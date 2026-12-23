"""Bounded, identified public HTTP reads and evidence-based media handling."""
import contextlib
import datetime as dt
import hashlib
import html
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

VERSION = '0.15.1'
ROOT = Path(__file__).resolve().parents[1]
CC0 = 'https://creativecommons.org/publicdomain/zero/1.0/'
PDM = 'https://creativecommons.org/publicdomain/mark/1.0/'
MAX_FILE = 96 * 1024 * 1024
COOLDOWN = 15 * 60  # seconds a provider is left alone after a 429 or a challenge
REGISTRY = json.loads((ROOT / 'providers.json').read_text())
PROXY_DENIAL = re.compile(r'Tunnel connection failed: 40[37]')


class Refused(Exception):
    def __init__(self, kind, message):
        super().__init__(message)
        self.kind = kind


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def clean(value):
    return html.unescape(re.sub(r'<[^>]+>', '', str(value or ''))).strip()[:4000]


def endpoint(base, **params):
    return base + '?' + urllib.parse.urlencode(params)


def https(url):
    # Preserve provider-returned host/path; never invent a CDN or fallback host.
    return urllib.parse.quote(str(url).replace('http://', 'https://', 1), safe=':/?&=%+,;@!$()')


def validate_url(url, domains):
    p = urllib.parse.urlsplit(url)
    try:
        port = p.port
    except ValueError:
        raise Refused('unsafe_url', 'Invalid port')
    if (p.scheme != 'https' or p.username or p.password or port not in (None, 443)
            or p.fragment or any(ord(c) < 33 for c in url)):
        raise Refused('unsafe_url', 'Only public HTTPS provider URLs without credentials are allowed')
    host = (p.hostname or '').lower()
    if not any(host == d or (d.startswith('.') and host.endswith(d)) for d in domains):
        raise Refused('unapproved_host', 'Provider returned an unreviewed host: ' + host)
    return url


def classify(status, headers):
    if headers.get('cf-mitigated') == 'challenge':
        return 'cloudflare_challenge'
    if status in (401, 403):
        return 'access_denied'
    if status == 429:
        return 'rate_limited'
    if status >= 500:
        return 'server_error'
    return 'http_error'


class Client:
    def __init__(self, provider, state, host, model, fresh=False):
        if provider not in REGISTRY:
            raise Refused('unknown_provider', provider)
        self.provider, self.policy = provider, REGISTRY[provider]
        if self.policy['policy'] != 'documented':
            raise Refused('policy_hold', self.policy['reason'])
        if not model.strip() or any(ord(c) < 32 for c in model):
            raise Refused('invalid_model', 'Supply the actual agent model identifier')
        self.state, self.host, self.model, self.fresh = Path(state), host, model, fresh
        if ROOT == self.state.resolve() or ROOT in self.state.resolve().parents:
            raise Refused('package_output', 'Keep operational state outside the plugin package')
        self.state.mkdir(parents=True, exist_ok=True)
        self.ua = (f'FrameCoreOpenAssets/{VERSION} '
                   '(https://github.com/FrameCoreWorks/framecore-open-assets; '
                   f'host={host}; model={model})')
        self.trace = []
        self.requests = 0

    @contextlib.contextmanager
    def serial(self):
        # OS-owned locks are released even if a process exits unexpectedly. Keep the
        # lock file: unlinking an inode can let two processes lock different files.
        lock = self.state / (self.provider + '.lock')
        fd = os.open(lock, os.O_CREAT | os.O_RDWR, 0o600)
        acquired = False
        try:
            if os.name == 'nt':
                import msvcrt
                if os.fstat(fd).st_size == 0:
                    os.write(fd, b'0')
                os.lseek(fd, 0, os.SEEK_SET)
                try:
                    msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                except OSError:
                    raise Refused('busy', 'Another request owns this provider lock; do not run concurrent requests')
            else:
                import fcntl
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    raise Refused('busy', 'Another request owns this provider lock; do not run concurrent requests')
            acquired = True
            stamp = self.state / (self.provider + '.last')
            last = float(stamp.read_text()) if stamp.exists() else 0
            delay = self.policy['min_interval_seconds'] - (time.time() - last)
            if delay > 0:
                time.sleep(delay)
            yield
        finally:
            try:
                if acquired:
                    (self.state / (self.provider + '.last')).write_text(str(time.time()))
            finally:
                os.close(fd)

    def paused(self):
        """Refuse without a request while this provider's pause lasts (see `pause`)."""
        try:
            row = json.loads((self.state / (self.provider + '.pause')).read_text())
            left, kind = float(row['until']) - time.time(), str(row['kind'])
        except (OSError, ValueError, KeyError, TypeError):
            return
        if left > 0:
            raise Refused(kind, f'{self.provider} refused this address earlier and is left alone for {int(left // 60) + 1} '
                                'more min; no request was sent. Use another provider of the same category')

    def pause(self, kind, headers):
        after = str(headers.get('retry-after', ''))
        wait = max(COOLDOWN, min(int(after), 86400) if after.isdigit() else 0)
        (self.state / (self.provider + '.pause')).write_text(json.dumps({'until': time.time() + wait, 'kind': kind}))

    def get(self, url, hypothesis, cap=8 * 1024 * 1024, accept='application/json'):
        url = validate_url(https(url), self.policy['allowed_domains'])
        if not hypothesis:
            raise Refused('missing_hypothesis', 'Name what this request tests')
        if self.requests >= 30:
            raise Refused('request_budget', 'This command reached its 30-request budget')
        self.requests += 1
        event = {'utc': utc(), 'provider': self.provider, 'url': url, 'hypothesis': hypothesis,
                 'request_headers': {'User-Agent': self.ua, 'Accept': accept}, 'redirects': []}
        cache_key = hashlib.sha256((url + accept).encode()).hexdigest()
        cache = self.state / (cache_key + '.cache.json')
        cached = None
        if cache.exists() and not self.fresh:
            try:
                cached = json.loads(cache.read_text())
                if cached['expires'] > time.time():
                    event.update({'cache_hit': True, 'http_status': None, 'headers': cached['headers']})
                    self.trace.append(event)
                    return cached['body'].encode(), cached['headers']
            except (ValueError, KeyError):
                cached = None
        self.paused()
        # No cookies, browser headers, credentials, proxy rotation or hidden retries.
        owner = self
        class Redirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, req, fp, code, msg, headers, newurl):
                validate_url(newurl, owner.policy['allowed_domains'])
                if len(event['redirects']) >= 5:
                    raise Refused('redirect_limit', 'Too many redirects')
                event['redirects'].append({'status': code, 'url': newurl})
                return super().redirect_request(req, fp, code, msg, headers, newurl)
        headers = dict(event['request_headers'])
        if cached and cached.get('etag') and not self.fresh:
            headers['If-None-Match'] = cached['etag']
        import sys
        print(json.dumps({'next_request': event}), file=sys.stderr, flush=True)
        try:
            with self.serial():
                start = time.monotonic()
                opener = urllib.request.build_opener(Redirect())
                try:
                    response = opener.open(urllib.request.Request(url, headers=headers), timeout=25)
                except urllib.error.HTTPError as exc:
                    response = exc
                with response:
                    h = {k.lower(): v for k, v in response.headers.items() if k.lower() in
                         ('content-type', 'content-length', 'cache-control', 'etag', 'last-modified',
                          'retry-after', 'cf-mitigated', 'cf-ray')}
                    event.update({'http_status': response.status, 'headers': h, 'final_url': response.url})
                    if response.status == 304 and cached:
                        event['revalidated'] = True
                        return cached['body'].encode(), cached['headers']
                    if response.status != 200:
                        raise Refused(classify(response.status, h), 'HTTP ' + str(response.status) + '; stop this provider')
                    if h.get('cf-mitigated') == 'challenge':
                        raise Refused('cloudflare_challenge', 'Stop this provider')
                    if int(h.get('content-length', '0')) > cap:
                        raise Refused('size_limit', 'Advertised file exceeds the byte budget')
                    chunks, size = [], 0
                    while True:
                        part = response.read(min(65536, cap + 1 - size))
                        if not part:
                            break
                        chunks.append(part)
                        size += len(part)
                        if size > cap or time.monotonic() - start > (60 if cap <= 16 * 1024 * 1024 else 180):
                            raise Refused('size_or_time_limit', 'Response exceeded its byte or time budget')
                    body = b''.join(chunks)
                    event.update({'bytes': size, 'sha256': hashlib.sha256(body).hexdigest()})
                    if body.lstrip()[:100].lower().startswith((b'<!doctype html', b'<html')) or 'text/html' in h.get('content-type', ''):
                        raise Refused('html_response', 'Received HTML instead of the requested data')
                    cc = h.get('cache-control', '').lower()
                    ttl = re.search(r'(?:^|[, ])max-age=(\d+)', cc)
                    # Cache only JSON; no-store/no-cache/private prohibit reuse here.
                    if accept != '*/*' and ttl and not any(x in cc for x in ('no-store', 'no-cache', 'private')):
                        try:
                            text = body.decode(); json.loads(text)
                            cache.write_text(json.dumps({'expires': time.time() + min(int(ttl[1]), 86400),
                                                         'body': text, 'headers': h, 'etag': h.get('etag')}))
                        except (ValueError, UnicodeError):
                            pass
                    elif cache.exists():
                        cache.unlink()
                    return body, h
        except Refused as exc:
            event['error'] = exc.kind
            if exc.kind in ('rate_limited', 'cloudflare_challenge'):
                self.pause(exc.kind, event.get('headers', {}))
            raise
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
            event['error'] = type(exc).__name__
            if PROXY_DENIAL.search(str(exc)):
                # The host's own egress policy refused the tunnel; the provider was never reached.
                host = urllib.parse.urlsplit(url).hostname
                event['error'] = 'network_blocked'
                raise Refused('network_blocked', 'This environment\'s network policy blocks ' + host +
                              '; the provider was not contacted. Allow the hosts printed by `runtime.py domains`, '
                              'or work where the internet is open') from exc
            raise Refused('transport_error', str(exc)) from exc
        finally:
            event['ended_utc'] = utc()
            self.trace.append(event)

    def json(self, url, hypothesis, accept='application/json'):
        body, _ = self.get(url, hypothesis, accept=accept)
        try:
            data = json.loads(body)
        except (ValueError, UnicodeError) as exc:
            raise Refused('invalid_json', 'Provider did not return JSON') from exc
        if isinstance(data, dict) and data.get('error'):
            raise Refused('api_error', clean(data['error']))
        return data


# Software-style licences (0.8.0, owner decision 2026-11-12) for icon and font sets. They allow commercial use but
# ask that the copyright notice and licence travel with the files, so an author is required (see `asset`).
PERMISSIVE = {'mit': 'MIT', 'isc': 'ISC', 'apache-2.0': 'Apache-2.0', 'bsd-2-clause': 'BSD-2-Clause',
              'bsd-3-clause': 'BSD-3-Clause', 'ofl-1.1': 'OFL-1.1'}
SPDX_CC = re.compile(r'(?i)cc-(by|by-sa)-(1\.0|2\.0|2\.5|3\.0|4\.0)')


def license_policy(value):
    token = str(value).strip().lower()
    if token in PERMISSIVE:
        return PERMISSIVE[token], 'eligible'
    if token == 'cc0-1.0':
        return 'CC0', 'eligible'
    m = SPDX_CC.fullmatch(str(value).strip())
    if m:
        value = f'https://creativecommons.org/licenses/{m[1].lower()}/{m[2]}/'
    p = urllib.parse.urlsplit(str(value).replace('http://', 'https://', 1))
    path = re.sub(r'/(?:deed|legalcode)(?:\.[a-zA-Z_-]+)?/?$', '', p.path).rstrip('/')
    if p.scheme == 'https' and p.hostname == 'creativecommons.org' and not p.username:
        if path == '/publicdomain/zero/1.0':
            return 'CC0', 'eligible'
        if path in ('/publicdomain/mark/1.0', '/share-your-work/public-domain/pdm'):
            return 'PDM', 'eligible'
        m = re.fullmatch(r'/licenses/(by|by-sa)/(1\.0|2\.0|2\.5|3\.0|4\.0)', path)
        if m:
            return 'CC ' + m[1].upper() + ' ' + m[2], 'review_sa' if m[1] == 'by-sa' else 'eligible'
    return clean(value) or 'Unknown', 'blocked'


MUSIC_PLATFORM_WARNING = ('Platforms (YouTube, TikTok, Instagram, Facebook, Pinterest) detect music automatically and '
                          'can mute a film or file a claim (Content ID) even under a free licence such as CC BY or '
                          'public domain, because labels and distributors register catalogues; tell the user before '
                          'using it in a published film and keep the source page and licence as dispute evidence.')


def asset(provider, id, title, creator, source, variants, license_url, category, warnings=None, review=None,
          license_id=None):
    warnings = list(warnings or [])
    if category == 'music' and MUSIC_PLATFORM_WARNING not in warnings:
        warnings.append(MUSIC_PLATFORM_WARNING)
    license_name, status = license_policy(license_id or license_url)
    if review:
        status = review
    if (license_name.startswith('CC BY') or license_name in PERMISSIVE.values()) and not clean(creator):
        status = 'blocked'
    return {'schema_version': 1, 'provider': provider, 'id': str(id), 'title': clean(title),
            'creator': clean(creator), 'source_page': source, 'license': license_name,
            'license_url': license_url, 'rights_status': status, 'category': category,
            'variants': [v for v in variants if v.get('url')], 'warnings': warnings,
            'attribution': f'{clean(title)} — {clean(creator) or provider}. {source}. {license_name}: {license_url}',
            'retrieved_utc': utc()}


def match_words(text):
    text = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', str(text))
    return [w for w in re.split(r'[^a-z0-9#]+', text.lower()) if w]


def query_terms(query):
    return list(dict.fromkeys(match_words(query)))


# Words that name the medium or its quality rather than the subject, and small joining words; sources rarely repeat them in titles.
MEDIUM_WORDS = {'texture', 'textures', 'material', 'seamless', 'photo', 'photos', 'photograph', 'picture', 'pictures',
                'image', 'images', 'icon', 'icons', 'sound', 'sounds', 'effect', 'effects', 'sfx', 'music', 'video',
                'footage', 'font', 'fonts', 'free', 'hd', '2k', '4k', '8k', 'resolution', '3d', 'model', 'models',
                'a', 'an', 'the', 'in', 'of', 'for', 'with', 'and', 'on'}


def core_terms(query):
    """The query words that name the subject; all of them when nothing else is left."""
    terms = query_terms(query)
    return [t for t in terms if t not in MEDIUM_WORDS] or terms


def match_score(terms, *texts):
    """How many query words start a word in the texts: "door" finds "Doors", "rain" does not find "train"."""
    found = [w for text in texts for w in match_words(text)]
    return sum(1 for t in terms if any(w.startswith(t) for w in found))


def variant(url, label='', **extra):
    return {'url': https(url), 'label': label, **extra}


SVG_DANGEROUS_TAGS = {'script', 'foreignobject', 'iframe', 'object', 'embed', 'audio', 'video', 'canvas', 'handler', 'listener'}
MAX_SVG = 2 * 1024 * 1024


def decode_svg(path):
    """Accept only static, self-contained SVG: no scripts, event handlers, external references or entities."""
    import xml.etree.ElementTree as ET
    raw = path.read_bytes()
    if len(raw) > MAX_SVG:
        raise Refused('svg_limit', 'SVG exceeds 2 MiB')
    text = raw.decode('utf-8', 'replace')
    low = text.lower()
    if '<!doctype' in low or '<!entity' in low or 'xml-stylesheet' in low:
        raise Refused('unsafe_svg', 'SVG declares a DOCTYPE, entity or stylesheet')
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        raise Refused('not_media', 'SVG is not well-formed XML') from exc
    if root.tag.rsplit('}', 1)[-1].lower() != 'svg':
        raise Refused('not_media', 'Root element is not svg')
    for el in root.iter():
        tag = str(el.tag).rsplit('}', 1)[-1].lower()
        if tag in SVG_DANGEROUS_TAGS:
            raise Refused('unsafe_svg', 'SVG contains an active element: ' + tag)
        if tag == 'style' and re.search(r'@import|url\(\s*[\'"]?(?!#)', el.text or '', re.I):
            raise Refused('unsafe_svg', 'SVG style loads an external resource')
        for key, val in el.attrib.items():
            name = key.rsplit('}', 1)[-1].lower()
            v = str(val).strip().lower()
            if name.startswith('on') or 'javascript:' in v or 'data:text/html' in v:
                raise Refused('unsafe_svg', 'SVG contains an event handler or script URL')
            if name == 'href' and not v.startswith('#'):
                raise Refused('unsafe_svg', 'SVG references an external resource')
            if name == 'style' and re.search(r'@import|url\(\s*[\'"]?(?!#)', v):
                raise Refused('unsafe_svg', 'SVG style loads an external resource')
    return {'kind': 'vector', 'format': 'SVG', 'viewBox': root.attrib.get('viewBox'), 'elements': sum(1 for _ in root.iter()),
            'active_content': False}


def decode_font(path, prefix):
    size = path.stat().st_size
    kind = prefix[:4]
    if size > 16 * 1024 * 1024:
        raise Refused('font_limit', 'Font file exceeds 16 MiB')
    if kind in (b'wOF2', b'wOFF'):
        if int.from_bytes(prefix[8:12], 'big') != size or int.from_bytes(prefix[12:14], 'big') < 1:
            raise Refused('not_media', 'WOFF header length or table count is inconsistent')
        return {'kind': 'font', 'format': kind.decode(), 'tables': int.from_bytes(prefix[12:14], 'big'),
                'loaded_by_renderer': False}
    try:
        from PIL import ImageFont
        face = ImageFont.truetype(str(path), 24)
        family, style = face.getname()
    except ImportError:
        raise Refused('decoder_missing', 'Pillow is required to verify fonts')
    except OSError as exc:
        raise Refused('not_media', 'FreeType could not load the font') from exc
    return {'kind': 'font', 'format': 'OpenType' if kind == b'OTTO' else 'TrueType', 'family': family, 'style': style,
            'loaded_by_renderer': True}


def decode(path):
    prefix = path.read_bytes()[:16]
    if prefix.startswith(b'glTF'):
        import gltf
        return gltf.inspect(path.read_bytes())
    if prefix.startswith((b'\xff\xd8', b'\x89PNG', b'GIF8', b'RIFF')) and not prefix[8:12] == b'WAVE':
        try:
            from PIL import Image
            Image.MAX_IMAGE_PIXELS = 40_000_000
            with Image.open(path) as im:
                if im.width * im.height > 40_000_000:
                    raise Refused('pixel_limit', 'Image exceeds 40 million pixels')
                im.load()
                return {'kind': 'image', 'format': im.format, 'width': im.width, 'height': im.height}
        except ImportError:
            raise Refused('decoder_missing', 'Pillow is required to verify images')
    if prefix.startswith(b'PK\x03\x04'):
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = 40_000_000
        count, unverified = 0, []
        with zipfile.ZipFile(path) as z:
            members = z.infolist()
            if len(members) > 100 or sum(x.file_size for x in members) > 128 * 1024 * 1024:
                raise Refused('archive_limit', 'Archive expands beyond its budget')
            for info in members:
                if info.is_dir():
                    continue
                if info.filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                    with Image.open(io.BytesIO(z.read(info))) as im:
                        if im.width * im.height > 40_000_000:
                            raise Refused('pixel_limit', 'Archive image exceeds 40 million pixels')
                        im.load(); count += 1
                elif info.filename.lower().endswith(('.blend', '.usdc', '.usda', '.mtlx', '.tres')):
                    unverified.append(info.filename)
                elif not info.filename.lower().endswith(('.txt', '.json', '.xml', '.md')):
                    raise Refused('unsupported_archive', 'Archive contains an unsupported member')
            if not count:
                raise Refused('not_media', 'No decodable images in archive')
            if z.testzip() is not None:
                raise Refused('archive_crc', 'Archive CRC verification failed')
        return {'kind': 'image_package', 'decoded_images': count, 'extracted': False,
                'crc_verified': True, 'unverified_project_members': unverified,
                'warning': 'Only raster images decoded; project files are not executed or approved for execution.'}
    head = path.read_bytes()[:512].lstrip(b'\xef\xbb\xbf \t\r\n').lower()
    if head.startswith((b'<svg', b'<?xml')):
        return decode_svg(path)
    if prefix[:4] in (b'wOF2', b'wOFF', b'\x00\x01\x00\x00', b'OTTO', b'true', b'ttcf'):
        return decode_font(path, prefix)
    if not shutil.which('ffprobe') or not shutil.which('ffmpeg'):
        raise Refused('decoder_missing', 'FFprobe and FFmpeg are required to verify audio/video')
    if not (prefix.startswith((b'ID3', b'OggS', b'fLaC', b'\x1aE\xdf\xa3'))
            or prefix[4:8] == b'ftyp' or prefix[:4] == b'RIFF' and prefix[8:12] == b'WAVE'
            or len(prefix) > 1 and prefix[0] == 255 and prefix[1] & 224 == 224):
        raise Refused('unsupported_media', 'No supported audio/video signature; playlists and active documents are refused')
    # Local files only; no playlist/network protocols or executable SVG/HTML payloads.
    formats = 'mov,matroska,mp3,wav,ogg,flac,aac'
    probe = subprocess.run(['ffprobe', '-v', 'error', '-protocol_whitelist', 'file,pipe', '-format_whitelist', formats,
                            '-show_streams', '-show_format', '-of', 'json', str(path)],
                           capture_output=True, text=True, timeout=30)
    if probe.returncode:
        raise Refused('not_media', 'FFprobe could not parse the downloaded file')
    data = json.loads(probe.stdout)
    streams = [s for s in data.get('streams', []) if s.get('codec_type') in ('audio', 'video')
               and not (s.get('disposition') or {}).get('attached_pic')]
    if not streams:
        raise Refused('not_media', 'No audio or video stream')
    run = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-threads', '2',
                          '-protocol_whitelist', 'file,pipe', '-format_whitelist', formats,
                          '-i', str(path), '-f', 'null', '-'],
                         capture_output=True, timeout=90)
    if run.returncode:
        raise Refused('decode_failed', 'Full media decode failed')
    return {'kind': 'video' if any(s['codec_type'] == 'video' for s in streams) else 'audio',
            'duration_seconds': data.get('format', {}).get('duration'),
            'codecs': [s.get('codec_name') for s in streams], 'full_decode': True}


def fetch(client, v, cap, why):
    """The bytes of one variant. A model kept in several files, or with collision shapes, becomes one clean GLB."""
    body, headers = client.get(v['url'], why, cap=cap, accept='*/*')
    if not v.get('parts') and v.get('tidy') != 'colliders':
        return body, headers, {}
    import gltf
    source = [{'url': v['url'], 'bytes': len(body), 'sha256': hashlib.sha256(body).hexdigest()}]
    if v.get('parts'):
        files, left = {}, cap - len(body)
        for name, url in v['parts'].items():
            files[name], _ = client.get(url, 'Fetch a file this 3D model is made of', cap=left, accept='*/*')
            left -= len(files[name])
            source.append({'url': url, 'bytes': len(files[name]), 'sha256': hashlib.sha256(files[name]).hexdigest()})
        return gltf.pack(body, files), headers, {'source_files': source, 'changes': 'Joined into one GLB; geometry and textures unchanged'}
    clean, count = gltf.without_colliders(body)
    if not count:
        return body, headers, {}
    return clean, headers, {'source_files': source, 'changes': f'{count} invisible collision shape(s) taken out of the scene'}


def download(client, item, target, choice=0, accept_sa=False, review_note=None, max_bytes=MAX_FILE, technical_only=False,
             provenance=None):
    if item['provider'] != client.provider:
        raise Refused('provider_mismatch', 'Result belongs to another provider')
    status = item['rights_status']
    if technical_only and status in ('review_sa', 'review_nasa', 'review_jurisdiction'):
        pass
    elif status == 'review_sa' and accept_sa:
        pass
    elif status in ('review_nasa', 'review_jurisdiction') and review_note:
        pass
    elif status != 'eligible':
        raise Refused('rights_blocked', 'Resolve this asset rights gate before downloading: ' + status)
    target = Path(target)
    sidecar = Path(str(target) + '.asset.json')
    if target.exists() or sidecar.exists() or target.is_symlink():
        raise Refused('output_exists', 'Choose a new output path; existing files are never overwritten')
    if ROOT == target.resolve() or ROOT in target.resolve().parents:
        raise Refused('package_output', 'Save downloaded assets outside the plugin package')
    v = item['variants'][choice]
    if v.get('bytes', 0) and int(v['bytes']) > max_bytes:
        raise Refused('size_limit', 'Select a smaller provider rendition')
    if client.provider == 'sfxmint':
        # This local count is conservative; the provider additionally enforces the network-wide quota.
        with client.serial():
            quota = client.state / ('sfxmint-' + utc()[:10] + '.json')
            used = json.loads(quota.read_text()) if quota.exists() else []
            if item['id'] not in used and len(used) >= 20:
                raise Refused('daily_quota', '20 distinct SFXMint sounds reserved today; stop until UTC midnight')
            if item['id'] not in used:
                used.append(item['id']); quota.write_text(json.dumps(used))
    body, headers, made = fetch(client, v, max_bytes, 'Download the selected rights-reviewed rendition and verify its media bytes')
    digest = hashlib.sha256(body).hexdigest()
    if v.get('sha256') and digest != v['sha256']:
        raise Refused('hash_mismatch', 'Provider SHA-256 differs from downloaded bytes')
    if v.get('bytes') and len(body) != int(v['bytes']):
        raise Refused('size_mismatch', 'Provider byte count differs from downloaded bytes')
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=target.parent, suffix=target.suffix)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(body)
        measured = decode(Path(tmp))
        if item['category'] in ('audio', 'music', 'sfx') and measured['kind'] != 'audio':
            raise Refused('wrong_media_type', 'Expected audio, received a different medium')
        if item['category'] in ('photos', 'graphics') and measured['kind'] not in ('image', 'image_package'):
            raise Refused('wrong_media_type', 'Expected an image or texture package')
        if item['category'] == 'photos' and measured['kind'] != 'image':
            raise Refused('wrong_media_type', 'Expected a single raster image')
        if item['category'] == 'icons' and measured['kind'] != 'vector':
            raise Refused('wrong_media_type', 'Expected a static SVG icon')
        if item['category'] == 'fonts' and measured['kind'] != 'font':
            raise Refused('wrong_media_type', 'Expected a font file')
        if item['category'] == 'video' and measured['kind'] != 'video':
            raise Refused('wrong_media_type', 'Expected video, received a different medium')
        if item['category'] == 'models' and measured['kind'] != 'model':
            raise Refused('wrong_media_type', 'Expected a 3D model')
        record = {**item, 'selected_variant': v, 'saved_path': str(target.resolve()),
                  'sha256': digest, 'bytes': len(body), 'response_headers': headers,
                  'verification': measured, 'rights_review_note': review_note,
                  'share_alike_accepted': accept_sa, 'technical_test_only': technical_only,
                  'downloaded_utc': utc(),
                  # Additive provenance (0.3.0): consumers read by key, so existing fields keep their meaning.
                  'hash_source': 'provider' if v.get('sha256') else 'local_only',
                  'host': client.host, 'model': client.model, 'runtime_version': VERSION,
                  'trace_sha256': hashlib.sha256(json.dumps(client.trace, sort_keys=True).encode()).hexdigest(),
                  **made, **{k: val for k, val in (provenance or {}).items() if k not in item}}
        created_target = created_sidecar = False
        try:
            with target.open('xb') as f:
                created_target = True
                f.write(body)
            with sidecar.open('x') as f:
                created_sidecar = True
                json.dump(record, f, indent=2); f.write('\n')
        except Exception:
            if created_sidecar:
                sidecar.unlink(missing_ok=True)
            if created_target:
                target.unlink(missing_ok=True)
            raise
        return record
    finally:
        Path(tmp).unlink(missing_ok=True)


def slice_sprite(source, out_dir, samples='all'):
    """Cut a downloaded sprite file (button-sounds/1 layout) into single press/release WAV files with sidecars.

    Reads the source's own sidecar, refuses a source whose bytes no longer match it, never overwrites, writes every
    piece with its own sidecar carrying the parent's licence, creator and provenance plus the cut segment.
    """
    source = Path(source)
    sidecar = Path(str(source) + '.asset.json')
    if not source.is_file() or not sidecar.is_file():
        raise Refused('missing_source', 'Slice a file downloaded by this runtime, with its .asset.json sidecar')
    parent = json.loads(sidecar.read_text())
    layout = (parent.get('selected_variant') or {}).get('sprite')
    if not layout or layout.get('layout') != 'button-sounds/1':
        raise Refused('not_a_sprite', 'This file has no sprite layout; only sprite sounds can be sliced')
    if hashlib.sha256(source.read_bytes()).hexdigest() != parent.get('sha256'):
        raise Refused('hash_mismatch', 'The file differs from its sidecar; download it again before slicing')
    if not shutil.which('ffmpeg'):
        raise Refused('decoder_missing', 'FFmpeg is required to slice audio')
    segments = {f'{kind}{n}': seg for kind in ('down', 'up')
                for n, seg in enumerate(layout[kind + '_ms'], 1)}
    wanted = list(segments) if samples == 'all' else [s.strip() for s in str(samples).split(',') if s.strip()]
    unknown = [s for s in wanted if s not in segments]
    if unknown or not wanted:
        raise Refused('invalid_segment', 'Unknown segment(s): ' + ', '.join(unknown) + '; use ' + ', '.join(segments))
    out_dir = Path(out_dir)
    if ROOT == out_dir.resolve() or ROOT in out_dir.resolve().parents:
        raise Refused('package_output', 'Save sliced assets outside the plugin package')
    stem = source.stem
    targets = [(name, out_dir / f'{stem}-{name}.wav') for name in wanted]
    for _, t in targets:
        if t.exists() or t.is_symlink() or Path(str(t) + '.asset.json').exists():
            raise Refused('output_exists', 'Choose a new output folder; existing files are never overwritten')
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for name, target in targets:
        start, length = segments[name]
        fade = 0.004
        fd, tmp = tempfile.mkstemp(dir=out_dir, suffix='.wav')
        os.close(fd)
        try:
            run = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-protocol_whitelist', 'file,pipe',
                                  '-i', str(source), '-af',
                                  f'atrim=start={start / 1000:.3f}:duration={length / 1000:.3f},asetpts=PTS-STARTPTS,'
                                  f'afade=t=out:st={length / 1000 - fade:.3f}:d={fade}',
                                  '-c:a', 'pcm_s24le', tmp], capture_output=True, timeout=60)
            if run.returncode:
                raise Refused('slice_failed', 'FFmpeg could not cut segment ' + name)
            body = Path(tmp).read_bytes()
            measured = decode(Path(tmp))
            if measured['kind'] != 'audio':
                raise Refused('wrong_media_type', 'Slice is not audio')
            with target.open('xb') as f:
                f.write(body)
            record = {**{k: v for k, v in parent.items() if k not in ('response_headers', 'trace')},
                      'id': f"{parent['id']}/{name}", 'title': f"{parent['title']} ({name})",
                      'saved_path': str(target.resolve()), 'sha256': hashlib.sha256(body).hexdigest(),
                      'bytes': len(body), 'verification': measured, 'hash_source': 'local_only',
                      'derived_from': {'saved_path': parent.get('saved_path'), 'sha256': parent.get('sha256'),
                                       'segment': name, 'start_ms': start, 'duration_ms': length,
                                       'operation': 'ffmpeg cut to 24-bit WAV with a 4 ms fade-out'},
                      'sliced_utc': utc(), 'runtime_version': VERSION}
            with Path(str(target) + '.asset.json').open('x') as f:
                json.dump(record, f, indent=2); f.write('\n')
            written.append({'segment': name, 'path': str(target.resolve()), 'sha256': record['sha256'],
                            'duration_seconds': measured.get('duration_seconds')})
        finally:
            Path(tmp).unlink(missing_ok=True)
    return {'status': 'PASS', 'source': str(source.resolve()), 'license': parent.get('license'),
            'creator': parent.get('creator'), 'pieces': written}

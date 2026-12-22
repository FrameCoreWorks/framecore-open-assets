"""USC optical and magnetic sound-effect libraries on the Internet Archive (Hollywood effects, 1930s to 1980s).

The collection `usc-sound-effect-archive` holds 180 items, all labelled CC0 by the uploader (checked 2026-12-22):
the Gold and Red libraries transferred from 1930s and 1940s optical film and the Sunset Editorial library, digitised
by Craig Smith. A search reads the matching items and ranks their single files by name, so each result is one
sound, not a whole reel.
"""
import urllib.parse

from core import asset, variant, endpoint, license_policy, MAX_FILE, query_terms, match_score as score

SEARCH = 'https://archive.org/advancedsearch.php'
META = 'https://archive.org/metadata/'
DOWNLOAD = 'https://archive.org/download/'
DETAILS = 'https://archive.org/details/'
COLLECTION = 'usc-sound-effect-archive'
FORMATS = (('VBR MP3', 'mp3'), ('Flac', 'flac'), ('24bit Flac', 'flac'), ('WAVE', 'wav'))
ITEMS = 3


def sounds(identifier, files):
    """Group the MP3, FLAC and WAV renditions of one recording under its file stem."""
    order = {name: i for i, (name, _) in enumerate(FORMATS)}
    found = {}
    for f in sorted((f for f in files if f.get('format') in order), key=lambda f: order[f['format']]):
        size = int(f.get('size') or 0)
        if not size or size > MAX_FILE or f.get('private') == 'true':
            continue
        stem, ext = f['name'].rsplit('.', 1)[0], dict(FORMATS)[f['format']]
        url = DOWNLOAD + urllib.parse.quote(identifier, safe='') + '/' + urllib.parse.quote(f['name'], safe='')
        found.setdefault(stem, []).append(variant(url, ext, bytes=size))
    return found


def search(client, query, category, limit):
    terms = query_terms(query)
    if not terms:
        return []
    q = f'collection:{COLLECTION} AND (' + ' OR '.join(terms) + ')'
    data = client.json(endpoint(SEARCH, q=q, rows=50, output='json') + '&fl%5B%5D=identifier&fl%5B%5D=title',
                       'Search the USC sound-effect collection for items that mention the query words')
    docs = sorted(data.get('response', {}).get('docs', []),
                  key=lambda d: (-score(terms, d.get('title'), d['identifier']), d['identifier']))
    ranked = []
    for doc in docs[:ITEMS]:
        ident = doc['identifier']
        meta = client.json(META + urllib.parse.quote(ident, safe=''),
                           'Read the item metadata (licence URL) and its real file list')
        m = meta.get('metadata', {})
        licence_url = m.get('licenseurl') or ''
        if license_policy(licence_url)[1] != 'eligible':
            continue
        for stem, variants in sounds(ident, meta.get('files', [])).items():
            hit = score(terms, stem)
            item_hit = score(terms, m.get('title'))
            if hit or item_hit:
                ranked.append((-(2 * hit + item_hit), ident, stem, str(m.get('title') or ident), licence_url, variants))
    out = []
    for _, ident, stem, title, licence_url, variants in sorted(ranked, key=lambda r: r[:3])[:limit]:
        out.append(asset('usc', f'{ident}/{stem}', f'{title}: {stem.rsplit("/", 1)[-1]}',
                         'USC sound-effect libraries, digitised by Craig Smith',
                         DETAILS + urllib.parse.quote(ident, safe=''), variants, licence_url, category,
                         ['The CC0 label is declared by the uploader and is not verified by the Internet Archive; '
                          'keep the item page and licence URL as evidence.',
                          'Vintage film recording: expect hiss and narrow bandwidth; some noise reduction helps.',
                          'Platform Content ID claims can still occur; the licence URL is the dispute evidence.']))
    return out

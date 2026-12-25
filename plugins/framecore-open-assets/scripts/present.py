"""Short views of a signed search result: a compact listing and a numbered contact sheet. Neither replaces the file."""
import io
from pathlib import Path
import zipfile

from core import ROOT, Client, Refused, core_terms, fetch, match_score

CELL_W, CELL_H, LABEL, COLUMNS = 360, 270, 26, 4
MAX_PREVIEW = 16 * 1024 * 1024
MAX_PIXELS = 40_000_000


def matched(item, terms):
    return match_score(terms, item['title'])


def rank(items, query):
    """Blocked items last, then titles naming more of the query; the final word (usually the noun) breaks ties."""
    terms = core_terms(query)
    return sorted(items, key=lambda i: (i['rights_status'] == 'blocked',
                                        -(matched(i, terms) + 0.5 * matched(i, terms[-1:]))))


def files_line(variants, shown=8):
    def one(v):
        size = f" {int(v['bytes']) / 1e6:.1f} MB" if v.get('bytes') else ''
        length = f" {round(float(v['duration_seconds']))} s" if v.get('duration_seconds') else ''
        return (v.get('label') or 'file') + size + length
    more = f'; +{len(variants) - shown} more in the file' if len(variants) > shown else ''
    return '; '.join(f'{n}={one(v)}' for n, v in enumerate(variants[:shown])) + more


def listing(payload, path):
    """Everything a person needs to choose, without the request trace and repeated warnings."""
    items = payload['items']
    out = [f"{len(items)} result(s) for \"{payload['query']}\" ({payload['category']}), signed file: {path}"]
    notes = {}
    for n, i in enumerate(items):
        out.append(f"#{n} {i['provider']} | {i['title']} | {i['creator'] or 'creator unknown'} | {i['license']} | "
                   f"{i['rights_status']}\n   page: {i['source_page']}\n   variants: {files_line(i['variants'])}")
        for w in i['warnings']:
            notes.setdefault(w, []).append(n)
    if notes:
        out.append('Warnings:')
        out += [f"- {'all' if len(ns) == len(items) else ', '.join(f'#{n}' for n in ns)}: {w}" for w, ns in notes.items()]
    terms = core_terms(payload['query'])
    if items and terms and not any(matched(i, terms) for i in items):
        out.append(f"No title names {' or '.join(terms)}: check that these fit, or try another word before offering them.")
    if not items:
        out.append('No candidates returned. Check the failures below before drawing conclusions.' if payload.get('failed_providers')
                   else 'No matches. Try one plain English noun in the same source.')
    out += [f"Failed: {f['provider']} ({f['error']}): {f['message']}" for f in payload.get('failed_providers', [])]
    return '\n'.join(out)


def preview_variant(item):
    """The lightest image of an item: by advertised size, else by its label, else the first."""
    variants = item['variants']
    sized = [v for v in variants if v.get('bytes')]
    if sized:
        return min(sized, key=lambda v: int(v['bytes']))
    for word in ('thumb', 'small', 'quarter', '800', 'web'):
        for v in variants:
            if word in v.get('label', '').lower():
                return v
    return variants[0]


def open_image(body):
    """Decode one picture, or the colour map inside a texture ZIP, within fixed limits."""
    from PIL import Image
    if body.startswith(b'PK\x03\x04'):
        with zipfile.ZipFile(io.BytesIO(body)) as z:
            pictures = [m for m in z.infolist() if m.filename.lower().endswith(('.jpg', '.jpeg', '.png'))
                        and m.file_size <= MAX_PREVIEW]
            if not pictures:
                raise Refused('not_media', 'No picture in the archive')
            best = next((m for m in pictures if 'color' in m.filename.lower()), pictures[0])
            body = z.read(best)
    with Image.open(io.BytesIO(body), formats=('JPEG', 'PNG', 'GIF', 'WEBP', 'TIFF')) as im:
        if im.width * im.height > MAX_PIXELS:
            raise Refused('pixel_limit', 'Preview exceeds 40 million pixels')
        im.draft('RGB', (CELL_W * 2, CELL_H * 2))
        return im.convert('RGB')


def sheet(payload, target, state, host, model, indexes=None):
    """Draw up to 16 results as one numbered picture so that a person or a model can choose by eye."""
    if payload['category'] not in ('photos', 'graphics', 'models'):
        raise Refused('unsupported_category', 'A contact sheet needs photos, graphics or 3D models')
    if not payload['items']:
        raise Refused('empty_results', 'This search returned no items to preview.')
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        raise Refused('decoder_missing', 'Pillow is required to draw a contact sheet')
    target = Path(target)
    if ROOT == target.resolve() or ROOT in target.resolve().parents:
        raise Refused('package_output', 'Write operational output outside the plugin package')
    if target.suffix.lower() not in ('.jpg', '.jpeg', '.png'):
        raise Refused('unsupported_media', 'Name the contact sheet .jpg or .png')
    if target.exists() or target.is_symlink():
        raise Refused('output_exists', 'Output already exists: ' + str(target))
    items = payload['items']
    wanted = list(range(len(items))) if indexes is None else indexes
    if any(n < 0 or n >= len(items) for n in wanted):
        raise Refused('invalid_index', 'Use result numbers from the search listing')
    open_items = [n for n in wanted if items[n]['rights_status'] != 'blocked' and items[n]['variants']]
    skipped = [{'index': n, 'reason': 'rights are blocked or no file is offered'} for n in wanted if n not in open_items]
    skipped += [{'index': n, 'reason': 'a sheet holds 16; ask for it with --items'} for n in open_items[16:]]
    clients, cells = {}, []
    for n in open_items[:16]:
        item = items[n]
        try:
            if item['provider'] not in clients:
                clients[item['provider']] = Client(item['provider'], state, host, model)
            body, _, _ = fetch(clients[item['provider']], preview_variant(item), MAX_PREVIEW,
                               'Fetch the smallest rendition for a numbered contact sheet')
            if payload['category'] == 'models':
                import gltf
                cells.append((n, item, gltf.draw(body, (CELL_W * 2, CELL_H * 2))))
            else:
                cells.append((n, item, open_image(body)))
        except Exception as exc:
            skipped.append({'index': n, 'reason': f"{getattr(exc, 'kind', 'not_media')}: {exc}"})
    if not cells:
        raise Refused('not_media', 'No preview could be drawn: ' + '; '.join(f"#{s['index']} {s['reason']}" for s in skipped))
    columns = min(COLUMNS, len(cells))
    rows = -(-len(cells) // columns)
    page = Image.new('RGB', (columns * CELL_W, rows * (CELL_H + LABEL)), (24, 24, 24))
    draw, font = ImageDraw.Draw(page), ImageFont.load_default(16)
    for place, (n, item, im) in enumerate(cells):
        x, y = place % columns * CELL_W, place // columns * (CELL_H + LABEL)
        im.thumbnail((CELL_W - 8, CELL_H - 8))
        page.paste(im, (x + (CELL_W - im.width) // 2, y + (CELL_H - im.height) // 2))
        draw.text((x + 8, y + CELL_H + 2), f"#{n}  {item['provider']}  {item['license'][:24]}", fill=(240, 240, 240), font=font)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as f:
        page.save(f, 'PNG' if target.suffix.lower() == '.png' else 'JPEG', quality=88)
    return {'status': 'PASS', 'saved_path': str(target.resolve()), 'shown': [n for n, _, _ in cells], 'skipped': skipped,
            'use': 'For choosing only: previews are not verified downloads and carry no asset record'}

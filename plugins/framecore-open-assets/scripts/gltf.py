"""glTF 2.0 / GLB: check a model, pack a .gltf with its files into one GLB, and draw a small preview. No external tools."""
import io
import json
import math
import struct

from core import Refused

MAX_JSON = 16 * 1024 * 1024
MAX_NODES = 20_000
MAX_DRAWN = 200_000
MAX_PIXELS = 40_000_000
SIZES = {5120: ('b', 1), 5121: ('B', 1), 5122: ('h', 2), 5123: ('H', 2), 5125: ('I', 4), 5126: ('f', 4)}
WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT2': 4, 'MAT3': 9, 'MAT4': 16}
IDENTITY = (1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)


def bad(message):
    return Refused('not_media', 'Not a usable GLB model: ' + message)


def split(body):
    """The JSON document and the binary chunk of a GLB."""
    if len(body) < 20 or body[:4] != b'glTF':
        raise bad('no glTF header')
    version, length, size, kind = struct.unpack('<IIII', body[4:20])
    if version != 2 or length != len(body) or kind != 0x4E4F534A or size > MAX_JSON or 20 + size > len(body):
        raise bad('wrong header')
    try:
        doc = json.loads(body[20:20 + size])
    except ValueError:
        raise bad('unreadable description')
    if not isinstance(doc, dict):
        raise bad('unreadable description')
    rest = body[20 + size:]
    if not rest:
        return doc, b''
    if len(rest) < 8:
        raise bad('cut-off data')
    size, kind = struct.unpack('<II', rest[:8])
    if kind != 0x004E4942 or 8 + size > len(rest):
        raise bad('cut-off data')
    return doc, rest[8:8 + size]


def view(doc, data, index):
    row = doc['bufferViews'][index]
    start, size = row.get('byteOffset', 0), row['byteLength']
    if row.get('buffer', 0) != 0 or start < 0 or size < 0 or start + size > len(data):
        raise bad('data outside the file')
    return data[start:start + size], row.get('byteStride')


def values(doc, data, index):
    """The rows of one accessor as tuples; normalised integers become 0..1."""
    row = doc['accessors'][index]
    letter, size = SIZES[row['componentType']]
    width, count = WIDTH[row['type']], row['count']
    if 'bufferView' not in row:
        return [(0,) * width] * min(count, MAX_DRAWN * 3)
    raw, stride = view(doc, data, row['bufferView'])
    stride, start = stride or size * width, row.get('byteOffset', 0)
    if count < 1 or start < 0 or stride < size * width or start + (count - 1) * stride + size * width > len(raw):
        raise bad('data outside the file')
    unpack = struct.Struct('<' + letter * width).unpack_from
    rows = [unpack(raw, start + n * stride) for n in range(count)]
    if row.get('normalized') and letter in 'BH':
        top = 255 if letter == 'B' else 65535
        rows = [tuple(v / top for v in r) for r in rows]
    return rows


def multiply(a, b):
    return tuple(sum(a[r + 4 * k] * b[k + 4 * c] for k in range(4)) for c in range(4) for r in range(4))


def local(node):
    if 'matrix' in node:
        return tuple(node['matrix'])
    x, y, z, w = node.get('rotation', (0, 0, 0, 1))
    sx, sy, sz = node.get('scale', (1, 1, 1))
    tx, ty, tz = node.get('translation', (0, 0, 0))
    return ((1 - 2 * (y * y + z * z)) * sx, 2 * (x * y + z * w) * sx, 2 * (x * z - y * w) * sx, 0,
            2 * (x * y - z * w) * sy, (1 - 2 * (x * x + z * z)) * sy, 2 * (y * z + x * w) * sy, 0,
            2 * (x * z + y * w) * sz, 2 * (y * z - x * w) * sz, (1 - 2 * (x * x + y * y)) * sz, 0, tx, ty, tz, 1)


def move(m, p):
    return tuple(m[r] * p[0] + m[4 + r] * p[1] + m[8 + r] * p[2] + m[12 + r] for r in range(3))


def parts(doc):
    """Every drawn primitive of the main scene with its place in the world."""
    nodes, scenes = doc.get('nodes', []), doc.get('scenes', [])
    roots = scenes[doc.get('scene', 0)].get('nodes', []) if scenes else range(len(nodes))
    stack, seen = [(n, IDENTITY) for n in roots], 0
    while stack:
        index, parent = stack.pop()
        seen += 1
        if seen > MAX_NODES:
            raise bad('too many or circular nodes')
        node = nodes[index]
        place = multiply(parent, local(node))
        stack += [(n, place) for n in node.get('children', [])]
        if 'mesh' in node:
            # A skinned mesh is placed by its skeleton, not by its own node.
            for primitive in doc['meshes'][node['mesh']]['primitives']:
                yield primitive, IDENTITY if 'skin' in node else place


def picture(doc, data, index):
    from PIL import Image
    row = doc['images'][index]
    if 'bufferView' not in row:
        raise bad('it needs a picture outside the file')
    raw, _ = view(doc, data, row['bufferView'])
    with Image.open(io.BytesIO(raw), formats=('PNG', 'JPEG', 'WEBP')) as im:
        if im.width * im.height > MAX_PIXELS:
            raise Refused('pixel_limit', 'A texture exceeds 40 million pixels')
        return im.convert('RGBA')


def inspect(body):
    """Check that a GLB is complete and self-contained, and measure what a person asks about first."""
    try:
        doc, data = split(body)
        if any(b.get('uri') for b in doc.get('buffers', [])):
            raise bad('it needs data outside the file')
        required = doc.get('extensionsRequired', [])
        low, high, triangles = [math.inf] * 3, [-math.inf] * 3, 0
        for primitive, place in parts(doc):
            row = doc['accessors'][primitive['attributes']['POSITION']]
            corners = [move(place, (x, y, z)) for x in (row['min'][0], row['max'][0])
                       for y in (row['min'][1], row['max'][1]) for z in (row['min'][2], row['max'][2])]
            low = [min(low[k], *(c[k] for c in corners)) for k in range(3)]
            high = [max(high[k], *(c[k] for c in corners)) for k in range(3)]
            count = doc['accessors'][primitive['indices']]['count'] if 'indices' in primitive else row['count']
            triangles += count // 3 if primitive.get('mode', 4) == 4 else max(0, count - 2)
            if not required:
                values(doc, data, primitive['attributes']['POSITION'])
        if not triangles or not all(math.isfinite(v) for v in low + high):
            raise bad('no geometry')
        for index in range(len(doc.get('images', []))):
            picture(doc, data, index)
    except (KeyError, IndexError, TypeError, ValueError, AttributeError, OSError, struct.error, RecursionError) as exc:
        raise bad(f'{type(exc).__name__}: {exc}') from exc
    return {'kind': 'model', 'format': 'GLB', 'triangles': triangles,
            'size_xyz': [round(high[k] - low[k], 3) for k in range(3)],
            'size_note': 'Width, height, depth in the file\'s own units (glTF means metres); stylised kits are often not to scale',
            'textures': len(doc.get('images', [])),
            'animations': [str(a.get('name', '')) for a in doc.get('animations', [])][:100],
            'skeleton': bool(doc.get('skins')), 'required_extensions': required}


def pack(source, files):
    """One GLB out of a .gltf and the files it names. `files` maps each name to its bytes; anything unnamed is refused."""
    try:
        doc = json.loads(source)
        data, starts = bytearray(), []
        for row in doc.get('buffers', []):
            starts.append(len(data))
            part = files[row['uri']]
            if len(part) < row['byteLength']:
                raise bad('cut-off data')
            data += part + b'\0' * (-len(part) % 4)
        views = doc.setdefault('bufferViews', [])
        for row in views:
            row['byteOffset'] = row.get('byteOffset', 0) + starts[row.get('buffer', 0)]
            row['buffer'] = 0
        for row in doc.get('images', []):
            if 'uri' in row:
                part = files[row.pop('uri')]
                row['mimeType'] = 'image/png' if part.startswith(b'\x89PNG') else 'image/jpeg'
                row['bufferView'] = len(views)
                views.append({'buffer': 0, 'byteOffset': len(data), 'byteLength': len(part)})
                data += part + b'\0' * (-len(part) % 4)
        doc['buffers'] = [{'byteLength': len(data)}]
    except (KeyError, IndexError, TypeError, ValueError, AttributeError) as exc:
        raise bad(f'{type(exc).__name__}: {exc}') from exc
    return join(doc, data)


def without_colliders(body):
    """Take invisible collision shapes (nodes named *_collider) out of the scene; they would show as grey boxes in a film."""
    doc, data = split(body)
    try:
        nodes = doc.get('nodes', [])
        gone = {n for n, row in enumerate(nodes) if str(row.get('name', '')).lower().endswith('collider')}
        if not gone:
            return body, 0
        for row in [*nodes, *doc.get('scenes', [])]:
            for key in ('nodes', 'children'):
                if key in row:
                    row[key] = [n for n in row[key] if n not in gone]
                    if not row[key]:
                        del row[key]
    except (AttributeError, TypeError) as exc:
        raise bad(f'{type(exc).__name__}: {exc}') from exc
    return join(doc, data), len(gone)


def join(doc, data):
    text = json.dumps(doc, separators=(',', ':')).encode()
    text += b' ' * (-len(text) % 4)
    return (struct.pack('<4sII', b'glTF', 2, 28 + len(text) + len(data)) + struct.pack('<II', len(text), 0x4E4F534A) + text
            + struct.pack('<II', len(data), 0x004E4942) + bytes(data))


def pieces(corners, uv, limit):
    """Halve long triangles so that far ones are painted before near ones and textures keep their detail."""
    stack = [(corners, uv, 0)]
    while stack:
        (p, q, r), t, depth = stack.pop()
        edges = [math.dist(p[:2], q[:2]), math.dist(q[:2], r[:2]), math.dist(r[:2], p[:2])]
        if max(edges) <= limit or depth == 9:
            yield (p, q, r), t
            continue
        for _ in range(edges.index(max(edges))):
            p, q, r, t = q, r, p, t and (t[1], t[2], t[0])
        middle = tuple((a + b) / 2 for a, b in zip(p, q))
        spot = t and tuple((a + b) / 2 for a, b in zip(t[0], t[1]))
        stack += [((p, middle, r), t and (t[0], spot, t[2]), depth + 1), ((middle, q, r), t and (spot, t[1], t[2]), depth + 1)]


def draw(body, size=(720, 540), turn=35, tilt=22):
    """A flat-shaded picture for choosing by eye: right for low-poly kits, rough for detailed textures."""
    from PIL import Image, ImageDraw
    doc, data = split(body)
    if doc.get('extensionsRequired'):
        raise Refused('no_preview', 'This model needs an extension the preview cannot draw')
    a, b = math.radians(turn), math.radians(tilt)
    pictures, faces = {}, []
    size_xyz = inspect(body)['size_xyz']
    limit = math.hypot(*size_xyz) / 18
    try:
        for primitive, place in parts(doc):
            if primitive.get('mode', 4) != 4:
                continue
            spots = [move(place, p) for p in values(doc, data, primitive['attributes']['POSITION'])]
            order = [i[0] for i in values(doc, data, primitive['indices'])] if 'indices' in primitive else range(len(spots))
            if len(faces) + len(order) // 3 > MAX_DRAWN:
                raise Refused('no_preview', 'Too many triangles for a preview')
            look = doc.get('materials', [])[primitive['material']] if 'material' in primitive else {}
            surface = look.get('pbrMetallicRoughness', {})
            tint, texture, uv = surface.get('baseColorFactor', (1, 1, 1, 1)), surface.get('baseColorTexture'), None
            if texture:
                n = doc['textures'][texture['index']]['source']
                if n not in pictures:
                    pictures[n] = picture(doc, data, n)
                key = f"TEXCOORD_{texture.get('texCoord', 0)}"
                if key in primitive['attributes']:
                    uv, image = values(doc, data, primitive['attributes'][key]), pictures[n]
                    pixels = image.load()
            side = place[0] * (place[5] * place[10] - place[9] * place[6]) - place[4] * (place[1] * place[10] - place[9] * place[2]) \
                + place[8] * (place[1] * place[6] - place[5] * place[2])
            seen = []
            for x, y, z in spots:
                x, z = x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a)
                seen.append((x, y * math.cos(b) - z * math.sin(b), y * math.sin(b) + z * math.cos(b)))
            for n in range(0, len(order) - 2, 3):
                i, j, k = order[n:n + 3]
                p, q, r = seen[i], seen[j], seen[k]
                u, v = [q[m] - p[m] for m in range(3)], [r[m] - p[m] for m in range(3)]
                normal = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
                length = math.sqrt(sum(m * m for m in normal))
                if not length or not look.get('doubleSided') and normal[2] * side < 0:
                    continue
                light = 0.55 + 0.45 * abs(0.35 * normal[0] + 0.8 * normal[1] + 0.48 * normal[2]) / length
                for (p, q, r), spot in pieces((p, q, r), uv and (uv[i], uv[j], uv[k]), limit):
                    color = (255, 255, 255, 255)
                    if spot:
                        s, t = sum(m[0] for m in spot) / 3, sum(m[1] for m in spot) / 3
                        color = pixels[min(int(s % 1 * image.width), image.width - 1),
                                       min(int(t % 1 * image.height), image.height - 1)]
                    if look.get('alphaMode', 'OPAQUE') != 'OPAQUE' and color[3] * tint[3] < 100:
                        continue
                    faces.append((p[2] + q[2] + r[2], (p[:2], q[:2], r[:2]),
                                  tuple(min(255, int(color[m] * max(0, tint[m]) ** (1 / 2.2) * light)) for m in range(3))))
                    if len(faces) > MAX_DRAWN * 2:
                        raise Refused('no_preview', 'Too many triangles for a preview')
    except (KeyError, IndexError, TypeError, ValueError, OSError, struct.error) as exc:
        raise Refused('no_preview', f'The preview could not be drawn ({type(exc).__name__})') from exc
    if not faces:
        raise Refused('no_preview', 'Nothing visible to draw')
    xs, ys = [p[0] for f in faces for p in f[1]], [p[1] for f in faces for p in f[1]]
    wide, high = size[0] * 2, size[1] * 2
    scale = 0.9 * min(wide / (max(xs) - min(xs) or 1), high / (max(ys) - min(ys) or 1))
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    page = Image.new('RGB', (wide, high), (236, 238, 242))
    pen = ImageDraw.Draw(page)
    for _, corners, color in sorted(faces, key=lambda f: f[0]):
        spot = [(wide / 2 + (x - cx) * scale, high / 2 - (y - cy) * scale) for x, y in corners]
        pen.polygon(spot, fill=color, outline=color)
    return page.resize(size, Image.LANCZOS)

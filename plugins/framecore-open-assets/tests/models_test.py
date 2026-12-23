import io
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import core, gltf, present
from providers import kaykit, polygonalmind, vsco


def scene(collider=False, uri='box.bin'):
    """A red-textured triangle 2 wide and 3 high, as a .gltf with its two files."""
    data = struct.pack('<9f', 0, 0, 0, 2, 0, 0, 0, 3, 0) + struct.pack('<6f', 0, 0, 1, 0, 0, 1) + struct.pack('<3H', 0, 1, 2) + b'\0\0'
    paint = io.BytesIO(); Image.new('RGB', (2, 2), (220, 20, 20)).save(paint, 'PNG')
    names = ['box', 'box_collider'] if collider else ['box']
    doc = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': list(range(len(names)))}],
           'nodes': [{'name': n, 'mesh': 0, **({'scale': [9, 9, 9]} if 'collider' in n else {})} for n in names],
           'meshes': [{'primitives': [{'attributes': {'POSITION': 0, 'TEXCOORD_0': 1}, 'indices': 2, 'material': 0}]}],
           'materials': [{'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}}}], 'textures': [{'source': 0}],
           'images': [{'uri': 'box.png'}], 'buffers': [{'uri': uri, 'byteLength': len(data)}],
           'bufferViews': [{'buffer': 0, 'byteOffset': 0, 'byteLength': 36}, {'buffer': 0, 'byteOffset': 36, 'byteLength': 24},
                           {'buffer': 0, 'byteOffset': 60, 'byteLength': 6}],
           'accessors': [{'bufferView': 0, 'componentType': 5126, 'type': 'VEC3', 'count': 3, 'min': [0, 0, 0], 'max': [2, 3, 0]},
                         {'bufferView': 1, 'componentType': 5126, 'type': 'VEC2', 'count': 3},
                         {'bufferView': 2, 'componentType': 5123, 'type': 'SCALAR', 'count': 3}]}
    return json.dumps(doc).encode(), {'box.bin': data, 'box.png': paint.getvalue()}


class Models(unittest.TestCase):
    def test_separate_files_become_one_checked_glb(self):
        body = gltf.pack(*scene())
        seen = gltf.inspect(body)
        self.assertEqual((seen['kind'], seen['triangles'], seen['size_xyz'], seen['textures']), ('model', 1, [2, 3, 0], 1))
        self.assertNotIn(b'"uri"', body)
        self.assertEqual(len(body) % 4, 0)

    def test_incomplete_or_dependent_models_are_refused(self):
        source, files = scene()
        whole = gltf.pack(source, files)
        for body in (whole[:-8], b'glTF', whole[:4] + struct.pack('<I', 1) + whole[8:]):
            with self.assertRaises(core.Refused):
                gltf.inspect(body)
        with self.assertRaises(core.Refused):
            gltf.pack(scene(uri='../../secret.bin')[0], files)
        with self.assertRaises(core.Refused):
            gltf.pack(source, {**files, 'box.bin': b'\0' * 10})
        doc, data = gltf.split(whole)
        for change in ({'images': [{'uri': 'https://example.com/a.png'}]}, {'nodes': [{'children': [0], 'mesh': 0}]},
                       {'accessors': [{**doc['accessors'][0], 'count': 10 ** 9}, *doc['accessors'][1:]]}):
            with self.assertRaises(core.Refused):
                gltf.inspect(gltf.join({**doc, **change}, data))

    def test_collision_shapes_leave_the_scene_and_nothing_else_changes(self):
        body = gltf.pack(*scene(collider=True))
        self.assertEqual(gltf.inspect(body)['size_xyz'], [18, 27, 0])
        clean, count = gltf.without_colliders(body)
        self.assertEqual((count, gltf.inspect(clean)['size_xyz']), (1, [2, 3, 0]))
        plain = gltf.pack(*scene())
        self.assertEqual(gltf.without_colliders(plain), (plain, 0))

    def test_preview_shows_the_model_in_its_texture_colour(self):
        page = gltf.draw(gltf.pack(*scene()), (120, 90))
        self.assertEqual(page.size, (120, 90))
        self.assertTrue(any(r > 100 and g < 60 for r, g, _ in (page.getpixel((x, y)) for x in range(120) for y in range(90))))

    def test_download_joins_the_parts_and_records_every_original(self):
        source, files = scene()
        base = 'https://raw.githubusercontent.com/x/'
        item = core.asset('kaykit', 'box', 'box', 'Kay Lousberg', base, [core.variant(base + 'box.gltf', 'GLB', parts={
            n: base + n for n in files})], core.CC0, 'models')
        served = {base + 'box.gltf': source, **{base + n: b for n, b in files.items()}}
        client = Mock(provider='kaykit', host='claude_code', model='test', trace=[])
        client.get.side_effect = lambda url, *a, **k: (served[url], {})
        with tempfile.TemporaryDirectory() as temp:
            record = core.download(client, item, Path(temp) / 'box.glb')
            self.assertEqual(gltf.inspect((Path(temp) / 'box.glb').read_bytes())['triangles'], 1)
        self.assertEqual([f['url'] for f in record['source_files']], [base + 'box.gltf', base + 'box.bin', base + 'box.png'])
        self.assertIn('one GLB', record['changes'])
        self.assertEqual(record['verification']['kind'], 'model')

    def test_a_picture_is_not_accepted_as_a_model(self):
        item = core.asset('polygonalmind', 'x', 'x', 'y', 'https://github.com/x', [core.variant('https://raw.githubusercontent.com/x', 'GLB')],
                          core.CC0, 'models')
        client = Mock(provider='polygonalmind', host='claude_code', model='test', trace=[])
        client.get.return_value = (scene()[1]['box.png'], {})
        with tempfile.TemporaryDirectory() as temp, self.assertRaises(core.Refused) as caught:
            core.download(client, item, Path(temp) / 'x.glb')
        self.assertEqual(caught.exception.kind, 'wrong_media_type')

    def test_model_search_finds_ordinary_words_without_a_request(self):
        def names(module, query):
            return [i['title'].split(' (')[0] for i in module.search(None, query, 'models', 5)]
        self.assertEqual(names(kaykit, 'sofa')[0], 'couch')
        self.assertTrue(all(n.startswith('car ') for n in names(kaykit, 'low poly cars')))
        self.assertIn('Knight', names(kaykit, 'person'))
        self.assertIn('Xmas Tree', names(polygonalmind, 'christmas tree'))
        self.assertEqual(names(kaykit, 'zzz') + names(polygonalmind, 'zzz'), [])

    def test_indexes_are_complete_and_carry_no_brands(self):
        rows = list(kaykit.models())
        self.assertEqual(len(rows), 903)
        self.assertTrue(all(len(r[3]) == 40 and r[5] in ('.gltf', '.glb', '.gltf.glb') for r in rows))
        self.assertTrue(all(bool(r[6]) == (r[5] == '.gltf') for r in rows))
        for title, _, _, name in polygonalmind.models():
            self.assertNotRegex(name.lower(), r'logo|sticker|poster|crypto|sponsor|tetris|gameboy')
            self.assertNotIn('_Art', title)
        self.assertGreater(len(list(polygonalmind.models())), 850)

    def test_orchestra_search_understands_full_words(self):
        first = vsco.search(None, 'violin section tremolo', 'audio', 2)[0]
        self.assertEqual(first['id'], 'Strings/Violin Section/Trem')
        self.assertIn('raw.githubusercontent.com/sgossner/VSCO-2-CE/', first['variants'][0]['url'])
        self.assertEqual(vsco.search(None, 'french horn staccato', 'audio', 1)[0]['id'], 'Brass/F Horn/stac')

    def test_the_sheet_draws_models(self):
        item = core.asset('polygonalmind', 'x', 'box', 'y', 'https://github.com/x', [core.variant('https://raw.githubusercontent.com/x', 'GLB')],
                          core.CC0, 'models')
        with tempfile.TemporaryDirectory() as temp, patch.object(core.Client, 'get', return_value=(gltf.pack(*scene()), {})):
            seen = present.sheet({'category': 'models', 'items': [item]}, Path(temp) / 's.jpg', Path(temp) / 'state', 'claude_code', 'test')
        self.assertEqual((seen['shown'], seen['skipped']), ([0], []))


if __name__ == '__main__':
    unittest.main()

"""Short listing, ordering and contact sheet of a signed search result. No provider calls."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import core
import present
import runtime
from providers import ambientcg, phylopic, wellcome
from PIL import Image

BASE = ['--host', 'claude_code', '--model', 'test']


def picture(size=(640, 480), kind='JPEG'):
    f = io.BytesIO(); Image.new('RGB', size, (200, 40, 40)).save(f, kind); return f.getvalue()


def item(title, provider='met', status='eligible', url='https://images.metmuseum.org/a.jpg', **variant):
    row = core.asset(provider, title, title, 'Someone', 'https://www.metmuseum.org/x', [core.variant(url, 'small', **variant)],
                     core.CC0, 'graphics', ['Same note.'])
    row['rights_status'] = status
    return row


class Present(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def run_cli(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = runtime.main(['--state', str(self.root / 'state'), *args])
        return code, out.getvalue()

    def results(self, items, category='graphics', query='old paper texture'):
        def fake(client, *_):
            return items if client.provider == 'met' else []
        with patch.object(runtime, 'search_one', side_effect=fake):
            return self.run_cli('search', *BASE, '--provider', 'all', '--category', category, '--query', query, '--brief',
                                '--out', str(self.root / 'r.json'))

    def sheet(self, *extra, body=None):
        with patch.object(core.Client, 'get', side_effect=lambda *a, **k: (body or picture(), {})) as get:
            code, out = self.run_cli('sheet', *BASE, '--results', str(self.root / 'r.json'), '--out',
                                     str(self.root / 's.jpg'), *extra)
        return code, json.loads(out), get

    def test_brief_prints_a_listing_and_keeps_the_whole_signed_file(self):
        code, out = self.results([item('Old Planks'), item('Paper006'), item('Sun', status='blocked')])
        self.assertEqual(code, 0)
        self.assertNotIn('signature', out)
        self.assertIn('page: https://www.metmuseum.org/x', out)
        self.assertEqual(out.count('Same note.'), 1)
        self.assertIn('- all: Same note.', out)
        self.assertEqual(len(json.loads((self.root / 'r.json').read_text())['payload']['items']), 3)

    def test_printed_numbers_are_the_saved_indexes_and_the_noun_wins(self):
        _, out = self.results([item('Paper', status='blocked'), item('Old Planks'), item('Paper006')])
        saved = [i['title'] for i in json.loads((self.root / 'r.json').read_text())['payload']['items']]
        self.assertEqual(saved, ['Paper006', 'Old Planks', 'Paper'])
        self.assertLess(out.index('#0 met | Paper006'), out.index('#1 met | Old Planks'))

    def test_listing_warns_when_no_title_names_the_subject(self):
        self.assertIn('No title names old or paper', self.results([item('Mount Hua')])[1])

    def test_status_brief_leaves_out_the_registry(self):
        code, out = self.run_cli('status', '--host', 'claude_code', '--brief')
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertNotIn('providers', data)
        self.assertIn('met', data['active_providers']); self.assertNotIn('nasasvs', data['active_providers'])

    def test_sheet_draws_usable_results_and_names_the_skipped_ones(self):
        self.results([item('One'), item('Two'), item('Three', status='blocked')])
        code, out, get = self.sheet()
        self.assertEqual((code, out['shown'], [s['index'] for s in out['skipped']]), (0, [0, 1], [2]))
        self.assertEqual(get.call_count, 2)
        with Image.open(self.root / 's.jpg') as im:
            self.assertEqual(im.size, (2 * present.CELL_W, present.CELL_H + present.LABEL))
        self.assertEqual(self.sheet()[1]['error'], 'output_exists')

    def test_sheet_refuses_a_changed_result_and_wrong_numbers(self):
        self.results([item('One')])
        self.assertEqual(self.sheet('--items', '4')[1]['error'], 'invalid_index')
        self.assertEqual(self.sheet('--items', 'x')[1]['error'], 'invalid_index')
        path = self.root / 'r.json'; path.write_text(path.read_text().replace('images.metmuseum.org/a', 'images.metmuseum.org/b'))
        code, out, get = self.sheet()
        self.assertEqual((code, out['error']), (2, 'untrusted_result')); get.assert_not_called()

    def test_bad_choices_keep_the_signed_list_without_any_fetch(self):
        self.results([item('Paper')])
        with patch.object(core.Client, 'get') as get:
            for command, option, number in [('verify', '--index', '1'), ('download', '--index', '-1'),
                                             ('verify', '--variant', '1')]:
                code, out = self.run_cli(command, *BASE, '--results', str(self.root/'r.json'),
                                         '--out', str(self.root/'choice.jpg'), option, number)
                error = json.loads(out)
                self.assertEqual((code, error['error']), (2, 'invalid_index'))
                self.assertIn('#0', error['message'])
                self.assertIn('signed list', error['next_action'])
            get.assert_not_called()

    def test_sheet_keeps_display_order_and_recovers_locally(self):
        self.results([item('A'), item('B'), item('C')])
        self.assertEqual(self.sheet('--items', '2,0')[1]['shown'], [2, 0])
        self.assertIn('fresh output path', self.sheet()[1]['next_action'])
        with patch.dict(sys.modules, {'PIL': None}):
            self.assertIn('decoder', self.sheet()[1]['next_action'])

    def test_empty_list_needs_no_preview(self):
        self.assertIn('same source', self.results([])[1])
        failed = {'query': 'taxi', 'category': 'models', 'items': [],
                  'failed_providers': [{'provider': 'test', 'error': 'transport_error', 'message': 'offline'}]}
        self.assertIn('Check the failures', present.listing(failed, 'results.json'))
        code, error, get = self.sheet()
        self.assertEqual((code, error['error']), (2, 'empty_results'))
        self.assertIn('subject noun', error['next_action'])
        get.assert_not_called()
        receipt = self.root / 'receipt.json'
        code, _ = self.run_cli('verify', *BASE, '--results', str(self.root/'r.json'),
                               '--out', str(self.root/'choice.jpg'), '--envelope-out', str(receipt))
        result = json.loads(receipt.read_text())
        self.assertEqual((code, result['status'], result['errors'][0]['code']), (2, 'refused', 'empty_results'))
        self.assertEqual(result['outputs'], [])

    def test_local_model_candidates_are_not_downloads(self):
        with patch.object(core.Client, 'get') as get, patch('socket.create_connection') as connect:
            for provider, query in [('kaykit', 'taxi'), ('polygonalmind', 'tree')]:
                path = self.root / (provider + '.json')
                code, out = self.run_cli('search', *BASE, '--provider', provider, '--category', 'models',
                                         '--query', query, '--brief', '--out', str(path))
                self.assertEqual(code, 0, out)
                self.assertIn('#0 ', out)
                self.assertEqual(json.loads(path.read_text())['payload']['trace'], [])
            get.assert_not_called()
            connect.assert_not_called()
            self.assertFalse(list(self.root.rglob('*.glb')))

    def test_sheet_reads_the_colour_map_of_a_texture_package(self):
        self.results([item('Paper006', 'ambientcg', url='https://ambientcg.com/get?file=a.zip')])
        body = io.BytesIO()
        with zipfile.ZipFile(body, 'w') as z:
            z.writestr('a_NormalGL.jpg', b'not a picture'); z.writestr('a_Color.jpg', picture())
        self.assertEqual(self.sheet(body=body.getvalue())[1]['shown'], [0])

    def test_sheet_needs_pictures(self):
        self.results([], category='sfx')
        self.assertEqual(self.sheet()[1]['error'], 'unsupported_category')

    def test_preview_uses_the_lightest_variant(self):
        rows = [core.variant('https://a.test/1', '4k', bytes=9), core.variant('https://a.test/2', '1k', bytes=3)]
        self.assertEqual(present.preview_variant({'variants': rows})['label'], '1k')
        rows = [core.variant('https://a.test/1', 'original'), core.variant('https://a.test/2', 'thumbnail')]
        self.assertEqual(present.preview_variant({'variants': rows})['label'], 'thumbnail')


class Adapters(unittest.TestCase):
    def client(self, *answers):
        class Fake:
            urls = []
            def json(self, url, *_):
                self.urls.append(url); return answers[len(self.urls) - 1]
        client = Fake(); client.urls = []
        return client

    def test_ambientcg_drops_medium_words_and_falls_back_to_the_noun(self):
        client = self.client({'assets': []}, {'assets': [{'id': 'Paper006', 'downloads': []}]})
        self.assertEqual(ambientcg.search(client, 'old paper texture in 4K', 'graphics', 3)[0]['id'], 'Paper006')
        self.assertIn('q=old+paper&', client.urls[0]); self.assertIn('q=paper&', client.urls[1])

    def test_phylopic_without_a_match_is_empty_not_a_failure(self):
        client = self.client({'build': 564, 'totalItems': 0})
        self.assertEqual(phylopic.search(client, 'paper', 'graphics', 3), [])
        self.assertEqual(len(client.urls), 1)

    def test_wellcome_asks_only_for_open_licences(self):
        client = self.client({'results': []})
        wellcome.search(client, 'christmas', 'photos', 3)
        self.assertIn('locations.license=cc-0%2Cpdm%2Ccc-by', client.urls[0])

    def test_met_second_image_host_is_reviewed(self):
        self.assertIn('images2.metmuseum.org', core.REGISTRY['met']['allowed_domains'])


if __name__ == '__main__':
    unittest.main()

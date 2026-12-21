"""Run: python3 -m unittest discover tests   (fake add-on on a local port, no Anki needed)"""
import contextlib, io, json, os, sys, threading, unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import anki_cli

RESULTS = {
    'ankivnProfiles': {'active': 'main', 'profiles': ['main', 'test'], 'profileOpen': True, 'cards': 5},
    'ankivnStudyInfo': {'unsynced': False},
    'ankivnDeckList': [{'name': 'A', 'n': 1, 'l': 2, 'r': 3}, {'name': 'A::B', 'n': 0, 'l': 0, 'r': 0}],
    'ankivnImportReviews': {'imported': 1, 'skipped': 0, 'errors': [], 'perCard': [{}]},
}


class H(BaseHTTPRequestHandler):
    def do_GET(self):  # fake GitHub "latest release"
        body = json.dumps({'tag_name': 'v9.9.9', 'html_url': 'https://example.test/r'}).encode()
        self.send_response(200)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        out = {'result': RESULTS[req['action']], 'error': None} if req['action'] in RESULTS else {'result': None, 'error': 'unknown action'}
        body = json.dumps(out).encode()
        self.send_response(200)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = anki_cli.main(list(argv))
        except SystemExit as e:
            code = e.code
    return code, out.getvalue(), err.getvalue()


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = HTTPServer(('127.0.0.1', 0), H)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.url = 'http://127.0.0.1:%d' % cls.srv.server_port

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def r(self, *a):
        return run('--url', self.url, *a)

    def test_status_text_and_json(self):
        code, out, _ = self.r('status')
        self.assertEqual(code, 0)
        self.assertIn('due now : new 1 · learning 2 · review 3', out)
        code, out, _ = self.r('status', '--json')  # flag also after the command
        self.assertEqual(json.loads(out)['due'], {'n': 1, 'l': 2, 'r': 3})

    def test_update_check(self):
        old, anki_cli.RELEASE_API = anki_cli.RELEASE_API, self.url + '/latest'
        try:
            code, out, _ = run('update', '--json')
            d = json.loads(out)
            self.assertEqual((code, d['latest'], d['updateAvailable']), (0, '9.9.9', True))
            self.assertIn('Upgrade', run('update')[1])
        finally:
            anki_cli.RELEASE_API = old

    def test_decks_filters(self):
        _, out, _ = self.r('decks', '--due')
        self.assertNotIn('B ', out)

    def test_addon_error_is_exit_1(self):
        code, _, err = self.r('call', 'nope')
        self.assertEqual(code, 1)
        self.assertIn('unknown action', err)

    def test_unreachable_is_exit_3(self):
        code, _, err = run('--url', 'http://127.0.0.1:1', '--timeout', '1', 'status')
        self.assertEqual(code, 3)
        self.assertIn('cannot reach Anki', err)

    def test_bad_usage_is_exit_2(self):
        self.assertEqual(run('bogus')[0], 2)
        self.assertEqual(self.r('call', 'x', '{bad')[0], 2)

    def test_import_dry_run(self):
        p = os.path.join(os.path.dirname(__file__), 'r.json')
        json.dump([{'cardId': 1}], open(p, 'w'))
        try:
            code, out, _ = self.r('import-reviews', p)
        finally:
            os.remove(p)
        self.assertEqual(code, 0)
        self.assertIn('dry run', out)

    def test_completion(self):
        self.assertIn('complete -F', run('completion', 'bash')[1])
        self.assertIn('status', run('completion', '--words')[1])
        self.assertIn('--write', run('completion', '--words', 'import-reviews')[1])


if __name__ == '__main__':
    unittest.main()

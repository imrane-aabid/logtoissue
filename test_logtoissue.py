import codecs
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from logtoissue import DEMO, LIMIT, decode, draft

SCRIPT = Path(__file__).with_name('logtoissue.py').resolve()
ENGINE = 'Cannot connect to the Docker daemon at unix:///var/run/docker.sock'
PORT = 'Bind for 0.0.0.0:8080 failed: port is already allocated'
PRIVATE = r'API_TOKEN=fake-canary alice@example.invalid C:\Users\Alice Example\private'
FENCES = '\n```\n# injected\n~~~\n<script>fake()</script>\n'


def cli(*args, data=b'', cwd=None, encoding='utf-8'):
    return subprocess.run([sys.executable, str(SCRIPT), *args], input=data,
                          capture_output=True, cwd=cwd,
                          env=dict(os.environ, PYTHONIOENCODING=encoding))


class DraftTests(unittest.TestCase):
    def test_engine(self):
        for line in (ENGINE, r'open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified.'):
            self.assertIn('Docker engine unavailable', draft(line, 'en'))

    def test_variable(self):
        self.assertIn('Variable obligatoire manquante', draft(DEMO, 'fr'))
        self.assertIn('DB_PASSWORD', draft(DEMO, 'en'))

    def test_port(self):
        for line in (PORT, 'listen tcp :80: bind: address already in use'):
            self.assertIn('Port déjà occupé', draft(line, 'fr'))

    def test_unknown(self):
        for line in ('', 'exit code 1', 'The "VAR" variable is not set. Defaulting to a blank string.', ENGINE + '\n' + PORT):
            self.assertIn('Unknown cause', draft(line, 'en'))

    def test_private_outputs_and_markdown(self):
        with tempfile.TemporaryDirectory() as folder:
            for i, signal in enumerate((ENGINE, PORT, DEMO, '', PORT + '\n' + DEMO)):
                data = (PRIVATE + FENCES + signal + ' ' + PRIVATE).encode()
                dest = Path(folder, f'{i}.md')
                for args in ([], ['--output', str(dest)]):
                    proc = cli(*args, data=data, cwd=folder)
                    self.assertEqual(proc.returncode, 0)
                    self.assertEqual(proc.stderr, b'')
                    if args:
                        self.assertEqual(proc.stdout, b'')
                    output = dest.read_bytes() if args else proc.stdout
                    for private in ('canary', 'Alice', 'example.invalid', 'Users', '~~~', 'injected', '<script>'):
                        self.assertNotIn(private.encode(), output)
                    self.assertEqual(output.count(b'```'), 2)

    def test_encodings(self):
        s = 'Échec à Montréal — ' + PORT
        for encoding in ('utf-8-sig', 'utf-16', 'cp1252'):
            self.assertEqual(decode(s.encode(encoding), 'auto'), s)
        self.assertEqual(decode(codecs.BOM_UTF16_BE + s.encode('utf-16-be'), 'auto'), s)
        proc = cli(data=s.encode('utf-16'), encoding='cp1252')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('Port déjà occupé', proc.stdout.decode('cp1252'))
        self.assertEqual(decode('réseau'.encode('cp850'), 'cp850'), 'réseau')

    def test_errors_do_not_echo_inputs(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, 'alice@example.invalid')
            for args in ([str(path)], ['--lang', 'alice@example.invalid']):
                proc = cli(*args)
                self.assertEqual(proc.returncode, 2)
                self.assertNotIn(b'alice', proc.stdout + proc.stderr)
            path.write_text('preserve', encoding='utf-8')
            self.assertEqual(cli('--output', str(path), data=b'x').returncode, 2)
            self.assertEqual(path.read_text(encoding='utf-8'), 'preserve')

    def test_input_limit_and_invalid_encoding(self):
        self.assertEqual(cli(data=b'x' * (LIMIT + 1)).returncode, 2)
        self.assertEqual(cli('--encoding', 'utf-8-sig', data=b'\xff').returncode, 2)

    def test_demo(self):
        proc = cli('--demo')
        self.assertEqual(proc.returncode, 0)
        for text in ('Avant / Before', 'Ce que j’ai essayé', 'What I tried'):
            self.assertIn(text.encode(), proc.stdout)
        self.assertNotIn(b'example.invalid', proc.stdout)


if __name__ == '__main__':
    unittest.main()

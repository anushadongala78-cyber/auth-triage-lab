import unittest
from auth_triage import main
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path


class ChangeTests(unittest.TestCase):
    def test_large_window(self):
        error, output = StringIO(), StringIO()
        with redirect_stderr(error), redirect_stdout(output):
            status = main([str(Path(__file__).parent / 'examples/auth.jsonl'), '--window-minutes', '999999999999999999'])
        self.assertEqual(status, 2)
        self.assertIn('auth-triage:', error.getvalue())
        self.assertEqual(output.getvalue(), '')

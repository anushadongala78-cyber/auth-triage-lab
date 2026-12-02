import unittest
from auth_triage import parse_events


class ChangeTests(unittest.TestCase):
    def test_array_diagnostic(self):
        with self.assertRaisesRegex(ValueError, 'line 2: expected a JSON object'):
            parse_events(['', '["unexpected"]'])

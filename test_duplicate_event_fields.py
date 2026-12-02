import unittest
from auth_triage import parse_events
from test_auth_triage import event


class ChangeTests(unittest.TestCase):
    def test_ambiguous_outcome_fails_on_input_line(self):
        line = event('x', 1).replace('"outcome": "failure"', '"outcome": "failure", "outcome": "success"')
        with self.assertRaisesRegex(ValueError, 'line 1: duplicate event field'):
            parse_events([line])

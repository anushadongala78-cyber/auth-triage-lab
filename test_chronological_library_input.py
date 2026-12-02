import unittest
from auth_triage import parse_events, triage
from test_auth_triage import event


class ChangeTests(unittest.TestCase):
    def test_direct_caller_cannot_reverse_time(self):
        events = parse_events([event('a', 0), event('b', 5)])
        with self.assertRaisesRegex(ValueError, 'chronological order'):
            triage(reversed(events))

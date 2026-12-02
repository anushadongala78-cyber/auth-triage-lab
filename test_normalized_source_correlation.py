import unittest
from auth_triage import parse_events, triage
from test_auth_triage import event


class ChangeTests(unittest.TestCase):
    def test_equivalent_source_forms_share_one_window(self):
        first = event('f1', 0, source='2001:0db8:0:0:0:0:0:9')
        same = event('f1', 0, source='2001:db8::9').replace('09:00:00Z', '10:00:00+01:00')
        rows = parse_events([first, same, event('f2', 1, source='2001:db8::9')])
        self.assertEqual(len(rows), 2)
        self.assertEqual(triage(rows, threshold=2)[0]['failure_ids'], ['f1', 'f2'])

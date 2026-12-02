import unittest
from auth_triage import parse_events, triage
from test_auth_triage import event


class ChangeTests(unittest.TestCase):
    def test_interleaved_sources_reset_separately(self):
        rows = [event('a1', 1), event('a2', 2), event('b1', 3, source='198.51.100.8'),
                event('a3', 4, 'success'), event('b2', 5, source='198.51.100.8'),
                event('b3', 6, 'success', source='198.51.100.8'), event('a4', 7, 'success')]
        self.assertEqual([alert['trigger_id'] for alert in triage(parse_events(rows), threshold=2)], ['a2', 'a3', 'b2', 'b3'])

import unittest
from auth_triage import parse_events, triage
from test_auth_triage import event


class ChangeTests(unittest.TestCase):
    def test_idle_period_rearms_threshold(self):
        rows = [event(str(minute), minute) for minute in [1, 2, 3, 4, 31, 32, 33, 34]]
        self.assertEqual([alert['trigger_id'] for alert in triage(parse_events(rows))], ['3', '33'])

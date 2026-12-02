import json
import unittest

from auth_triage import parse_events, triage
from examples.generate_workload import workload


class WorkloadTests(unittest.TestCase):
    def test_generated_sample_has_three_explainable_alerts(self):
        events = parse_events(json.dumps(row) for row in workload())
        self.assertEqual(len(events), 248)
        self.assertEqual([(item['rule'], item['trigger_id']) for item in triage(events)], [
            ('failure_burst', 'paired-failure-3'),
            ('success_after_failures', 'paired-success'),
            ('failure_burst', 'burst-only-3'),
        ])

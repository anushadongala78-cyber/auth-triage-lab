import json
from pathlib import Path
import subprocess
import sys
import unittest

from auth_triage import parse_events, triage


def event(event_id, minute, outcome='failure', source='192.0.2.12', account='demo'):
    return json.dumps({
        'event_id': event_id, 'timestamp': f'2026-01-12T09:{minute:02}:00Z',
        'account': account, 'source': source, 'outcome': outcome,
    })


class TriageTests(unittest.TestCase):
    def test_sorts_and_deduplicates_before_correlating(self):
        events = parse_events([event('d', 7, 'success'), event('b', 2), event('b', 2), event('a', 0), event('c', 4)])
        self.assertEqual(len(events), 4)
        alerts = triage(events)
        self.assertEqual([alert['rule'] for alert in alerts], ['failure_burst', 'success_after_failures'])
        self.assertEqual(alerts[-1]['failure_ids'], ['a', 'b', 'c'])

    def test_expires_old_failures_and_keeps_sources_and_accounts_separate(self):
        events = parse_events([
            event('a', 0), event('b', 11), event('c', 12, source='198.51.100.1'),
            event('d', 13, account='different'), event('e', 14), event('f', 15, 'success'),
        ])
        self.assertEqual(triage(events), [])

    def test_inclusive_window_and_success_reset(self):
        events = parse_events([event('a', 0), event('b', 5), event('c', 10, 'success'), event('d', 11, 'success')])
        self.assertEqual([a['trigger_id'] for a in triage(events, threshold=2)], ['b', 'c'])

    def test_equal_timestamps_are_not_ordered_as_failure_before_success(self):
        events = parse_events([event('a', 7), event('b', 7, 'success')])
        self.assertEqual([a['rule'] for a in triage(events, threshold=1)], ['failure_burst'])

    def test_timezone_offsets_and_ipv6_are_normalized(self):
        raw = event('a', 0, source='2001:0db8:0:0:0:0:0:1').replace('09:00:00Z', '10:00:00+01:00')
        [parsed] = parse_events([raw])
        self.assertEqual(parsed.timestamp.isoformat(), '2026-01-12T09:00:00+00:00')
        self.assertEqual(parsed.source, '2001:db8::1')

    def test_reports_bad_json_and_conflicting_event_ids(self):
        with self.assertRaisesRegex(ValueError, r'line 2: conflicting event_id'):
            parse_events([event('a', 1), event('a', 2)])
        with self.assertRaisesRegex(ValueError, r'line 1:'):
            parse_events(['{'])

    def test_demo_cli_output(self):
        root = Path(__file__).resolve().parent
        result = subprocess.run([sys.executable, 'auth_triage.py', 'examples/auth.jsonl'], cwd=root,
                                check=True, capture_output=True, text=True)
        data = json.loads(result.stdout)
        self.assertEqual(data['events'], 5)
        self.assertEqual([alert['trigger_id'] for alert in data['alerts']], ['demo-3', 'demo-4'])

    def test_cli_rejects_zero_window(self):
        root = Path(__file__).resolve().parent
        result = subprocess.run([sys.executable, 'auth_triage.py', 'examples/auth.jsonl', '--window-minutes', '0'],
                                cwd=root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('positive integers', result.stderr)


if __name__ == '__main__':
    unittest.main()

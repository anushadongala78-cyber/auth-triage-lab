import unittest
import json
import subprocess
import sys
from pathlib import Path


class ChangeTests(unittest.TestCase):
    def test_priority_view_retains_ingested_event_count(self):
        command = [sys.executable, 'auth_triage.py', 'examples/auth.jsonl', '--high-priority-only']
        outcome = subprocess.run(command, cwd=Path(__file__).parent, check=True, capture_output=True, text=True)
        data = json.loads(outcome.stdout)
        self.assertEqual(data['events'], 5)
        self.assertEqual([item['trigger_id'] for item in data['alerts']], ['demo-4'])

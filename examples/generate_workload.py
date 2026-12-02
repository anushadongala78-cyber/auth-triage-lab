"""Print a repeatable fictional authentication workload as JSON Lines."""

from datetime import datetime, timedelta, timezone
import json


START = datetime(2026, 2, 16, 9, tzinfo=timezone.utc)


def event(event_id, minute, account, source, outcome):
    return {
        'event_id': event_id,
        'timestamp': (START + timedelta(minutes=minute)).isoformat(),
        'account': account,
        'source': source,
        'outcome': outcome,
    }


def workload():
    for minute in range(10):
        for account in range(1, 25):
            yield event(f'normal-{minute:02}-{account:02}', minute,
                        f'demo-user-{account:02}', f'192.0.2.{account}', 'success')
    for offset in range(3):
        yield event(f'paired-failure-{offset + 1}', 30 + offset, 'demo-paired', '198.51.100.12', 'failure')
    yield event('paired-success', 33, 'demo-paired', '198.51.100.12', 'success')
    for offset in range(4):
        yield event(f'burst-only-{offset + 1}', 40 + offset, 'demo-burst', '203.0.113.4', 'failure')


if __name__ == '__main__':
    for row in workload():
        print(json.dumps(row, separators=(',', ':')))

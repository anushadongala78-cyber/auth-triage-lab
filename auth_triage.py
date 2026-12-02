"""Produce a review queue from a local JSON Lines authentication event export."""

import argparse
from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from ipaddress import ip_address
import json
from pathlib import Path
import sys


@dataclass(frozen=True)
class Event:
    event_id: str
    timestamp: datetime
    account: str
    source: str
    outcome: str


def unique_fields(pairs):
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError("duplicate event field")
        fields[key] = value
    return fields


def parse_events(lines):
    by_id = {}
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            data = json.loads(line, object_pairs_hook=unique_fields)
            keys = ('event_id', 'timestamp', 'account', 'source', 'outcome')
            values = [data[key] for key in keys]
            if any(not isinstance(value, str) or not value.strip() for value in values):
                raise ValueError('all five fields must be nonempty strings')
            event_id, raw_timestamp, account, source, outcome = values
            timestamp = datetime.fromisoformat(raw_timestamp.replace('Z', '+00:00'))
            if timestamp.tzinfo is None:
                raise ValueError('timestamp must include a timezone')
            if outcome not in {'failure', 'success'}:
                raise ValueError('outcome must be failure or success')
            event = Event(event_id, timestamp.astimezone(timezone.utc), account, str(ip_address(source)), outcome)
            if event_id in by_id and by_id[event_id] != event:
                raise ValueError(f'conflicting event_id {event_id!r}')
            by_id[event_id] = event
        except (KeyError, TypeError, ValueError, OverflowError) as error:
            raise ValueError(f'line {number}: {error}') from error
    return sorted(by_id.values(), key=lambda event: (event.timestamp, event.event_id))


def triage(events, threshold=3, window_minutes=10):
    if threshold < 1 or window_minutes < 1:
        raise ValueError('threshold and window must be positive integers')
    window = timedelta(minutes=window_minutes)
    recent = defaultdict(deque)
    alerts = []
    for event in events:
        key = (event.account, event.source)
        failures = recent[key]
        while failures and event.timestamp - failures[0].timestamp > window:
            failures.popleft()

        if event.outcome == 'failure':
            failures.append(event)
            if len(failures) == threshold:
                alerts.append(make_alert('failure_burst', event, failures))
        else:
            # A tied failure timestamp provides no evidence of preceding the success.
            preceding = [failure for failure in failures if failure.timestamp < event.timestamp]
            if len(preceding) >= threshold:
                alerts.append(make_alert('success_after_failures', event, preceding))
            recent[key] = deque(failure for failure in failures if failure.timestamp == event.timestamp)
    return alerts


def make_alert(kind, event, failures):
    return {
        'rule': kind,
        'priority': 'high' if kind == 'success_after_failures' else 'medium',
        'time_utc': event.timestamp.isoformat(),
        'account': event.account,
        'source': event.source,
        'trigger_id': event.event_id,
        'failure_ids': [failure.event_id for failure in failures],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='UTF-8 JSON Lines input file')
    parser.add_argument('--threshold', type=int, default=3)
    parser.add_argument('--window-minutes', type=int, default=10)
    args = parser.parse_args(argv)
    try:
        with args.input.open(encoding='utf-8-sig') as lines:
            events = parse_events(lines)
        alerts = triage(events, args.threshold, args.window_minutes)
    except (OSError, ValueError) as error:
        print(f'auth-triage: {error}', file=sys.stderr)
        return 2
    print(json.dumps({'events': len(events), 'alerts': alerts}, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())

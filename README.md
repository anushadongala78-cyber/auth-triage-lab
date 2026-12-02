# Auth Triage Lab

Auth Triage Lab is an offline Python CLI that turns authentication audit events into a review queue. It flags repeated failures and checks whether a later successful sign-in followed those failures. Every alert includes the event IDs an analyst needs to review the evidence.

## Run the demo

Requires Python 3.11 or later. The CLI uses the standard library.

```sh
python auth_triage.py examples/auth.jsonl
python -m unittest discover -v
```

The demo produces two alerts from five synthetic events. Add the high-priority-only flag to view the successful sign-in that followed repeated failures.

| Rule | Trigger | Supporting failures | Priority |
| --- | --- | --- | --- |
| `failure_burst` | `demo-3` | `demo-1`, `demo-2`, `demo-3` | Medium |
| `success_after_failures` | `demo-4` | `demo-1`, `demo-2`, `demo-3` | High |

## Input and rules

Provide a UTF-8 JSON Lines file with one object per line. Each record has `event_id`, `timestamp` (ISO 8601 with timezone), `account`, `source` (IPv4 or IPv6 address), and `outcome` (`failure` or `success`). Events are normalized to UTC, deduplicated by event ID, and sorted before analysis. Conflicting event IDs or invalid rows produce an error with a line number.

The default threshold is three failures in ten minutes for the same account and source. `--threshold` and `--window-minutes` set those values. The tool flags the threshold crossing, then checks a later success against failures within the same window. A success clears the earlier failures for that account and source. Equal timestamps provide insufficient evidence to order a failure before a success.

```mermaid
flowchart LR
    A[Local JSON Lines file] --> B[Validate, normalize and sort]
    B --> C[Review per account and source]
    C --> D[JSON alerts with evidence IDs]
```

## Example investigation

Read [the analyst walkthrough](docs/investigation.md) for the reasoning behind the two alerts, alternative explanations, and the next evidence to request. The rules are intentionally scoped to one account and source pair. Distributed activity across multiple addresses needs additional correlation. The CLI processes local exports in memory and makes zero network requests.

Try the [shift handoff exercise](docs/shift-handoff.md) for time-zone and correlation edge cases.

Generate the [248-event workload](docs/working-with-sample-data.md) if you want to review several alert types against a larger synthetic log.

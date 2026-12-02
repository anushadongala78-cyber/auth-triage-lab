# Shift handoff exercise

Run `python auth_triage.py examples/shift-handoff.jsonl`. This second fictional dataset combines timestamps from three offsets and two documentation IP addresses.

The three operator failures normalize to 12:00, 12:02, and 12:04 UTC. The 12:05 success is from a different source, and the 12:17 success is outside the ten-minute window. Expect one `failure_burst` at `shift-03` and zero high-priority alerts.

Include the three failure IDs in the handoff and record both successes as separate observations. The available events do not establish whether they involved the same device. A reviewer could ask for session and device IDs before making that connection.

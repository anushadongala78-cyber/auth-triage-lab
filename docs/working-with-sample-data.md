# Generated sign-in workload

Run the example from the repository root. The second line reads only the file created by the first.

```sh
python examples/generate_workload.py > workload.jsonl
python auth_triage.py workload.jsonl
```

The dataset contains 240 ordinary successful sign-ins and eight events for two review cases. Expect three alerts. At 09:32 UTC, the first account crosses the failure threshold. Its 09:33 success raises a second alert. At 09:42, the second account crosses the threshold. Its fourth failure stays in the same burst and adds no duplicate alert.

An analyst can compare the two cases by their event IDs and check the result against `test_workload.py`. All accounts and addresses are fictional. The fixture demonstrates deterministic rules and does not measure detection quality against real traffic.

# Investigating the sample alerts

The dataset is synthetic. `192.0.2.12` and `198.51.100.4` are documentation addresses.

At 09:04 UTC, `demo-analyst` reached three failed sign-ins from the same source in four minutes. At 09:07 UTC, the same account and source produced a success. That timing earns higher review priority because access succeeded after repeated failures. A user correcting a mistyped password could produce the same pattern.

An analyst would retrieve the original events, review the MFA result and session metadata, and compare the source and device with the account’s recent history. If that evidence makes the sign-in unexpected, the next step is to review activity in the resulting session and escalate through the organization’s incident process. An expected device with normal MFA and routine session activity may support closing the alert as benign.

The separate `demo-support` success has no previous failures for its account and source pair. It provides a simple comparison case and generates no alert under these rules.

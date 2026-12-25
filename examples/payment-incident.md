# Synthetic payment incident

Input (UTC):
```json
{"timestamp":"2026-01-01T10:00:00Z","service":"checkout","trace_id":"abc","event":"checkout_started"}
{"timestamp":"2026-01-01T10:00:01Z","service":"payment","trace_id":"abc","event":"provider_call","duration_ms":4000,"error":"timeout"}
{"timestamp":"2026-01-01T10:00:05Z","service":"checkout","trace_id":"abc","event":"checkout_failed"}
```

Expected analysis: one observed failed checkout associated with a payment provider timeout. The provider itself is not confirmed as root cause; network, client configuration and upstream saturation remain hypotheses. No population-level failure rate can be inferred. Request provider metrics, client traces and healthy baseline.

# Analysis playbooks

## Log analysis
Parse structured JSON or text; group by service, severity, normalized error signature and time bucket. Count occurrences and distinct affected transactions. Identify first observed errors, retry storms and changes from baseline. Preserve source references.

## Root cause analysis
Establish incident timeline and blast radius. Compare healthy and unhealthy windows, inspect deployment changes, downstream failures, resource saturation and trace critical paths. Rank hypotheses by supporting and contradictory evidence; specify a discriminating read-only test for each.

## Observability audit
Assess telemetry coverage, context propagation, structured logging, metrics cardinality, trace sampling, retention, privacy, dashboards, alert ownership and SLOs. Score each 0–3 (absent, partial, operational, mature); mark unknown separately. Recommend improvements by impact and effort.

## Service mapping
Use parent-child spans and explicit caller/callee fields to build directed edges. Include protocol, request counts, error rate and latency where available. Distinguish observed edges from inferred edges. Represent async queues separately.

## Business flow discovery
Group by business transaction ID, trace ID or explicit correlation ID. Map business milestones and technical operations separately. Order by timestamps and causal links, account for retries, branches and asynchronous events. Report completion rates only with a defined denominator and observation window. Label incomplete traces and inferred milestones.

## Performance
Apply RED (rate, errors, duration), USE (utilization, saturation, errors) and golden signals. Compare p50/p95/p99, throughput, saturation and errors against baseline. Do not average percentiles. Inspect critical path, queue time, database and external calls.

## SLI/SLO
Define user journey, good events, eligible events, window and target. Error budget = eligible events × (1 − target). Burn rate = observed bad-event fraction / allowed bad-event fraction. Recommend actionable multi-window alerts, ownership and runbooks.

## Platform adaptation
Use OpenTelemetry semantic conventions when present. For Dynatrace use DQL/Grail and business events; for Grafana use PromQL, LogQL and TraceQL as appropriate; for Datadog use APM and log/metric queries; for Elastic use ES|QL or KQL according to context. Verify syntax against deployed versions. Never claim queries were executed unless tools actually executed them.

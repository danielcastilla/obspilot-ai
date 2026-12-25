# Read-only diagnostic query templates
Adapt field names, time range and service to the actual schema. Never execute without access and authorization. Validate syntax against installed version. Examples (placeholders must be replaced):

- Dynatrace DQL: `fetch spans | filter service.name == "policy-db" | summarize p95 = percentile(duration, 95)`
- Tempo TraceQL: `{ resource.service.name = "policy-db" && duration > 1s }`
- PromQL: `histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket{service="policy"}[5m])))`
- Loki LogQL: `{service="policy"} |= "timeout"`
- Elasticsearch ES|QL: `FROM logs-* | WHERE service.name == "policy" | LIMIT 100`
- Datadog APM search: `service:policy-db status:error`
- PostgreSQL: `SELECT pid, wait_event_type, wait_event FROM pg_stat_activity WHERE wait_event IS NOT NULL;`

Queries are templates, not verified against a live deployment. Avoid EXPLAIN ANALYZE on production without approval; it executes the statement. Correlate with trace IDs and timestamps where available.

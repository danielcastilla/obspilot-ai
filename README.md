# obspilot-ai
obspilot-ai


## ObsPilot AI
Vendor-neutral observability and incident intelligence skill.

Capabilities: log analysis, root cause investigation, observability audits, service mapping, business flow discovery, performance and SLI/SLO advisory.

## Usage
Import SKILL.md and references into a compatible skill runtime. Provide sanitized telemetry and describe your objective.

## Status
Initial development version; no live connectors. See [playbooks](references/playbooks.md), [reports](references/reports.md) and [synthetic example](examples/payment-incident.md).

## Quick start — offline CLI (Python 3.10+)

No third-party Python packages are required.

### 1. Clone the repository

```bash
git clone https://github.com/danielcastilla/obspilot-ai.git
cd obspilot-ai
```

### 2. Generate synthetic telemetry

```bash
python scripts/generate_dataset.py > logs.jsonl
```

Expected dataset: 20 transactions, 60 events, 16 successful transactions and 4 failed payments. The generator produces JSONL events with trace identifiers, not full OTLP exports.

### 3. Analyze the logs

```bash
python scripts/analyze.py logs.jsonl
```

### 4. Generate a Markdown report with Mermaid diagrams

```bash
python scripts/analyze.py logs.jsonl --output markdown > report.md
```

### 5. Analyze an existing OpenTelemetry trace export

Provide your own sanitized OTLP JSON trace file named traces.json:

```bash
python scripts/analyze.py traces.json --format otlp
python scripts/analyze.py traces.json --format otlp --output markdown > traces-report.md
```

### 6. Run automated tests

```bash
python -m unittest discover -s tests -v
```

See [GitHub Actions](https://github.com/danielcastilla/obspilot-ai/actions) for CI results.

## Advanced insurance simulator

Generate 100 insurance applications with payment timeouts:

```bash
python scripts/generate_insurance.py --scenario payment-timeout --transactions 100 > insurance.jsonl
python scripts/analyze.py insurance.jsonl --output markdown > insurance-report.md
```

Generate and analyze an OTLP trace export:

```bash
python scripts/generate_insurance.py --scenario database-saturation --format otlp > insurance-traces.json
python scripts/analyze.py insurance-traces.json --format otlp --output markdown > insurance-traces-report.md
```

| Scenario | Expected evidence (20 applications) |
| --- | --- |
| normal | 20 successful applications |
| service-down | 20 risk service failures |
| payment-timeout | 4 payment timeouts of 5000 ms |
| database-saturation | 20 policy database spans of 3000 ms |
| progressive-degradation | Increasing quotation latency |
| policy-failure | 5 issuance failures |
| slo-breach | All gateway spans exceed an illustrative 1000 ms latency objective |

The simulator is deterministic and offline. It models latency and errors, not real infrastructure load. The OTLP CLI evaluates a configurable latency threshold (default 1000 ms). Keep expected outcomes separate from telemetry when evaluating AI responses.

## Limitations
OTLP support covers JSON trace exports only. No live connectors or arbitrary text log parser. Reports describe observed evidence; they do not prove root cause. Use sanitized telemetry.

## v1.1 advanced OTLP diagnostics

```bash
python scripts/analyze.py traces.json --format otlp --gateway api-gateway --target-ms 1000
python scripts/compare.py baseline.json current.json --target-ms 1000
```

Includes observed incident classification, trace evidence, overlap-aware uncovered intervals, conditional latency budgets, retry/timeout/error candidates and baseline comparison. Platform query templates are in [references/platform-queries.md](references/platform-queries.md). Other resilience patterns require corroboration; no automatic root cause or live query execution. JSONL behavior is unchanged.

## v1.2
OTLP analysis now includes temporal trends, anomaly candidates, periodicity, cohorts, milestone variants, silent degradation and instrumentation gap candidates. Export evidence with `python scripts/analyze.py traces.json --format otlp --evidence-csv evidence.csv`. Percentiles use nearest-rank. Forecasts and optimization are conditional. See references/advanced-analysis.md.

## Automated evaluation (v1.2.0 RC)

See [automated evaluation](evaluations/AUTOMATED.md) for the seven-scenario CLI regression suite, Mermaid rendering, evidence checks and CI artifacts. This does not replace independent blind model evaluation.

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

## Limitations
OTLP support covers JSON trace exports only. No live connectors or arbitrary text log parser. Reports describe observed evidence; they do not prove root cause. Use sanitized telemetry.

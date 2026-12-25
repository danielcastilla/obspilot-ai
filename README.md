# obspilot-ai
obspilot-ai


## ObsPilot AI
Vendor-neutral observability and incident intelligence skill.

Capabilities: log analysis, root cause investigation, observability audits, service mapping, business flow discovery, performance and SLI/SLO advisory.

## Usage
Import SKILL.md and references into a compatible skill runtime. Provide sanitized telemetry and describe your objective.

## Status
Initial development version; no live connectors. See [playbooks](references/playbooks.md), [reports](references/reports.md) and [synthetic example](examples/payment-incident.md).

## Offline CLI (Python 3.10+)
```bash
python scripts/generate_dataset.py > logs.jsonl
python scripts/analyze.py logs.jsonl --output markdown > report.md
python scripts/analyze.py traces.json --format otlp
python -m unittest discover -s tests -v
```
OTLP support covers JSON trace exports only. No live connectors or arbitrary text log parser. Reports describe observed evidence; they do not prove root cause.

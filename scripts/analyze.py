"""Run the offline telemetry pipeline."""
import argparse
import json
from parse_logs import parse
from discover_services import discover as services
from discover_flows import discover as flows
from analyze_metrics import summarize
from otel import convert
from render_report import render

def analyze(lines):
    events, errors = parse(lines)
    return {"valid_events": len(events), "invalid_lines": errors, "services": services(events), "flows": flows(events), "event_durations": summarize(events)}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("file")
    p.add_argument("--format", choices=["jsonl","otlp"], default="jsonl")
    p.add_argument("--output", choices=["json","markdown"], default="json")
    args = p.parse_args()
    with open(args.file, encoding="utf-8") as f:
        result = analyze(f if args.format == "jsonl" else (json.dumps(e) for e in convert(json.load(f))))
    print(render(result) if args.output == "markdown" else json.dumps(result, indent=2))

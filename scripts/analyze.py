"""Run the offline telemetry pipeline."""
import argparse
import json
from parse_logs import parse
from discover_services import discover as services
from discover_flows import discover as flows
from analyze_metrics import summarize
from otel import convert
from render_report import render
from diagnostics import inspect

def analyze(lines):
    events, errors = parse(lines)
    return {"valid_events": len(events), "invalid_lines": errors, "services": services(events), "flows": flows(events), "event_durations": summarize(events)}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("file")
    p.add_argument("--format", choices=["jsonl","otlp"], default="jsonl")
    p.add_argument("--output", choices=["json","markdown"], default="json")
    p.add_argument("--gateway", default="api-gateway")
    p.add_argument("--target-ms", type=float, default=1000)
    args = p.parse_args()
    with open(args.file, encoding="utf-8") as f:
        if args.format == "jsonl":
            result = analyze(f)
        else:
            data = json.load(f)
            result = analyze(json.dumps(e) for e in convert(data))
            result["diagnostics"] = inspect(data, args.gateway, args.target_ms)
    if args.output == "markdown":
        print(render(result))
        if "diagnostics" in result:
            d = result["diagnostics"]
            print("\n## OTLP diagnostics\n")
            print(f"Classification: {d['classification']}; roots: {d['root_count']}; errors: {d['error_count']}; breaches: {d['breach_count']}")
            print("\n```json\n" + json.dumps(d, indent=2) + "\n```")
    else:
        print(json.dumps(result, indent=2))

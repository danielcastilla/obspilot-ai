"""Run the offline telemetry pipeline."""
import argparse
import json
from parse_logs import parse
from discover_services import discover as services
from discover_flows import discover as flows
from analyze_metrics import summarize

def analyze(lines):
    events, errors = parse(lines)
    return {"valid_events": len(events), "invalid_lines": errors, "services": services(events), "flows": flows(events), "event_durations": summarize(events)}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("file")
    args = p.parse_args()
    with open(args.file, encoding="utf-8") as f:
        print(json.dumps(analyze(f), indent=2))

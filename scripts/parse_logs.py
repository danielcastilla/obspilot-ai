"""Normalize JSONL telemetry without external dependencies."""
import json
from datetime import datetime, timezone

def parse(lines):
    events, errors = [], []
    for n, line in enumerate(lines, 1):
        if not line.strip(): continue
        try:
            e = json.loads(line)
            if not isinstance(e, dict): raise ValueError("expected object")
            t = datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00"))
            if t.tzinfo is None: raise ValueError("timezone required")
            events.append({**e, "timestamp": t.astimezone(timezone.utc).isoformat(), "_line": n})
        except (ValueError, KeyError, TypeError, AttributeError):
            errors.append(n)
    return events, errors

if __name__ == "__main__":
    import sys
    with open(sys.argv[1], encoding="utf-8") as f:
        events, errors = parse(f)
    print(json.dumps({"events": events, "invalid_lines": errors}, indent=2))

"""Group events by explicit identifiers; never correlate by time alone."""
from collections import defaultdict

def correlate(events):
    groups, unknown = defaultdict(list), []
    for e in events:
        key = next(((k, str(e[k])) for k in ("business_id", "trace_id") if e.get(k)), None)
        if key is None: unknown.append(e); continue
        groups[key].append(e)
    return {k: sorted(v, key=lambda e: e["timestamp"]) for k,v in groups.items()}, unknown

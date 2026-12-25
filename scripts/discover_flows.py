"""Aggregate observed milestone sequences, not causal call graphs."""
from collections import Counter
from correlate_events import correlate

def discover(events):
    groups, unknown = correlate(events)
    variants = Counter()
    for seq in groups.values():
        seen, path = set(), []
        for e in seq:
            if e.get("event_id"):
                if e["event_id"] in seen: continue
                seen.add(e["event_id"])
            if e.get("milestone"): path.append(str(e["milestone"]))
        if path: variants[tuple(path)] += 1
    return {"variants": [{"milestones": list(p), "instances": n} for p,n in variants.most_common()], "correlated_groups": len(groups), "uncorrelated_events": len(unknown), "ordering": "temporal, not necessarily causal"}

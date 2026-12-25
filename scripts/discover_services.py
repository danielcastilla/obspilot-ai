"""Extract only explicit caller/callee relationships."""
from collections import Counter

def discover(events):
    nodes, edges = set(), Counter()
    spans = {(e.get('trace_id'), e.get('span_id')): e.get('service') for e in events if e.get('trace_id') and e.get('span_id') and e.get('service')}
    for e in events:
        for k in ("service", "caller", "callee"):
            if e.get(k): nodes.add(str(e[k]))
        if e.get("caller") and e.get("callee"):
            edges[(str(e["caller"]), str(e["callee"]))] += 1
        elif e.get("trace_id") and e.get("parent_span_id") and e.get("service"):
            parent = spans.get((e["trace_id"], e["parent_span_id"]))
            if parent and parent != e["service"]:
                edges[(str(parent), str(e["service"]))] += 1
    return {"nodes": sorted(nodes), "edges": [{"caller": a, "callee": b, "observations": n} for (a,b),n in sorted(edges.items())]}

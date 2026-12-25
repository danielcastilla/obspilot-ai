"""Extract only explicit caller/callee relationships."""
from collections import Counter

def discover(events):
    nodes, edges = set(), Counter()
    for e in events:
        for k in ("service", "caller", "callee"):
            if e.get(k): nodes.add(str(e[k]))
        if e.get("caller") and e.get("callee"):
            edges[(str(e["caller"]), str(e["callee"]))] += 1
    return {"nodes": sorted(nodes), "edges": [{"caller": a, "callee": b, "observations": n} for (a,b),n in sorted(edges.items())]}

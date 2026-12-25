"""Render aggregate results without embedding raw telemetry."""
import json

def diagram(nodes, edges):
    ids = {n:f"n{i}" for i,n in enumerate(nodes)}
    def label(s):
        return str(s).replace("&","&amp;").replace('"',"&quot;").replace("<","&lt;").replace(">","&gt;").replace("\n"," ").replace("\r"," ").replace("`","'")
    lines = ["flowchart LR"] + [f'  {ids[n]}["{label(n)}"]' for n in nodes]
    lines += [f"  {ids[a]} --> {ids[b]}" for a,b in edges]
    return "\n".join(lines)

def render(r):
    s=r["services"]; f=r["flows"]; m=r["event_durations"]
    service_graph=diagram(s["nodes"],[(e["caller"],e["callee"]) for e in s["edges"]])
    nodes=sorted({n for v in f["variants"] for n in v["milestones"]})
    edges=sorted({(a,b) for v in f["variants"] for a,b in zip(v["milestones"],v["milestones"][1:])})
    flow_graph=diagram(nodes,edges)
    variants_json = json.dumps(f['variants'],indent=2).replace('`','\\u0060')
    return f"""# Observability report
Valid events: {r['valid_events']}; invalid lines: {len(r['invalid_lines'])}.
Correlated groups: {f['correlated_groups']}; uncorrelated events: {f['uncorrelated_events']}.

## Service dependencies (explicit observations)
```mermaid
{service_graph}
```

## Business milestones (temporal, not causal)
```mermaid
{flow_graph}
```

## Observed variants
```json
{variants_json}
```

## Event duration statistics
Samples: {m['samples']}; P50: {m['p50_ms']} ms; P95: {m['p95_ms']} ms; P99: {m['p99_ms']} ms.

## Limitations and next steps
Validate correlation identifiers, coverage and milestone semantics. Compare with a healthy baseline. Inspect slow spans and dependencies before attributing root cause. Event durations are not end-to-end latency.
"""

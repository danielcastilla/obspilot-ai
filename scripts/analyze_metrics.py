"""Summarize measured request durations using nearest-rank percentiles."""
import math

def summarize(events):
    values = sorted(e["duration_ms"] for e in events if type(e.get("duration_ms")) in (int,float) and math.isfinite(e["duration_ms"]) and e["duration_ms"] >= 0)
    def percentile(p):
        return values[math.ceil(p * len(values))-1] if values else None
    return {"samples": len(values), "p50_ms": percentile(.5), "p95_ms": percentile(.95), "p99_ms": percentile(.99), "method": "nearest rank"}

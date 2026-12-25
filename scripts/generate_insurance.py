"""Deterministic insurance telemetry simulator; no external dependencies."""
import argparse
import json
from collections import defaultdict
from datetime import datetime, timezone, timedelta

SCENARIOS = ("normal", "service-down", "payment-timeout", "database-saturation",
             "progressive-degradation", "policy-failure", "slo-breach")
BASE = datetime(2026, 1, 1, tzinfo=timezone.utc)
STAGES = [
    ("quotation", "quoted", 80),
    ("risk", "risk_approved", 120),
    ("payment", "paid", 150),
    ("policy", "policy_issued", 100),
    ("notification", "notified", 50),
]

def generate(scenario="normal", count=20):
    if scenario not in SCENARIOS or count < 1:
        raise ValueError("Invalid scenario or transaction count")
    for i in range(count):
        trace = f"{i+1:032x}"
        root = f"{1:016x}"
        business = f"application-{i+1}"
        start = BASE + timedelta(seconds=i*30)
        elapsed = 10
        failed = False
        def event(service, milestone, duration, offset, span, parent=None, error=None):
            return {"timestamp": (start+timedelta(milliseconds=offset)).isoformat(),
                    "service": service, "business_id": business, "trace_id": trace,
                    "span_id": f"{span:016x}", "parent_span_id": parent,
                    "event_id": f"{trace}-{span}", "operation": service,
                    "milestone": milestone, "duration_ms": duration,
                    "status": "ERROR" if error else "OK",
                    **({"error": error} if error else {})}
        children = []
        for j, (service, milestone, duration) in enumerate(STAGES, 2):
            error = None
            if scenario == "service-down" and service == "risk":
                error, duration = "UNAVAILABLE", 30
            if scenario == "payment-timeout" and service == "payment" and i%5 == 0:
                error, duration = "DEADLINE_EXCEEDED", 5000
            if scenario == "database-saturation" and service == "policy":
                duration = 3100
                children.append(event("policy-db", None, 3000, elapsed+10, 8, f"{j:016x}"))
            if scenario == "progressive-degradation" and service == "quotation":
                duration += i*150
            if scenario == "policy-failure" and service == "policy" and i%4 == 0:
                error, duration = "ISSUANCE_FAILED", 200
            if scenario == "slo-breach" and service == "payment":
                duration = 2500
            children.append(event(service, service+"_failed" if error else milestone,
                                  duration, elapsed, j, root, error))
            elapsed += duration
            if error:
                failed = True
                break
        yield event("api-gateway", "application_started", elapsed+10, 0, 1,
                    error="DOWNSTREAM_FAILURE" if failed else None)
        yield from sorted(children, key=lambda e: e["timestamp"])

def to_otlp(events):
    grouped = defaultdict(list)
    epoch = datetime(1970, 1, 1, tzinfo=timezone.utc)
    for e in events:
        delta = datetime.fromisoformat(e["timestamp"]) - epoch
        start = (delta.days*86400 + delta.seconds)*10**9 + delta.microseconds*1000
        attrs = {"business.id": e["business_id"], "business.milestone": e["milestone"],
                 "error.type": e.get("error")}
        span = {"traceId": e["trace_id"], "spanId": e["span_id"], "name": e["operation"],
                "kind": 2, "startTimeUnixNano": str(start),
                "endTimeUnixNano": str(start+e["duration_ms"]*10**6),
                "status": {"code": 2 if e["status"] == "ERROR" else 1},
                "attributes": [{"key": k, "value": {"stringValue": v}}
                               for k,v in attrs.items() if v is not None]}
        if e["parent_span_id"]:
            span["parentSpanId"] = e["parent_span_id"]
        grouped[e["service"]].append(span)
    return {"resourceSpans": [
        {"resource": {"attributes": [{"key": "service.name", "value": {"stringValue": service}}]},
         "scopeSpans": [{"scope": {"name": "obspilot-simulator"}, "spans": spans}]}
        for service, spans in sorted(grouped.items())]}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--scenario", choices=SCENARIOS, default="normal")
    p.add_argument("--transactions", type=int, default=20)
    p.add_argument("--format", choices=("jsonl", "otlp"), default="jsonl")
    args = p.parse_args()
    if args.transactions < 1:
        p.error("--transactions must be positive")
    events = generate(args.scenario, args.transactions)
    if args.format == "otlp":
        print(json.dumps(to_otlp(events), indent=2))
    else:
        for e in events:
            print(json.dumps(e))

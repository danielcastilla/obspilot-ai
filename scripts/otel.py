"""Convert OTLP JSON trace exports to normalized events."""
from datetime import datetime, timezone, timedelta

def convert(payload):
    def attrs(items):
        return {a["key"]: next(iter(a.get("value", {}).values()), None) for a in items}
    for resource in payload.get("resourceSpans", []):
        service = attrs(resource.get("resource", {}).get("attributes", [])).get("service.name", "unknown")
        for scope in resource.get("scopeSpans", []):
            for span in scope.get("spans", []):
                start = int(span["startTimeUnixNano"])
                end = int(span.get("endTimeUnixNano", start))
                ts = datetime(1970,1,1,tzinfo=timezone.utc) + timedelta(microseconds=start//1000)
                a = attrs(span.get("attributes", []))
                yield {"timestamp":ts.isoformat(),"service":service,"trace_id":span.get("traceId"),"span_id":span.get("spanId"),"parent_span_id":span.get("parentSpanId"),"operation":span.get("name"),"duration_ms":(end-start)/1e6,"business_id":a.get("business.id"),"milestone":a.get("business.milestone"),"status":span.get("status",{}).get("code")}

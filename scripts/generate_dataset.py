"""Generate deterministic synthetic checkout telemetry."""
import json
from datetime import datetime, timedelta, timezone

def generate(n=20):
    base = datetime(2026,1,1,tzinfo=timezone.utc)
    for i in range(n):
        failed = i % 5 == 0
        for j,(service,milestone) in enumerate([("checkout","started"),("payment","payment_failed" if failed else "paid"),("checkout","failed" if failed else "completed")]):
            yield {"timestamp": (base+timedelta(seconds=i*10+j)).isoformat(), "service": service, "business_id": f"order-{i}", "trace_id": f"trace-{i}", "event_id": f"{i}-{j}", "milestone": milestone, "duration_ms": 4000 if failed and j==1 else 100, **({"caller":"checkout","callee":"payment"} if j==1 else {})}

if __name__ == "__main__":
    for event in generate(): print(json.dumps(event))

import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from analyze import analyze
from generate_dataset import generate

class PipelineTests(unittest.TestCase):
    def test_synthetic(self):
        r = analyze(json.dumps(e) for e in generate())
        self.assertEqual(r["valid_events"], 60)
        self.assertEqual(r["flows"]["correlated_groups"], 20)
        self.assertEqual(r["services"]["edges"][0]["observations"], 20)
        self.assertEqual(sorted(v["instances"] for v in r["flows"]["variants"]), [4,16])
        self.assertEqual(r["event_durations"]["p95_ms"], 4000)
    def test_invalid(self):
        r = analyze(["invalid", "{}"])
        self.assertEqual(r["invalid_lines"], [1,2])
        self.assertIsNone(r["event_durations"]["p95_ms"])
    def test_no_inferred_edges(self):
        r = analyze([json.dumps({"timestamp":"2026-01-01T00:00:00Z","service":"a"}),json.dumps({"timestamp":"2026-01-01T00:00:01Z","service":"b"})])
        self.assertEqual(r["services"]["edges"], [])
        self.assertEqual(r["flows"]["uncorrelated_events"], 2)

    def test_timezone_and_order(self):
        rows = [{"timestamp":"2026-01-01T02:00:02+02:00","trace_id":"a","milestone":"end"},{"timestamp":"2026-01-01T00:00:01Z","trace_id":"a","milestone":"start"}]
        result = analyze(map(json.dumps, rows))
        self.assertEqual(result["flows"]["variants"][0]["milestones"], ["start","end"])
    def test_duplicate_milestones(self):
        e = {"timestamp":"2026-01-01T00:00:00Z","business_id":"a","event_id":"x","milestone":"start"}
        result = analyze(map(json.dumps, [e,e]))
        self.assertEqual(result["flows"]["variants"][0]["milestones"], ["start"])
    def test_invalid_durations(self):
        rows = [{"timestamp":"2026-01-01T00:00:00Z","duration_ms":v} for v in [-1,True,"12",0,10]]
        result = analyze(map(json.dumps, rows))
        self.assertEqual(result["event_durations"]["samples"], 2)
        self.assertEqual(result["event_durations"]["p95_ms"], 10)

    def test_otlp(self):
        from otel import convert
        def resource(service, span):
            return {"resource":{"attributes":[{"key":"service.name","value":{"stringValue":service}}]},"scopeSpans":[{"spans":[span]}]}
        base={"traceId":"abc","startTimeUnixNano":"1000000000","endTimeUnixNano":"1100000000"}
        payload={"resourceSpans":[resource("a",{**base,"spanId":"1"}),resource("b",{**base,"spanId":"2","parentSpanId":"1"})]}
        result=analyze(map(json.dumps,convert(payload)))
        self.assertEqual(result["services"]["edges"], [{"caller":"a","callee":"b","observations":1}])
        self.assertEqual(result["event_durations"]["p95_ms"],100)
    def test_markdown(self):
        from render_report import render
        report=render(analyze(json.dumps(e) for e in generate()))
        self.assertIn("flowchart LR",report)
        self.assertIn("temporal, not causal",report)

if __name__ == "__main__":
    unittest.main()

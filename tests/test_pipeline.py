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

if __name__ == "__main__":
    unittest.main()

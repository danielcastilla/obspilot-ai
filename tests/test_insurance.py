import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from generate_insurance import generate, to_otlp, SCENARIOS
from analyze import analyze
from otel import convert

class InsuranceTests(unittest.TestCase):
    def test_scenarios(self):
        for scenario in SCENARIOS:
            with self.subTest(scenario=scenario):
                events = list(generate(scenario))
                result = analyze(map(json.dumps, events))
                self.assertEqual(result["invalid_lines"], [])
                self.assertEqual(result["flows"]["correlated_groups"], 20)
                converted = analyze(map(json.dumps, convert(to_otlp(events))))
                self.assertEqual(converted, result)

    def test_expected_failures(self):
        for scenario, expected in [("normal",0),("service-down",20),
                                   ("payment-timeout",4),("policy-failure",5)]:
            events = list(generate(scenario))
            self.assertEqual(sum(e["status"]=="ERROR" for e in events
                                 if e["service"]=="api-gateway"), expected)

    def test_latency(self):
        events = list(generate("database-saturation"))
        self.assertEqual(sum(e["service"]=="policy-db" for e in events),20)
        self.assertTrue(all(e["duration_ms"]==3000 for e in events if e["service"]=="policy-db"))
        durations = [e["duration_ms"] for e in generate("progressive-degradation")
                     if e["service"]=="quotation"]
        self.assertEqual(durations, sorted(durations))
        self.assertGreater(durations[-1], durations[0])
        self.assertTrue(all(e["duration_ms"]>1000 for e in generate("slo-breach")
                            if e["service"]=="api-gateway"))

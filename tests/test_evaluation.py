import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from evaluate import EXPECTED, evaluate, verify_evidence, diagrams

class EvaluationTests(unittest.TestCase):
    def test_all_scenarios_without_renderer(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in EXPECTED:
                with self.subTest(name=name):
                    result=evaluate(name,Path(tmp)/name)
                    self.assertEqual(result["score"],95,result)
                    self.assertFalse(result["passed"])
                    self.assertEqual(result["mermaid_status"],"not_run")

    def test_invalid_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            evaluate("normal",out)
            data=json.loads((out/"input.json").read_text())
            d=json.loads((out/"analysis.json").read_text())["diagnostics"]
            with (out/"evidence.csv").open(newline="") as f:
                rows=list(csv.DictReader(f))
            self.assertTrue(verify_evidence(data,d,rows))
            self.assertFalse(verify_evidence(data,d,rows[:-1]))
            self.assertFalse(verify_evidence(data,d,rows+[rows[0]]))
            rows[0]["span_id"]="invented"
            self.assertFalse(verify_evidence(data,d,rows))

    def test_diagram_extraction(self):
        self.assertEqual(len(diagrams("\x60\x60\x60mermaid\nflowchart LR\n A --> B\n\x60\x60\x60\n")),1)
        self.assertEqual(diagrams("no diagram"),[])

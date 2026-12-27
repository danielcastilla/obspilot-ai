import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from validate_report import validate, COLUMNS

class ReportValidationTests(unittest.TestCase):
    def setUp(self):
        self.t="0"*31+"1"
        self.s="0"*15+"1"
        self.data={"resourceSpans":[{"resource":{"attributes":[{"key":"service.name","value":{"stringValue":"api-gateway"}}]},"scopeSpans":[{"spans":[{"traceId":self.t,"spanId":self.s,"startTimeUnixNano":"1","endTimeUnixNano":"2"}]}]}]}
        self.rows=[dict(zip(COLUMNS,[self.t,self.s,"api-gateway","1","2","OK","",""]))]
        self.report=f"| E01 | {self.t} | {self.s} |\n"
        self.report+="```mermaid\nflowchart LR\nA-->B\n```\n"*2
    def test_valid_structure(self):
        checks=validate(self.data,self.report,self.rows)
        self.assertTrue(all(v for k,v in checks.items() if k!="mermaid_rendered"))
        self.assertFalse(checks["mermaid_rendered"])
    def test_placeholder(self):
        self.assertFalse(validate(self.data,self.report+"traceId: `{e.t}`",self.rows)["no_id_placeholders"])
    def test_invalid_pair(self):
        self.assertFalse(validate(self.data,self.report.replace(self.s+" |","f"*16+" |"),self.rows)["cited_pairs_valid"])
    def test_duplicate_csv(self):
        self.assertFalse(validate(self.data,self.report,self.rows*2)["csv_coverage"])
    def test_wrong_timestamp(self):
        self.rows[0]["end_time_unix_nano"]="3"
        self.assertFalse(validate(self.data,self.report,self.rows)["csv_service_and_timestamps"])
    def test_missing_mermaid(self):
        self.assertFalse(validate(self.data,"rendered CSS",self.rows)["mermaid_source"])

import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from diagnostics import inspect,union
from compare import compare

def capture(duration=3520,status=1):
    def span(i,parent,a,b,code):
        return dict(traceId='a',spanId=i,parentSpanId=parent,startTimeUnixNano=str(a*1000000),endTimeUnixNano=str(b*1000000),status={'code':code})
    return {'resourceSpans':[{'resource':{'attributes':[{'key':'service.name','value':{'stringValue':name}}]},'scopeSpans':[{'spans':[s]}]} for name,s in [('api-gateway',span('r','',0,duration,status)),('db',span('d','r',10,duration-510,1))]]}
class DiagnosticsTest(unittest.TestCase):
    def test_budget(self):
        x=inspect(capture())
        self.assertEqual(x['classification'],'performance')
        self.assertEqual(x['latency_budget'][0]['max_candidate_ms'],480)
    def test_overlap(self):
        self.assertEqual(union([(0,10),(5,15),(20,25)]),20)
    def test_mixed(self):
        self.assertEqual(inspect(capture(status=2))['classification'],'mixed')
    def test_unknown(self):
        self.assertEqual(inspect(capture(900,0))['classification'],'insufficient_evidence')
    def test_compare(self):
        x=compare(inspect(capture(900)),inspect(capture()))
        self.assertEqual(x['rates']['breach_count']['absolute'],1)

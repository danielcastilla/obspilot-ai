import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from advanced import temporal,advanced,optimization
from diagnostics import inspect,stats
from test_diagnostics import capture

class AdvancedTest(unittest.TestCase):
    def test_trend(self):
        rows=[dict(start_ns=i*30_000_000_000,trace_id=str(i),duration_ms=520+150*i,error=False,breach=i>=4) for i in range(20)]
        x=temporal(rows,1000)
        self.assertAlmostEqual(x['slope_ms_per_minute'],300)
        self.assertEqual(x['first_breach_trace_id'],'4')
        self.assertEqual(stats([r['duration_ms'] for r in rows])['p50'],1870)
    def test_periodic(self):
        rows=[dict(start_ns=i*30_000_000_000,trace_id=str(i),duration_ms=5220 if i%5==0 else 520,error=i%5==0,breach=i%5==0) for i in range(20)]
        x=temporal(rows,1000)
        self.assertTrue(x['periodic_error_candidate'])
        self.assertEqual(x['error_spacing_seconds'],[150]*3)
    def test_silent(self):
        x=advanced(inspect(capture()))
        self.assertEqual(x['silent_degradation_trace_ids'],['a'])
        self.assertEqual(x['cohorts']['ok']['services']['db']['budget']['p50'],480)
    def test_empty(self):
        self.assertEqual(advanced(inspect({}))['temporal']['count'],0)
    def test_optimization(self):
        self.assertTrue(optimization(2870,[1870])['meets_target'])
        with self.assertRaises(ValueError): optimization(100,[101])

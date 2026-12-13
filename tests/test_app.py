import unittest, tempfile, csv
from pathlib import Path
from app import analyze, summarize, generate, FIELDS
class TestAnalysis(unittest.TestCase):
    def row(self, values):
        d=tempfile.TemporaryDirectory(); self.addCleanup(d.cleanup); p=Path(d.name)/'input.csv'
        with p.open('w',encoding='utf-8',newline='') as f:
            w=csv.writer(f); w.writerow(FIELDS); w.writerow(values)
        return p
    def test_sample(self):
        s=summarize(analyze(Path(__file__).resolve().parents[1]/'sample_data.csv'))
        self.assertEqual(s['total'],10); self.assertEqual(s['completion'],60); self.assertEqual(s['fte'],26)
        self.assertAlmostEqual(s['payback'],2770000000/364000000)
    def test_zero_saving(self):
        p=self.row(['A','P',100,0,20,'진행','']); self.assertIsNone(analyze(p)[0]['payback_months'])
    def test_invalid_progress(self):
        with self.assertRaises(ValueError): analyze(self.row(['A','P',100,1,101,'완료','']))
    def test_invalid_status(self):
        with self.assertRaises(ValueError): analyze(self.row(['A','P',100,1,100,'진행','']))
    def test_outputs(self):
        with tempfile.TemporaryDirectory() as d:
            generate(analyze(self.row(['A','P',100,1,100,'완료',''])),d)
            for name in ['analysis.csv','dashboard.html','weekly_report.md']: self.assertTrue((Path(d)/name).stat().st_size>0)
if __name__=='__main__': unittest.main()

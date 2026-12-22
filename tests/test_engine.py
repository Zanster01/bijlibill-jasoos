import unittest,json
from bijlibill.engine import analyse,slab_breakdown,load_bill
SLABS=[{"up_to":100,"rate":3.5},{"up_to":200,"rate":4.5},{"up_to":400,"rate":5.5},{"up_to":None,"rate":6.5}]
class TestSlabs(unittest.TestCase):
    def test_first_slab_only(self):
        r=slab_breakdown(80,SLABS); self.assertEqual(len(r),1); self.assertEqual(r[0]["amount"],280.0)
    def test_crossing_slabs(self):
        r=slab_breakdown(420,SLABS)
        self.assertEqual([x["units"] for x in r],[100,100,200,20])
        self.assertEqual(sum(x["amount"] for x in r),350+450+1100+130)
    def test_zero(self): self.assertEqual(slab_breakdown(0,SLABS),[])
class TestAnalyse(unittest.TestCase):
    def setUp(self): self.r=analyse({"units":420,"previous_units":260,"sanctioned_load_kw":3,"days":31,"fixed_charge_per_kw":100,"duty_pct":5,"slabs":SLABS})
    def test_total(self): self.assertEqual(self.r["total"],round((2030+300)*1.05,2))
    def test_anomaly_jump(self): self.assertTrue(any("jumped" in a for a in self.r["anomalies"]))
    def test_tips_have_savings(self): self.assertTrue(all(t["saving_rs"]>0 for t in self.r["tips"]))
    def test_disclaimer(self): self.assertIn("verify",self.r["disclaimer"].lower())
    def test_csv_input(self):
        b=load_bill("x.csv",text="units,previous_units,sanctioned_load_kw\n180,170,2\n")
        self.assertEqual(b["units"],180.0)
if __name__=="__main__": unittest.main()

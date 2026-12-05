import sys, unittest, random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from rsd_sat_experiment import brute,backtrack,field,valid
from rsd_adaptive_experiment import solve,ref,MODES
class TestSolvers(unittest.TestCase):
    def test_field(self):
        self.assertEqual(field(3,[(1,-2,3)]),[.125,-.125,.125])
    def test_generated(self):
        for seed in range(30):
            r=random.Random(seed); n=6
            cs=[tuple(v*r.choice((-1,1)) for v in r.sample(range(1,n+1),3)) for _ in range(26)]
            expected=brute(n,cs)[0] is not None
            self.assertEqual(ref(cs),expected)
            for guided in (False,True):
                ans,_,_=backtrack(n,cs,guided)
                self.assertEqual(ans is not None,expected)
                if ans is not None:self.assertTrue(valid(cs,ans))
            for mode in MODES:
                self.assertEqual(solve(n,cs,mode,cap=10000)['status'],'SAT' if expected else 'UNSAT')
    def test_budget(self):
        self.assertEqual(solve(6,[(1,2,3)],'BT',cap=1)['status'],'BUDGET')
if __name__=='__main__':unittest.main()

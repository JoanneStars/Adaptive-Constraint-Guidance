import random,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from acg3 import fast_field,solve3
from acg3_phase2 import solve4
from acg3_phase3 import solve5
from rsd_sat_experiment import field,brute
from rsd_adaptive_experiment import solve
class TestACG3Phase3(unittest.TestCase):
    def test_exact_search(self):
        for seed in range(50):
            r=random.Random(seed); n=6
            cs=[tuple(v*r.choice((-1,1)) for v in r.sample(range(1,n+1),3)) for _ in range(26)]
            expected='SAT' if brute(n,cs)[0] is not None else 'UNSAT'
            for cap in (1,10,3000):
                old=solve(n,cs,'Full adaptive',cap)
                for new in (solve5(n,cs,cap),):
                    self.assertEqual(tuple(new[k] for k in ('status','nodes','conflicts')),tuple(old[k] for k in ('status','nodes','conflicts')))
                    if cap==3000:self.assertEqual(new['status'],expected)
    def test_reject_unsupported(self):
        for cs in ([()],[(1,-1)],[(0,)],[(7,)]):
            with self.assertRaises(ValueError):solve5(6,cs)

import sys, unittest, random, itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from acg42 import solve_dual, MODES
class TestDual(unittest.TestCase):
    def test_brute(self):
        r=random.Random(42)
        for n in range(1,7):
            for _ in range(20):
                cs=[tuple(v*r.choice((-1,1)) for v in r.sample(range(1,n+1),r.randint(0,n))) for _ in range(8)]
                sat=any(all(any(vals[abs(l)-1]==(l>0) for l in c) for c in cs) for vals in itertools.product((False,True),repeat=n))
                for mode in MODES:
                    z=solve_dual(n,cs,mode)
                    self.assertEqual(z['status'],'SAT' if sat else 'UNSAT')
    def test_uniform(self):
        r=random.Random(43)
        for _ in range(30):
            cs=[tuple(v*r.choice((-1,1)) for v in r.sample(range(1,13),3)) for _ in range(50)]
            for f in ('static','adaptive'):
                a=solve_dual(12,cs,'count_'+f)
                for m in ('uu','uw','wu','ww'):
                    b=solve_dual(12,cs,'dual_'+m+'_'+f)
                    self.assertEqual(tuple(a[k] for k in ('status','nodes','decisions','conflicts')),tuple(b[k] for k in ('status','nodes','decisions','conflicts')))

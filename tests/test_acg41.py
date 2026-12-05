import sys, unittest, random,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from acg41 import solve_matched, MODES
class TestMatched(unittest.TestCase):
    def test_bruteforce(self):
        r=random.Random(41)
        for n in range(1,7):
            for _ in range(25):
                cs=[tuple(v*r.choice((-1,1)) for v in r.sample(range(1,n+1),r.randint(0,n))) for _ in range(r.randint(0,15))]
                sat=any(all(any(b[abs(l)-1]==(l>0) for l in c) for c in cs) for b in itertools.product((False,True),repeat=n))
                for mode in MODES:
                    self.assertEqual(solve_matched(n,cs,mode,timeout=2)['status'],'SAT' if sat else 'UNSAT')
    def test_uniform_equivalence(self):
        r=random.Random(42)
        for _ in range(30):
            cs=[tuple(v*r.choice((-1,1)) for v in r.sample(range(1,13),3)) for _ in range(50)]
            for suffix in ('static','adaptive'):
                a,b=[solve_matched(12,cs,m+'_'+suffix) for m in ('acg','polarity')]
                for key in ('status','nodes','decisions','forced','conflicts','model'):self.assertEqual(a[key],b[key])

import sys,unittest,random,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from acg43 import solve_holdout
from acg42 import solve_dual
from benchmark_acg43 import MODES,cases

class TestHoldout(unittest.TestCase):
    def test_exhaustive_and_frozen(self):
        r=random.Random(9433)
        for n in range(2,8):
            for _ in range(20):
                cs=[[v*r.choice((-1,1)) for v in r.sample(range(1,n+1),r.randrange(0,n+1))] for _ in range(r.randrange(0,14))]
                sat=any(all(any(t[abs(l)-1]==(l>0) for l in c) for c in cs) for t in itertools.product((False,True),repeat=n))
                for mode in MODES:
                    z=solve_holdout(n,cs,mode,timeout=2)
                    self.assertEqual(z['status'],'SAT' if sat else 'UNSAT')
                    if mode not in ('jw_dynamic','moms_dynamic'):
                        old=solve_dual(n,cs,mode,timeout=2)
                        for k in ('status','nodes','decisions','forced','conflicts','model'): self.assertEqual(z[k],old[k])
    def test_manifest(self):
        cs=list(cases());self.assertEqual(len(cs),600);self.assertEqual(len({c['id'] for c in cs}),600)
        for c in cs:
            self.assertTrue(all(len({abs(l) for l in cl})==len(cl) and all(1<=abs(l)<=c['n'] for l in cl) for cl in c['clauses']))

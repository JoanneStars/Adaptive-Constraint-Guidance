import itertools,random,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from acg4 import solve_hybrid
class TestHybrid(unittest.TestCase):
    def test_exhaustive_reference(self):
        r=random.Random(447)
        for n in range(1,7):
            for _ in range(40):
                cs=[tuple(i*r.choice((-1,1)) for i in r.sample(range(1,n+1),r.randrange(1,n+1))) for _ in range(r.randrange(18))]
                expected=any(all(any(bits[abs(l)-1]==(l>0) for l in c) for c in cs) for bits in itertools.product((False,True),repeat=n))
                for mode in ('occurrence','static','adaptive'):
                    self.assertEqual(solve_hybrid(n,cs,mode)['status'],'SAT' if expected else 'UNSAT')
    def test_units_and_empty(self):
        for mode in ('occurrence','static','adaptive'):
            self.assertEqual(solve_hybrid(3,[(1,),(-1,2),(-2,3)],mode)['forced'],3)
            self.assertEqual(solve_hybrid(1,[(1,),(-1,)],mode)['status'],'UNSAT')
            self.assertEqual(solve_hybrid(0,[()],mode)['status'],'UNSAT')
            self.assertEqual(solve_hybrid(0,[],mode)['status'],'SAT')
    def test_limits_and_validation(self):
        self.assertEqual(solve_hybrid(2,[(1,2)],cap=1)['status'],'BUDGET')
        self.assertEqual(solve_hybrid(2,[(1,2)],timeout=1e-12)['status'],'TIMEOUT')
        with self.assertRaises(ValueError): solve_hybrid(2,[(1,-1)])
if __name__=='__main__': unittest.main()

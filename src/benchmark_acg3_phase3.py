"""Paired benchmark: same pilot cases, original solver versus equivalent optimizations."""
import argparse,csv,random,statistics as S,sys,platform
from pathlib import Path
from rsd_adaptive_experiment import solve,ref
from acg3 import solve3
from acg3_phase2 import solve4
from acg3_phase3 import solve5
ROOT=Path(__file__).resolve().parents[1]
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'results'/'acg3'/'phase3_local')
    parser.add_argument('--seed-offset',type=int,default=0)
    args=parser.parse_args()
    OUT=args.output
    OUT.mkdir(parents=True,exist_ok=False)
    rows=[]; rng=random.Random(917)
    variants={'BT':lambda n,c:solve(n,c,'BT'),'ACG baseline':lambda n,c:solve(n,c,'Full adaptive'),'ACG3 scan':lambda n,c:solve3(n,c,indexed=False),'ACG3 indexed':solve3,'ACG3 free-list':solve4,'ACG3 branch-mask':solve5}
    for n in (16,20,24,28,32,36,40):
        for d in (3.,4.,4.26,5.):
            for k in range(8):
                seed=100000*n+1000*int(d*100)+k+args.seed_offset;r=random.Random(seed)
                cs=[tuple(v*r.choice((-1,1)) for v in r.sample(range(1,n+1),3)) for _ in range(round(n*d))]
                expected='SAT' if ref(cs) else 'UNSAT'; names=list(variants); rng.shuffle(names)
                z={name:variants[name](n,cs) for name in names}
                for name in ('ACG3 scan','ACG3 indexed','ACG3 free-list','ACG3 branch-mask'):
                    assert all(z[name][key]==z['ACG baseline'][key] for key in ('status','nodes','conflicts')), (seed,name,z)
                for name in variants:
                    q=z[name]; rows.append(dict(instance_id=f'{n}-{d}-{k}',variables=n,density=d,seed=seed,algorithm=name,reference=expected,correct='' if q['status']=='BUDGET' else q['status']==expected,**q))
        print('finished',n,flush=True)
    def write(path,rr):
        with path.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
    write(OUT/'paired_results.csv',rows)
    by={(r['instance_id'],r['algorithm']):r for r in rows}; summary=[]
    for name in variants:
        rr=[r for r in rows if r['algorithm']==name]; completed=[r for r in rr if r['status']!='BUDGET']
        paired=[r for r in completed if by[r['instance_id'],'BT']['status']!='BUDGET']
        speed=[by[r['instance_id'],'ACG baseline']['runtime_ms']/r['runtime_ms'] for r in completed if by[r['instance_id'],'ACG baseline']['status']!='BUDGET']
        z=dict(algorithm=name,runs=len(rr),completed=len(completed),wrong=sum(r['correct']==False for r in rr),paired_bt=len(paired),median_node_ratio=S.median(r['nodes']/by[r['instance_id'],'BT']['nodes'] for r in paired) if paired else None,median_overhead=S.median(r['overhead'] for r in rr),paired_runtime=len(speed),median_speedup_vs_acg=S.median(speed) if speed else None,median_runtime_ms=S.median(r['runtime_ms'] for r in rr))
        summary.append(z);print(z,flush=True)
    write(OUT/'paired_summary.csv',summary)
    (OUT/'environment.txt').write_text(f'{sys.version}\n{platform.platform()}\n')
if __name__=='__main__':main()

"""Frozen Phase 3 validation; run from existing repository. Python 3.10+."""
import argparse, csv, hashlib, json, platform, random, statistics as st, sys, time
from pathlib import Path
from rsd_adaptive_experiment import solve, ref
from acg3_phase2 import solve4
from acg3_phase3 import solve5


def cases():
    for n in (16,24,32,40,48):
        for density in (3,4.26,5):
            for k in range(4):
                seed=90000000+n*10000+round(density*100)*10+k
                r=random.Random(seed)
                yield f'random-{seed}', 'random', n, [tuple(v*r.choice((-1,1)) for v in r.sample(range(1,n+1),3)) for _ in range(round(n*density))], None
        for k in range(4):
            seed=91000000+n*100+k; r=random.Random(seed)
            model={i:r.choice((-1,1)) for i in range(1,n+1)}; cs=[]
            for _ in range(5*n):
                c=[v*r.choice((-1,1)) for v in r.sample(range(1,n+1),3)]
                if not any(model[abs(l)]*l>0 for l in c): c[0]=-c[0]
                cs.append(tuple(c))
            yield f'planted-{seed}', 'planted', n, cs, 'SAT'
    # Pigeonhole: p pigeons, h holes; each pigeon gets a hole, no shared hole.
    for h in (2,3,4,5):
        for p in (h,h+1):
            cs=[tuple(i*h+j+1 for j in range(h)) for i in range(p)]
            cs += [(-(i*h+j+1),-(k*h+j+1)) for j in range(h) for i in range(p) for k in range(i+1,p)]
            yield f'php-{p}-{h}', 'pigeonhole', p*h, cs, 'SAT' if p<=h else 'UNSAT'


def native(cls,n,cs):
    # Includes construction, loading, solving, model extraction, validation, deletion.
    with cls(bootstrap_with=cs) as solver:
        answer=solver.solve(); model=solver.get_model() if answer else None
        if answer:
            lits=set(model)
            if not all(any(l in lits for l in c) for c in cs): raise RuntimeError('Invalid native SAT model')
        stats=solver.accum_stats()
    return {'status':'SAT' if answer else 'UNSAT','nodes':'','conflicts':stats.get('conflicts',''),'overhead':''}


def write(path,rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader();w.writerows(rows)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--repeats',type=int,default=5)
    p.add_argument('--cap',type=int,default=3000);p.add_argument('--python-only',action='store_true')
    p.add_argument('--smoke',action='store_true'); args=p.parse_args()
    if args.repeats<1 or args.cap<1: p.error('positive repeats and cap required')
    variants={'BT':lambda n,c:solve(n,c,'BT',args.cap),'DPLL':lambda n,c:solve(n,c,'DPLL',args.cap),'ACG baseline':lambda n,c:solve(n,c,'Full adaptive',args.cap),'ACG3 free-list':lambda n,c:solve4(n,c,args.cap),'ACG3 branch-mask':lambda n,c:solve5(n,c,args.cap)}
    version='not used'
    if not args.python_only:
        try:
            from pysat.solvers import Minisat22,Glucose4
            from importlib.metadata import version as get_version
            version=get_version('python-sat')
        except ImportError: p.error('Install python-sat (python -m pip install python-sat), or explicitly use --python-only')
        variants.update({'MiniSat 2.2':lambda n,c:native(Minisat22,n,c),'Glucose 4':lambda n,c:native(Glucose4,n,c)})
    out=args.output;out.mkdir(parents=True,exist_ok=False)
    dataset=list(cases()); dataset=dataset[:3]+dataset[-2:] if args.smoke else dataset
    rng=random.Random(4404); rows=[]; manifest=[]
    for ident,family,n,cs,known in dataset:
        expected='SAT' if ref(cs) else 'UNSAT'
        if known and known!=expected: raise RuntimeError(f'Reference disagreement {ident}')
        digest=hashlib.sha256(json.dumps(cs,separators=(',',':')).encode()).hexdigest()
        manifest.append(dict(id=ident,family=family,n=n,clauses=cs,sha256=digest,reference=expected,known=known))
        # One untimed warmup per solver/instance, followed by independently shuffled trials.
        for fn in variants.values(): fn(n,cs)
        for rep in range(args.repeats):
            names=list(variants);rng.shuffle(names); trial={}
            for index,name in enumerate(names):
                start=time.perf_counter_ns(); z=variants[name](n,cs); elapsed=(time.perf_counter_ns()-start)/1e6
                status=z['status']; correct='' if status=='BUDGET' else status==expected
                row=dict(instance_id=ident,family=family,variables=n,clauses=len(cs),repeat=rep,order=index,algorithm=name,reference=expected,status=status,correct=correct,wall_ms=elapsed,nodes=z['nodes'],conflicts=z['conflicts'],overhead=z['overhead'])
                rows.append(row);trial[name]=row
            for name in ('ACG3 free-list','ACG3 branch-mask'):
                if any(trial[name][k]!=trial['ACG baseline'][k] for k in ('status','nodes','conflicts')): raise RuntimeError(f'Search divergence {ident} {name}')
        print('finished',ident,flush=True)
    write(out/'trials.csv',rows)
    (out/'instances.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    summary=[]; groups={}
    for name in variants:
        for ident,*_ in dataset:
            rr=[r for r in rows if r['algorithm']==name and r['instance_id']==ident]
            groups[name,ident]=(rr[0]['status'],st.median(r['wall_ms'] for r in rr),all(r['correct']==True for r in rr))
    for family in ('all','random','planted','pigeonhole'):
        ids=[ident for ident,f,*_ in dataset if family=='all' or family==f]
        if not ids:continue
        for name in variants:
            rr=[r for r in rows if r['algorithm']==name and r['instance_id'] in ids]; done=[i for i in ids if groups[name,i][2]]
            paired=[i for i in done if groups['ACG baseline',i][2]]
            common=[i for i in done if groups['ACG3 branch-mask',i][2]]
            z=dict(family=family,algorithm=name,instances=len(ids),repeats=args.repeats,completed_correct=len(done),budget_instances=sum(groups[name,i][0]=='BUDGET' for i in ids),wrong_trials=sum(r['correct']==False for r in rr),median_all_ms=st.median(groups[name,i][1] for i in ids),median_completed_ms=st.median(groups[name,i][1] for i in done) if done else '',paired_baseline=len(paired),speedup_vs_baseline=st.median(groups['ACG baseline',i][1]/groups[name,i][1] for i in paired) if paired else '',paired_branch_mask=len(common),speedup_vs_branch_mask=st.median(groups['ACG3 branch-mask',i][1]/groups[name,i][1] for i in common) if common else '',median_overhead=st.median(r['overhead'] for r in rr) if rr[0]['overhead']!='' else '')
            summary.append(z)
            if family=='all':print(z,flush=True)
    write(out/'summary.csv',summary)
    (out/'environment.txt').write_text(f'Python: {sys.version}\nPlatform: {platform.platform()}\nPySAT: {version}\nOptions: {args}\nPython node cap: {args.cap}; native solvers uncapped; no common wall timeout.\n',encoding='utf-8')

if __name__=='__main__':main()

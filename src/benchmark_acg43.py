"""Frozen holdout protocol. No tuning on these instances."""
import argparse,csv,json,random,statistics as S,hashlib,platform,sys,math
from pathlib import Path
from collections import defaultdict
from acg43 import solve_holdout
MODES=('count_static','count_adaptive','dynamic','dual_wu_static','dual_wu_adaptive','dual_ww_static','jw_dynamic','moms_dynamic')

def cases(smoke=False):
    # 200 per family: 5 sizes x 4 densities/settings x 10 seeds
    for family in ('uniform','mixed','structured'):
        for n in (16,32,48,80,128) if not smoke else (16,):
            for setting,d in enumerate((3,4,4.26,5)):
                for j in range(10 if not smoke else 1):
                    seed=943000000+('uniform','mixed','structured').index(family)*1000000+n*1000+setting*100+j
                    r=random.Random(seed); cs=[]
                    if family=='structured':
                        # Graph coloring, 3 or 4 colors; random graph, exact CNF.
                        k=3 if setting<2 else 4; vertices=n//k
                        for v in range(vertices):
                            a=[v*k+c+1 for c in range(k)];cs.append(a)
                            cs.extend([-a[i],-a[h]] for i in range(k) for h in range(i+1,k))
                        prob=(.35,.65,.35,.65)[setting]
                        for u in range(vertices):
                            for v in range(u+1,vertices):
                                if r.random()<prob:
                                    cs.extend([-u*k-c-1,-v*k-c-1] for c in range(k))
                    else:
                        for _ in range(round(n*d)):
                            length=3 if family=='uniform' else r.choice((2,3,4,5))
                            cs.append([v*r.choice((-1,1)) for v in r.sample(range(1,n+1),length)])
                    yield dict(id=str(seed),family=family,n=n,setting=setting,clauses=cs,sha256=hashlib.sha256(json.dumps(cs,separators=(',',':')).encode()).hexdigest())

def reference(c,smoke):
    try:
        from pysat.solvers import Minisat22
    except ImportError:
        if not smoke: raise RuntimeError('Full run requires python-sat: python -m pip install python-sat')
        # Independent exhaustive reference for 16-variable smoke only.
        masks=[(sum(1<<(l-1) for l in cl if l>0),sum(1<<(-l-1) for l in cl if l<0)) for cl in c['clauses']]
        return ('SAT' if any(all(p&t or q&~t for p,q in masks) for t in range(1<<c['n'])) else 'UNSAT'),'exhaustive'
    with Minisat22(bootstrap_with=c['clauses']) as solver:
        return ('SAT' if solver.solve() else 'UNSAT'),'MiniSat22'

def write(path,rows):
    with path.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def summarize(rows,cs,out):
    groups=defaultdict(list)
    for r in rows:groups[r['id'],r['mode']].append(r)
    done=lambda rr:all(r['correct'] is True for r in rr)
    med=lambda rr,k:S.median(r[k] for r in rr)
    summary=[]
    for family in ('uniform','mixed','structured','all'):
        ids=[c['id'] for c in cs if family=='all' or family==c['family']]
        for mode in MODES:
            rr=[r for i in ids for r in groups[i,mode]]; both=[i for i in ids if done(groups[i,mode]) and done(groups[i,'count_static'])]
            summary.append(dict(family=family,mode=mode,instances=len(ids),completed=sum(done(groups[i,mode]) for i in ids),wrong=sum(r['correct'] is False for r in rr),timeouts=sum(r['status']=='TIMEOUT' for r in rr),budgets=sum(r['status']=='BUDGET' for r in rr),paired=len(both),node_ratio=S.median(med(groups[i,mode],'nodes')/med(groups[i,'count_static'],'nodes') for i in both) if both else '',speedup=S.median(med(groups[i,'count_static'],'wall_ms')/med(groups[i,mode],'wall_ms') for i in both) if both else ''))
    write(out/'summary.csv',summary)
    if any(r['correct'] is False for r in rows):
        raise RuntimeError('Reference disagreement: inference withheld; inspect trials.csv and summary.csv')
    # Prespecified primary comparisons: static vs count and static JW; adaptive vs static.
    comparisons=[]; rng=random.Random(9431)
    for family in ('mixed','uniform','structured'):
        seen=set();ids=[]
        for c in cs:
            if c['family']==family and c['sha256'] not in seen:
                ids.append(c['id']);seen.add(c['sha256'])
        for candidate,control in [('dual_wu_static','count_static'),('dual_wu_static','dual_ww_static'),('dual_wu_adaptive','dual_wu_static'),('dual_wu_static','jw_dynamic'),('dual_wu_static','moms_dynamic')]:
            ratios=[];wins=losses=ties=unresolved=0
            for i in ids:
                a,b=groups[i,candidate],groups[i,control];da,db=done(a),done(b)
                if da and db:
                    v=med(a,'nodes')/med(b,'nodes');ratios.append(v);wins+=v<1;losses+=v>1;ties+=v==1
                elif da and all(r['correct'] is not False for r in b):wins+=1
                elif db and all(r['correct'] is not False for r in a):losses+=1
                else:unresolved+=1
            boot=sorted(S.median(rng.choices(ratios,k=len(ratios))) for _ in range(2000)) if ratios else []
            m=wins+losses
            p=min(1.,2*sum(math.comb(m,k) for k in range(min(wins,losses)+1))/2**m) if m else 1.
            comparisons.append(dict(family=family,candidate=candidate,control=control,unique_instances=len(ids),paired=len(ratios),wins=wins,losses=losses,ties=ties,unresolved=unresolved,median_ratio=S.median(ratios) if ratios else '',ci_low=boot[50] if boot else '',ci_high=boot[1949] if boot else '',sign_p=p,holm_p=''))
    prev=0
    for j,r in enumerate(sorted(comparisons,key=lambda r:r['sign_p'])):
        prev=max(prev,min(1.,(len(comparisons)-j)*r['sign_p']));r['holm_p']=prev
    write(out/'comparisons.csv',comparisons)
    for r in summary:print(r)

def main():
    p=argparse.ArgumentParser();p.add_argument('--smoke',action='store_true');p.add_argument('--output',type=Path,required=True);p.add_argument('--repeats',type=int,default=5);p.add_argument('--timeout',type=float,default=.25);p.add_argument('--cap',type=int,default=100000);a=p.parse_args()
    if a.repeats<1 or a.timeout<=0 or a.cap<1:p.error('invalid limits')
    if not a.smoke:
        from pysat.solvers import Minisat22
    cs=list(cases(a.smoke));a.output.mkdir(parents=True,exist_ok=False);rng=random.Random(9432);rows=[]
    for c in cs:
        c['reference'],c['reference_engine']=reference(c,a.smoke)
        for rep in range(a.repeats):
            order=list(MODES);rng.shuffle(order)
            for index,mode in enumerate(order):
                z=solve_holdout(c['n'],c['clauses'],mode,a.timeout,a.cap);z.pop('model');z.pop('branch_feedback_ms')
                rows.append(dict(id=c['id'],family=c['family'],n=c['n'],setting=c['setting'],reference=c['reference'],repeat=rep,order=index,mode=mode,correct=None if z['status'] in ('TIMEOUT','BUDGET') else z['status']==c['reference'],**z))
        print('finished',c['id'],flush=True)
    write(a.output/'trials.csv',rows);(a.output/'instances.json').write_text(json.dumps(cs,indent=2));(a.output/'environment.txt').write_text(f'{sys.version}\n{platform.platform()}\n{a}\nCooperative timeout; no proof certificates.\n');summarize(rows,cs,a.output)
if __name__=='__main__':main()

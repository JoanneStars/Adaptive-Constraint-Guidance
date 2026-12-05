"""Exploratory matched branching experiment; fixed seeds, uniform and mixed lengths."""
import argparse,csv,json,random,statistics as S,hashlib,platform,sys
from pathlib import Path
from acg42 import solve_dual,MODES
from rsd_adaptive_experiment import ref

def cases_new():
    for family in ('uniform','mixed'):
        for n in (16,24,32,40,48):
            for d in (3,4.26,5):
                for j in range(4):
                    seed=820000000+(family=='mixed')*10000000+n*10000+round(d*100)*10+j
                    rng=random.Random(seed)
                    cs=[tuple(v*rng.choice((-1,1)) for v in rng.sample(range(1,n+1),3 if family=='uniform' else rng.choice((2,3,4,5)))) for _ in range(round(n*d))]
                    yield dict(id=str(seed),family=family,n=n,clauses=cs,reference='SAT' if ref(cs) else 'UNSAT',sha256=hashlib.sha256(json.dumps(cs,separators=(',',':')).encode()).hexdigest())

def cases_new_smoke():
    from itertools import islice
    return islice(cases_new(), 4)

def write(path,rows):
    with path.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser();p.add_argument('--smoke',action='store_true');p.add_argument('--output',type=Path,required=True);p.add_argument('--repeats',type=int,default=5);p.add_argument('--timeout',type=float,default=.25);p.add_argument('--cap',type=int,default=100000);a=p.parse_args()
    if a.repeats<1 or a.timeout<=0 or a.cap<1:p.error('invalid limits')
    cases=list(cases_new()) if not a.smoke else list(cases_new_smoke());a.output.mkdir(parents=True,exist_ok=False);rows=[];rng=random.Random(8201)
    for c in cases:
        for mode in MODES:solve_dual(c['n'],c['clauses'],mode,a.timeout,a.cap)
        for rep in range(a.repeats):
            order=list(MODES);rng.shuffle(order)
            for mode in order:
                z=solve_dual(c['n'],c['clauses'],mode,a.timeout,a.cap);z.pop('model');z.pop('branch_feedback_ms')
                rows.append(dict(id=c['id'],family=c['family'],n=c['n'],repeat=rep,mode=mode,correct=z['status']==c['reference'],**z))
    write(a.output/'trials.csv',rows);(a.output/'instances.json').write_text(json.dumps(cases,indent=2));(a.output/'environment.txt').write_text(f'{sys.version}\n{platform.platform()}\n{a}\nCooperative deadline; reference DPLL not proof certified.\n')
    groups={}
    for c in cases:
        for mode in MODES:
            rr=[r for r in rows if r['id']==c['id'] and r['mode']==mode];groups[c['id'],mode]=(all(r['correct'] for r in rr),S.median(r['wall_ms'] for r in rr),S.median(r['nodes'] for r in rr),S.median(r['decisions'] for r in rr))
    summary=[]
    for family in ('uniform','mixed','all'):
        ids=[c['id'] for c in cases if family=='all' or c['family']==family]
        if not ids: continue
        for mode in MODES:
            done=[i for i in ids if groups[i,mode][0]];paired=[i for i in done if groups[i,'count_static'][0]]
            rr=[r for r in rows if r['id'] in ids and r['mode']==mode]
            z=dict(family=family,mode=mode,instances=len(ids),completed=len(done),wrong=sum(not r['correct'] and r['status'] not in ('TIMEOUT','BUDGET') for r in rr),paired=len(paired),median_ms=S.median(groups[i,mode][1] for i in ids),median_nodes=S.median(groups[i,mode][2] for i in done) if done else '',median_decisions=S.median(groups[i,mode][3] for i in done) if done else '',speedup_vs_count=S.median(groups[i,'count_static'][1]/groups[i,mode][1] for i in paired) if paired else '',node_ratio_vs_count=S.median(groups[i,mode][2]/groups[i,'count_static'][2] for i in paired) if paired else '')
            summary.append(z);print(z,flush=True)
    write(a.output/'summary.csv',summary)
if __name__=='__main__':main()

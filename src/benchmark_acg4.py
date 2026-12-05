"""Matched-engine branching ablation; use frozen Phase 4 manifest or fresh generated suite."""
import argparse,csv,json,random,statistics,sys,time,platform,hashlib
from pathlib import Path
from acg4 import solve_hybrid

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--manifest',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--repeats',type=int,default=5);p.add_argument('--timeout',type=float,default=.25);p.add_argument('--cap',type=int,default=100000);p.add_argument('--fresh',action='store_true');args=p.parse_args()
    if args.repeats<1 or args.timeout<=0 or args.cap<1 or (not args.fresh and not args.manifest):p.error('valid limits and --manifest or --fresh required')
    if args.fresh:
        from rsd_adaptive_experiment import ref
        cases=[]
        for n in (16,24,32,40,48):
            for d in (3,4.26,5):
                for j in range(4):
                    seed=440000000+n*10000+round(d*100)*10+j;r=random.Random(seed);cs=[tuple(v*r.choice((-1,1)) for v in r.sample(range(1,n+1),3)) for _ in range(round(n*d))]
                    cases.append(dict(id=f'fresh-{seed}',family='random',n=n,clauses=cs,reference='SAT' if ref(cs) else 'UNSAT'))
    else:cases=json.loads(args.manifest.read_text(encoding='utf-8'))
    for c in cases:
        digest=hashlib.sha256(json.dumps(c['clauses'],separators=(',',':')).encode()).hexdigest()
        if c.get('sha256',digest)!=digest:raise ValueError('Manifest hash mismatch')
        c['sha256']=digest
    args.output.mkdir(parents=True,exist_ok=False);rows=[];rng=random.Random(4501);modes=['occurrence','static','adaptive']
    for c in cases:
        for mode in modes:solve_hybrid(c['n'],c['clauses'],mode,args.timeout,args.cap)
        for rep in range(args.repeats):
            order=modes[:];rng.shuffle(order)
            for i,mode in enumerate(order):
                t=time.perf_counter_ns();z=solve_hybrid(c['n'],c['clauses'],mode,args.timeout,args.cap);ms=(time.perf_counter_ns()-t)/1e6
                status=z['status'];correct='' if status in ('TIMEOUT','BUDGET') else status==c['reference']
                rows.append(dict(id=c['id'],family=c['family'],n=c['n'],repeat=rep,order=i,mode=mode,status=status,correct=correct,wall_ms=ms,nodes=z['nodes'],decisions=z['decisions'],forced=z['forced'],conflicts=z['conflicts']))
        print('finished',c['id'],flush=True)
    summary=[];groups={}
    for mode in modes:
        for c in cases:
            rr=[r for r in rows if r['id']==c['id'] and r['mode']==mode];groups[mode,c['id']]=(all(r['correct']==True for r in rr),statistics.median(r['wall_ms'] for r in rr),statistics.median(r['decisions'] for r in rr))
    for mode in modes:
        ids=[c['id'] for c in cases];done=[i for i in ids if groups[mode,i][0]];paired=[i for i in done if groups['occurrence',i][0]];rr=[r for r in rows if r['mode']==mode]
        z=dict(mode=mode,instances=len(ids),completed=len(done),wrong_trials=sum(r['correct']==False for r in rr),timeout_trials=sum(r['status']=='TIMEOUT' for r in rr),budget_trials=sum(r['status']=='BUDGET' for r in rr),median_all_ms=statistics.median(groups[mode,i][1] for i in ids),paired=len(paired),speedup_vs_occurrence=statistics.median(groups['occurrence',i][1]/groups[mode,i][1] for i in paired) if paired else '',median_decisions_completed=statistics.median(groups[mode,i][2] for i in done) if done else '')
        summary.append(z);print(z,flush=True)
    for name,data in [('trials',rows),('summary',summary)]:
        with (args.output/(name+'.csv')).open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
    (args.output/'instances.json').write_text(json.dumps(cases,indent=2),encoding='utf-8');(args.output/'environment.txt').write_text(f'{sys.version}\n{platform.platform()}\n{args}\nCooperative deadline, not hard process timeout; common recursive visit cap. Reference labels not proof-certified.\n',encoding='utf-8')
if __name__=='__main__':main()

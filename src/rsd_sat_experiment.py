"""RSD-inspired SAT benchmark. Classical heuristic, not retrocausal physics.
Run: python rsd_sat_experiment.py
All solvers are exact, including for UNSAT. Python standard library only.
"""
import itertools, random, time, csv
from collections import defaultdict
from pathlib import Path


def valid(clauses, a):
    return all(any(a[abs(l)-1] == (l>0) for l in c) for c in clauses)


def brute(n, clauses):
    nodes=0
    for a in itertools.product((False,True), repeat=n):
        nodes+=1
        if valid(clauses,a): return a,nodes,0.0
    return None,nodes,0.0


def field(n, clauses):
    # Enumerate local assignments to each clause (at most eight). Aggregate
    # signed marginal satisfaction counts; no global solution is supplied.
    scores=[0.0]*n
    for c in clauses:
        ids=sorted({abs(l) for l in c})
        counts={v:[0,0] for v in ids}
        for bits in itertools.product((0,1), repeat=len(ids)):
            a=dict(zip(ids,bits))
            if any(a[abs(l)] == (l>0) for l in c):
                for v in ids: counts[v][a[v]]+=1
        for v,(neg,pos) in counts.items(): scores[v-1]+=(pos-neg)/(2**len(ids))
    return scores


def backtrack(n, clauses, guided=False):
    start=time.perf_counter()
    scores=field(n,clauses) if guided else [0]*n
    build=time.perf_counter()-start if guided else 0.0
    order=sorted(range(n),key=lambda i:-abs(scores[i])) if guided else list(range(n))
    a=[None]*n; nodes=0
    def visit(depth):
        nonlocal nodes
        nodes+=1
        # Identical pruning in both backtracking solvers.
        for c in clauses:
            if all(a[abs(l)-1] is not None and a[abs(l)-1] != (l>0) for l in c): return None
        if depth==n: return tuple(a)
        v=order[depth]
        preferred=scores[v]>0
        for value in (preferred,not preferred):
            a[v]=value
            answer=visit(depth+1)
            if answer is not None: return answer
        a[v]=None
        return None
    return visit(0),nodes,build


def make_case(n,seed,kind):
    rng=random.Random(seed)
    if kind=='random':
        return [tuple(v*rng.choice((-1,1)) for v in rng.sample(range(1,n+1),3)) for _ in range(round(4.25*n))]
    if kind=='planted':
        target=[rng.choice((False,True)) for _ in range(n)]
        out=[]
        while len(out)<round(4.25*n):
            c=tuple(v*rng.choice((-1,1)) for v in rng.sample(range(1,n+1),3))
            if valid([c],target): out.append(c)
        return out
    # All eight clauses over the same three variables forbid every assignment.
    out=[tuple(v*s for v,s in zip((n-2,n-1,n), signs)) for signs in itertools.product((-1,1),repeat=3)]
    return out+[tuple(v*rng.choice((-1,1)) for v in rng.sample(range(1,n+1),3)) for _ in range(n)]


def run():
    rows=[]
    for n in (8,12,16):
        for kind in ('random','planted','unsat'):
            for seed in range(4):
                clauses=make_case(n,seed,kind)
                expected=None
                for name,solver in [('Brute force',brute),('Backtracking',backtrack),('RSD-inspired',lambda n,c:backtrack(n,c,True))]:
                    t=time.perf_counter(); answer,nodes,build=solver(n,clauses); elapsed=time.perf_counter()-t
                    sat=answer is not None
                    if sat: assert valid(clauses,answer)
                    if name=='Brute force': expected=sat
                    else: assert sat==expected
                    rows.append(dict(n=n,kind=kind,seed=seed,solver=name,sat=sat,nodes=nodes,seconds=elapsed,field_seconds=build))
    path=Path(__file__).with_name('rsd_sat_results.csv')
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    for n in (8,12,16):
        for name in ('Brute force','Backtracking','RSD-inspired'):
            subset=[r for r in rows if r['n']==n and r['solver']==name]
            print(n,name,'nodes',sum(r['nodes'] for r in subset),'ms',round(sum(r['seconds'] for r in subset)*1000,2),'field ms',round(sum(r['field_seconds'] for r in subset)*1000,2))
    print('All',len(rows),'solver runs agree with exhaustive search.')
    return rows

if __name__=='__main__': run()

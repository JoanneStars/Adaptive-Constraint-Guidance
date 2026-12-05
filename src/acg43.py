"""Experimental DPLL engine with interchangeable branching rules (not CDCL)."""
from time import perf_counter

MODES=("dynamic","count_static","count_adaptive","polarity_static","polarity_adaptive","acg_static","acg_adaptive")

MODES += tuple(f"dual_{i}{j}_{f}" for i in "uw" for j in "uw" for f in ("static","adaptive"))

MODES += ("jw_dynamic", "moms_dynamic")

def solve_holdout(n, clauses, mode='dual_ww_static', timeout=0.25, cap=100000, instrument=False):
    if mode not in MODES or n<0 or timeout<=0 or cap<1:
        raise ValueError('Invalid solver configuration')
    start=perf_counter(); deadline=start+timeout
    feedback=mode.endswith("_adaptive"); counts0=[0.0]*n; weighted=[0.0]*n
    dual=mode.startswith("dual_")
    importance_weighted=dual and mode[5]=="w"
    preference_weighted=(dual and mode[6]=="w") or mode.startswith("acg_")
    masks=[]; scores=[0.0]*n; activity=[0.0]*n; p0=[0.0]*n; p1=[0.0]*n
    for c in clauses:
        if len({abs(l) for l in c})!=len(c) or any(not 1<=abs(l)<=n for l in c):
            raise ValueError('Expected distinct valid variables per clause')
        pos=neg=0; w=2.0**(-len(c))
        for l in c:
            i=abs(l)-1; bit=1<<i
            if l>0: pos|=bit
            else: neg|=bit
            weight=w if preference_weighted else .125
            scores[i]+=weight if l>0 else -weight
            counts0[i]+=.125
            weighted[i]+=w
        masks.append((pos,neg,pos|neg))
    base=(weighted if importance_weighted else counts0) if dual else (counts0 if mode.startswith('count_') else list(map(abs,scores)))
    nodes=decisions=forced=conflicts=0; guidance=0.0
    def check():
        if perf_counter()>=deadline: raise TimeoutError
    def visit(assigned,true):
        nonlocal nodes,decisions,forced,conflicts,guidance
        check()
        if nodes>=cap: raise OverflowError
        nodes+=1
        while True:
            check(); pending=[]; unit=0; unit_true=False
            for pos,neg,k in masks:
                if pos&true or neg&assigned&~true: continue
                free=k&~assigned
                if not free:
                    conflicts+=1
                    if feedback:
                        q=perf_counter() if instrument else 0
                        bits=k
                        while bits:
                            bit=bits&-bits; bits^=bit; i=bit.bit_length()-1
                            activity[i]=.95*activity[i]+.125
                            if true&bit: p1[i]+=.125
                            else: p0[i]+=.125
                        if instrument: guidance+=perf_counter()-q
                    return None
                if free&(free-1)==0:
                    unit=free; unit_true=bool(pos&free); break
                pending.append((pos,free))
            if not unit: break
            assigned|=unit
            if unit_true: true|=unit
            forced+=1
        if not pending: return true
        q=perf_counter() if instrument else 0
        if mode in ('dynamic','jw_dynamic','moms_dynamic'):
            counts=[0]*n; signs=[0]*n
            shortest=min(free.bit_count() for _,free in pending) if mode=='moms_dynamic' else 0
            for pos,free in pending:
                length=free.bit_count()
                if mode=='moms_dynamic' and length!=shortest: continue
                weight=2.0**(-length) if mode=='jw_dynamic' else 1
                while free:
                    bit=free&-free; free^=bit; i=bit.bit_length()-1
                    counts[i]+=weight; signs[i]+=weight if pos&bit else -weight
            v=max(range(n),key=lambda i:counts[i]); preferred=signs[v]>0
        else:
            active=0
            for _,free in pending: active|=free
            v=-1; best=-1.0
            while active:
                bit=active&-active; active^=bit; i=bit.bit_length()-1
                score=base[i]+activity[i]
                if score>best: v=i; best=score
            preferred=scores[v]+p0[v]-p1[v]>0
        if instrument: guidance+=perf_counter()-q
        decisions+=1; bit=1<<v
        for val in (preferred,not preferred):
            result=visit(assigned|bit,true|bit if val else true)
            if result is not None: return result
        return None
    model=None
    try:
        ans=visit(0,0)
        if ans is not None:
            model=[i+1 if ans>>i&1 else -(i+1) for i in range(n)]
            literals=set(model)
            if not all(any(l in literals for l in c) for c in clauses): raise RuntimeError('Invalid SAT model')
        check(); status='SAT' if ans is not None else 'UNSAT'
    except TimeoutError: status='TIMEOUT'; model=None
    except OverflowError: status='BUDGET'; model=None
    return dict(status=status,model=model,nodes=nodes,decisions=decisions,forced=forced,conflicts=conflicts,wall_ms=(perf_counter()-start)*1000,branch_feedback_ms=guidance*1000 if instrument else None)

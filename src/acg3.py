"""ACG 3.0 candidate: equivalent clause scoring and indexed priority selection.
Scope: nonempty clauses with distinct variables, as in the frozen pilot.
"""
from bisect import bisect_left, insort
from time import perf_counter
from rsd_sat_experiment import valid


def fast_field(n, cs):
    scores = [0.0]*n
    for c in cs:
        if not c or len({abs(l) for l in c}) != len(c) or any(not 1 <= abs(l) <= n for l in c):
            raise ValueError('Expected nonempty clauses with distinct valid variables')
        w = 2.0**(-len(c))
        for l in c:
            scores[abs(l)-1] += w if l > 0 else -w
    return scores


def solve3(n, cs, cap=3000, indexed=True):
    t = perf_counter()
    s = fast_field(n, cs)
    f = perf_counter()-t
    a = [0.0]*n; p0 = [0.0]*n; p1 = [0.0]*n
    base = list(map(abs,s)); bits = [1<<i for i in range(n)]
    allbits = (1<<n)-1
    q = perf_counter()
    keys = [(-base[i],i) for i in range(n)]
    order = sorted(keys) if indexed else None
    update = perf_counter()-q
    occ = [[] for _ in range(n)]
    for c in cs:
        pos = sum(1<<(l-1) for l in c if l>0)
        neg = sum(1<<(-l-1) for l in c if l<0)
        z = (pos,neg,pos|neg,tuple(abs(l)-1 for l in c))
        for i in z[3]: occ[i].append(z)
    nodes = conflicts = 0
    def visit(assigned,true):
        nonlocal nodes,conflicts,update
        if nodes>=cap: raise TimeoutError
        nodes+=1
        if assigned==allbits: return true
        q=perf_counter()
        if indexed:
            for _,v in order:
                if not assigned & bits[v]: break
        else:
            free=allbits^assigned; best=-1.0; v=-1
            while free:
                bit=free&-free; i=bit.bit_length()-1; free^=bit
                score=base[i]+a[i]
                if score>best: best=score; v=i
        b=int(s[v]+p0[v]-p1[v]>0)
        update+=perf_counter()-q
        bit=bits[v]; new=assigned|bit
        for val in (b,1-b):
            tr=true|bit if val else true
            bad=None
            for pos,neg,k,ids in occ[v]:
                if k&new==k and not(pos&tr or neg&new&~tr):
                    bad=ids; break
            if bad is not None:
                if nodes>=cap: raise TimeoutError
                nodes+=1; conflicts+=1
                q=perf_counter()
                for i in bad:
                    a[i]=.95*a[i]+.125
                    if tr&bits[i]: p1[i]+=.125
                    else: p0[i]+=.125
                    if indexed:
                        order.pop(bisect_left(order,keys[i]))
                        keys[i]=(-(base[i]+a[i]),i)
                        insort(order,keys[i])
                update+=perf_counter()-q
            else:
                ans=visit(new,tr)
                if ans is not None: return ans
        return None
    try:
        ans=visit(0,0); status='SAT' if ans is not None else 'UNSAT'
        if ans is not None: assert valid(cs,[(ans>>i)&1 for i in range(n)])
    except TimeoutError: status='BUDGET'
    total=perf_counter()-t
    return dict(status=status,nodes=nodes,conflicts=conflicts,runtime_ms=total*1000,field_ms=f*1000,update_ms=update*1000,overhead=(f+update)/total)

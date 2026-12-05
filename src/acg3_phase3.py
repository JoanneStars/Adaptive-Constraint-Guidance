"""ACG 3.0 Phase 3: filter occurrence lists by falsifying branch and simplify conflict masks.
Scope: nonempty clauses with distinct variables, as in the frozen pilot.
"""
from bisect import insort
from time import perf_counter
from rsd_sat_experiment import valid


from acg3 import fast_field


def solve5(n, cs, cap=3000):
    t = perf_counter()
    s = fast_field(n, cs)
    f = perf_counter()-t
    a = [0.0]*n; p0 = [0.0]*n; p1 = [0.0]*n
    base = list(map(abs,s)); bits = [1<<i for i in range(n)]
    allbits = (1<<n)-1
    q = perf_counter()
    order = sorted((-base[i],i) for i in range(n))
    update = perf_counter()-q
    occ = [([], []) for _ in range(n)]
    for c in cs:
        pos = sum(1<<(l-1) for l in c if l>0)
        neg = sum(1<<(-l-1) for l in c if l<0)
        z = (neg,pos|neg,tuple(abs(l)-1 for l in c))
        for l in c: occ[abs(l)-1][int(l<0)].append(z)
    nodes = conflicts = 0
    def visit(assigned,true):
        nonlocal nodes,conflicts,update
        if nodes>=cap: raise TimeoutError
        nodes+=1
        if assigned==allbits: return true
        q=perf_counter()
        _,v = order.pop(0)
        b=int(s[v]+p0[v]-p1[v]>0)
        update+=perf_counter()-q
        bit=bits[v]; new=assigned|bit
        for val in (b,1-b):
            tr=true|bit if val else true
            bad=None
            for neg,k,ids in occ[v][val]:
                if k&new==k and tr&k==neg:
                    bad=ids; break
            if bad is not None:
                if nodes>=cap: raise TimeoutError
                nodes+=1; conflicts+=1
                q=perf_counter()
                for i in bad:
                    a[i]=.95*a[i]+.125
                    if tr&bits[i]: p1[i]+=.125
                    else: p0[i]+=.125
                    # Every variable in a falsified clause is assigned;
                    # it is absent from the free-variable priority list.
                update+=perf_counter()-q
            else:
                ans=visit(new,tr)
                if ans is not None: return ans
        q=perf_counter()
        insort(order, (-(base[v]+a[v]),v))
        update+=perf_counter()-q
        return None
    try:
        ans=visit(0,0); status='SAT' if ans is not None else 'UNSAT'
        if ans is not None: assert valid(cs,[(ans>>i)&1 for i in range(n)])
    except TimeoutError: status='BUDGET'
    total=perf_counter()-t
    return dict(status=status,nodes=nodes,conflicts=conflicts,runtime_ms=total*1000,field_ms=f*1000,update_ms=update*1000,overhead=(f+update)/total)

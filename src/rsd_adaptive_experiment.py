import random,time,csv,statistics as S
from pathlib import Path
from rsd_sat_experiment import field,valid
P=Path(__file__).parent
MODES=['BT','Static','Adaptive only','Full adaptive','DPLL']
def ref(cs):
 while cs:
  if any(not c for c in cs):return False
  u=next((c[0] for c in cs if len(c)==1),None)
  if u is None:break
  cs=[tuple(l for l in c if l!=-u) for c in cs if u not in c]
 if not cs:return True
 v=min(cs,key=len)[0]
 return any(ref([tuple(l for l in c if l!=-u) for c in cs if u not in c]) for u in (v,-v))
def solve(n,cs,mode,cap=3000):
 t=time.perf_counter(); static=mode in ['Static','Full adaptive']; adaptive=mode in ['Adaptive only','Full adaptive']; s=field(n,cs) if static else [0.]*n; f=time.perf_counter()-t if static else 0.; a=[0.]*n; p=[[0.,0.] for _ in range(n)]; order=sorted(range(n),key=lambda i:-abs(s[i])); nodes=conflicts=0; update=0.; occ=[[] for _ in range(n)]; masks=[]
 for c in cs:
  pos=sum(1<<(l-1) for l in c if l>0);neg=sum(1<<(-l-1) for l in c if l<0); z=(pos,neg,pos|neg,c);masks.append(z)
  for l in c:occ[abs(l)-1].append(z)
 def visit(assigned,true):
  nonlocal nodes,conflicts,update
  if nodes>=cap:raise TimeoutError
  nodes+=1
  if assigned==(1<<n)-1:return true
  forced=False
  if adaptive:
   q=time.perf_counter();v=max((i for i in range(n) if not assigned>>i&1),key=lambda i:abs(s[i])+a[i]);b=int(s[v]+p[v][0]-p[v][1]>0);update+=time.perf_counter()-q
  elif mode=='DPLL':
   counts=[0]*n;sign=[0]*n
   for pos,neg,k,c in masks:
    if pos&true or neg&assigned&~true:continue
    free=k&~assigned
    if free and free&(free-1)==0:v=free.bit_length()-1;b=int(bool(pos&free));forced=True;break
    for l in c:
     i=abs(l)-1
     if free>>i&1:counts[i]+=1;sign[i]+=1 if l>0 else -1
   if not forced:v=max((i for i in range(n) if not assigned>>i&1),key=lambda i:counts[i]);b=int(sign[v]>0)
  else:v=next(i for i in order if not assigned>>i&1);b=int(s[v]>0)
  bit=1<<v; new=assigned|bit
  for val in ((b,) if forced else (b,1-b)):
   tr=true|bit if val else true
   bad=next((c for pos,neg,k,c in occ[v] if k&new==k and not(pos&tr or neg&new&~tr)),None)
   if bad:
    if nodes>=cap:raise TimeoutError
    nodes+=1;conflicts+=1
    if adaptive:
     q=time.perf_counter()
     for l in bad:
      i=abs(l)-1;a[i]=.95*a[i]+.125;p[i][int(bool(tr>>i&1))]+=.125
     update+=time.perf_counter()-q
   else:
    ans=visit(new,tr)
    if ans is not None:return ans
  return None
 try:
  ans=visit(0,0);status='SAT' if ans is not None else 'UNSAT'
  if ans is not None:assert valid(cs,[(ans>>i)&1 for i in range(n)])
 except TimeoutError:status='BUDGET'
 total=time.perf_counter()-t
 return dict(status=status,nodes=nodes,conflicts=conflicts,runtime_ms=total*1000,field_ms=f*1000,update_ms=update*1000,overhead=(f+update)/total)
def write(name,rows):
 with (P/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
 rows=[];pairs=[]
 for n in (16,20,24,28,32,36,40):
  for d in (3.,4.,4.26,5.):
   for k in range(8):
    seed=100000*n+1000*int(d*100)+k;r=random.Random(seed);cs=[tuple(v*r.choice((-1,1)) for v in r.sample(range(1,n+1),3)) for _ in range(round(n*d))];expected='SAT' if ref(cs) else 'UNSAT'; results={}
    for mode in MODES:
     z=solve(n,cs,mode);results[mode]=z;rows.append(dict(instance_id=f'{n}-{d}-{k}',variables=n,clauses=len(cs),density=d,seed=seed,algorithm=mode,reference=expected,correct='' if z['status']=='BUDGET' else z['status']==expected,**z))
    for mode in MODES[1:]:
     a,b=results[mode],results['BT']
     if a['status']!='BUDGET' and b['status']!='BUDGET':pairs.append((n,mode,a['nodes']/b['nodes']))
  print('finished',n,flush=True)
 write('rsd_pilot_results.csv',rows);summary=[];rng=random.Random(99)
 for mode in MODES:
  for n in (0,16,20,24,28,32,36,40):
   rr=[r for r in rows if r['algorithm']==mode and (not n or r['variables']==n)];a=[v for size,m,v in pairs if m==mode and (not n or size==n)];boot=sorted(S.median(rng.choices(a,k=len(a))) for _ in range(1000)) if a else []
   summary.append(dict(algorithm=mode,variables=n or 'all',runs=len(rr),budget=sum(r['status']=='BUDGET' for r in rr),wrong=sum(r['correct']==False for r in rr),paired=len(a),median_ratio=S.median(a) if a else '',ci_low=boot[25] if a else '',ci_high=boot[974] if a else '',median_overhead=S.median(r['overhead'] for r in rr)))
 write('rsd_pilot_summary.csv',summary)
if __name__=='__main__':main()

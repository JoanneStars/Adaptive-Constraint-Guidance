import csv, statistics as s, argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--input',type=Path,default=Path(__file__).parent/'results/archived/rsd_pilot_results.csv');args=p.parse_args()
with args.input.open(newline='') as f: rows=list(csv.DictReader(f))
base={r['instance_id']:r for r in rows if r['algorithm']=='BT' and r['status']!='BUDGET'}
for mode in dict.fromkeys(r['algorithm'] for r in rows):
    rr=[r for r in rows if r['algorithm']==mode]; done=[r for r in rr if r['status']!='BUDGET']; pairs=[int(r['nodes'])/int(base[r['instance_id']]['nodes']) for r in done if r['instance_id'] in base]
    print(mode, 'completed',len(done),'/',len(rr),'wrong',sum(r['correct']!='True' for r in done),'paired',len(pairs),'median ratio',s.median(pairs) if pairs else None,'median overhead',s.median(float(r['overhead']) for r in rr))

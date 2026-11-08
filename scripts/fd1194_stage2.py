"""Pilot-49 admission followed by exact first-death searches on iid strings."""
from fd1194_calls import *
from concurrent.futures import ThreadPoolExecutor

def iid(seed):
 rng=random.Random(seed);return [[rng.randrange(83)for _ in range(1027)]]
def main():
 clock('stage2_start');catalog={m['name']:m for m in designs()};names=read(R/'SELECTION1194_V2.json')['selected'];rows=[]
 write(R/'FLEXIBILITY_FREEZE1194.json',dict(names=names,solver=pin('scripts/fd1194_solver.py'),calls=pin('scripts/fd1194_calls.py'),pilot_seed=1194618000,pilot_cells=49,pilot_cap=120,census_seeds='1194619000+host_index*100+i',strings=8,cap_each=120,workers=2,first_death='One-based cells in a single iid83-glyph string of1027cells. No reset or concatenated-packet substitution. Initial254 probe then exact bisection; SAT prefix certifies a lower bound, UNSAT prefix certifies upper.',skip='If pilot49 not certified SAT at batch cap, record UNRESOLVED and do not run8-string census.'))
 for hi,name in enumerate(names):
  m=catalog[name];o=call(dict(model=m,ct=[iid(1194618000+hi)[0][:49]]),120,f'flex_pilot_{name}')
  row=dict(name=name,pilot_status=o['status'],pilot_receipt=o['receipt'],intervals=[],status='UNRESOLVED',certified_lower=50 if o['status']=='SAT'else 1)
  if o['status']=='SAT':
   with ThreadPoolExecutor(max_workers=2)as ex:outs=list(ex.map(lambda i:death(m,iid(1194619000+hi*100+i),120,f'flex_{name}_{i}'),range(8)))
   intervals=[o['interval']for o in outs];lo=statistics.median(z[0]for z in intervals);up=statistics.median(z[1]if z[1]is not None else 1028 for z in intervals)
   row.update(intervals=intervals,median_interval=[lo,up if up<1028 else None],status='FLEXIBLE'if lo>=255 else'RIGID'if up<255 else'UNRESOLVED',certified_lower=lo,exact=sum(o['first_death']is not None for o in outs),searches=outs)
  rows.append(row);write(R/'FLEXIBILITY1194.json',dict(rows=rows))
 rank=sorted(rows,key=lambda r:(r['status']!='FLEXIBLE',-r['certified_lower'],names.index(r['name'])))
 write(R/'HOSTS1194.json',dict(selected=[r['name']for r in rank[:2]],rows=rank,diagnostic=read(R/'SELECTION1194_V2.json')['status']=='DIAGNOSTIC'));clock('stage2_complete')
if __name__=='__main__':main()

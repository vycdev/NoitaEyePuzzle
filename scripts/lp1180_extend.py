"""Frozen extra synthetic horizons only, until the3:10 extension boundary."""
from lp1180_model import *
def main():
 clock('extension_start');f=read(R/'EXTENSION_FREEZE1180.json');rows=[];deadline=START+dt.timedelta(seconds=11400)
 for ix,family in enumerate([f['selected'],f['unselected']]):
  if not (R/f'{family}_MODEL1180.json').exists():continue
  cfg=read(R/f'{family}_MODEL1180.json');ii=cc=0
  for j in range(36 if ix==0 else 192):
   if (deadline-dt.datetime.now(dt.timezone.utc)).total_seconds()<320:break
   conditioned=j%3==2;kind='opening_conditioned' if conditioned else 'iid';seeds=f[('unselected_' if ix else '')+('conditioned' if conditioned else 'iid')];index=cc if conditioned else ii;seed=seeds[index]
   if conditioned:cc+=1
   else:ii+=1
   rr=call(dict(config=cfg,ct=random_packet(seed,conditioned),first_death=True),300,f'extra_{family}_{j:03d}_{kind}');rows.append(dict(family=family,kind=kind,seed=seed,result=rr));write(R/'EXTENDED1180.json',dict(rows=rows))
  if (deadline-dt.datetime.now(dt.timezone.utc)).total_seconds()<320:break
 stats={}
 for family in {r['family'] for r in rows}:
  stats[family]={}
  for kind in ('iid','opening_conditioned'):
   rr=[r for r in rows if r['family']==family and r['kind']==kind];v=[r['result']['first_death_cell'] for r in rr if r['result']['first_death_cell'] is not None];stats[family][kind]=dict(attempted=len(rr),exact=len(v),median=statistics.median(v) if v else None,min=min(v) if v else None,max=max(v) if v else None,survive_250=sum(x>250 for x in v))
 write(R/'EXTENDED1180.json',dict(rows=rows,summary=stats,stop='Frozen3:10boundary, reserves closeout, no extra Eye calls or label regrading.'));clock('extension_complete',cases=len(rows));checkpoint('leftover frozen synthetic survival extension')
if __name__=='__main__':main()

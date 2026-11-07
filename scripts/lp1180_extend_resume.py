"""Resume the unchanged frozen extension after an administrative field-name typo.

The original frozen consumer remains byte-preserved. Its selected-family list
is named opening_conditioned in the protocol but was looked up as conditioned.
No solver, seed, input, cap, order, label, or stopping rule changes here.
"""
from lp1180_model import *
def main():
 clock('extension_resume');f=read(R/'EXTENSION_FREEZE1180.json');assert pin(f['code']['path'])==f['code'];rows=read(R/'EXTENDED1180.json')['rows'];done={(r['family'],r['kind'],r['seed']):r for r in rows};assert len(done)==len(rows);deadline=START+dt.timedelta(seconds=11400)
 write(R/'EXTENSION_ADAPTER1180.json',dict(original_consumer=f['code'],frozen_protocol=pin(R/'EXTENSION_FREEZE1180.json'),adapter=pin(ROOT/'scripts/lp1180_extend_resume.py'),issue='Original consumer looked up selected-family conditioned; protocol names that exact list opening_conditioned. KeyError after2completed iid controls, before any conditioned input was generated.',correction='Use the already frozen opening_conditioned list; resume at the first uncompleted seed. Original frozen consumer preserved. No solver/parameter/input/order/cap/stop/label changes or output regrading.',completed_before_adapter=[dict(family=r['family'],kind=r['kind'],seed=r['seed'],output=r['result']['output']) for r in rows],resumed_utc=dt.datetime.now(dt.timezone.utc).isoformat()))
 checkpoint('leftover administrative seed-list adapter preserves frozen plan and prior outputs')
 for ix,family in enumerate([f['selected'],f['unselected']]):
  if not (R/f'{family}_MODEL1180.json').exists():continue
  cfg=read(R/f'{family}_MODEL1180.json');ii=cc=0
  for j in range(36 if ix==0 else 192):
   conditioned=j%3==2;kind='opening_conditioned' if conditioned else 'iid';key=('unselected_conditioned' if conditioned else 'unselected_iid') if ix else ('opening_conditioned' if conditioned else 'iid');index=cc if conditioned else ii;seed=f[key][index]
   if conditioned:cc+=1
   else:ii+=1
   if (family,kind,seed) in done:continue
   if (deadline-dt.datetime.now(dt.timezone.utc)).total_seconds()<320:break
   rr=call(dict(config=cfg,ct=random_packet(seed,conditioned),first_death=True),300,f'extra_{family}_{j:03d}_{kind}');row=dict(family=family,kind=kind,seed=seed,result=rr);rows.append(row);done[family,kind,seed]=row;write(R/'EXTENDED1180.json',dict(rows=rows))
  if (deadline-dt.datetime.now(dt.timezone.utc)).total_seconds()<320:break
 stats={}
 for family in {r['family'] for r in rows}:
  stats[family]={}
  for kind in ('iid','opening_conditioned'):
   rr=[r for r in rows if r['family']==family and r['kind']==kind];v=[r['result']['first_death_cell'] for r in rr if r['result']['first_death_cell'] is not None];stats[family][kind]=dict(attempted=len(rr),exact=len(v),median=statistics.median(v) if v else None,min=min(v) if v else None,max=max(v) if v else None,survive_250=sum(x>250 for x in v))
 write(R/'EXTENDED1180.json',dict(rows=rows,summary=stats,stop='Frozen3:10boundary, reserves closeout, no extra Eye calls or label regrading.',administrative_adapter=pin(R/'EXTENSION_ADAPTER1180.json')));clock('extension_complete',cases=len(rows));checkpoint('leftover frozen synthetic survival extension complete')
if __name__=='__main__':main()

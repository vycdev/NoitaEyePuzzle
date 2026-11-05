from rd1039_model import *
from rd1039_nulls import null
clock('stage1_price_before')
assert read(R/'CONTROLS1039.json')['status']=='PASS'
pins=read(R/'PINS1039.json');mp=next(p['path'] for p in pins['files'] if p['path'].endswith('EYE_MENU_A27.json'))
menu=read(mp);entries=[e for e in menu['real'] if e['eligible']]+menu['D1']
idx=sorted(random.Random(1039130000).sample(range(1534),20))
write(R/'PRICING_PROTOCOL1039.json',dict(status='FROZEN_BEFORE_NULLS',entries=idx,seed=1039130000,
      null_seeds='1039140000+i',null_parent='task supplied-key nonzero truth0',
      projection='4times measured serial20null census plus20null constructions, scaled to1534 null+1534Eye entries; initial offsets quotiented exactly.',
      ceiling_minutes=120,subset_if_needed='seed1039150000, stratify by shape and source then frozen roundrobin before any Eye read',
      eye_payload_read=False))
parent=read(G/'answers/truth0.json')['ct'];ps=[];nullseconds=0;certs=[]
for i,j in enumerate(idx):
    t=time.monotonic();child,cert=null(parent,1039140000+i);nullseconds+=time.monotonic()-t
    path=G/f'inputs/price_null{i}.json';write(path,dict(ct=child,cert=cert,entry=j));certs.append(pin(path))
    cr=[[ALPH.index(c) for c in s] for s in entries[j]['prefixes']];assert list(map(len,cr))==SHAPE
    ps.append(packet(child,cr,wide=True))
out,call=batch('pricing20_nulls',ps)
assert all(o['status']=='ROOT_CENSUS' and o['words']==729 and o['represented_roots']==1102248 for o in out)
projection=4*(2*call['wall_seconds']+nullseconds)*1534/20/60
assert projection<120,'Exact quotient unexpectedly too slow; freeze stratified subset before proceeding'
write(R/'PRICING1039.json',dict(status='FULL_MENU_FITS',entry_count=1534,canonical_roots_per_entry=729,
      nominal_roots_per_entry=1102248,call=call,null_construction_seconds=nullseconds,
      conservative_projected_machine_minutes=projection,fourfold_margin=True,subset=None,
      nulls=certs,surviving_null_entries=sum(bool(o['survivor_ids']) for o in out),
      request_draft_needed=False,eye_payload_read=False))
clock('stage1_complete',projected_census_machine_minutes=projection,admitted_entries=1534)

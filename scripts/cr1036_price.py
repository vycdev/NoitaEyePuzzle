from cr1036_models import *
from cr1036_nulls import null
clock('stage1_pricing_before')
f=read(R/'VARIANTS1036.json');pins=read(R/'PINS1036.json');mp=next(p['path']for p in pins['files']if p['path'].endswith('EYE_MENU_A27.json'));menu=read(mp);entries=[e for e in menu['real']if e['eligible']]+menu['D1'];assert len(entries)==1534
sp=OG/'inputs/pilot_PRETURN_0_plant.json';parent=read(sp)['ct'];packets=[];nullseconds=0;certs=[]
for j in range(20):
 t=time.monotonic();child,cert=null(parent,1036000000+j);nullseconds+=time.monotonic()-t
 write(G/f'inputs/price_null{j}.json',dict(ciphertext=child,certificate=cert));certs.append(pin(G/f'inputs/price_null{j}.json'));cr=[[ALPH.index(c)for c in s]for s in entries[j]['prefixes']];assert list(map(len,cr))==SHAPE;packets.append(packet(child,cr,cap=1))
rows=[];total=0;admitted=[]
for model in f['unique_ids']:
 clock('stage1_price_variant',model=model)
 out,rec=batch('price_'+model,model,packets)
 complete=all(o['status']=='ROOT_CENSUS'and o['words']==729 for o in out)
 estimate=4*rec['wall_seconds']*1534/20*2/60
 fits=complete and total+estimate+4*nullseconds*1534/20/60<=110
 if fits:admitted.append(model);total+=estimate
 rows.append(dict(model=model,complete=complete,call=rec,projected_machine_minutes_with_factor4=estimate,admitted=fits,price_surviving_entries=sum(bool(o['survivor_ids'])for o in out)))
 write(R/'PRICING1036.json',dict(status='IN_PROGRESS',prices=rows,admitted=admitted))
write(R/'PRICING1036.json',dict(status='FROZEN',admitted=admitted,not_admitted=[m for m in f['unique_ids']if m not in admitted],prices=rows,projected_machine_minutes=total+4*nullseconds*1534/20/60,null_construction_seconds=nullseconds,synthetic_parent=pin(sp),nulls=certs,pricing_rule='20 synthetic nulls per variant, cap1second/entry; any unfinished root set means not admitted. Fourfold serial census projection plus shared null construction must sum<=110minutes. Admission follows frozen variant order; no Eye payload access.',control_sample_seed=1036100000,pilot_variant_seed=1036200000,pilot_source_seed='1036210000+i',pilot_key_seed='1036220000+i',pilot_null_seeds='1036230000+4*j+i,i=0..3',eye_payload_read=False))
clock('stage1_pricing_complete',admitted=len(admitted),projected_minutes=total)

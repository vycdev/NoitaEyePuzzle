"""Prospective S3 root controls and once-only actual packet screen."""
from s3c1230_root import *
from s3c1230_data import source,s959

def freeze():
 dump('ROOT1230',dict(utc=utc(),models=hosts(),skeleton=pin(SKPATH),sources=pin(R/'SOURCES1230.json'),reservations=pin(R/'RESERVATIONS1230.json'),code=[pin(p)for p in (ROOT/'scripts').glob('s3c1230_*')],root_cap_seconds=300,encoding='Plaintext equality al_c(x[g])=al_d(x[h]) on every S3 class; one shared injective inverse naming, host-specific unchanged atlas and transport, necessary reset-reachable state image domains. Intersect all equalities on each glyph pair, then exact arc consistency plus Hall matching. This root is necessary, not full-host feasibility; a SURVIVES root does not assert an encoder witness.',controls='100 EN +100 FI fresh S3-projected plants for each of34 variants; known true orientation survival witnesses unknown-orientation root survival. Fault: change one target plaintext letter and re-encrypt with the same legal host key; full unknown root must reject, else explicitly UNPOWERED fault sensitivity. 100 protected S3-preserving959-style nulls +50 realizable untied-text nulls for each host family, representative round1; exact supplied-key positives check all34 transports.',grading='SURVIVES if Eye necessary root survives; EYE_ONLY_DEATH only if Eye rejects and all8parents survive; DIES_WITH_PARENTS if Eye and all8parents reject. Mixed parents reported separately; cap UNKNOWN, never exclusion.',nulls='Fixed seed law, no solver-conditioned null selection. 959-style nulls preserve all S3 coordinate bytes/borders, first49, accidental detected rich spans and body histograms; realizable nulls encrypt fresh untied source text at unchanged coordinates.',seeds=dict(development=[1230000000001,1230000001001,1230000002001],controls_base=1230000100000,null_base=1230000200000),Eye_commitment=read(R/'PINS1230.json')['Eye'],parents=read(R/'PINS1230.json')['parents'],prior_exposure='All nine packets and framing are calibrated historical inputs. No held-out or new independent cipher-signal claim.',pushed_before_Eye=True))
 checkpoint('ROOT1230 S3 equality model controls nulls and actual root freeze');pushed('ROOT1230')

def controls(parity):
 clock('stage1_controls_start',True);pushed('ROOT1230');rows=[]
 for hi,d in enumerate(hosts()):
  if hi%2!=parity:continue
  tick=time.monotonic();seed=1230000100000+hi*10000;pos=[];faults=[]
  for j in range(200):
   if j%20==0:clock('controls:'+d['name']);print('CONTROL',d['name'],j,round(time.monotonic()-tick,2),flush=True)
   lang=('EN','FI')[j%2];pt,prov=source(lang,seed+j);k,s=draw(seed+1000+j,d);ct=encode(d,k,s,pt);r,_=key_s3(d,k,ct);assert r['status']=='SURVIVES',(d,j,r);assert replay(d,k,s,pt)==ct
   tag=d['name']+'_'+str(j);write(G/'inputs'/('control_'+tag+'.json'),dict(host=d,ct=ct));write(G/'answers'/('control_'+tag+'.json'),dict(plaintext=pt,key=k,sigma=s,provenance=prov));pos.append(dict(case=j,language=lang,key=k,status='SURVIVES_KNOWN_ORIENTATION_WITNESS'))
   # Detect a genuinely corrupted single tie under the full unknown root.
   # Preserve all healthy controls even if fault sensitivity is incomplete.
   if j<2:
    es=edges();eid=next(e for e,(a,b)in enumerate(es)if b[1]>=49);a,b=es[eid];bad=[r.copy()for r in pt];bad[b[0]][b[1]]=(bad[b[0]][b[1]]+1)%27;badct=encode(d,k,s,bad);f=root(d,badct,all_keys=False);faults.append(dict(case=j,language=lang,corrupted_edge=eid,cell=b,planted_mismatch=True,status=f['status'],seconds=f['seconds']));write(G/'outputs'/('fault_'+tag+'.json'),f)
  nulls=[]
  if d['transport_round']==1:
   for j in range(150):
    if j%20==0:clock('nulls:'+d['name']);print('NULL',d['name'],j,flush=True)
    lang=('EN','FI')[j%2];seedn=1230000200000+d['index']*10000+j;pt,prov=source(lang,seedn,tied=j<100);k,s=draw(seedn+1000,d);ct=encode(d,k,s,pt)
    if j<100:ct,cert=s959(ct,seedn+2000)
    else:cert=dict(status='REALIZABLE',key=k,host=d['name'],S3_coordinates_unchanged=True,source_plaintext_untied=True)
    rr=root(d,ct,all_keys=False);write(G/'inputs'/('null_'+d['name']+'_'+str(j)+'.json'),dict(host=d,ct=ct,certificate=cert));write(G/'outputs'/('null_'+d['name']+'_'+str(j)+'.json'),rr);nulls.append(dict(case=j,language=lang,kind='959_STYLE'if j<100 else'REALIZABLE',status=rr['status'],seconds=rr['seconds']))
  rec=dict(host=d['name'],index=d['index'],round=d['transport_round'],positive_total=200,EN=100,FI=100,positive_survive=200,faults=faults,fault_powered=all(x['status']=='REJECTS'for x in faults),null_counts={kind:dict(collections.Counter(x['status']for x in nulls if x['kind']==kind))for kind in ['959_STYLE','REALIZABLE']},nulls=nulls,seconds=time.monotonic()-tick)
  rows.append(rec);dump('CONTROLS1230_'+str(parity),dict(utc=utc(),rows=rows));letter_masks.cache_clear();body_atlases.cache_clear();atlas.cache_clear()
 dump('CONTROLS1230_'+str(parity),dict(utc=utc(),status='PASS_POSITIVES',rows=rows,seconds=clock('controls_done')))

def actual():
 clock('stage1_actual',True);pushed('ROOT1230');pins=read(R/'PINS1230.json');p=pins['Eye'];assert pin(ROOT/p['path'])==p;packets=[('Eye',read(ROOT/p['path'])['ct'])]
 for row in pins['parents']['rows']:
  p=row['input'];assert pin(ROOT/p['path'])==p;packets.append(('parent'+str(row['case']),read(ROOT/p['path'])['ct']))
 rows=[]
 for d in hosts():
  rr=[]
  for label,ct in packets:
   clock('actual_root:'+d['name']+':'+label,True);r=root(d,ct,300,True,True);path=G/'outputs'/('root_'+d['name']+'_'+label+'.json');write(path,r);rr.append(dict(packet=label,status=r['status'],seconds=r['seconds'],receipt=pin(path)))
  eye=rr[0]['status'];ps=[x['status']for x in rr[1:]]
  verdict='UNKNOWN'if 'UNKNOWN'in [eye,*ps]else'SURVIVES'if eye=='SURVIVES'else'EYE_ONLY_DEATH'if all(x=='SURVIVES'for x in ps)else'DIES_WITH_PARENTS'if all(x=='REJECTS'for x in ps)else'MIXED_PARENT_DEATH'
  rows.append(dict(name=d['name'],index=d['index'],round=d['transport_round'],verdict=verdict,packets=rr));dump('STAGE1_PROGRESS1230',dict(utc=utc(),rows=rows));print('ACTUAL_ROOT',d['name'],verdict,[x['status']for x in rr],flush=True);letter_masks.cache_clear();body_atlases.cache_clear();atlas.cache_clear()
 dump('STAGE1_1230',dict(utc=utc(),rows=rows,counts=dict(collections.Counter(x['verdict']for x in rows)),Eye_contrast=any(x['verdict']=='EYE_ONLY_DEATH'for x in rows),seconds=clock('stage1_done')));checkpoint('stage1 S3 roots all34 Eye and eight parents')
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 elif sys.argv[1]=='controls':controls(int(sys.argv[2]))
 else:actual()

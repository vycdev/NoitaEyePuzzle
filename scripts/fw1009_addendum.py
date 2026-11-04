"""Freeze then run the previously untested Kanteletar A30 rank remainder."""
from fw1009_common import *
from fw1009_menuutil import stream_unique,d1_entry
from fw1009_continue import ladder,hit_stop

def prepare():
 clock('kanteletar_addendum_prepare_before');assert elapsed()+40*60+1500<12000
 paths=[OG/'source_specs.json',OG/'windows_KANTELETAR_R2_30.json',OG/'windows_KAL_FI_R1_27.json',ROOT/'results/marathon72_1002_20261104/generated/windows_KAL_EN_R0_27.json',ROOT/'results/marathon72_1002_20261104/generated/windows_KAL_EN_R0_30.json',ROOT/'results/marathon72_1002_20261104/PRICE1002.json']
 write(R/'INPUTS1009.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_addendum_count_or_full_package=True,files=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))for p in paths]))
 a=next(a for a in read(OLD/'MENU1004.json')['arms']if a['arm']=='KANTELETAR_R2_A30');rows=read(OG/'windows_KANTELETAR_R2_30.json');base=read(OG/'menu_KANTELETAR_R2_A30.json');real=[]
 for rank,e in enumerate(stream_unique(rows),1):
  if rank<=7607:continue
  e.update(id=f'KANTELETAR_R2_A30:{rank}',source='KANTELETAR',representation='R2',A=30,kind='real',rank=rank);real.append(e)
 assert len(real)==6649 and real[-1]['rank']==14256
 dec=[];forbidden={tuple(e['prefixes'])for e in real}
 for e in real:
  d=d1_entry(e,30,1009100000+e['rank'],forbidden);dec.append(d);forbidden.add(tuple(d['prefixes']))
 need=math.ceil(len(real)/10);D2=[];old={tuple(e['prefixes'])for e in base['D2']};seen={tuple(e['prefixes'])for e in real+dec}
 for rank,e in enumerate(stream_unique(read(ROOT/'results/marathon72_1002_20261104/generated/windows_KAL_EN_R0_30.json')),1):
  if rank<=1000 or tuple(e['prefixes'])in old|seen:continue
  e.update(id=f'D2:KANTELETAR_REMAINDER:{rank}',source='KAL_EN',representation='R0',A=30,kind='D2',rank=rank);D2.append(e)
  if len(D2)==need:break
 assert len(D2)==need
 mp=G/'menu_KANTELETAR_REMAINDER.json';write(mp,dict(real=real,D1=dec,D2=D2))
 prior=read(OG/'EYE_KANTELETAR_R2_A30_logical.json');nulls=[s for s in prior if s['phase']=='EYE_NULL'];assert len(nulls)==8400 and not any(s['hits']or s['cap']for s in nulls)
 doc=dict(before_eye_output=True,arm='KANTELETAR_R2_A30_REMAINDER',parent_arm=a['arm'],model=a['model'],A=30,representation='R2',shape=a['shape'],ranks=[7608,14256],real=len(real),D1=len(dec),D2=len(D2),menu_path=str(mp.relative_to(ROOT)),menu_sha256=sha(mp),cap_rule_sha256=sha(OLD/'CAPS1004.json'),consumer_sha256=sha(G/'engine30'),gate_sha256=sha(OLD/'GATE1004.json'),completed_nulls=dict(calls=8400,keys=0,caps=0,logical_seal_sha256=sha(OG/'EYE_KANTELETAR_R2_A30_logical.json'),certificates_sha256=sha(OLD/'EYE_NULL_CERTS_KANTELETAR_R2_A30_1004.json')),order='real canonical rank, D1 parent order, D2 KAL_EN R0 rank>1000 excluding previous D2',stop='Any legal key: independent physical reencryption, stop all further Eye runs; null/decoy key means consumer loose; unresolvedcap UNKNOWN',eye_cap_seconds=1800,gate_credit='Reuse identical1004 consumer/alphabet/representation/shape/cap gate, four exact plants',seeds='D1=1009100000+canonicalrank; original completednullseeds unchanged',submitted=False)
 write(R/'KANTELETAR_ADDENDUM1009.json',doc);clock('kanteletar_addendum_prepare_checkpoint',real=len(real),D2=len(D2))
def run():
 clock('kanteletar_addendum_run_before');assert not(R/'EYE_HIT1009.json').exists();d=read(R/'KANTELETAR_ADDENDUM1009.json');pushed=read(R/'KANTELETAR_PUSHED1009.json');assert pushed['pushed']and pushed['protocol_sha256']==sha(R/'KANTELETAR_ADDENDUM1009.json');assert sha(ROOT/d['menu_path'])==d['menu_sha256'];m=read(ROOT/d['menu_path']);ct=read(G/'EYE_INPUT.json')['ciphertext'];a=dict(arm=d['arm'],model=d['model'],A=30);rows=[];spent=0
 for kind in ['real','D1','D2']:
  for k,e in enumerate(m[kind]):
   if spent+62>=1800 or elapsed()+60+1500>=12000:break
   name=f'EYE_{a["arm"]}_p0_{kind}_{k:05d}';s=ladder(name,a,ct,e,1800-spent);s.update(phase='EYE',arm=a['arm'],plant=0,kind=kind,index=k,entry=e['id']);append(G/'logical_calls1009.jsonl',s);rows.append(s);spent+=s['wall_seconds']
   if s['hits']:hit_stop(a,s,ct)
   if s['hits']or s['cap']:break
   if(k+1)%400==0:print('KANTELETAR_REMAINDER',kind,k+1,flush=True)
  if any(s['hits']or s['cap']for s in rows)or len([s for s in rows if s['kind']==kind])!=len(m[kind]):break
 write(G/'COMPLETE_KANTELETAR_REMAINDER.json',rows);d['result']=dict(calls=len(rows),planned=sum(map(len,m.values())),keys=sum(s['hits']for s in rows),caps=sum(s['cap']for s in rows),rung1_caps=sum(s['rung1_cap']for s in rows),seconds=spent,classes={k:sum(s['kind']==k for s in rows)for k in m},label='EYE_EMPTY'if len(rows)==sum(map(len,m.values()))and not any(s['hits']or s['cap']for s in rows)else'EYE_PARTIAL_OR_HIT',output_seal_sha256=sha(G/'COMPLETE_KANTELETAR_REMAINDER.json'));write(R/'KANTELETAR_ADDENDUM1009.json',d);clock('kanteletar_addendum_run_checkpoint',result=d['result'])
if __name__=='__main__':{'prepare':prepare,'run':run}[sys.argv[1]]()

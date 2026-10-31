import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common755 import *
clock('stage0_before')
save('START.json',dict(start_utc=START.isoformat(),deadline_utc='2026-10-31T05:33:26Z',delivery_from='2026-10-31T05:08:26Z',threads=1,namespace=755000000,synthetic_only=True,raw_Eye_access=0,excluded=['steps752,753','scratch','historical answers'],bootstrap='absolute Python -I -S -B via unedited boot754.py'))
pins=[]
prior=json.loads((PREV/'INPUT_PINS.json').read_text())
for v in prior['files']+prior['native_readonly']:
 p=ROOT/v['path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==v['sha256'];pins.append(v)
for name in ['boot754.py','common754.py','factory754.cjs','campaign754.py','freeze754.py','THEORY.md','PROTOCOL.json','RECTANGLE.json','RECTANGLE_CARD.json','SAVED_DIRECT_JOINT.json','theory754.cpp']:
 p=PREV/name;pins.append(dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size))
save('INPUT_PINS.json',dict(status='DONE',files=pins))
oldrows=readrows(PREV/'generated/rectangle_rows.jsonl');oldpack=readrows(PREV/'generated/rectangle_packets.jsonl');ks=readrows(PREV/'generated/rectangle_keys.jsonl');ss=readrows(PREV/'generated/rectangle_sources.jsonl')
server=Server();reg=[];recount=[];by={(r['language'],r['key_index'],r['source_index']):r for r in oldrows}
try:
 os.environ['EDIT_NAMESPACE']='754000000'
 # Server created before env change; restart explicitly for historical source namespace.
 server.close();server=Server()
 for lang in LANGS:
  klist=[q for q in ks if q['language']==lang];slist=[q for q in ss if q['source']['A']==(27 if lang=='en' else 30)]
  for j in range(4):
   kq=server.call({'mode':'keys','A':27 if lang=='en' else 30,'trials':[klist[j]['trial']]})[0];sq=server.call({'mode':'sources','trials':[slist[j]['trial']]})[0];assert canon(kq['key'])==canon(klist[j]['key']) and canon(sq)==canon(slist[j]);q=next(q for q in oldpack if q['language']==lang and q['key_index']==j and q['source_index']==j);fresh=copy.deepcopy(q);fresh['key']=kq['key'];fresh['pt']=sq['source']['pt'];fresh['S']=[codec(kq['key'],p) for p in fresh['pt']];fresh['H']=A.detect(fresh['S']);assert digest(fresh)==digest(q);reg.append(dict(language=lang,key_index=j,object_hash=digest(q)))
finally:server.close();os.environ['EDIT_NAMESPACE']='755000000'
fields=['S2','E8','lag_counts','J','R','M','hits','joint','C5','closures','passages','extras','noncommuting','triangle_agreements']
start=time.monotonic()
for lang in LANGS:
 for j in range(4):
  for i in range(4):
   q=next(q for q in oldpack if q['language']==lang and q['key_index']==j and q['source_index']==i);Run.physical_parent(q);r,H=score(q);old=by[lang,j,i]
   for f in fields:assert canon(r[f])==canon(old[f]),(lang,j,i,f)
   for f,(lo,hi) in zip(BINS,[(0,4),(4,8),(8,16),(16,32),(32,64)]):assert sum(r['lag_counts'][lo:hi])==old[f]
   recount.append([lang,j,i,digest(r)])
save('STAGE0_REPLAY.json',dict(status='DONE',regenerated_objects=reg,recounted_rows=32,fields=fields+ BINS,differences=0,packet_seconds=(time.monotonic()-start)/32,recount_hash=digest(recount)))
ledger(controls_done=False,complete=False,instrument=False,logic_repairs=0,no_value_repairs=0,formatting_repairs=0)
save('REPAIRS.json',dict(pre_stage2_no_value=[],post_stage2_no_value=[],logic=[],formatting=[],bookkeeping=[]))
clock('stage0_checkpoint')
print('STAGE0_DONE',flush=True)

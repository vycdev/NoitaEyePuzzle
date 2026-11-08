"""Exposed synthetic R power pilots. No Eye input or plaintext in search."""
from m105_1200_sources import *
from m105_1200_engine import call,ENGINE
from m105_1200_selector import select
def plant(cfg,seed,lang,book,tag):
 ap=G/f'answers/{tag}.json';ip=G/f'inputs/packet_{tag}.json';mp=G/f'inputs/descriptor_{tag}.json';cfgsha=hashlib.sha256(json.dumps(cfg,sort_keys=True).encode()).hexdigest()
 if mp.exists():
  m=read(mp);assert (m['seed'],m['book'],m['language'],m['config_sha256'])==(seed,book,lang,cfgsha)
  if ap.exists()and ip.exists():assert pin(ip)==m['packet']and pin(ap)==m['answer'];return m
 # Resume never parses an answer. An interrupted preparation is regenerated
 # solely from frozen seeds/books, then checked against any existing opaque
 # byte commitments before missing files or the descriptor are completed.
 pt,prov=source_packet(lang,seed,book=book);key,sig=draw(seed,cfg);ct=encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct
 def ensure(path,value):
  b=(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
  if path.exists():assert hashlib.sha256(path.read_bytes()).hexdigest()==hashlib.sha256(b).hexdigest()
  else:write(path,value)
 ensure(ip,dict(ct=ct));ensure(ap,dict(config=cfg,key=key,sigma=sig,plaintext=pt,ciphertext=ct,seed=seed,book=book,language=lang,provenance=prov,packet_sha256=pin(ip)['sha256']))
 m=dict(answer=pin(ap),packet=pin(ip),seed=seed,book=book,language=lang,config_sha256=cfgsha);write(mp,m);return m
def frozen():
 passing=read(R/'CONTROLS1200.json')['passing'];ds={d['name']:d for d in designs()}
 dump('PILOT_FREEZE1200',dict(order=passing,designs=[ds[n]for n in passing],cap_seconds=1800,languages=['EN','FI'],books=[521,13919],seeds={n:[1200300000+100*i,1200300001+100*i]for i,n in enumerate(passing)},rule='2/2 after fixed S1200 at least1007/1027, every residual certified by both legal full reencrypting witnesses; no gate credit. SAT is selected only after raw output seal. Capped call UNKNOWN, unsuccessful for pilot. Known planted ciphertext UNSAT is a failed control.',engine=pin(ENGINE),selector=pin(R/'SELECTOR1200.json'),Eye_bytes_opened=False))
def pilot_one(name,pair_deadline=None):
 f=read(R/'PILOT_FREEZE1200.json');cfg=next(d for d in f['designs']if d['name']==name);rows=read(R/'PILOT1200.json').get('rows',[])if(R/'PILOT1200.json').exists()else[]
 if any(r['name']==name and r.get('complete')for r in rows):return
 pp=[plant(cfg,seed,lang,book,f'pilot_{name}_{i}')for i,(seed,lang,book)in enumerate(zip(f['seeds'][name],f['languages'],f['books']))]
 dump('PILOT_INPUT_SEAL_'+name,dict(packets=pp,freeze=pin(R/'PILOT_FREEZE1200.json'),all_before_decode=True))
 outputs=[]
 for i,p in enumerate(pp):
  if pair_deadline and (pair_deadline-dt.datetime.now(dt.timezone.utc)).total_seconds()<1820:
   row=dict(name=name,complete=False,status='PARTIAL_SEALED',completed_calls=i,answers_not_opened=True,gate_credit=False)
   rows=[r for r in rows if r['name']!=name]+[row];dump('PILOT1200',dict(rows=rows,powered=[r['name']for r in rows if r.get('status')=='POWERED'],unpiloted=[n for n in f['order']if not any(r['name']==n and r['complete']for r in rows)],cap_each=1800,Eye_bytes_opened=False));checkpoint('stage3 partial sealed pilot '+name+'; next full cap cannot fit stage budget');return
  clock('stage3_before_'+name+'_'+p['language']);ct=read(ROOT/p['packet']['path'])['ct']
  o=call(dict(config=cfg,ct=ct),1800,f'pilot_{name}_{i}',heartbeat=lambda:print(json.dumps(dict(pilot=name,language=p['language'],utc=utc())),flush=True));outputs.append(o)
  dump('PILOT_PARTIAL_SEAL_'+name,dict(completed_outputs=[pin(G/f'outputs/pilot_{name}_{j}.seal.json')for j in range(i+1)],answers_not_opened=True))
 dump('PILOT_OUTPUT_SEAL_'+name,dict(outputs=[pin(G/f'outputs/pilot_{name}_{i}.seal.json')for i in range(2)],both_sealed_before_answers=True))
 grades=[]
 for i,(o,p)in enumerate(zip(outputs,pp)):
  a=read(ROOT/p['answer']['path']);assert o['status']!='UNSAT','FAILED_CONTROL: legal planted ciphertext rejected'
  q,s=select(o,cfg,a['ciphertext']);g=grade(q,cfg,a);g['gate_success']=g['gate_success']and o.get('seconds',1801)<=1800;g.update(language=p['language'],seconds=o.get('seconds'),selection=s,seed=p['seed'],book=p['book']);grades.append(g)
  if q['status']=='SAT':write(G/f'outputs/selected_pilot_{name}_{i}.json',q)
 row=dict(name=name,complete=True,status='POWERED'if all(g['gate_success']for g in grades)else'UNPOWERED',grades=grades,total_native_seconds=sum(o.get('seconds',1800)for o in outputs),gate_credit=False)
 rows=[r for r in rows if r['name']!=name]+[row];dump('PILOT1200',dict(rows=rows,powered=[r['name']for r in rows if r['status']=='POWERED'],unpiloted=[n for n in f['order']if not any(r['name']==n and r['complete']for r in rows)],cap_each=1800,Eye_bytes_opened=False))
 clock('stage3_completed_'+name);print(json.dumps(row),flush=True);checkpoint('stage3 sealed R pilot '+name+' '+row['status'])
if __name__=='__main__':
 if sys.argv[1]=='freeze':frozen()
 else:pilot_one(sys.argv[1],dt.datetime.fromisoformat(sys.argv[2])if len(sys.argv)>2 else None)

"""One frozen TOFFOLI19C12 public puzzle-menu campaign; durable entry receipts."""
from tf1172_common import *
from tf1172_prefilter import Prefilter,numeric,tables
from tf1172_reference import encrypt,public_charts
from tf1172_sources import TREE
from tf1172_run import call,control
from tf1172_nulls import strict_null
from tf1172_readability import score
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
STAGE_END=START+dt.timedelta(hours=3,minutes=5)

def import_once():
 choices=[ROOT/'results/c1k1_eye_run_20261102/generated/EYE_INPUT.json',ROOT/'results/redteam_invariant_1065_20261105/generated/packet1065.json']
 for p in choices:
  if p.is_file():
   raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA;return json.loads(raw)['ciphertext'],dict(source=str(p),sha256=PACKET_SHA,bytes=len(raw),original_source_reads=1)
 p=ROOT/'data/derived/messages.json';raw=p.read_bytes();s=hashlib.sha256(raw).hexdigest();assert s=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08';x=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[x[n]['values'][1:]for n in names];canonical=(json.dumps(dict(ciphertext=ct),sort_keys=True,indent=2)+'\n').encode();assert hashlib.sha256(canonical).hexdigest()==PACKET_SHA
 return ct,dict(source=str(p),source_sha256=s,sha256=PACKET_SHA,bytes=len(canonical),original_source_reads=1,public_framing_regenerated=True)

def constructor(parent,seed):
 tag=f'parent_build_{seed}';op=G/'outputs'/f'{tag}.json'
 if op.exists()and read(op)['status']=='PASS':return read(op)
 ip=G/'inputs'/f'{tag}.json';write(ip,dict(parent=parent,seed=seed))
 for cap in (120,600):
  rp=G/'logs'/f'{tag}_{cap}.monitor.json';lp=G/'logs'/f'{tag}_{cap}.log';cmd=[PY,'-B','scripts/tf1172_limit.py','--cap',str(cap),'--memory',str(6*1024**3),'--mode','libproc','--receipt',str(rp),'--','scripts/tf1172_nulls.py',str(ip),str(op)]
  clock('parent_null_constructor_before',seed=seed,cap=cap)
  with lp.open('w')as f:subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
  mon=read(rp)
  with(R/'CHILDREN1172.jsonl').open('a')as f:f.write(canon(dict(tag=tag,monitor=mon,log=pin(lp)))+'\n')
  if op.exists()and read(op)['status']=='PASS':return read(op)
  if mon['reason']not in ('TIME','MEMORY','EXIT'):raise RuntimeError('FAILED_NULL_CONSTRUCTOR '+str(mon))
 return dict(status='CAPPED',seed=seed)

def review_sat(out,tag,seal):
 # Every candidate is sealed before the exact text is exposed or scored.
 text=[''.join(ABC[a]for a in row)for row in out['plaintext']];sc=score(out['plaintext']);row=dict(tag=tag,output=seal,text=text,A27_v3_report_only=sc,readable='PENDING_FULL_TEXT_REVIEW')
 path=R/'SAT_REVIEWS1172.json';prior=read(path)if path.exists()else dict(rows=[])
 found=next((r for r in prior['rows']if r['output']['sha256']==seal['sha256']),None)
 if found is not None:return found.get('readable')is not False
 prior['rows'].append(row);write(path,prior);print('SEALED_SAT_REVIEW',canon(row),flush=True);return True

def entry(pf,ct,e,kind,index,primary_end):
 tag=f'{kind}_{index:04d}';rp=G/'eye_rows'/f'{tag}.json';rp.parent.mkdir(exist_ok=True)
 if rp.exists():
  row=read(rp)
  if row['status']=='SAT':
   out=read(ROOT/row['output']['path']);return row,review_sat(out,tag,row['output'])
  return row,False
 crib=numeric(e['prefixes']);tick=time.monotonic();pre=pf.run(crib);row=dict(kind=kind,index=index,entry_id=e['id'],entry_sha256=digest(e),prefilter=pre,cap_seconds=600)
 if pre['status']=='UNSAT':row.update(status='UNSAT',proof='Sound prefilter',seconds=time.monotonic()-tick)
 elif(primary_end-dt.datetime.now(dt.timezone.utc)).total_seconds()<615:row.update(status='UNRUN_TIME_LIMIT',reason='Less than the full frozen600second call plus sealing reserve remains; no shortened replacement')
 else:
  z=call(dict(name='TOFFOLI19',ct=ct,crib=crib,seconds=590,horizons=True),tag,600);op=G/'outputs'/f'{tag}.json';seal=pin(op);write(R/f'SEAL_{tag}_1172.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),entry=digest(e),input=pin(G/'inputs'/f'{tag}.json'),output=seal));row.update(status=z['status'],output=seal,seconds=time.monotonic()-tick)
  if z['status']=='SAT':
   assert encrypt(z['plaintext'],z['key'],z['sigma'],public_charts())==ct,'FAILED_CONTROL: independent Eye reencryption mismatch';row['independent_reencryption']=True;write(rp,row);return row,review_sat(z,tag,seal)
  # Synthetic parent-control raised reruns retain the original equal-budget CAPPED count. Actual menu and decoy banks both keep600seconds.
  if z['status']=='CAPPED'and kind.startswith('parent')and(primary_end-dt.datetime.now(dt.timezone.utc)).total_seconds()>915:
   rz=call(dict(name='TOFFOLI19',ct=ct,crib=crib,seconds=890,horizons=True),tag+'_raised',900);row['raised_control_status']=rz['status'];row['raised_control_output']=pin(G/'outputs'/f'{tag}_raised.json')
   if rz['status']=='SAT':
    assert encrypt(rz['plaintext'],rz['key'],rz['sigma'],public_charts())==ct;write(rp,row);return row,review_sat(rz,tag+'_raised',row['raised_control_output'])
 write(rp,row);return row,False

def conditioned(seed):
 rng=random.Random(seed);offset=[sum(L[:i])for i in range(9)];P=list(range(sum(L)))
 def root(x):
  while P[x]!=x:P[x]=P[P[x]];x=P[x]
  return x
 def union(x,y):P[root(y)]=root(x)
 for i,j,k in TREE:
  for t in range(k):union(offset[i]+t,offset[j]+t)
 mask=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
 for t,yes in enumerate(mask):
  if yes:union(offset[0]+t,offset[1]+t)
 edges=collections.defaultdict(set)
 def neq(x,y):
  a,b=root(x),root(y);assert a!=b;edges[a].add(b);edges[b].add(a)
 for i,j,k in TREE:neq(offset[i]+k,offset[j]+k)
 for t,yes in enumerate(mask):
  if not yes:neq(t,offset[1]+t)
 for b,n in enumerate(L):
  for t in range(n-1):neq(offset[b]+t,offset[b]+t+1)
 vals={}
 for i in range(sum(L)):
  q=root(i)
  if q not in vals:
   banned={vals[a]for a in edges[q]if a in vals};vals[q]=rng.choice([a for a in range(83)if a not in banned])
 return [[vals[root(offset[b]+t)]for t in range(n)]for b,n in enumerate(L)]

def optional(ct,nulls):
 path=R/'UNGATED98_1172.json'
 if path.exists()and read(path).get('complete'):return read(path)
 # Include reachable raised caps for all6controls in the admission reserve.
 room=(STAGE_END-dt.datetime.now(dt.timezone.utc)).total_seconds()
 admitted=G/'OPTIONAL_ADMITTED1172.json'
 if not admitted.exists() and room<4800+60:
  obj=dict(status='UNRUN_TIME_LIMIT',required_reachable_caps_seconds=4800,remaining_seconds=room,complete=True,reason='All7initial caps and6possible raised-control caps do not fit before Stage4boundary');write(path,obj);return obj
 if not admitted.exists():write(admitted,dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),remaining_seconds=room,all_reachable_caps_seconds=4800))
 jobs=[]
 for i in range(2):
  rng=random.Random(1172600000+i);full=[[rng.randrange(83)for _ in range(n)]for n in L];jobs.append((f'iid{i}',full,1172600000+i))
 for i in range(2):jobs.append((f'opening{i}',conditioned(1172600100+i),1172600100+i))
 for i in range(2):jobs.append((f'parent{i}',nulls[i]['ciphertext'],1172300000+i))
 jobs.append(('eye',ct,None));rows=[]
 for kind,full,seed in jobs:
  target=[full[0][:98]];tag='ungated98_'+kind;spec=dict(name='TOFFOLI19',ct=target,horizons=False)
  z=call(spec|dict(seconds=290),tag,300)if kind=='eye'else control(spec,tag,300,450)
  op=G/'outputs'/f'{tag}.json';seal=pin(op);row=dict(kind=kind,seed=seed,status=z.get('primary_status',z['status']),final_status=z['status'],output=z.get('effective_output',seal),horizon=98,cap_seconds=300,raised_control_cap_seconds=450 if z.get('primary_status')=='CAPPED'else None)
  if z['status']=='SAT':
   assert encrypt(z['plaintext'],z['key'],z['sigma'],public_charts())==target;row['independent_reencryption']=True
   write(R/f'SEAL_{tag}_1172.json',dict(output=row['output'],input=pin(G/'inputs'/f'{tag}.json'),utc=dt.datetime.now(dt.timezone.utc).isoformat()))
   if review_sat(z,tag,row['output']):rows.append(row);write(path,dict(rows=rows,complete=False,status='SAT_REVIEW_NEEDED'));return read(path)
  rows.append(row);write(path,dict(rows=rows,complete=False))
 write(path,dict(rows=rows,complete=True,status='COMPLETE'));return read(path)

def save_verdict(obj):
 rows=obj.pop('rows',None)
 if rows is not None:
  write(G/'EYE_ROWS1172.json',rows);obj['rows_artifact']=pin(G/'EYE_ROWS1172.json')
 write(R/'EYE_VERDICTS1172.json',obj)

def main():
 clock('stage4_before')
 assert (R/'FREEZE1172.json').exists()
 freeze=read(R/'FREEZE1172.json')
 for pinned in freeze['code']:assert pin(ROOT/pinned['path'])==pinned,('FROZEN_CODE_DRIFT',pinned['path'])
 for field in ('menu','decoy','null_menu64'):
  pinned=read(R/'MENU1172.json')[field];assert pin(ROOT/pinned['path'])==pinned
 if not(R/'EYE_IMPORT1172.json').exists():
  head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();subprocess.run(['git','fetch','origin','main'],check=True);assert subprocess.run(['git','merge-base','--is-ancestor',head,'origin/main']).returncode==0
  ct,receipt=import_once();assert list(map(len,ct))==L;cache=G/'inputs/eye_once.json';write(cache,dict(ciphertext=ct));write(R/'EYE_IMPORT1172.json',receipt|dict(freeze_commit=head,cache=pin(cache),utc=dt.datetime.now(dt.timezone.utc).isoformat()))
 else:ct=read(G/'inputs/eye_once.json')['ciphertext']
 manifest=read(R/'MENU1172.json');menu=read(ROOT/manifest['menu']['path']);decoys=read(ROOT/manifest['decoy']['path']);null_menu=read(ROOT/manifest['null_menu64']['path']);tables()
 nulls=[]
 for seed in (1172300000,1172300001):
  null=constructor(ct,seed);assert null['status']=='PASS','TIME_LIMIT_OR_NULL_CONSTRUCTOR_CAP';nulls.append(null)
 write(R/'EYE_PARENT_NULLS1172.json',dict(rows=[dict(seed=1172300000+i,status=z['status'],certificate=z['certificate'],seed_replayed=True,artifact=pin(G/'outputs'/f'parent_build_{1172300000+i}.json'))for i,z in enumerate(nulls)]))
 previous=read(R/'EYE_VERDICTS1172.json')if(R/'EYE_VERDICTS1172.json').exists()else{}
 if sum(sum(c.values())for c in previous.get('counts',{}).values())==2*manifest['M']+128:
  result=optional(ct,nulls);previous.update(status='COMPLETE'if result.get('complete')else'SAT_REVIEW_NEEDED',optional=pin(R/'UNGATED98_1172.json'));write(R/'EYE_VERDICTS1172.json',previous);clock('stage4_resume_complete',status=previous['status']);return
 primary_state=G/'PRIMARY_START.json'
 if not primary_state.exists():write(primary_state,dict(start=dt.datetime.now(dt.timezone.utc).isoformat()))
 primary_end=min(STAGE_END,dt.datetime.fromisoformat(read(primary_state)['start'])+dt.timedelta(minutes=60));sets=[('menu',ct,menu),('decoy',ct,decoys),('parent0',nulls[0]['ciphertext'],null_menu),('parent1',nulls[1]['ciphertext'],null_menu)];allrows=[]
 for kind,target,es in sets:
  pf=Prefilter(target)
  for i,e in enumerate(es):
   row,pending=entry(pf,target,e,kind,i,primary_end);allrows.append(row)
   if pending:
    save_verdict(dict(status='SAT_REVIEW_NEEDED',rows=allrows,counts={k:dict(collections.Counter(r['status']for r in allrows if r['kind']==k))for k,_,_ in sets}));return
   if i%128==127:print('MENU_PROGRESS',kind,i+1,len(es),flush=True)
  save_verdict(dict(status='RUNNING',rows=allrows,counts={k:dict(collections.Counter(r['status']for r in allrows if r['kind']==k))for k,_,_ in sets}))
 counts={k:dict(collections.Counter(r['status']for r in allrows if r['kind']==k))for k,_,_ in sets}
 save_verdict(dict(status='PRIMARY_COMPLETE',counts=counts,rows=allrows))
 result=optional(ct,nulls)
 save_verdict(dict(status='COMPLETE'if result.get('complete')else'SAT_REVIEW_NEEDED',counts=counts,rows=allrows,optional=pin(R/'UNGATED98_1172.json')))
 clock('stage4_complete',counts=counts)
if __name__=='__main__':main()

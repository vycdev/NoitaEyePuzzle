"""Null-first sequential M69 puzzle census; frozen989 numerical definitions.

Only orchestration/storage are new. Durable chunks are never repeated. Future
two-worker runs use fixed disjoint halves; in-step tests use one worker.
"""
from jq1082_common import *
import argparse, math
NAME='m69_queue_1082';BASE=ROOT/'results'/NAME/'generated'
OPEN=[24,24,24,5,9,5,20,20,20]
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5)for i in range(9)for j in range(i+1,9)]
def validate_framing(x):
 assert list(map(len,x))==L
 for i,j,n in TREE:assert x[i][:n]==x[j][:n]and x[i][n]!=x[j][n]
def frozen():
 fr=read(OLD/'FREEZE989.json');draft=read(OLD/'REQUEST_DRAFT_989.json')
 assert sha(OLD/'GATE_RESULTS989.json')==draft['gate_results_sha256']
 for p,h in fr['code_hashes'].items():assert sha(ROOT/p)==h,p
 for n,h in fr['binaries'].items():assert sha(OLD/'generated'/n)==h,n
 assert sha(OLD/'generated/EYE_INPUT.json')==fr['eye_packet_sha256']
 for id in ['M69-03','M69-10','M69-04']:
  g=next(x for x in read(OLD/'GATE_RESULTS989.json')['rows']if x['id']==id);assert g['label']=='GATED'
 return fr
def state(base):
 fingerprint=dict(program_sha256=sha(ROOT/'scripts/jq1082_m69.py'),freeze_sha256=sha(OLD/'FREEZE989.json'),gate_sha256=sha(OLD/'GATE_RESULTS989.json'),domain=[0,2**32],split=2**31,chunk_cap_seconds=40,max_chunk=2**24)
 p=base/'STATE.json'
 if p.exists():assert read(p)==fingerprint,'CHANGED_PROGRAM_OR_FROZEN_INPUT'
 else:write(p,fingerprint)
def engine():
 # Compile exactly the frozen Native class without the obsolete task clock.
 ns=definitions(ROOT/'scripts/m69c_989_native.py',{'Native'},dict(G=OLD/'generated',flatten=lambda x:sum(x,[]),split=lambda x:[list(x[o:o+n])for o,n in zip(OFF,L)]))
 return ns['Native']()
def null_functions():
 import numpy as np
 extra=dict(G=OLD/'generated',OPEN=OPEN,TREE=TREE,LENGTHS=L,flatten=lambda x:sum(x,[]),split=lambda x:[list(x[o:o+n])for o,n in zip(OFF,L)],validate_framing=validate_framing,np=np)
 names={'array','ptr','Hit','pattern','discover','null904'}
 ns=definitions(ROOT/'scripts/m69c_989_nulls.py',names,extra)
 cert=definitions(ROOT/'scripts/m69c_989_nullcert.py',{'lcp','pattern','equivalent','independent_blocks','masks','certificate'},extra)
 return ns['null904'],cert['certificate']
def prepare(base,ids):
 fr=frozen();ct=read(OLD/'generated/EYE_INPUT.json')['ciphertext'];queue=read(TP/'JOBQUEUE1078.json');builder,certifier=null_functions()
 for id in ids:
  q=next(x for x in fr['proposals']if x['id']==id);jq=next(x for x in queue['items']if x['id']==id);qi=fr['proposals'].index(q)
  assert jq['nulls']['seeds']==[989900000+4*qi+i for i in range(4)]and jq['nulls']['window']==q['W']
  d=base/id;d.mkdir(parents=True,exist_ok=True)
  target=d/'INPUTS.json'
  if target.exists():
   z=read(target);assert z['parent_sha256']==digest(ct)and z['proposal']==q;continue
  packets=[]
  for seed in jq['nulls']['seeds']:
   nul,cert=builder(ct,seed);assert nul is not None
   ind=certifier(ct,nul,cert['permutation']);assert ind['label']=='NULL_CERTIFIED'
   lo,hi=q['domain'];start=lo+(random.Random(seed).randrange(lo,hi)-lo)%(hi-lo);end=start+q['W']
   rr=[[start,min(hi,end)]]+([[lo,lo+end-hi]]if end>hi else[])
   packets.append(dict(seed=seed,ciphertext=nul,production=cert,independent=ind,ranges=rr,input_sha256=digest(nul)))
  write(target,dict(proposal=q,parent_sha256=digest(ct),nulls=packets,eye=ct))
 return fr
def rows_for(base,id,kind):
 d=base/id/kind;rows=[]
 if d.exists():
  for p in sorted(d.glob('chunk_*.json')):
   z=read(p);assert z['seed_count']==z['end']-z['begin']==sum(z['depth_histogram'].values());rows.append(z)
 return sorted(rows,key=lambda x:x['begin'])
def coverage(rows,lo,hi):
 cursor=lo
 for z in rows:
  assert z['begin']==cursor and cursor<z['end']<=hi,('RANGE_GAP_OVERLAP',cursor,z,hi)
  cursor=z['end']
 return cursor
def stopped(base):return (base/'STOP').exists()or any(base.glob('KEY_SEAL_*.json'))
def recover_key_seals(base):
 for p in sorted(base.glob('M69-*/**/chunk_*.json')):
  z=read(p)
  if z['hits']:
   out=base/f'KEY_SEAL_{z["machine"]}_{z["kind"]}.json'
   if not out.exists():write(out,dict(before_decoding=True,recovered_from_durable_chunk=True,machine=z['machine'],kind=z['kind'],chunk=pin(p),keys=z['hits'],input_sha256=z['input_sha256']))
def validate_null_seal(base,id):
 seal=read(base/id/'NULL_SEAL.json');assert seal['before_eye']
 assert sha(base/id/'INPUTS.json')==seal['input']['sha256']
 for x in seal['chunks']:
  # Adopted test storage can move; authenticate the same logical null chunk.
  rel=Path(x['path']);p=base/id/rel.parts[-2]/rel.name
  assert rel.parts[-2]in [f'null{i}'for i in range(4)]and sha(p)==x['sha256']
 assert all(n['complete']and not n['keys']for n in seal['nulls'])
def worker(base,id,kind,limit):
 inputs=read(base/id/'INPUTS.json');q=inputs['proposal'];e=engine();d=base/id/kind;d.mkdir(parents=True,exist_ok=True)
 if kind.startswith('null'):
  packet=inputs['nulls'][int(kind[4:])];ct=packet['ciphertext'];rr=packet['ranges']
 else:
  part=int(kind[3:]);ct=inputs['eye'];rr=[[part*2**31,min((part+1)*2**31,limit)]]
  if rr[0][0]>=rr[0][1]:return
 existing=rows_for(base,id,kind);assert all(z['input_sha256']==digest(ct)for z in existing)
 if any(z['hits']for z in existing):recover_key_seals(base);return
 for begin,end in rr:
  applicable=[z for z in existing if begin<=z['begin']<end];lo=coverage(applicable,begin,end)
  while lo<end and not stopped(base):
   z=e.sweep(q['j'],ct,lo,min(end,lo+2**24),40)
   assert z['begin']==lo and lo<z['end']<=end and z['seed_count']==z['end']-lo
   z.update(input_sha256=digest(ct),machine=id,kind=kind,utc=dt.datetime.now(dt.timezone.utc).isoformat())
   p=d/f'chunk_{lo:010d}.json';assert not p.exists();write(p,z);lo=z['end']
   if z['hits']:
    write(base/f'KEY_SEAL_{id}_{kind}.json',dict(before_decoding=True,machine=id,kind=kind,chunk=pin(p),keys=z['hits'],input_sha256=digest(ct)));return
def summary(base,ids,limit):
 machines={};hits=[]
 for id in ids:
  if not(base/id/'INPUTS.json').exists():continue
  inp=read(base/id/'INPUTS.json');nulls=[];eye=[]
  for i,p in enumerate(inp['nulls']):
   rr=rows_for(base,id,f'null{i}');covered=[]
   for lo,hi in p['ranges']:covered.append([lo,coverage([z for z in rr if lo<=z['begin']<hi],lo,hi)])
   nulls.append(dict(seed=p['seed'],covered=covered,requested=p['ranges'],complete=covered==p['ranges'],seeds=sum(z['seed_count']for z in rr),keys=sum(len(z['hits'])for z in rr)))
   hits += [dict(id=id,kind=f'null{i}',key=k)for z in rr for k in z['hits']]
  for part in range(2):
   lo=part*2**31;hi=min((part+1)*2**31,limit)
   if lo>=hi:continue
   rr=rows_for(base,id,f'eye{part}');end=coverage(rr,lo,hi);eye.append([lo,end]);hits += [dict(id=id,kind=f'eye{part}',key=k)for z in rr for k in z['hits']]
  machines[id]=dict(nulls=nulls,eye_coverage=eye,eye_seeds=sum(b-a for a,b in eye),eye_complete=sum(b-a for a,b in eye)==limit)
 return dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),machines=machines,keys=hits,scope_end=limit,remaining_eye_seeds=sum(limit-z['eye_seeds']for z in machines.values()))
def run(base,ids,limit,pause_after):
 workers=int(os.environ.get('LONGJOB_WORKERS','1'));assert workers in [1,2]
 assert ids==['M69-03','M69-10','M69-04'][:len(ids)]and ids
 state(base);recover_key_seals(base)
 if any(base.glob('KEY_SEAL_*.json')):
  write(base/'RESULT.json',dict(status='KEY_SEALED_REQUIRES_REVIEW',seals=[pin(p)for p in sorted(base.glob('KEY_SEAL_*.json'))]));return
 prepare(base,ids)
 if(base/'RESULT.json').exists():
  old=read(base/'RESULT.json')
  if old['scope_end']<limit:write(base/'EARLIER_TEST_RESULT.json',old);(base/'RESULT.json').unlink()
 children=[];stop=False
 def halt(*_):
  nonlocal stop
  stop=True;write(base/'STOP',dict(reason='OWN_CONTROLLER_SIGNAL'))
 signal.signal(signal.SIGTERM,halt);signal.signal(signal.SIGINT,halt)
 assert not any(base.glob('KEY_SEAL_*.json')),'SEALED_KEY_REQUIRES_REVIEW'
 if(base/'STOP').exists():(base/'STOP').unlink()
 def progress(state):
  s=summary(base,ids,limit);s.update(status=state,workers=workers,active=[k for k,p in children if p.poll()is None]);write(base/'PROGRESS.json',s);return s
 def batch(id,kinds):
  nonlocal children
  for offset in range(0,len(kinds),workers):
   children=[]
   for kind in kinds[offset:offset+workers]:
    log=(base/id/(kind+'.log')).open('a');cmd=[PY,'-B',str(ROOT/'scripts/jq1082_m69.py'),'--worker',id,kind,'--base',str(base),'--test-end',str(limit)]
    p=subprocess.Popen(cmd,stdout=log,stderr=log,env=os.environ);log.close();children.append((kind,p))
   while any(p.poll()is None for _,p in children):
    s=progress('RUNNING');count=len(list(base.glob('M69-*/eye*/chunk_*.json')))
    if pause_after and count>=pause_after and not stop:
     # Wait for each current chunk to commit, then expose a true kill point.
     write(base/'STOP',dict(reason='KILL_TEST_CHECKPOINT'))
    # Block on an own child, with bounded periodic progress; no busy polling.
    live=next((p for _,p in children if p.poll()is None),None)
    if live is not None:
     try:live.wait(timeout=10)
     except subprocess.TimeoutExpired:pass
   for kind,p in children:assert p.returncode==0,(id,kind,p.returncode)
   progress('CHECKPOINTED')
   if pause_after and len(list(base.glob('M69-*/eye*/chunk_*.json')))>=pause_after:
    write(base/'PAUSED_FOR_KILL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),committed_eye_chunks=len(list(base.glob('M69-*/eye*/chunk_*.json')))))
    while True:signal.pause()
   if stop or stopped(base):return False
  return True
 try:
  for id in ids:
   if not batch(id,[f'null{i}'for i in range(4)]):break
   s=summary(base,ids,limit)['machines'][id];assert all(n['complete']and not n['keys']for n in s['nulls']),'NULL_NOT_EMPTY'
   seal=base/id/'NULL_SEAL.json'
   if not seal.exists():write(seal,dict(before_eye=True,input=pin(base/id/'INPUTS.json'),nulls=s['nulls'],chunks=[pin(p)for p in sorted((base/id).glob('null*/chunk_*.json'))]))
   validate_null_seal(base,id)
   if not batch(id,['eye0','eye1']if limit>2**31 else['eye0']):break
  s=progress('KEY_SEALED'if any(base.glob('KEY_SEAL_*.json'))else'CHECKPOINTED_STOP'if stop else'TEST_COMPLETE'if limit<2**32 else'EYE_EMPTY')
  if not s['keys']and not stop:assert all(x['eye_complete']for x in s['machines'].values())
  write(base/'RESULT.json',s);print(canon(s),flush=True)
 except Exception as error:
  write(base/'STOP',dict(reason='OWN_CONTROLLER_ERROR',error=str(error)))
  for _,p in children:
   if p.poll()is None:
    try:p.wait(timeout=55)
    except subprocess.TimeoutExpired:p.terminate();p.wait(timeout=5)
  s=progress('FAILED_CHECKPOINTED');s['error']=str(error);write(base/'RESULT.json',s)
  raise
 finally:
  # Only own helpers are stopped; native40s chunk returns durably first.
  if any(p.poll()is None for _,p in children):write(base/'STOP',dict(reason='CONTROLLER_EXIT'))
  for _,p in children:
   if p.poll()is None:p.wait(timeout=60)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--base',type=Path,default=BASE);ap.add_argument('--worker',nargs=2);ap.add_argument('--test-end',type=int,default=2**32);ap.add_argument('--pause-after',type=int,default=0);ap.add_argument('--ids',nargs='+',default=['M69-03','M69-10','M69-04']);a=ap.parse_args()
 base=a.base.resolve();assert base.is_relative_to(ROOT/'generated/jq1082')or base==BASE.resolve();assert 0<a.test_end<=2**32
 base.mkdir(parents=True,exist_ok=True)
 if a.worker:worker(base,*a.worker,a.test_end)
 else:run(base,a.ids,a.test_end,a.pause_after)
if __name__=='__main__':main()

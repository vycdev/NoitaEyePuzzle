"""Offline, threadless two-engine puzzle runner with per-call shard checkpoints.

This is a prepared long job, not a job submission. Synthetic toy mode exercises
this same runner. Only the bundle's already gated menus can reach actual Eyes.
"""
from fw1009_common import *
from fw1009_models import catalog
from fw1009_physical import encrypt
import argparse,selectors,signal
STOP=False

def atomic(p,x):
 p=Path(p);tmp=p.with_suffix(p.suffix+'.tmp');write(tmp,x);os.replace(tmp,p)
def records(p):
 if not p.exists():return[]
 raw=p.read_bytes();lines=raw.splitlines(keepends=True);out=[];good=0
 for j,line in enumerate(lines):
  try:x=json.loads(line)
  except (ValueError,UnicodeError):
   assert j==len(lines)-1,'Corrupt committed ledger';break
  out.append(x);good+=len(line)
 if good<len(raw):
  with p.open('r+b')as f:f.truncate(good)
 if good and not p.read_bytes().endswith(b'\n'):
  with p.open('ab')as f:f.write(b'\n')
 return out

def input_text(A,ct,e,cap):
 domains=next(a['domains']for a in catalog(A)if a['id']=='M61_A4');args=[83,A,9,A,cap,1000,0,0,-1]
 for d in domains:args +=[len(d)]+d
 args +=[-1]*83
 for b,s in zip(ct,e['prefixes']):c=[ALPH[A].index(z)for z in s];args +=[len(b),len(c)]+b+c
 return ' '.join(map(str,args))+'\n'

def verify_witness(A,h,ct,e):
 domains=next(x['domains']for x in catalog(A)if x['id']=='M61_A4')
 assert len(h['w'])==4 and all(v in d for v,d in zip(h['w'],domains))
 assert sorted(h['q'])==list(range(83))and list(map(len,h['text']))==L
 assert encrypt('M61_A4',h['w'],h['q'],h['text'],A)==ct
 assert all(b[:len(ss)]==[ALPH[A].index(z)for z in ss]for b,ss in zip(h['text'],e['prefixes']))


class Shard:
 def __init__(self,spec,work,bundle,toy=False):
  self.spec=spec;self.id=spec['id'];self.A=spec['A'];self.work=work/self.id;self.work.mkdir(parents=True,exist_ok=True);self.bundle=bundle;self.toy=toy;self.stop_on_key=not toy or bundle.get('stop_test',False)
  path=ROOT/spec['path'];assert sha(path)==spec['sha256'];self.data=read(path);self.tasks=[]
  for i,n in enumerate(self.data['nulls']):
   assert n['certificate']['label']=='NULL_CERTIFIED'
   for kind in ['real','D1','D2']:
    for k,e in enumerate(n['menu'][kind]):self.tasks.append(('NULL',i,kind,k,e,n['ct']))
  for kind in ['real','D1','D2']:
   for k,e in enumerate(self.data['menu'][kind]):self.tasks.append(('EYE',0,kind,k,e,self.data['ct']))
  self.physical=records(self.work/'PHYSICAL.jsonl');self.logical=records(self.work/'COVERAGE.jsonl');self.cache={x['name']:x for x in self.physical};self.done={x['name']:x for x in self.logical};assert len(self.cache)==len(self.physical)and len(self.done)==len(self.logical)
  for row in self.physical:
   assert hashlib.sha256(row['output'].encode()).hexdigest()==row['output_sha256']
   raw=[json.loads(x)for x in row['output'].splitlines()];assert raw[-1]==row['summary']and raw[:-1]==row['witnesses']
  self.index=0;self.context=None;
  ap=self.work/'ACTIVE.json'
  if ap.exists():
   a=read(ap);known={x.get('attempt_id')for x in self.physical};interrupted=records(self.work/'INTERRUPTED.jsonl')
   if a['attempt_id']not in known and a['attempt_id']not in{x['attempt_id']for x in interrupted}:append(self.work/'INTERRUPTED.jsonl',dict(a,status='INTERRUPTED_UNSEALED_AT_RESTART'))
  self.started=time.monotonic();self.resumed=len(self.logical)
 def name(self,t):return f'{self.id}_{t[0]}_p{t[1]}_{t[2]}_{t[3]:06d}'
 def next(self):
  while self.index<len(self.tasks)and self.name(self.tasks[self.index])in self.done:self.index+=1
  if self.index==len(self.tasks):return None
  t=self.tasks[self.index];n=self.name(t);attempts=[]
  for rung,cap in [(1,60),(2,600)]:
   pn=n+f'_r{rung}'
   if pn in self.cache:
    p=self.cache[pn];assert p['input_sha256']==hashlib.sha256(input_text(self.A,t[5],t[4],cap).encode()).hexdigest();attempts.append(p)
    if p['summary']['exhaustive']or p['summary']['hits']or rung==2:return self.commit(t,attempts)
    assert p['summary']['status']=='UNKNOWN','Only a native time cap admits rung2'
   else:return t,rung,cap,attempts
  raise AssertionError('unreachable')
 def commit(self,t,attempts):
  n=self.name(t);caps=not attempts[-1]['summary']['exhaustive'];keys=sum(a['summary']['hits']for a in attempts)
  row=dict(name=n,phase=t[0],plant=t[1],kind=t[2],index=t[3],entry=t[4]['id'],attempts=[a['name']for a in attempts],physical_calls=len(attempts),rung1_cap=not attempts[0]['summary']['exhaustive'],cap=caps,keys=keys,seconds=sum(a['summary']['seconds']for a in attempts),wall_seconds=sum(a['wall_seconds']for a in attempts))
  append(self.work/'COVERAGE.jsonl',row);self.logical.append(row);self.done[n]=row;self.index+=1
  if keys and self.stop_on_key:
   hs=[h for a in attempts for h in a['witnesses']];h=hs[0];assert encrypt('M61_A4',h['w'],h['q'],h['text'],self.A)==t[5]
   atomic(self.work.parent/'STOP.json',dict(rule='STOP_ANY_LEGAL_KEY',label='EYE_CANDIDATE'if t[0]=='EYE'and t[2]=='real'else'CONSUMER_LOOSE',shard=self.id,call=row,witness=h,decoded_text=[''.join(ALPH[self.A][c]for c in b)for b in h['text']],independent_reencryption=True,solved=False));return 'STOP'
  if caps and not(self.toy and keys and t[0]=='EYE'and t[2]=='real'and t[4]['id']==self.data['expected_entry']):
   atomic(self.work/'BLOCKED.json',dict(rule='Unresolved600secondcap UNKNOWN; no shardabsencecredit',call=row));return 'BLOCKED'
  return self.next()
 def complete(self):
  rows=self.logical;assert len(rows)==len(self.tasks)
  report=dict(id=self.id,complete=True,calls=len(rows),physical_calls=sum(x['physical_calls']for x in rows),keys=sum(x['keys']for x in rows),caps=sum(x['cap']for x in rows),rung1_caps=sum(x['rung1_cap']for x in rows),classes=dict(collections.Counter(x['phase']+'_'+x['kind']for x in rows)),coverage_sha256=sha(self.work/'COVERAGE.jsonl'),physical_sha256=sha(self.work/'PHYSICAL.jsonl'),menu_sha256=self.spec['sha256'],resumed_committed_calls=self.resumed)
  atomic(self.work/'DONE.json',report);return report

def main():
 global STOP
 p=argparse.ArgumentParser();p.add_argument('--bundle',required=True);p.add_argument('--workdir',required=True);p.add_argument('--resume',action='store_true');p.add_argument('--toy',action='store_true');args=p.parse_args()
 workers=int(os.environ.get('LONGJOB_WORKERS','2'));assert workers in[1,2]
 bundle=read(ROOT/args.bundle);assert bool(bundle.get('synthetic_only'))==args.toy
 for x in bundle['dependencies']:assert sha(ROOT/x['path'])==x['sha256']
 work=ROOT/args.workdir;assert work.is_relative_to(G);work.mkdir(parents=True,exist_ok=True)
 if(work/'STOP.json').exists():print('STOP receipt already present; no more calls');return
 def stop(signum,frame):
  global STOP
  STOP=True
 signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
 todo=[];completed=[];blocked=[]
 for spec in bundle['shards']:
  dp=work/spec['id']/'DONE.json'
  if dp.exists():
   d=read(dp);assert d['menu_sha256']==spec['sha256']and sha(dp.parent/'COVERAGE.jsonl')==d['coverage_sha256']and sha(dp.parent/'PHYSICAL.jsonl')==d['physical_sha256'];completed.append(d)
  elif(work/spec['id']/'BLOCKED.json').exists():blocked.append(spec['id'])
  else:todo.append(spec)
 sel=selectors.DefaultSelector();active={};slots=[];last=0;calls_before=0;launches=0;started=time.monotonic()
 def progress(final=False):
  allrows=[d['calls']for d in completed];live=sum(len(s.logical)for s in slots);r=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),shards_total=len(bundle['shards']),shards_done=len(completed),shards_remaining=len(todo)+len(slots),blocked=blocked,logical_calls_done=sum(allrows)+live,physical_calls_done=sum(d['physical_calls']for d in completed)+sum(len(s.physical)for s in slots),live_shards={s.id:dict(calls=len(s.logical),planned=len(s.tasks),resumed=s.resumed)for s in slots},workers=workers,numerical_children=len(active),launches_this_invocation=launches,elapsed_seconds=time.monotonic()-started,stopped=STOP or(work/'STOP.json').exists(),final=final)
  atomic(work/'PROGRESS.json',r)
  if final:atomic(work/'RESULT.json',dict(**r,completed=completed,synthetic_only=args.toy))
 try:
  while todo or slots or active:
   if STOP or(work/'STOP.json').exists():break
   while len(slots)<workers and todo:slots.append(Shard(todo.pop(0),work,bundle,args.toy))
   for s in list(slots):
    if s.context is not None:continue
    task=s.next()
    if task in ['STOP','BLOCKED']:
     if task=='STOP':STOP=True
     else:blocked.append(s.id);slots.remove(s)
     continue
    if task is None:completed.append(s.complete());slots.remove(s);continue
    t,rung,cap,attempts=task;n=s.name(t)+f'_r{rung}';inp=input_text(s.A,t[5],t[4],cap);ip=s.work/'ACTIVE.in';ip.write_text(inp)
    proc=subprocess.Popen([str(ROOT/bundle['engines'][str(s.A)]),str(ROOT/bundle['tables'][str(s.A)])],stdin=ip.open(),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    proc.stdin if proc.stdin else None
    attempt_id=n+'_'+str(time.time_ns());atomic(s.work/'ACTIVE.json',dict(name=n,attempt_id=attempt_id,input_sha256=hashlib.sha256(inp.encode()).hexdigest(),cap_seconds=cap))
    c=dict(shard=s,proc=proc,attempt_id=attempt_id,t=t,rung=rung,cap=cap,attempts=attempts,name=n,input_sha256=hashlib.sha256(inp.encode()).hexdigest(),start=time.monotonic(),buffer=bytearray());s.context=c;active[proc.pid]=c;sel.register(proc.stdout,selectors.EVENT_READ,c);launches+=1
   if STOP or(work/'STOP.json').exists():break
   if time.monotonic()-last>30:progress();last=time.monotonic()
   if not active:continue
   for key,event in sel.select(timeout=30):
    c=key.data;chunk=os.read(key.fd,65536)
    if chunk:
     c['buffer'].extend(chunk)
     if not args.toy or bundle.get('stop_test'):
      lines=bytes(c['buffer']).split(b'\n')[:-1]
      for line in lines:
       h=json.loads(line)
       if h.get('summary'):continue
       verify_witness(c['shard'].A,h,c['t'][5],c['t'][4])
       label='EYE_CANDIDATE'if c['t'][0]=='EYE'and c['t'][2]=='real'else'CONSUMER_LOOSE'
       atomic(work/'STOP.json',dict(rule='STOP_ANY_LEGAL_KEY',synthetic_only=args.toy,label=label,shard=c['shard'].id,call=c['name'],entry=c['t'][4]['id'],witness=h,decoded_text=[''.join(ALPH[c['shard'].A][v]for v in b)for b in h['text']],independent_reencryption=True,solved=False));STOP=True;break
     continue
    sel.unregister(c['proc'].stdout);proc=c['proc'];rc=proc.wait();stderr=proc.stderr.read();assert rc==0,(rc,stderr);out=c['buffer'].decode();raw=[json.loads(x)for x in out.splitlines()];summary=raw[-1];hs=raw[:-1];assert summary['hits']==len(hs)
    if summary['exhaustive']:assert summary['words']==math.prod(map(len,next(x['domains']for x in catalog(c['shard'].A)if x['id']=='M61_A4')))
    for h in hs:verify_witness(c['shard'].A,h,c['t'][5],c['t'][4])
    if hs and args.toy:assert c['t'][0]=='EYE'and c['t'][2]=='real'and c['t'][4]['id']==c['shard'].data['expected_entry']and any(digest(h['text'])==c['shard'].data['expected_text_sha256']for h in hs)
    row=dict(name=c['name'],attempt_id=c['attempt_id'],input_sha256=c['input_sha256'],output_sha256=hashlib.sha256(out.encode()).hexdigest(),output=out,summary=summary,witnesses=hs,wall_seconds=time.monotonic()-c['start'],cap_seconds=c['cap'])
    s=c['shard'];append(s.work/'PHYSICAL.jsonl',row);s.physical.append(row);s.cache[row['name']]=row;s.context=None;del active[proc.pid];proc.stdout.close();proc.stderr.close()
    if summary['exhaustive']or summary['hits']or c['rung']==2:
     outcome=s.commit(c['t'],c['attempts']+[row])
     if outcome=='STOP':STOP=True
     elif outcome=='BLOCKED':blocked.append(s.id);slots.remove(s)
  progress(final=(work/'STOP.json').exists()or(not todo and not slots))
 finally:
  for c in active.values():
   proc=c['proc'];append(c['shard'].work/'INTERRUPTED.jsonl',dict(name=c['name'],attempt_id=c['attempt_id'],input_sha256=c['input_sha256'],cap_seconds=c['cap'],status='STOP_AFTER_VERIFIED_KEY'if(work/'STOP.json').exists()else'INTERRUPTED_BY_OWN_CONTROLLER',partial_output=bytes(c['buffer']).decode(),elapsed_seconds=time.monotonic()-c['start']))
   if proc.poll()is None:proc.terminate()
  for c in active.values():
   proc=c['proc'];proc.wait(timeout=10);proc.stdout.close();proc.stderr.close()
  active.clear();sel.close();progress(final=(work/'STOP.json').exists()or(not todo and not slots))
 print(canon(read(work/'PROGRESS.json')))
if __name__=='__main__':main()

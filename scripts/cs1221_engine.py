"""Native puzzle port, corrected-history copy checks and bounded two-worker wave."""
from cs1221_models import *

def ties():return read(R/'SKELETON1221.json')['levels']['S2c']
def tied(ties,a,t,b,u):return any([a,t] in c and [b,u] in c for c in ties)
def copy_offsets(d,sk=None):
 sk=ties() if sk is None else sk;out=[];memory=1 if d['law']=='CARRY' else 2
 for group in (range(3),range(3,9)):
  for a,b in itertools.combinations(group,2):
   offsets=[]
   for off in range(34):
    # A common reset supplies the missing prehistory at offset0. Otherwise
    # every source position used by finite memory must also be tied.
    if all(tied(sk,a,ALIGN[a]+q,b,ALIGN[b]+q) for q in range(max(0,off-memory),off+1)):offsets.append(off)
   out.append((a,b,offsets))
 return out

def native_text(spec,cap):
 d=spec['host'];states=3 if d['law']=='CARRY'else 9
 def ctx(s):return s if d['law']=='CARRY'else context(d,s)
 def nxt(s,a):return a%3 if d['law']=='CARRY'else advance(d,s,a)
 def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
 def rows(v):return str(len(v))+'\n'+''.join(vec(r)for r in v)
 rootstate=spec.get('root_state',0);allowed=sum(1<<a for a in spec.get('alphabet',list(range(27))))
 txt=f'{cap} {states} {rootstate} {int(spec.get("enumerate",False))} {allowed}\n'+rows(spec['ct'])+rows(spec.get('crib',[]))+vec(spec.get('sigma',[]))
 cells=[(b,t)for b,row in enumerate(spec['ct'])for t in range(len(row))];txt+=vec([int(t in boundaries(b))for b,t in cells]);sk=spec.get('ties',[]);txt+=str(len(sk))+'\n'
 for cl in sk:txt+=str(len(cl))+' '+' '.join(str(x)for cell in cl for x in cell)+'\n'
 txt+=' '.join(str(nxt(s,a))for s in range(states)for a in range(27))+'\n';keys=spec.get('keys',d['orientation_keys']);txt+=str(len(keys))+'\n'
 for k in keys:
  txt+=str(k)+'\n'
  for b,t in cells:
   aa=atlas(d['index'],k,local(b,t));pp=chart(spec.get('chart_override',d.get('chart','IDENTITY')),b) if t>=ALIGN[b] else tuple(range(83));txt+=' '.join(str(pp[aa[3*a+ctx(s)if d['index']%2==0 else a+27*ctx(s)]])for s in range(states)for a in range(27))+'\n'
 return txt

def copy_certificate(spec):
 if list(map(len,spec['ct']))!=L or spec.get('root_state',0)!=0 or 'chart_override' in spec:return None
 d=spec['host'];ct=spec['ct']
 for a,b,offsets in copy_offsets(d,spec.get('ties',[])):
  f={};r={}
  for off in offsets:
   g,h=ct[a][ALIGN[a]+off],ct[b][ALIGN[b]+off]
   if (g in f and f[g][0]!=h)or(h in r and r[h][0]!=g):
    old=f[g][1] if g in f and f[g][0]!=h else r[h][1]
    return dict(constraint='S2c_HISTORY_CERTIFIED_COPY_ISOMORPHISM',bodies=[a,b],offsets=[old,off],history_checked=True)
   f[g]=(h,off);r[h]=(g,off)
   # Identity relative chart requires equality at each usable offset too.
   if chart(d.get('chart','IDENTITY'),a)==chart(d.get('chart','IDENTITY'),b) and g!=h:return dict(constraint='S2c_HISTORY_CERTIFIED_IDENTICAL_SITE',bodies=[a,b],offset=off,glyphs=[g,h])
 return None

def wave(entries,label,not_after=None):
 clock(label);pending=list(entries);active={};outs={};last=time.monotonic()
 try:
  while pending or active:
   while pending and len(active)<2:
    tag,spec,cap=pending.pop(0);end=CUTOFF if not_after is None else min(CUTOFF,not_after)
    if(end-dt.datetime.now(dt.timezone.utc)).total_seconds()<cap+10:outs[tag]=dict(status='NOT_RUN_TIME_LIMIT',seconds=0);continue
    disk('before:'+tag,True);ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';np=G/f'tmp/{tag}.native.txt';assert not op.exists() and not(R/f'SEAL_{tag}.json').exists(),tag;write(ip,spec)
    tick=time.monotonic();cert=copy_certificate(spec)
    if cert is not None:
     o=dict(status='UNSAT',complete=True,seconds=time.monotonic()-tick,branches=0,max_depth=0,orientations_tested=0,where='COPY_ISOMORPHISM_PRECHECK_S2c',certificate=cert);write(op,o);outs[tag]=o;dump('SEAL_'+tag,dict(utc=utc(),input=pin(ip),output=pin(op),cap=cap,elapsed=o['seconds'],sealed_before_grading=True));continue
    np.write_text(native_text(spec,cap));f=(G/f'logs/{tag}.log').open('w');cmd=[str(G/'solver'),str(np),str(op)];disk('before_native:'+tag,True);p=subprocess.Popen(cmd,cwd=ROOT,env=os.environ.copy(),stdout=f,stderr=subprocess.STDOUT);active[p.pid]=dict(tag=tag,p=p,f=f,tick=time.monotonic(),cap=cap,ip=ip,op=op,np=np,reason='EXIT');event('CHILDREN1221',dict(action='launch',label=tag,pid=p.pid,cmd=cmd))
   for pid,x in list(active.items()):
    p=x['p'];elapsed=time.monotonic()-x['tick']
    if p.poll()is None and elapsed>x['cap']+8:x['reason']='TIME';p.terminate()
    if p.poll()is not None:
     code=p.wait();x['f'].close();event('CHILDREN1221',dict(action='reaped',label=x['tag'],pid=pid,code=code,seconds=elapsed,reason=x['reason']))
     if code==0 and x['op'].exists():o=read(x['op'])
     else:o=dict(status='CAPPED'if x['reason']!='EXIT'else'CHILD_ERROR',seconds=elapsed,code=code,reason=x['reason']);write(x['op'],o)
     outs[x['tag']]=o;dump('SEAL_'+x['tag'],dict(utc=utc(),input=pin(x['ip']),output=pin(x['op']),cap=x['cap'],elapsed=elapsed,sealed_before_grading=True));x['np'].unlink();del active[pid]
   if disk_due():
    free=disk('heartbeat:'+label);dump('PROGRESS1221',dict(utc=utc(),wave=label,active=[dict(tag=x['tag'],seconds=time.monotonic()-x['tick'])for x in active.values()],pending=len(pending)));print(label,[(x['tag'],round(time.monotonic()-x['tick']))for x in active.values()],flush=True)
    if free<3*1024**3:
     for x in active.values():x['reason']='DISK_BELOW_3_GiB';x['p'].terminate()
   if active:time.sleep(.25)
 finally:
  for x in active.values():
   if x['p'].poll()is None:x['p'].terminate()
   try:x['p'].wait(timeout=5)
   except subprocess.TimeoutExpired:x['p'].kill();x['p'].wait()
   x['f'].close();event('CHILDREN1221',dict(action='reaped_finally',label=x['tag'],pid=x['p'].pid));x['np'].unlink(missing_ok=True)
 return outs

def independent(d,k,sigma,pt):
 kind=['SHIFT','SQUARE','REFLECT','CYCLE41_42','CYCLE27_28_28','TRIANGLE','IDENTITY'].index(d.get('chart','IDENTITY'));data=f"{d['index']} {k} {len(pt)} 0 {kind}\n"+' '.join(map(str,sigma))+'\n'+''.join(str(len(r))+' '+' '.join(map(str,r))+'\n' for r in pt)
 disk('before_independent',True);o=subprocess.run([str(G/'replay')],input=data,capture_output=True,text=True,check=True,timeout=30);return [list(map(int,r.split()))for r in o.stdout.splitlines()]
def verify(o,d,ct,sk=None):
 if o['status']!='SAT':return
 pt=o['plaintext'];assert encode(d,o['key'],o['sigma'],pt)==ct;assert replay(d,o['key'],o['sigma'],pt)==ct;assert independent(d,o['key'],o['sigma'],pt)==ct
 for cl in ties() if sk is None else sk:assert len({pt[b][t]for b,t in cl})==1
 assert sorted(o['sigma'])==list(range(83))
def grade(o,d,a,cap):
 if o['status']!='SAT':return dict(status=o['status'],seconds=o['seconds'],correct=None,success=False)
 verify(o,d,a['ciphertext']);assert independent(d,a['key'],a['sigma'],a['plaintext'])==a['ciphertext'];correct=sum(x==y for p,q in zip(o['plaintext'],a['plaintext'])for x,y in zip(p,q));return dict(status='SAT',seconds=o['seconds'],correct=correct,total=1027,success=correct>=1007 and o['seconds']<=cap,residual_equivalence_certified=True,two_complete_legal_reencryptions=True)

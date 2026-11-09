"""Owned native serializer, two-worker monitor and independent puzzle replay."""
from ic1219_models import *
def native_text(spec,cap):
 d=spec['host'];states=3 if d['law']=='CARRY'else 9
 def ctx(s):return s if d['law']=='CARRY'else context(d,s)
 def nxt(s,a):return a%3 if d['law']=='CARRY'else advance(d,s,a)
 def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
 def rows(v):return str(len(v))+'\n'+''.join(vec(r)for r in v)
 rootstate=spec.get('root_state',0);allowed=sum(1<<a for a in spec.get('alphabet',list(range(27))))
 txt=f'{cap} {states} {rootstate} {int(spec.get("enumerate",False))} {allowed}\n'+rows(spec['ct'])+rows(spec.get('crib',[]))+vec(spec.get('sigma',[]))
 cells=[(b,t)for b,row in enumerate(spec['ct'])for t in range(len(row))];txt+=vec([int(t in boundaries(b))for b,t in cells]);ties=spec.get('ties',[]);txt+=str(len(ties))+'\n'
 for cl in ties:txt+=str(len(cl))+' '+' '.join(str(x)for cell in cl for x in cell)+'\n'
 txt+=' '.join(str(nxt(s,a))for s in range(states)for a in range(27))+'\n';keys=spec.get('keys',d['orientation_keys']);txt+=str(len(keys))+'\n'
 for k in keys:
  txt+=str(k)+'\n'
  for b,t in cells:
   aa=atlas(d['index'],k,local(b,t));pp=chart(spec.get('chart_override',d['chart']),b) if t>=ALIGN[b] else tuple(range(83));txt+=' '.join(str(pp[aa[3*a+ctx(s)if d['index']%2==0 else a+27*ctx(s)]])for s in range(states)for a in range(27))+'\n'
 return txt
def copy_certificate(spec):
 """Universal necessary certificate for this fixed-chart S2 model only.

 Same source/history/clock gives the same underlying parent site. Each body's
 entrance chart and naming are bijections, so every full copied block must
 induce a one-to-one glyph map. This is independent of all fitted key values.
 """
 if list(map(len,spec['ct']))!=L or spec.get('root_state',0)!=0 or 'chart_override' in spec:return None
 if spec.get('ties')!=read(ROOT/'results/skelr_1205_20261108/SKELETON1205.json')['levels']['S2']:return None
 ct=spec['ct']
 for group in (range(3),range(3,9)):
  for b,c in itertools.combinations(group,2):
   forward={};backward={}
   for off in range(34):
    g,h=ct[b][ALIGN[b]+off],ct[c][ALIGN[c]+off]
    if g in forward and forward[g][0]!=h:
     old,at=forward[g];return dict(constraint='COPY_ISOMORPHISM',bodies=[b,c],offsets=[at,off],left_glyphs=[g,g],right_glyphs=[old,h],violation='One left glyph would need two distinct right glyphs under a fixed bijection.')
    if h in backward and backward[h][0]!=g:
     old,at=backward[h];return dict(constraint='COPY_ISOMORPHISM',bodies=[b,c],offsets=[at,off],left_glyphs=[old,g],right_glyphs=[h,h],violation='Two distinct left glyphs would need the same right glyph under a fixed bijection.')
    forward[g]=(h,off);backward[h]=(g,off)
 return None
def wave(entries,label,not_after=None):
 clock(label);pending=list(entries);active={};outs={};last=time.monotonic()
 try:
  while pending or active:
   while pending and len(active)<2:
    tag,spec,cap=pending.pop(0)
    if(not_after is not None and(not_after-dt.datetime.now(dt.timezone.utc)).total_seconds()<cap+8)or(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<cap+1500:
     outs[tag]=dict(status='NOT_RUN_TIME_LIMIT',seconds=0);continue
    disk('before:'+tag);ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';np=G/f'tmp/{tag}.native.txt';assert not op.exists()and not(R/f'SEAL_{tag}.json').exists(),tag;write(ip,spec)
    tick=time.monotonic();cert=copy_certificate(spec)
    if cert is not None:
     o=dict(status='UNSAT',complete=True,seconds=time.monotonic()-tick,branches=0,max_depth=0,orientations_tested=0,where='COPY_ISOMORPHISM_PRECHECK',certificate=cert);write(op,o);outs[tag]=o;dump('SEAL_'+tag,dict(utc=utc(),input=pin(ip),output=pin(op),cap=cap,elapsed=o['seconds'],sealed_before_grading=True,exact_necessary_certificate=True));continue
    np.write_text(native_text(spec,cap));f=(G/f'logs/{tag}.log').open('w');cmd=[str(G/'solver'),str(np),str(op)];p=subprocess.Popen(cmd,cwd=ROOT,env=os.environ.copy(),stdout=f,stderr=subprocess.STDOUT);active[p.pid]=dict(tag=tag,p=p,f=f,tick=time.monotonic(),cap=cap,ip=ip,op=op,np=np,reason='EXIT');event('CHILDREN1219',dict(action='launch',label=tag,pid=p.pid,cmd=cmd))
   for pid,x in list(active.items()):
    p=x['p'];elapsed=time.monotonic()-x['tick']
    if p.poll()is None and elapsed>x['cap']+8:x['reason']='TIME';p.terminate()
    if p.poll()is not None:
     code=p.wait();x['f'].close();event('CHILDREN1219',dict(action='reaped',label=x['tag'],pid=pid,code=code,seconds=elapsed,reason=x['reason']))
     if code==0 and x['op'].exists():o=read(x['op'])
     else:o=dict(status='CAPPED'if x['reason']!='EXIT'else'CHILD_ERROR',seconds=elapsed,code=code,reason=x['reason']);write(x['op'],o)
     outs[x['tag']]=o;dump('SEAL_'+x['tag'],dict(utc=utc(),input=pin(x['ip']),output=pin(x['op']),cap=x['cap'],elapsed=elapsed,sealed_before_grading=True));x['np'].unlink();del active[pid]
   if time.monotonic()-last>=30:
    free=disk('heartbeat:'+label,False);last=time.monotonic();dump('PROGRESS1219',dict(utc=utc(),wave=label,active=[dict(tag=x['tag'],seconds=time.monotonic()-x['tick'])for x in active.values()],pending=len(pending)));print(label,[(x['tag'],round(time.monotonic()-x['tick']))for x in active.values()],flush=True)
    if free<3*1024**3:
     for x in active.values():x['reason']='DISK_BELOW_3_GiB';x['p'].terminate()
   if active:time.sleep(.25)
 finally:
  for x in active.values():
   if x['p'].poll()is None:x['p'].terminate()
   try:x['p'].wait(timeout=5)
   except subprocess.TimeoutExpired:x['p'].kill();x['p'].wait()
   x['f'].close();event('CHILDREN1219',dict(action='reaped_finally',label=x['tag'],pid=x['p'].pid));x['np'].unlink(missing_ok=True)
 return outs
def independent(d,k,sigma,pt):
 disk('independent_replay:'+d['name']);law={'CARRY':0,'BILINEAR9':1,'SKEW9':2}[d['law']];kind=['SHIFT','SQUARE','REFLECT','CYCLE41_42','CYCLE27_28_28','TRIANGLE'].index(d['chart']);data=f"{d['index']} {k} {len(pt)} {law} {kind}\n"+' '.join(map(str,sigma))+'\n'+''.join(str(len(r))+' '+' '.join(map(str,r))+'\n' for r in pt)
 tick=time.monotonic();o=subprocess.run([str(G/'replay')],input=data,capture_output=True,text=True,check=True,timeout=30);event('INDEPENDENT1219',dict(host=d['name'],seconds=time.monotonic()-tick,cells=sum(map(len,pt)),binary=pin(G/'replay'),reaped=True));return [list(map(int,r.split())) for r in o.stdout.splitlines()]
def verify(o,d,ct,ties):
 if o['status']!='SAT':return
 pt=o['plaintext'];assert encode(d,o['key'],o['sigma'],pt)==ct;assert replay(d,o['key'],o['sigma'],pt)==ct;assert independent(d,o['key'],o['sigma'],pt)==ct
 for cl in ties:assert len({pt[b][t]for b,t in cl})==1
 assert sorted(o['sigma'])==list(range(83))
def grade(o,d,a,cap):
 if o['status']!='SAT':return dict(status=o['status'],seconds=o['seconds'],correct=None,success=False)
 verify(o,d,a['ciphertext'],read(ROOT/'results/skelr_1205_20261108/SKELETON1205.json')['levels']['S2']);assert replay(d,a['key'],a['sigma'],a['plaintext'])==a['ciphertext']
 assert independent(d,a['key'],a['sigma'],a['plaintext'])==a['ciphertext']
 correct=sum(x==y for p,q in zip(o['plaintext'],a['plaintext'])for x,y in zip(p,q))
 return dict(status='SAT',seconds=o['seconds'],correct=correct,total=1027,success=correct>=1007 and o['seconds']<=cap,residual_equivalence_certified=True,two_complete_legal_reencryptions=True)

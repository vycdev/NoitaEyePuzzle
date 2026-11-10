"""Foreground timed ACTJOB children and separately sealed puzzle output grading."""
from aj1241_model import *
import ast

def readability_prepare():
 global _MODEL
 _MODEL=None
 old=read(ROOT/'results/marathon111_1233_20261109/A27V3_1233.json')
 for bid in (11,84):
  p=G/f'books/TRAIN{bid}.txt'
  if not p.exists():shutil.copyfile(Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')/f'generated/m111_1233/books/TRAIN{bid}.txt',p)
 for path,names in [('scripts/fs1076_readability.py',{'model'}),('scripts/m74g_1014_v3.py',{'features','independent_features'})]:
  nodes=[n for n in ast.parse((ROOT/path).read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names];exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),globals())
 model();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256'];assert old['rule_sha256']=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
 dump('A27V3_1241',dict(utc=utc(),table=pin(G/'lm27.npy'),rule_sha256=old['rule_sha256'],unchanged=True))

def export(ct,path,cap,sigma=None,prefix=None,law=0,baseline=False):
 grid,nvar=schema();initial=[-1]*nvar
 for b,row in enumerate(prefix or [[]for _ in L]):
  for t,v in enumerate(row):
   if v<0:continue
   cl=grid[b][t];assert initial[cl]in(-1,v);initial[cl]=v
 nums=[1238,*L,nvar,cap,int(sigma is not None),0 if baseline else 1,*(sigma if sigma is not None else[-1]*83),*initial]+sum(grid,[])+sum(ct,[])
 for site,p,_ in actions(law):nums+=[site,*p]
 nums+=[len(windows())]
 for w in windows():nums += [w['i'],w['start'],w['j'],w['other_start'],w['length']]
 path.write_text(' '.join(map(str,nums))+'\n')

def parse(out,ct,law=0,kind='ENDING1'):
 ss=out.read_text().split();r=dict(status=ss[0],nodes=int(ss[1]),leaves=int(ss[2]),native_seconds=float(ss[3]),max_depth=int(ss[4]),restarts=int(ss[5]),transport_checks=int(ss[6]),hall_checks=int(ss[7]),beam_pruned=int(ss[8]),domain_cuts=int(ss[9]),output=pin(out))
 mp=Path(str(out)+'.meta');pp=Path(str(out)+'.partial')
 if mp.exists():
  rss,size=map(int,mp.read_text().split());r.update(peak_RSS_bytes=rss,state_bytes=size,peak_memory_method='macOS getrusage ru_maxrss bytes')
 if pp.exists():
  x=list(map(int,pp.read_text().split()));grid,nvar=schema();assert len(x)==9+nvar;r.update(partial_positions=x[:9],partial_latent=[[x[9+c]if x[9+c]!=255 else-1 for c in row]for row in grid],partial=pin(pp))
 if r['status']=='SAT':
  sig=list(map(int,ss[10:93]));vals=list(map(int,ss[93:]));grid,nvar=schema();assert len(vals)==nvar;z=[[vals[c]for c in row]for row in grid];p=render(z,kind);assert sorted(sig)==list(range(83))and legal(z,law)and replay(sig,p,law,kind)==ct;r.update(sigma=sig,latent=z,plaintext=p,exact_reencryption=True,source_legal=True)
 return r

def batch(entries,cap,baseline=False):
 assert 0<len(entries)<=2;clock('before_launch');disk('before_launch');active=[];lastdisk=time.monotonic();out=[]
 try:
  for e in entries:
   wd=G/'runs'/e['label'];wd.mkdir(parents=True,exist_ok=True);ip=wd/'input.txt';op=wd/'output.txt';export(e['ct'],ip,cap,e.get('sigma'),e.get('prefix'),e.get('law',0),baseline)
   err=(wd/'stderr.txt').open('w');p=subprocess.Popen([str(G/('baseline'if baseline else'fast_solver')),str(ip),str(op),str(G/('lm_'+e.get('language','EN')+'.bin'))],cwd=wd,env=os.environ.copy(),stdout=subprocess.DEVNULL,stderr=err);active.append(dict(process=p,err=err,entry=e,ip=ip,op=op,start=time.monotonic()));event('CHILDREN1241',dict(action='launch',pid=p.pid,label=e['label'],workers=len(active),cap=cap))
  while any(a['process'].poll()is None for a in active):
   # Sleeping waits, always interruptible at <=10s; no process inventory or busy wait.
   for a in active:
    if a['process'].poll()is None:
     try:a['process'].wait(timeout=5)
     except subprocess.TimeoutExpired:pass
     if time.monotonic()-a['start']>cap+15:
      a['process'].terminate();a['process'].wait(timeout=5);raise RuntimeError('OWNED_CHILD_EXCEEDED_CAP')
   clock('workers_running')
   if time.monotonic()-lastdisk>=590:disk('ten_minute_children');lastdisk=time.monotonic()
  for a in active:
   assert a['process'].returncode==0,(a['entry']['label'],a['process'].returncode)
   e=a['entry'];r=parse(a['op'],e['ct'],e.get('law',0),e.get('kind','ENDING1'));r['input']=pin(a['ip']);out.append(r)
  return out
 finally:
  for a in active:
   if a['process'].poll()is None:a['process'].terminate();a['process'].wait(timeout=5)
   event('CHILDREN1241',dict(action='reaped',pid=a['process'].pid,label=a['entry']['label'],code=a['process'].returncode));a['err'].close()

def controls():
 clock('controls_start');readability_prepare();rows=[];faults=[];prepare_lm();spec=read(ROOT/'results/marathon111_1233_20261109/LATE_NATIVE_CONTROLS1233.json');foreign=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/m111_1233')
 for j,c in enumerate(spec['rows']):
  name=c['name'];tag=name+'_'+str(c['case']);a=read(foreign/'answers'/(tag+'.json'));ct=read(foreign/'inputs'/(tag+'.json'))['ct'];m=re.search('KLEIN(\d)',name);law=int(m[1])if m else(1 if name.endswith('DIGRAPH')else 0);e=dict(ct=ct,sigma=a['sigma'],law=law,kind=name.split('_')[-1],language='EN')
  rs=[]
  for base in (True,False):
   r=batch([dict(e,label=f'fast_control_{j}_{base}')],30,base)[0];assert r['status']=='SAT'and r['latent']==a['latent']and r['plaintext']==a['plaintext']and r['sigma']==a['sigma'];rs.append(dict(status=r['status'],seconds=r['native_seconds'],output=r['output']))
  rows.append(dict(case=j,name=name,baseline=rs[0],instrumented=rs[1],exact=True))
  if j<4:
   bad=[row.copy()for row in ct];bad[1][0]=(bad[0][0]+1)%83
   for base in (True,False):
    r=batch([dict(e,ct=bad,label=f'fast_fault_{j}_{base}')],30,base)[0];assert r['status']=='UNSAT';faults.append(dict(case=j,baseline=base,status=r['status'],output=r['output']))
 dump('TAILFAST_CONTROLS1241',dict(utc=utc(),packets=28,characters=28756,faults_per_engine=4,rows=rows,faults=faults,gate_credit=0,source=pin(ROOT/'scripts/aj1241_tailfast_solver.cpp')));clock('tail_variant_controls_complete');checkpoint('stage3 separate tail variant28 packets4faults')

def grade(c):
 rr=read(ROOT/c['output']['path']);g={k:rr.get(k)for k in('status','native_seconds','nodes','max_depth','leaves','restarts','peak_RSS_bytes')};g.update(case=c['label'],rung=c['rung'],budget=c['budget'],kind=c['kind'],language=c['language'],correct=0,first_wrong=None,owner_success=False,readable=False,strict_Klein=False,exact=False)
 a=read(ROOT/c['answer']['path'])if c['kind']=='plant'else None
 if a and 'partial_latent'in rr:
  zz=rr['partial_latent'];known=[(b,t,v)for b,row in enumerate(zz)for t,v in enumerate(row)if v>=0];wrong=[(b,t)for b,t,v in known if v!=a['latent'][b][t]];g.update(partial_assigned=len(known),partial_latent_correct=sum(v==a['latent'][b][t]for b,t,v in known),partial_first_wrong=wrong[0]if wrong else None)
 if rr['status']=='SAT':
  ct=read(ROOT/c['input']['path'])['ct'];assert legal(rr['latent'])and replay(rr['sigma'],rr['plaintext'])==ct;f=features(rr['plaintext']);ff=independent_features(rr['plaintext']);assert all(abs(f[k]-ff[k])<1e-7 for k in f);g.update(valid=True,features=f,readable=f['accepted_v3'])
  if a:
   dif=[dict(body=b,position=t,planted=x,recovered=y)for b,(p,q)in enumerate(zip(a['plaintext'],rr['plaintext']))for t,(x,y)in enumerate(zip(p,q))if x!=y];correct=1027-len(dif);klein=False
   for perm in itertools.permutations((23,24,25)):
    m=list(range(27))
    for x,y in zip((23,24,25),perm):m[x]=y
    if all(m[x]==y for p,q in zip(a['latent'],rr['latent'])for x,y in zip(p,q)):klein=True;break
   g.update(correct=correct,exact=correct==1027,strict_Klein=correct>=1007 and klein,owner_success=correct>=1007,differences=dif,first_wrong=[dif[0]['body'],dif[0]['position']]if dif else None,differences_certified=True,certificate='Returned legal key plus full independent1027cell replay witnesses this exact alternative plaintext for the same ciphertext.')
 return g

if __name__=='__main__':globals()[sys.argv[1]]()

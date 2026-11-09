"""Authorized CARRY S3 legality tail, retaining exact non-released ties."""
from nc1227_plants import *
import functools
ALIGN=[54,57,60,50,52,54,56,58,60]
def loaddefs(path,names):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names];assert {n.name for n in nodes}==names;exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())
loaddefs(ROOT/'generated/ck1225/cache/sk1205_model.py',{'rankmap','site','legal','encode','draw','ties_hold','check'})
loaddefs(ROOT/'generated/ck1225/cache/sk1208_run.py',{'native_text'})
loaddefs(ROOT/'scripts/ck1225_tail.py',{'independent'})
def config():return read(ROOT/'generated/ck1225/cache/DECODER_FREEZE1208.json')['model']
def ties(V):
 d=DSU();V=set(map(tuple,V))
 for a,b,copy in EDGES:
  if not(copy and b in V):d.join(a,b)
 cc=collections.defaultdict(list)
 for b,n in enumerate(L):
  for t in range(n):cc[d.find((b,t))].append([b,t])
 return [x for x in cc.values()if len(x)>1]
def fresh_pt(lang,seed,V):
 rng=random.Random(seed);pt=[]
 for n in L:
  book,s=rng.choice(corpus(lang));off=rng.randrange(len(s)-n);pt.append([ABC.index(c)for c in s[off:off+n]])
 for cl in ties(V):
  b,t=cl[0];a=pt[b][t]
  for b,t in cl:pt[b][t]=a
 return pt
def readability(pt):
 import numpy as np
 globals().update(np=np,_MODEL=None)
 for b in (11,84):
  src=ROOT/f'generated/ck1225/books/TRAIN{b}.txt';dst=G/f'books/TRAIN{b}.txt'
  if not dst.exists():shutil.copyfile(src,dst)
  expected=next(p for p in read(ROOT/'results/coreskel3_1225_20261109/PINS1225.json')['A27_v3']['training']if p['path'].endswith(f'TRAIN{b}.txt'));assert pin(dst)['sha256']==expected['sha256']
 loaddefs(ROOT/'generated/ck1225/cache/fs1076_readability.py',{'model'})
 loaddefs(ROOT/'generated/ck1225/cache/m74g_1014_v3.py',{'features','independent_features'})
 aa=features(pt);bb=independent_features(pt)
 assert pin(G/'lm27.npy')['sha256']==read(ROOT/'results/coreskel3_1225_20261109/PINS1225.json')['A27_v3']['table']['sha256']
 for k in aa:
  if type(aa[k])is bool:assert aa[k]==bb[k]
  else:assert abs(aa[k]-bb[k])<1e-7
 return aa
def wave(entries):
 todo=list(entries);active={};outs={};last=0
 try:
  while todo or active:
   while todo and len(active)<2:
    tag,spec,cap=todo.pop(0);clock('carry_launch:'+tag,True);ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';np=G/f'tmp/{tag}.native.txt';assert not op.exists();write(ip,spec|dict(seconds=cap));np.write_text(native_text(spec|dict(seconds=cap)));log=(G/f'logs/{tag}.log').open('w');p=subprocess.Popen([str(G/'cache/carry_host'),str(np),str(op)],stdout=log,stderr=subprocess.STDOUT,cwd=ROOT,env=os.environ.copy());active[tag]=dict(p=p,log=log,start=time.monotonic(),cap=cap,ip=ip,op=op,np=np,spec=spec);event('CHILDREN1227',dict(action='carry_launch',tag=tag,pid=p.pid,cap_seconds=cap))
   for tag,a in list(active.items()):
    p=a['p'];sec=time.monotonic()-a['start']
    if p.poll()is None and(sec>a['cap']+5 or dt.datetime.now(dt.timezone.utc)>CUTOFF):p.terminate()
    if p.poll()is not None:
     code=p.wait();a['log'].close();o=read(a['op'])if code==0 and a['op'].exists()else dict(status='CAPPED',seconds=sec,external_exit=code)
     if not a['op'].exists():write(a['op'],o)
     dump('SEAL_'+tag,dict(utc=utc(),input=pin(a['ip']),output=pin(a['op']),cap_seconds=a['cap'],before_grade=True));event('CHILDREN1227',dict(action='carry_reaped',tag=tag,pid=p.pid,code=code,seconds=sec));outs[tag]=o;a['np'].unlink(missing_ok=True);del active[tag]
     spec=a['spec'];check(o,spec['config'],spec['ct'],spec['ties'])
     if o['status']=='SAT':
      key=o['key']|dict(tau=o['tau'][:27]);assert independent(spec['config'],key,o['sigma'],o['plaintext'])==spec['ct'];outs[tag]['independent_reencryption']=True
      if tag=='carry_Eye':
       score=readability(o['plaintext']);outs[tag]['A27_v3']=score
       if score['accepted_v3']:
        dump('ALERT1227',dict(utc=utc(),tag=tag,plaintext=o['plaintext'],A27_v3=score,independent_reencryption=True));return outs
   if time.monotonic()-last>30:clock('carry_tail');print('carry',[(t,round(time.monotonic()-a['start']))for t,a in active.items()],flush=True);last=time.monotonic()
   if active:time.sleep(1)
 finally:
  for tag,a in active.items():
   if a['p'].poll()is None:a['p'].terminate()
   try:a['p'].wait(timeout=5)
   except subprocess.TimeoutExpired:a['p'].kill();a['p'].wait()
   a['log'].close();a['np'].unlink(missing_ok=True);event('CHILDREN1227',dict(action='carry_finally_reaped',tag=tag,pid=a['p'].pid))
 return outs
def prepare():
 clock('carry_prepare',True);pushed('NEARCOPY1227');eye=next(x for x in read(R/'EYE_IDENTITY_1227.json')['rows']if x['pool']=='P_ALL');assert eye['status']=='OPTIMAL';V=eye['V'];p=ROOT/'generated/ck1225/legacy_host';dst=G/'cache/carry_host';shutil.copyfile(p,dst);dst.chmod(0o755);assert pin(dst)['sha256']==pin(p)['sha256'];c=config();tt=ties(V);rows=[]
 for i,lang in enumerate(['EN','FI']):
  pt=fresh_pt(lang,3123300000+i,V);k,s=draw(c,3123300100+i);ct=encode(c,k,s,pt);assert independent(c,k,s,pt)==ct
  bad=[r.copy()for r in ct];bad[-1][-1]=(bad[-1][-1]+1)%83;spec=dict(config=c,ct=ct,supplied=k,tau=k['tau'],sigma=s,crib=pt,ties=tt)
  deleted=[(a,b)for a,b,cp in EDGES if cp and b in set(map(tuple,V))and pt[a[0]][a[1]]!=pt[b[0]][b[1]]];assert deleted
  a,b=deleted[0];wrong=tt+[[list(a),list(b)]]
  oo=wave([(f'carry_control_{lang}',spec,30),(f'carry_fault_{lang}',spec|dict(ct=bad),30),(f'carry_retie_fault_{lang}',spec|dict(ties=wrong),30)]);assert oo[f'carry_control_{lang}']['status']=='SAT'and oo[f'carry_control_{lang}']['plaintext']==pt and oo[f'carry_fault_{lang}']['status']=='UNSAT'and oo[f'carry_retie_fault_{lang}']['status']=='UNSAT'
  rows.append(dict(language=lang,exact_characters=1027,supplied='SAT',fault='UNSAT',retie_fault='UNSAT',genuinely_unequal_deleted_edges=len(deleted),released_cells=len(V),independent_reencryption=True))
 dump('CARRY_CONTROLS1227',dict(status='PASS',rows=rows,binary=pin(dst),inherited_binary=pin(p),config=c,source_model=pin(ROOT/'generated/ck1225/cache/sk1205_model.py'),serializer=pin(ROOT/'generated/ck1225/cache/sk1208_run.py'),scalar=pin(ROOT/'scripts/ck1225_tail.py')));checkpoint('stage3 CARRY supplied-key and fault controls')
def freeze():
 pushed('NEARCOPY1227');clock('carry_freeze',True);r=read(R/'EYE_IDENTITY_1227.json');e=next(x for x in r['rows']if x['pool']=='P_ALL');assert e['status']=='OPTIMAL'and e['k_min']is not None
 f=dict(utc=utc(),code=pin(Path(__file__)),group='CARRY_BUTTERFLY/CARRY_SWAP identity transport',minimum=pin(R/'EYE_IDENTITY_1227.json'),V=e['V'],cost=e['k_min'],tie_classes=ties(e['V']),controls=pin(R/'CARRY_CONTROLS1227.json'),cap_seconds=1800,calls=['carry_Eye','carry_parent0','carry_parent1'],purpose='Stage3(b) exact ciphertext-only CARRY1212 legality. Release only incoming copy clauses whose actual target is in frozen optimum V; recompute equality closure from retained opening/mask/copy edges. No crib, no language objective, no Eye R/gate credit.',input=read(R/'ACTUAL_ACCESS1227.json')['input'])
 dump('CARRY_FREEZE1227',f);checkpoint('stage3 CARRY released-cell legality freeze');pushed('CARRY_FREEZE1227')
def actual():
 pushed('CARRY_FREEZE1227');clock('carry_actual',True);f=read(R/'CARRY_FREEZE1227.json');data=read(G/'inputs/frozen_actual.json');c=config();entries=[('carry_Eye',dict(config=c,ct=data['Eye'],ties=f['tie_classes']),1800)]+[(f'carry_parent{i}',dict(config=c,ct=p,ties=f['tie_classes']),1800)for i,p in enumerate(data['parents'][:2])];oo=wave(entries)
 rows=[dict(tag=tag,**{k:v for k,v in oo.get(tag,dict(status='NOT_RUN_ALERT')).items()if k in ('status','seconds','nodes','branches','max_depth','A27_v3','independent_reencryption')})for tag,spec,cap in entries];dump('CARRY_TAIL1227',dict(utc=utc(),rows=rows,released_cells=f['cost'],retained_equality_rank=sum(len(c)-1 for c in f['tie_classes'])));checkpoint('stage3 CARRY Eye and two-parent legality results')
if __name__=='__main__':{'prepare':prepare,'freeze':freeze,'actual':actual}[sys.argv[1]]()

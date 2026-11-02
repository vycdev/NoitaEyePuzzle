"""Physical catalogue controls and read-only historical A27 replays."""
from a27_speed946_native import *
from a27_speed946_collect import physical
from a27_speed946_physical import rebuild_key,physical_encrypt
from a27_speed946_reference import expand
class Legacy:
 def __init__(self,rule):
  self.rule=rule;self.lib=C.CDLL(str(G/('baseline941.dylib'if rule=='B2'else'baseline926.dylib')));P=C.c_void_p
  self.lib.init898.argtypes=[C.c_int];self.lib.init898(27)
  self.lib.wordmodel904.argtypes=[P,P,P,P,C.c_int,C.c_double,C.c_double,C.c_double];self.lib.wordmodel904(None,None,None,None,0,0.,0.,1e300)
  self.lib.eval898.argtypes=[P,P,P,C.c_int,C.c_int,P,C.c_double,P,P,P]
  self.lib.search898.argtypes=[P,P,P,P,C.c_int,P,C.c_double,P,P,P,P,P]
  self.lib.receiver_set918.argtypes=[P];self.lib.limitsearch898.argtypes=[C.c_double]
 def evaluate(self,ct,k):
  pt=(C.c_int*1027)();sc=C.c_double();mc=C.c_int();ok=self.lib.eval898(integers(sum(ct,[])),None,integers(k['w']),k['mul'],k['off'],None,-1e300,pt,C.byref(sc),C.byref(mc))
  return split(list(pt))if ok else None
 def search(self,inp,fixed,cap=120):
  hits=[];errors=[];CB=C.CFUNCTYPE(None,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_double)
  def emit(w,m,o,p,score):
   try:hits.append(dict(key=dict(A=27,w=list(C.cast(w,C.POINTER(C.c_int))[:6]),mul=m,off=o),plaintext=split(list(C.cast(p,C.POINTER(C.c_int))[:1027]))))
   except BaseException as err:errors.append(repr(err))
  cb=CB(emit);self.lib.receiver_set918(cb);self.lib.limitsearch898(cap);st=(C.c_uint64*4)();bk=(C.c_int*8)();bp=(C.c_int*1027)();score=C.c_double();mc=C.c_int();t=time.monotonic()
  try:self.lib.search898(integers(sum(inp['ciphertext'],[])),None,integers(fixed),integers(sum(inp['labels'],[])),len(inp['labels']),None,-1e300,bk,bp,C.byref(score),st,C.byref(mc))
  finally:self.lib.receiver_set918(None)
  assert not errors and not st[3],('LEGACY_CAP',errors,list(st))
  return dict(hits=hits,seconds=time.monotonic()-t,tested=int(st[0]))
def caught(f):
 try:f()
 except AssertionError:return True
 raise AssertionError('FAULT_NOT_CAUGHT')
def check(ct,hits,rule,sig):
 assert signature(hits)==sig
 for h in hits:assert physical(ct,h['key'],rule,True)==h['plaintext']and physical(h['plaintext'],h['key'],rule)==ct

def build_replay():
 for stem in ['engine','baseline941','baseline926','independent937','source759']:
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/f'scripts/a27_speed946_{stem}.cpp'),'-o',str(G/f'{stem}.dylib')],check=True)
 replay()
 write(R/'BUILD.json',dict(sources={s:sha(ROOT/f'scripts/a27_speed946_{s}.cpp')for s in ['engine','baseline941','baseline926','independent937','source759']},binaries={s:sha(G/f'{s}.dylib')for s in ['engine','baseline941','baseline926','independent937','source759']}))
def replay():
 e=Engine();rows=[];previous=read(R/'REPLAY.json')['rows']if(R/'REPLAY.json').exists()else[]
 for rule in RULES:
  if rule!='B2':
   p=ROOT/f'results/short_rule_crib_20261102/generated/control_{rule}_27.json'
   if p.exists():x=read(p)
   else:
    ri=['T1','H2','H3','B3','L1'].index(rule);rng=random.Random(923001000+100*ri+27);k=sample(27,923010000+ri*10000+2700);pt=[[rng.randrange(27)for _ in range(n)]for n in L];x=dict(key=k,plaintext=pt,ciphertext=physical(pt,k,rule));p=G/f'replayed923/control_{rule}_27.json';write(p,x)
  else:
   p=G/'historical/packets/PLANT_0.json'
   if not p.exists():
    # Initial build uses the923T1 public engineering text; replay is finalized
    # after the exact937 public packet regeneration, without waiting on any job.
    q=ROOT/'results/short_rule_crib_20261102/generated/control_T1_27.json'
    if q.exists():x=read(q)
    else:
     rng=random.Random(923001027);k=sample(27,923012700);x=dict(key=k,plaintext=[[rng.randrange(27)for _ in range(n)]for n in L])
    x=dict(key=x['key'],plaintext=x['plaintext']);x['ciphertext']=physical(x['plaintext'],x['key'],'B2');p=G/'replayed923/B2_initial.json';write(p,x)
   else:
    original=next(r for r in read(ROOT/'results/b2_engine_redteam_20261102/PACKETS.json')['rows']if r['case']=='PLANT_0');assert sha(p)==original['sha256'];x=read(G/'historical/answers/PLANT_0.json');x['ciphertext']=read(p)['ciphertext']
  k=x['key'];pt=x['plaintext'];ct=physical(pt,k,rule);assert ct==x['ciphertext']and e.evaluate(ct,k,rule)==pt
  if rule!='B2'and previous:assert digest(ct)==next(r for r in previous if r['rule']==rule)['cipher_sha256']
  if rule=='B2':
   import importlib.util
   spec=importlib.util.spec_from_file_location('reference898',ROOT/'results/small_key_solver_20261102/independent898.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);assert m.encode(pt,**k)==ct
  rows.append(dict(rule=rule,source=str(p.relative_to(ROOT)),source_sha256=sha(p),cipher_sha256=digest(ct),byte_exact=True,stored_cipher_replay=True,legacy_frozen_source=True,B2_independent898=rule=='B2'))
 write(R/'REPLAY.json',dict(rows=rows,all_pass=True,B2_stored937_packet_after_exact_regeneration=True))

def finite():
 rows=[];e=Engine()
 for ri,rule in enumerate(RULES):
  clock('stage1_finite_'+rule);rng=random.Random(946000000+ri);pt=[[rng.randrange(27)for _ in range(n)]for n in L];k=dict(A=27,w=[0,1,0,1,1,0],mul=2,off=1);ct=physical(pt,k,rule)
  labels=[[r,m,o]for r in range(720)for m in [1,2]for o in range(3)];inp=dict(A=27,ciphertext=ct,labels=labels);s=e.search(inp,rule,[-1]*6,domain=2);brute=[];legacy=[];old=Legacy(rule)if rule in ('B2','H3')else None
  for w in itertools.product(range(2),repeat=6):
   for m in [1,2]:
    for off in range(3):
     kk=dict(A=27,w=list(w),mul=m,off=off);pp=physical(ct,kk,rule,True)
     if pp is not None:brute.append(dict(key=kk,plaintext=pp))
     if old:
      op=old.evaluate(ct,kk)
      if op is not None:legacy.append(dict(key=kk,plaintext=op))
  sig=signature(brute);assert s['stats']['tested']==384 and signature(s['hits'])==sig
  if old:assert signature(legacy)==sig
  parts=sum((e.search(inp,rule,[-1]*6,lo,hi,domain=2)['hits']for lo,hi in [(0,73),(73,191),(191,384)]),[]);assert signature(parts)==sig
  faults={'dropped_completion':caught(lambda:check(ct,s['hits'][1:],rule,sig))}
  bad=json.loads(canon(s['hits']));bad[0]['plaintext'][0][0]=(bad[0]['plaintext'][0][0]+1)%27;faults['off_by_one_naming']=caught(lambda:check(ct,bad,rule,sig))
  full=rebuild_key(params(k,rule));bc=[b[:]for b in ct];bc[0][0]=full['deck'][next(p for p in range(83)if p not in full['read'])];assert e.evaluate(bc,k,rule)is None
  faults['wrong_reader']=caught(lambda:check(bc,[dict(key=k,plaintext=pt)],rule,signature([dict(key=k,plaintext=pt)])))
  expansions=[]
  for j in range(16):
   seed=946001000+100*ri+j;kk=sample(27,seed);a=e.expanded(kk,rule);b=expand(params(kk,rule));c=rebuild_key(params(kk,rule));assert all(a[x]==b[x]==c[x]for x in a)
   pp=[[rng.randrange(27)for _ in range(n)]for n in L];cipher=physical(pp,kk,rule);assert cipher==encode(pp,a)==physical_encrypt(pp,c);assert e.evaluate(cipher,kk,rule)==physical(cipher,kk,rule,True)==pp
   expansions.append(dict(seed=seed,key_sha256=digest(kk),cipher_sha256=digest(cipher)))
  write(G/f'finite/{rule}.json',s);rows.append(dict(rule=rule,label='PASS',tuples=384,legal_keys=len(sig),reference_identical=True,legacy_identical=True if old else None,legacy='941 R_OFF eval for every tuple'if rule=='B2'else'926 language disabled eval for every tuple'if old else None,faults=faults,expansions=expansions,partition_exact=True))
  write(R/'FINITE_CONTROLS.json',dict(rows=rows))
if __name__=='__main__':stage('stage0_'+sys.argv[1],{'build':build_replay,'replay':replay,'finite':finite}[sys.argv[1]])

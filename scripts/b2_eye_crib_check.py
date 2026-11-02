"""Independent physical898 and warmup919 audit; no raw Eye dependency."""
import os,sys,json,hashlib,time,math,types,ctypes as C,itertools,collections,datetime,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/b2_eye_crib_20261102';G=R/'generated'
for n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS']:os.environ[n]='1'
sys.dont_write_bytecode=True
import numpy as np
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:b]) for b in range(9)];START=datetime.datetime.fromisoformat('2026-11-02T16:53:06+00:00')
def read(p):return json.loads(Path(p).read_text())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def load(name,p):
 m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(Path(p).read_bytes(),str(p),'exec'),m.__dict__);return m
PH=load('physical898_independent921',ROOT/'results/small_key_solver_20261102/checker898.py')
def run():
 t=time.monotonic();now=datetime.datetime.now(datetime.timezone.utc);assert (now-START).total_seconds()<12600
 with (R/'CLOCK.jsonl').open('a') as f:f.write(canon(dict(stage='stage4_before',utc=now.isoformat(),awake_seconds=(now-START).total_seconds()))+'\n')
 counts=collections.Counter();byA=collections.defaultdict(collections.Counter);routes=list(itertools.permutations(range(6)));zeros=collections.defaultdict(list)
 seal=read(R/'CONTROL_SEAL.json');inputs=read(R/'CONTROL_INPUTS.json');assert seal['input_commitment_sha256']==sha(R/'CONTROL_INPUTS.json')
 for mr,sr in zip(inputs['rows'],seal['outputs']):
  case=mr['case'];ip=G/f'control_inputs/{case}.json';op=G/f'control_outputs/{case}.jsonl';assert sha(ip)==mr['input_sha256'] and sha(op)==sr['output_sha256'];q=read(ip);out=[json.loads(s) for s in op.read_text().splitlines()];A=q['A'];assert len(out)==mr['entries']==sr['rows'];ans=None
  if mr['kind']=='PLANT':
   ap=G/f'control_answers/{case}.json';assert sha(ap)==mr['answer_sha256'];ans=read(ap)
  for h,s in zip(q['searches'],out):
   assert s['id']==h['id'] and s['crib']==h['crib'] and s['menu_index']==h['menu_index'];expected=sum(math.comb(A+5-sum(x>y for x,y in zip(routes[r],routes[r][1:])),6) for r,m,o in s['labels']);assert expected==s['expected_words'];assert s['tested_words']<=expected and (s['capped'] or s['tested_words']==expected)
   assert s['count']==len(s['hits']);shared=0;seen=set()
   for hit in s['hits']:
    k=hit['key'];assert k['A']==A and len(k['w'])==6 and all(0<=v<A for v in k['w']) and 0<k['mul']<83 and 0<=k['off']<83;assert canon(k) not in seen;seen.add(canon(k))
    pt=PH.physical(q['ciphertext'],k,True);assert pt==hit['plaintext'] and PH.physical(pt,k)==q['ciphertext'];assert pt[0][:6]==h['crib'];counts['physical_key_reencryptions']+=1;shared+=all(pt[b][:6]==h['crib'] for b in [0,1,2])
   assert s['shared_count']==shared
   cc=byA[A];cc['searches']+=1;cc['caps']+=s['capped'];cc['hits']+=s['count']
   if mr['kind']=='NULL':cc['null_entries']+=1;cc['null_entries_with_keys']+=bool(s['count']);passed=not s['capped'] and s['count']==0
   elif h['id']=='inserted_true':
    passed=not s['capped'] and s['count']==1 and s['hits'][0]['key']==ans['key'] and s['hits'][0]['plaintext']==ans['plaintext']
    if passed:cc['exact_plants']+=1;cc['correct_characters']+=1027;cc['full_reencryptions']+=1
   elif h['id']=='one_character_fault':cc['faults']+=1;passed=not s['capped'] and s['count']==0;cc['faults_passed']+=passed
   else:cc['wrong_entries']+=1;cc['wrong_entries_with_keys']+=bool(s['count']);passed=not s['capped'] and s['count']==0
   cc['failed_rows']+=not passed
   counts['search_rows_recounted']+=1
   if mr['kind']=='NULL' and s['count']==0 and not s['capped']:zeros[A].append((case,h,s))
  if mr['kind']=='NULL':
   packet=read(G/(case+'.json'));parent=packet['parent'];per=packet['receipt']['permutation']
   for b in range(9):
    before=parent[b];after=q['ciphertext'][b];assert collections.Counter(before)==collections.Counter(after);assert all(x!=y for x,y in zip(after,after[1:]))
    for j in range(L[b]):
     pos=OFF[b]+j
     if packet['fixed'][pos]:assert after[j]==before[j]
     elif packet['mask'][pos]:assert after[j]==per[before[j]]
   counts['synthetic_null_preservation_packets']+=1
 # Independent warmup enumeration and stable-order coverage on64 diagnostic
 # null zeros/A. These are explicitly not the requested Eye zero entries.
 lib=C.CDLL(str(G/'check921.dylib'));lib.warmcheck919.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_void_p];warm=[]
 for A in [27,30]:
  picks=random.Random(921050000+A).sample(zeros[A],64)
  for case,h,s in picks:
   q=read(G/f'control_inputs/{case}.json');c=np.asarray(sum(q['ciphertext'],[]),np.int32);kn=np.asarray(h['crib']+[-1]*1021,np.int32);out=np.empty(720*6806*3,np.int32);n=lib.warmcheck919(c.ctypes.data,kn.ctypes.data,A,out.ctypes.data);labels=out[:3*n].reshape(-1,3).tolist();assert labels==s['labels'];expected=sum(math.comb(A+5-sum(x>y for x,y in zip(routes[r],routes[r][1:])),6)for r,m,o in labels);assert expected==s['expected_words']==s['tested_words']
   warm.append(dict(A=A,case=case,id=h['id'],surviving_labels=n,expected_words=expected,coverage_matches=True));counts['independent_diagnostic_warmups']+=1
 # Recount template witnesses, framing partitions and normalized alphabet.
 menu=read(R/'MENU.json');tree=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5)for i in range(9)for j in range(i+1,9)]
 for A in [27,30]:
  entries=menu['alphabets'][str(A)];abc='abcdefghijklmnopqrstuvwxyz'+('äöå'if A==30 else'')+' ';assert len(entries)==4096 and len({e['crib']for e in entries})==4096
  for e in entries:assert len(e['crib'])==6 and [abc.index(c)for c in e['crib']]==e['symbols'];counts['menu_entries_recounted']+=1
  for row in menu['templates']:
   if not row['kept']:continue
   pref=row['witnesses'][str(A)]['body_prefixes']
   for i,j,f in tree:assert pref[i][:f]==pref[j][:f] and pref[i][f]!=pref[j][f];counts['template_tree_relations']+=1
 for p,h in read(R/'EYE_FREEZE.json')['files'].items():assert sha(ROOT/p)==h
 reported=read(R/'CONTROLS.json')['alphabets']
 for A,cc in byA.items():
  for k,v in cc.items():assert reported[str(A)][k]==v,(A,k)
 write(R/'RECHECK.json',dict(passed=True,counts=dict(counts),control_recounts={str(A):dict(c)for A,c in byA.items()},independent_diagnostic_null_rows=warm,eye_zero_entries_checked=0,eye_zero_entry_check_status='NOT_RUN: no Eye run admitted',scope='checker898 physical re-encryption of every admitted synthetic control key, all search/menu rows recounted, check919 independent warmup survivors and combinatorial keyword coverage on64 diagnostic null entries/A. No independent re-exhaustion of all rejected keyword paths.',seconds=time.monotonic()-t))
 ledger=R/'MACHINE.jsonl';used=sum(json.loads(x)['seconds']for x in ledger.read_text().splitlines());s=time.monotonic()-t;assert used+s<=4200
 with ledger.open('a') as f:f.write(canon(dict(stage='stage4_independent_check',seconds=s,total_seconds=used+s))+'\n')
 with (R/'CLOCK.jsonl').open('a') as f:f.write(canon(dict(stage='stage4_complete',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),passed=True))+'\n')
 print(canon(dict(passed=True,counts=dict(counts))),flush=True)
if __name__=='__main__':run()

from b2_redteam937_common import *
import ctypes as C, argparse, collections
from b2_redteam937_model import physical
P=C.c_void_p
def array(e,x,dtype=None):return e.np.ascontiguousarray(x,dtype=e.np.int32 if dtype is None else dtype)
def ptr(a):return a.ctypes.data
def packet(flat):return [list(flat[sum(L[:b]):sum(L[:b+1])]) for b in range(9)]
def collector(e):
 keys={};texts={};errors=[]
 def add(w,m,o,p):
  try:
   k=tuple(C.cast(w,C.POINTER(C.c_int))[i] for i in range(6))+(int(m),int(o))
   raw=C.string_at(p,1027*4);h=hashlib.sha256(raw).hexdigest()
   if h in texts:assert texts[h]==raw
   else:texts[h]=raw
   assert k not in keys;keys[k]=h
  except BaseException as err:errors.append(repr(err))
 return keys,texts,errors,add
def dump_set(path,keys,texts):
 # Exact raw int bytes are retained, hashes are just compact references.
 write(path,dict(keys=[list(k)+[v] for k,v in sorted(keys.items())],texts={h:list(C.cast(C.c_char_p(raw),C.POINTER(C.c_int))[:1027]) for h,raw in texts.items()}))
def load_set(path):
 x=read(path);return {tuple(r[:8]):r[8] for r in x['keys']},x['texts']
def production(e,cipher,fixed,pruned=False):
 n=e.Native(pruned=pruned);n.init(27);lib=n.lib
 lib.receiver_set918.argtypes=[P];lib.wordmodel904.argtypes=[P,P,P,P,C.c_int,C.c_double,C.c_double,C.c_double]
 keys,texts,errors,add=collector(e);seen=0
 def receive(w,m,o,p,score):
  nonlocal seen
  seen+=1
  try:
   if pruned:
    pt=packet(C.cast(p,C.POINTER(C.c_int))[:1027])
    if not e.accepts_v3(e.features_v3(pt,27),e.RULE,27):return
   add(w,m,o,p)
  except BaseException as err:errors.append(repr(err))
 cb=C.CFUNCTYPE(None,P,C.c_int,C.c_int,P,C.c_double)(receive);lib.receiver_set918(cb)
 ls,lr=n.labels(cipher,27)
 if not pruned:lib.wordmodel904(None,None,None,None,0,0.,0.,1e300)
 c=array(e,sum(cipher,[]));f=array(e,fixed);best=array(e,[-1]*8);plain=array(e,[-1]*1027);stats=e.np.zeros(4,e.np.uint64);score=C.c_double();mc=C.c_int()
 base=e.read(e.D917/'generated/pins/904/CALIBRATION.json')['rules']['27'];lp=e.models(27)['lp']
 lib.limitsearch898(1200.);t=time.monotonic()
 lib.search898(ptr(c),None,ptr(f),ptr(ls),len(ls),ptr(lp) if pruned else None,base['ngram_floor'] if pruned else -1e300,ptr(best),ptr(plain),C.byref(score),ptr(stats),C.byref(mc))
 lib.receiver_set918(None)
 extra=e.np.zeros(2,e.np.uint64);lib.wordstats904.argtypes=[P];lib.wordstats904(ptr(extra))
 assert not errors,errors
 assert not stats[3],'PRODUCTION_CAPPED'
 assert int(stats[0])==e.countwords(27,ls,tuple(fixed))
 return keys,texts,dict(seconds=time.monotonic()-t,tested_words=int(stats[0]),base_survivors=int(stats[1]),callback_count=seen,word_prunes=int(extra[0]),label_count=len(ls)),ls.tolist()

def legality():
 tstage=time.monotonic();stage('2_START');e=provision()
 libpath=G/'independent937.dylib'
 if not libpath.exists():subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/b2_redteam937_independent.cpp'),'-o',str(libpath)],check=True)
 lib=C.CDLL(str(libpath));lib.enumerate937.argtypes=[P,P,P,P,P];lib.physical937.argtypes=[P,P,C.c_int,C.c_int,P,C.c_int]
 rows=[];misses=[]
 for row in read(R/'PACKETS.json')['rows']:
  assert time.monotonic()-tstage<1800,'STAGE2_30_MACHINE_MINUTES'
  inp=read(G/row['path']);cipher=inp['ciphertext'];fixed=inp['supplied']+[-1]*4;name=row['case'];ts=time.monotonic()
  # Independent Python/C++ supplied-key physical cross-check on every B2 packet.
  ans=read(G/'answers'/f'{name}.json');k=ans['key'];is_b2='I_ARC' not in name
  if is_b2:
   assert physical(ans['plaintext'],k)==cipher
   c=array(e,sum(cipher,[]));w=array(e,k['w']);plain=e.np.empty(1027,e.np.int32)
   assert lib.physical937(ptr(c),ptr(w),k['mul'],k['off'],ptr(plain),0)==1
   assert plain.tolist()==sum(ans['plaintext'],[])
  ik,it,errors,add=collector(e);cb=C.CFUNCTYPE(None,P,C.c_int,C.c_int,P)(add)
  c=array(e,sum(cipher,[]));f=array(e,fixed);stats=e.np.zeros(6,e.np.uint64);labels=e.np.empty(720*6806*3,e.np.int32)
  rc=lib.enumerate937(ptr(c),ptr(f),cb,ptr(stats),ptr(labels));assert rc==0 and not errors,(rc,errors)
  assert int(stats[2])==27**4 and stats[4]==stats[5]==len(ik)
  pk,pt,ps,pls=production(e,cipher,fixed,False)
  il=labels[:3*int(stats[1])].reshape(-1,3).tolist();assert il==pls,'INDEPENDENT_LABEL_SET_DIFF'
  equal=ik==pk and it==pt
  missing=[list(k) for k in ik.keys()-pk.keys()];extra=[list(k) for k in pk.keys()-ik.keys()]
  if not equal:misses.append(dict(case=name,missing=missing[:10],extra=extra[:10],plaintext_disagrees=[list(k) for k in ik.keys()&pk.keys() if ik[k]!=pk[k]][:10]))
  dump_set(G/'legal'/f'{name}.json',ik,it)
  rr=dict(case=name,kind=row['kind'],legal_independent=len(ik),legal_production=len(pk),exact_set_agreement=equal,distinct_plaintexts=len(it),independent_stats=[int(v) for v in stats],production=ps,seconds=time.monotonic()-ts)
  rows.append(rr);write(R/'LEGAL_COMPARE.json',dict(label='ENGINE_MISSES' if misses else 'RUNNING',rows=rows,misses=misses))
  print(canon(rr),flush=True)
 elapsed=time.monotonic()-tstage;assert elapsed<=1800
 totals={kind:sum(x['legal_independent'] for x in rows if x['kind']==kind) for kind in sorted({x['kind'] for x in rows})}
 write(R/'LEGAL_COMPARE.json',dict(label='ENGINE_MISSES' if misses else 'ENGINE_AGREES',rows=rows,misses=misses,legal_totals=totals,seconds=elapsed,nominal_keys_per_packet=27**4*82*83,exact_tolerance=0))
 charge('2_complete_legality_comparison',elapsed);stage('2_CHECKPOINT',misses=len(misses),legal_totals=totals)

def prune():
 tstage=time.monotonic();stage('3_START');e=provision();rows=[];misses=[]
 for row in read(R/'PACKETS.json')['rows']:
  assert time.monotonic()-tstage<900,'STAGE3_15_MACHINE_MINUTES'
  name=row['case'];inp=read(G/row['path']);ik,texts=load_set(G/'legal'/f'{name}.json');decisions={};features={}
  # The unchanged final decision is an oracle only on complete independent text.
  for h,flat in texts.items():
   features[h]=e.features_v3(packet(flat),27);decisions[h]=e.accepts_v3(features[h],e.RULE,27)
  expected={k:h for k,h in ik.items() if decisions[h]}
  actual,at,ps,_=production(e,inp['ciphertext'],inp['supplied']+[-1]*4,True)
  eq=expected==actual
  missing=[list(k) for k in expected.keys()-actual.keys()];extra=[list(k) for k in actual.keys()-expected.keys()]
  if not eq:misses.append(dict(case=name,missing=missing[:10],extra=extra[:10]))
  rr=dict(case=name,kind=row['kind'],legal_keys=len(ik),oracle_accepted=len(expected),production_accepted=len(actual),rejected_only_by_language=len(ik)-len(expected),exact_set_agreement=eq,oracle_distinct_full_text_calls=len(texts),production=ps)
  write(G/'final_oracle'/f'{name}.json',dict(decisions=decisions,features=features))
  rows.append(rr);write(R/'PRUNE_COMPARE.json',dict(label='PRUNE_UNSOUND' if misses else 'RUNNING',rows=rows,misses=misses));print(canon(rr),flush=True)
 elapsed=time.monotonic()-tstage;assert elapsed<=900
 totals={kind:dict(legal=sum(x['legal_keys'] for x in rows if x['kind']==kind),accepted=sum(x['oracle_accepted'] for x in rows if x['kind']==kind),language_rejected=sum(x['rejected_only_by_language'] for x in rows if x['kind']==kind)) for kind in sorted({x['kind'] for x in rows})}
 boundary=read(R/'BOUNDARY_REPLAY.json') if (R/'BOUNDARY_REPLAY.json').exists() else None
 label='PRUNE_UNSOUND' if misses or (boundary and boundary['label']=='PRUNE_UNSOUND') else 'ENGINE_AGREES'
 write(R/'PRUNE_COMPARE.json',dict(label=label,fresh_suite_label='PRUNE_UNSOUND' if misses else 'ENGINE_AGREES',rows=rows,misses=misses,totals=totals,seconds=elapsed,exact_tolerance=0,oracle='unchanged frozen full-text features_v3 + accepts_v3',rule_sha256=sha(ROOT/D917/'READABILITY_V3.md'),supplementary_boundary=boundary))
 charge('3_complete_prune_comparison',elapsed);stage('3_CHECKPOINT',label=label)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['legality','prune']);args=p.parse_args()
 try:legality() if args.stage=='legality' else prune()
 except BaseException as err:
  write(R/'ERROR.json',dict(stage=args.stage,error=repr(err),utc=now()));raise

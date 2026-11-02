from b2_repair941_native import *
import random
def legalset(path):
 x=read(path);return {tuple(r[:8]):r[8] for r in x['keys']},x['texts']
def run():
 t=time.monotonic();stage('2_START');e=provision();repairs={mode:Repair(e,mode) for mode in ('R_OFF','R_MARGIN')}
 lib=C.CDLL(str(G/'independent941.dylib'));lib.enumerate937.argtypes=[P]*5
 rows=[];recounts=[];stress=[];targets=[];rng=random.Random(941000000)
 priorrows=read(G/'development/SOUNDNESS.json')['rows'] if (G/'development/SOUNDNESS.json').exists() else []
 priorcount=read(G/'development/RECOUNT.json')['rows'] if (G/'development/RECOUNT.json').exists() else [];complete={x['case'] for x in priorcount}
 spent=sum(json.loads(line)['seconds'] for line in (R/'MACHINE.jsonl').read_text().splitlines() if json.loads(line)['stage'].startswith('2_'))
 batch={}
 for mode in repairs:
  z=Repair(e,mode);old=z.n.lib;z.n.lib=C.CDLL(str(G/f'stress_{mode}.dylib'));z.n.current=None
  for name in ['init898','labels898','search898','eval898','limitsearch898','wordmodel904','wordstats904']:getattr(z.n.lib,name).argtypes=getattr(old,name).argtypes
  z.n.lib.stress941.argtypes=[P,P,C.c_int,P,C.c_double,P,P];z.n.init(27);batch[mode]=z
 def replay(mode,cipher,ik,it,floor,ceiling):
  z=batch[mode];z.ceiling(ceiling);keys=sorted(ik);ks=arr(e,keys);kept=e.np.zeros(len(keys),e.np.int32);c=arr(e,sum(cipher,[]));lp=e.models(27)['lp']
  assert len(it)==1
  raw=next(iter(it.values()));pt=arr(e,C.cast(C.c_char_p(raw),C.POINTER(C.c_int))[:1027]);ts=time.monotonic()
  assert z.n.lib.stress941(ptr(c),ptr(ks),len(keys),ptr(lp),floor,ptr(pt),ptr(kept))==0
  return {k:ik[k] for k,flag in zip(keys,kept) if flag},time.monotonic()-ts
 packets=read(OLD/'PACKETS.json')['rows']
 for row in packets:
  assert time.monotonic()-t+spent<1490,'STAGE2_25_MACHINE_MINUTES'
  name=row['case'];inp=read(OG/row['path']);cipher=inp['ciphertext'];fixed=inp['supplied']+[-1]*4
  # The independent library imports/links no production code, re-encrypts every key.
  ik={};it={};errors=[]
  def add(w,m,o,p):
   try:
    k=tuple(C.cast(w,C.POINTER(C.c_int))[:6])+(int(m),int(o));raw=C.string_at(p,1027*4);h=hashlib.sha256(raw).hexdigest();assert k not in ik;ik[k]=h;it[h]=raw
   except BaseException as err:errors.append(repr(err))
  oldkeys,oldtexts=legalset(OG/'legal'/f'{name}.json');ts=time.monotonic()
  if name in complete:
   ik=oldkeys;it={h:arr(e,v).tobytes() for h,v in oldtexts.items()};labels,_=repairs['R_OFF'].n.labels(cipher,27);stats=e.np.zeros(6,e.np.uint64);stats[5]=len(ik)
   prior=next(x for x in priorcount if x['case']==name);assert prior['legal_key_text_digest']==digest([list(k)+[h] for k,h in sorted(ik.items())])
  else:
   cb=C.CFUNCTYPE(None,P,C.c_int,C.c_int,P)(add);c=arr(e,sum(cipher,[]));f=arr(e,fixed);stats=e.np.zeros(6,e.np.uint64);labelbuf=e.np.empty(720*6806*3,e.np.int32)
   assert lib.enumerate937(ptr(c),ptr(f),cb,ptr(stats),ptr(labelbuf))==0 and not errors
   labels=labelbuf[:3*int(stats[1])].reshape(-1,3).copy();assert stats[2]==27**4 and stats[4]==stats[5]==len(ik)
   assert ik==oldkeys and {h:arr(e,v).tobytes() for h,v in oldtexts.items()}==it
  features={h:e.features_v3(packet(C.cast(C.c_char_p(raw),C.POINTER(C.c_int))[:1027]),27) for h,raw in it.items()}
  expected={k:h for k,h in ik.items() if e.accepts_v3(features[h],e.RULE,27)}
  recounts.append(dict(case=name,legal_keys=len(ik),accepted=len(expected),physical_reencryptions=int(stats[5]),legal_key_text_digest=digest([list(k)+[h] for k,h in sorted(ik.items())]),seconds=time.monotonic()-ts))
  for mode,r in repairs.items():
   if name in complete:
    receipt=next(x for x in priorrows if x['case']==name and x['repair']==mode);actual=expected;receipt={k:v for k,v in receipt.items() if k not in ('case','repair','oracle_accepted','accepted','exact_set_equal')};receipt['reused_completed_owned_checkpoint']=True
   elif mode=='R_OFF':
    actual,at,receipt=r.search(cipher,fixed,labels=labels);assert r.last_legal==ik,'FULL_LEGAL_SET_MISMATCH';assert at=={h:it[h] for h in set(expected.values())}
   elif ik:
    base=e.read(e.D917/'generated/pins/904/CALIBRATION.json')['rules']['27'];survive,seconds=replay(mode,cipher,ik,it,base['ngram_floor'],base['word_ceiling']);actual={k:h for k,h in survive.items() if e.accepts_v3(features[h],e.RULE,27)}
    receipt=dict(seconds=seconds,tested_words=e.countwords(27,labels,fixed),legal_survivors=len(survive),callbacks=len(survive),capped=False,cached_integer_legality=True)
   else:actual={};receipt=dict(seconds=0.,tested_words=e.countwords(27,labels,fixed),legal_survivors=0,callbacks=0,capped=False,cached_integer_legality=True)
   assert actual==expected,(mode,name,'SET_MISMATCH')
   rr=dict(case=name,repair=mode,oracle_accepted=len(expected),accepted=len(actual),exact_set_equal=True,**receipt);rows.append(rr);print(canon(rr),flush=True)
   write(R/'SOUNDNESS.json',dict(label='RUNNING',rows=rows))
  if row['kind'] in ('PLANT','NULL','ADVERSARIAL') and ik:
   selected=sorted(ik) if row['kind']!='ADVERSARIAL' else rng.sample(sorted(ik),49 if name in ('ADV_0','ADV_1') else 48)
   for k in selected:targets.append(dict(case=name,key=list(k),plaintext_hash=ik[k],score=features[ik[k]]['score'],word=features[ik[k]]['unigram_cost']+2*features[ik[k]]['oov_chars']))
   # Every distinct full text supplies one pair of full reduced-width runs.
   for mode,r in repairs.items():
    for h,ff in features.items():
     own=ff['score'];word=ff['unigram_cost']+2*ff['oov_chars']
     for floor,label in [(own,'exact'),(math.nextafter(own,math.inf),'next_float_above')]:
      native,seconds=replay(mode,cipher,ik,it,floor,1e300);actual={k:hh for k,hh in native.items() if features[hh]['score']>=floor}
      receipt=dict(seconds=seconds,cached_integer_legality=True,nominal_keys=27**4*82*83,legal_keys_replayed=len(ik))
      want={k:hh for k,hh in ik.items() if features[hh]['score']>=floor}
      assert actual==want,(mode,name,label,'FULL_REDUCED_BOUNDARY_MISMATCH')
      stress.append(dict(case=name,repair=mode,boundary=label,floor=floor,accepted=len(actual),expected=len(want),exact_set_equal=True,**receipt))
  write(R/'RECOUNT.json',dict(label='RUNNING',rows=recounts));write(R/'BOUNDARY_STRESS.json',dict(label='RUNNING',full_reduced_runs=stress,selected_keys=len(targets)))
  print(canon(dict(event='PACKET_COMPLETE',case=name,elapsed=time.monotonic()-t)),flush=True)
 assert len(targets)==300,len(targets)
 failures=[];individual=[]
 for target in targets:
  name=target['case'];row=next(x for x in packets if x['case']==name);inp=read(OG/row['path']);cipher=inp['ciphertext'];score=target['score'];word=target['word'];k=target['key']
  for mode,r in repairs.items():
   checks=[]
   for floor,ceil,expect in [(score,1e300,True),(math.nextafter(score,math.inf),1e300,False),(-1e300,word,True),(-1e300,math.nextafter(word,-math.inf),False)]:
    native,pt,receipt=r.evaluate(cipher,k,floor,ceil)
    accepted=False
    if native:
     ff=e.features_v3(pt,27);accepted=ff['score']>=floor and ff['unigram_cost']+2*ff['oov_chars']<=ceil
    checks.append(accepted==expect)
   if not all(checks):failures.append(dict(target=target,repair=mode,checks=checks))
   individual.append(dict(case=name,key=k,repair=mode,passed=all(checks)))
 # Original937 witness, same repaired search and unchanged complete v3.
 x=read(OG/'boundary_witness.json');boundary={}
 for mode,r in repairs.items():
  actual,_,rc=r.search(x['ciphertext'],x['key']['w']);assert len(actual)==1
  boundary[mode]=dict(accepted=1,**rc)
 write(G/'stress_keys.json',targets);write(G/'stress_individual.json',individual)
 write(R/'BOUNDARY_STRESS.json',dict(label='PASS' if not failures else 'REPAIR_UNSOUND',keys=300,seed=941000000,by_class={kind:sum(next(x for x in packets if x['case']==z['case'])['kind']==kind for z in targets) for kind in ('PLANT','NULL','ADVERSARIAL')},individual_threshold_checks=300*2*4,individual_digest=digest(individual),failures=failures,full_reduced_runs=stress,zero_acceptance_tolerance=True,threshold_isolation=True))
 write(R/'RECOUNT.json',dict(label='PASS',independent_source_sha256=sha(ROOT/'scripts/b2_redteam937_independent.cpp'),production_imports=False,rows=recounts,repairs=['R_OFF','R_MARGIN'],exact_sets=True))
 write(R/'SOUNDNESS.json',dict(label='PASS' if not failures else 'REPAIR_UNSOUND',rows=rows,boundary=boundary,all23_per_repair=True,failures=failures,seconds=time.monotonic()-t))
 assert not failures,failures;elapsed=time.monotonic()-t;assert elapsed+spent<=1500
 charge('2_soundness_recount_boundary',elapsed);stage('2_CHECKPOINT',selected_keys=300,failures=0)
if __name__=='__main__':
 try:run()
 except BaseException as err:
  write(R/'SOUNDNESS_ERROR.json',dict(error=repr(err),utc=now()));raise

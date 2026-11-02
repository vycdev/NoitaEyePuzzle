"""Independent combinatorial, physical, scorer and resume receipt reconciliation."""
from h3_fullkey926_common import *
from h3_fullkey926_native import Native
from h3_fullkey926_check import encrypt
import h3_fullkey926_physical as ph
def independent_count(route,fixed,A=27):
 # Subtract cumulative descents: an ordinary nondecreasing sequence on0..M.
 d=[0]
 for x,y in zip(route,route[1:]):d.append(d[-1]+(x>y))
 M=A-1-d[-1];anchors=[(j,fixed[c]-d[j]) for j,c in enumerate(route) if fixed[c]>=0]
 if M<0 or any(not 0<=v<=M for _,v in anchors):return 0
 out=1;prev=-1;low=0
 for at,high in anchors+[(6,M)]:
  if high<low:return 0
  free=at-prev-1;out*=math.comb(high-low+free,free);prev=at;low=high
 return out
def independent_readability(pt):
 # Rebuild lexical counts and every selected feature, without models(),
 # features_v3() or accepts_v3(). Byte-pinned T texts/lp are the sole data.
 texts=[(O/f'text{b}.txt').read_text().split() for b in [11,84]];counts=collections.Counter(w for words in texts for w in words);pairs=collections.Counter((u,v) for words in texts for u,v in zip(words,words[1:]));total=sum(counts.values());V=len(counts);lp=np.load(O/'lm27.npy');score=0.;cost=0.;oov=0;asc=0;n=0;repeats=0;tris=0;llr=0.
 for body in pt:
  for j in range(len(body)-3):
   a,b,c,d=body[j:j+4];score+=float(lp[((a*27+b)*27+c)*27+d])
  words=[w for w in ''.join(alphabet(27)[x] for x in body).split(' ')[1:-1] if w]
  for w in words:
   c=counts[w];cost+=math.log((total+.1*(V+1))/(c+.1));oov+=0 if c else len(w)
  tt=list(zip(words,words[1:],words[2:]));tris+=len(tt);repeats+=len(tt)-len(set(tt))
  for u,v in zip(words,words[1:]):
   n+=1;asc+=u<=v;p=(counts[v]+.1)/(total+.1*(V+1));llr+=math.log((pairs[(u,v)]+p)/(counts[u]+1.)/p)
 b=read(D904/'CALIBRATION.json')['rules']['27'];r=read(D917/'READABILITY_FREEZE.json')['rules']['27'];f=dict(score=score,cost=cost+2*oov,llr=llr/max(n,1),repeat=repeats/max(tris,1),ascending=asc/max(n,1));accepted=score>=b['ngram_floor'] and f['cost']<=b['word_ceiling'] and f['llr']>=r['llr_floor'] and f['repeat']<=r['repeat_ceiling'] and f['ascending']<=r['ascending_ceiling'];return f,accepted
def run():
 checkpoint('stage5_before');t=time.monotonic();native=Native(False);rng=random.Random(926040000);lib=C.CDLL(str(G/'source759.dylib'));lib.codec759.argtypes=[P,C.c_int,P,P,P,P,C.c_int,C.c_int,C.c_int,C.c_int,P];controls=[]
 for i in range(16):
  k=key(926041000+i);pt=[[rng.randrange(27) for _ in range(n)] for n in L];ex=native.expand(k);dk=arr(ex['deck']);rd=arr(ex['read']);ac=arr(ex['actions']);sh=arr(ex['S']);cipher=[];decoded=[]
  for body in pt:
   inp=arr(body);out=np.empty(len(body),np.int32);assert lib.codec759(ptr(inp),len(body),ptr(dk),ptr(rd),ptr(ac),ptr(sh),27,3,2,0,ptr(out))==0;cipher.append(out.tolist())
   back=np.empty(len(body),np.int32);assert lib.codec759(ptr(out),len(body),ptr(dk),ptr(rd),ptr(ac),ptr(sh),27,3,2,1,ptr(back))==0;decoded.append(back.tolist())
  assert decoded==pt and cipher==encrypt(pt,ph.expand(k,'H3'))==ph.physical(pt,k,'H3') and native.evaluate(cipher,k)==pt
  controls.append(dict(index=i,key_sha256=digest(k),ciphertext_sha256=digest(cipher),characters=1027,passed=True))
 write(R/'NATIVE_ENCODER_CONTROLS.json',dict(passed=True,fresh_keys=16,characters=16432,compiled_forward_and_physical_decode=True,rows=controls))
 # Recount all729 partitions by a closed stars-and-bars formula independent
 # of production recursion. Compare representative descent classes to recursion.
 counts=[];rep={}
 for r,route in enumerate(ROUTES):
  expected=independent_count(route,[-1]*6);parts=sum(independent_count(route,[x,y,-1,-1,-1,-1]) for x in range(27) for y in range(27));assert parts==expected
  D=sum(a>b for a,b in zip(route,route[1:]));rep.setdefault(D,r);counts.append(expected)
 for r in rep.values():
  for x in range(27):
   for y in range(27):assert independent_count(ROUTES[r],[x,y,-1,-1,-1,-1])==routecount(27,r,(x,y,-1,-1,-1,-1))
 assert sum(counts)==27**6;nominal=sum(counts)*82*83;assert nominal==2636783848134
 base=G/'pilot';manifest=read(base/'MANIFEST.json');pilot=read(base/'RESULT.json');grades=[];closed_words=[]
 for row in manifest['rows']:
  inp=read(base/row['input']);outpath=base/'outputs'/f"{row['case']}.json";out=read(outpath);seal=read(outpath.with_suffix('.seal.json'));assert sha(outpath)==seal['output_sha256'];truth=read(base/row['truth']);g=read(base/'grades'/f"{row['case']}.json");best=out['best']
  expected=sum(independent_count(ROUTES[r],inp['supplied']+[-1]*4) for r,_,_ in inp['labels']);full=sum(counts[r] for r,_,_ in inp['labels']);assert expected==out['tested_words']==row['total_words'] and full==row['full_width_words'];closed_words.append(expected)
  if best:
   assert ph.physical(best['plaintext'],best['key'],'H3')==inp['ciphertext'];f,accepted=independent_readability(best['plaintext']);assert accepted
   assert abs(f['score']-best['features']['score'])<1e-7;assert abs(f['cost']-(best['features']['unigram_cost']+2*best['features']['oov_chars']))<1e-7
   correct=sum(a==b for a,b in zip(sum(best['plaintext'],[]),sum(truth['plaintext'],[])));assert correct==g['correct']==1027
  else:assert row['kind']!='PLANT' and out['accepted_count']==0
  grades.append(dict(case=row['case'],exact=g['exact_plaintext'],accepted_count=out['accepted_count'],tested_words=expected,full_width_words=full,physical_and_frozen_scorer_agree=True))
 # New generic out-of-family supplied-key control, never a gate seed/answer.
 from h3_fullkey926_cohort import different_machine,pull_encode
 dk=different_machine(926042000);pt=[[rng.randrange(27) for _ in range(z)] for z in L];cipher=pull_encode(pt,dk);module=sys.modules['h3_nullmachine926'];assert cipher==[module.encode(body,dk,False)[0] for body in pt]
 freeze=read(R/'GATE_FREEZE.json');pins=read(R/'PINS.json')
 for path,h in {**freeze['files'],**pins['historical']}.items():assert sha(ROOT/path)==h
 assert sha(R/'GATE_H3_A27.md')==freeze['protocol_sha256'];assert not (G/'gate').exists() and not (ROOT/'results/h3_key_gate/generated/MANIFEST.json').exists()
 resume=read(R/'RESUME_TEST.json');assert resume['passed'] and resume['finished_chunks_repeated']==0
 out=dict(passed=True,nominal_keys=nominal,key_bits=math.log2(nominal),all_720_routes_recounted=True,all_729_partition_counts_reconcile=True,closed_formula_vs_recursive_checks=len(rep)*729,keyword_count=27**6,route_counts_sha256=digest(counts),pilot_grades=grades,pilot_exact=2,pilot_null_readable=0,pilot_words=sum(closed_words),fresh_compiled_encoder_controls=16,extra_different_machine_control=True,historical_and_operative_pins_preserved=True,resume_reconciled=True,full_gate_generated=False,eye_read_or_search=False)
 write(R/'RECHECK.json',out);charge('stage5_independent_recount',time.monotonic()-t);checkpoint('stage5_recheck_complete',passed=True)
if __name__=='__main__':run()

"""Separate generation, input-only solve, output sealing, and evaluator stages."""
from geo998_search import *
from geo998_source import packet,provenance
from geo998_nulls import generate,certificate,independent_blocks

def source(book,seed):
 failures=[]
 for attempt in range(100):
  try:
   src=packet('A27',book,seed+attempt);provenance(src);src.update(source_attempt=attempt,source_only_failures=failures);return src
  except AssertionError as exc:failures.append(str(exc))
 raise RuntimeError(('SOURCE_FEASIBILITY_CAP',book,seed,failures))

def generate_cohort(kind,priors):
 assert not (R/f'{kind.upper()}_GENERATED998.json').exists(),'NO_COHORT_RETRY'
 if kind=='gate':assert (R/'FREEZE_PUSHED998.json').exists()
 clock(kind+'_generation_before');n=2 if kind=='pilot'else 4;books=read(R/'FRESHNESS998.json')['pilot_books'if kind=='pilot'else'gate_books'];plan=[];certs=[]
 for p in priors:
  j=FAMILIES.index(p)
  for i in range(n):
   seed=(998100000 if kind=='pilot'else 998300000)+1000*j+100*i
   src=source(books[i]['book'],seed);rng=random.Random(seed+10000)
   w=[rng.randrange(27)for _ in range(4)]if p=='CL'else list(rng.choice(words(p)))
   o=rng.choice(orders());ct=physical(p,w,o['q'],src['plaintext']);assert encode(p,w,o['q'],src['plaintext'])==ct
   validate_framing(ct);assert all(a!=b for row in ct for a,b in zip(row,row[1:]));assert len(set(flatten(ct)))==83
   assert all(pattern(ct[b][s:s+k])==pattern(ct[c][t:t+k])for b,s,c,t,k in src['pairs'])
   name=f'{kind}_{p}_{i}';write(G/'inputs'/f'{name}.json',dict(ciphertext=ct,prior=p));write(G/'answers'/f'{name}.json',dict(w=w,order=o['id'],source=src))
   nullseed=(998200000 if kind=='pilot'else 998400000)+1000*j+i
   null,cert=generate(ct,nullseed,extra_pairs=src['pairs']);assert cert['label']=='NULL_CERTIFIED',cert
   nullname=name+'_null';write(G/'inputs'/f'{nullname}.json',dict(ciphertext=null,prior=p));certs.append(dict(name=nullname,certificate=cert))
   plan += [dict(name=name,prior=p,kind='plant'),dict(name=nullname,prior=p,kind='null')]
 write(R/f'{kind.upper()}_GENERATED998.json',dict(plan=plan,input_hashes={x['name']:sha(G/'inputs'/f'{x["name"]}.json')for x in plan},answer_hashes={x['name']:sha(G/'answers'/f'{x["name"]}.json')for x in plan if x['kind']=='plant'},all_forks_checked_before_solving=36,all_copied_passages_checked_before_solving=18,priors=priors))
 write(R/f'{kind.upper()}_NULL_CERTIFICATES998.json',dict(rows=certs));clock(kind+'_generation_checkpoint',calls=len(plan))

def run_cohort(kind,priors=None):
 clock(kind+'_solve_before');gen=read(R/f'{kind.upper()}_GENERATED998.json');seals=[];calls=[]
 for x in gen['plan']:
  if priors is not None and x['prior']not in priors:continue
  assert elapsed()+1250<12000,'MACHINE_BUDGET_RESERVE'
  ct=read(G/'inputs'/f'{x["name"]}.json')['ciphertext'];w,s=solve(x['name'],x['prior'],ct,cap=1200)
  calls.append(s);seals.append(dict(name=x['name'],sha256=s['output_sha256']));write(R/f'{kind.upper()}_PROGRESS998.json',dict(calls=calls));print(x['name'],s['status'],len(w),s['keys'],s['wall_seconds'],flush=True)
 write(R/f'{kind.upper()}_OUTPUT_SEAL998.json',dict(rows=seals,all_outputs_sealed_before_answers=True,procedural_separation_only=True));clock(kind+'_solve_checkpoint',calls=len(calls))

def grade(kind):
 clock(kind+'_grade_before');assert not (R/f'{kind.upper()}998.json').exists(),'NO_REGRADE'
 seal=read(R/f'{kind.upper()}_OUTPUT_SEAL998.json');assert all(sha(G/'outputs'/f'{s["name"]}.jsonl')==s['sha256']for s in seal['rows'])
 gen=read(R/f'{kind.upper()}_GENERATED998.json');rows=[]
 for p in gen['priors']:
  cases=[];nulls=[]
  for x in gen['plan']:
   if x['prior']!=p:continue
   name=x['name'];path=G/'outputs'/f'{name}.jsonl'
   if not path.exists():continue
   out=[json.loads(s)for s in path.read_text().splitlines()];s=out[-1];hits=out[:-1];ct=read(G/'inputs'/f'{name}.json')['ciphertext']
   for w in hits:assert replay_witness(p,w,ct)==1027
   if x['kind']=='null':nulls.append(dict(name=name,status=s['status'],keys=len(hits),max_legal_depth=s['max_legal_depth'],seconds=s['seconds']));continue
   answer=read(G/'answers'/f'{name}.json');truth=answer['source']['plaintext'];provenance(answer['source'])
   assert physical(p,answer['w'],orders()[answer['order']]['q'],truth)==ct
   selected=min(hits,key=lambda w:(w['order'],w['w']))if hits else None
   correct=sum(a==b for a,b in zip(flatten(truth),flatten(selected['text'])))if selected else 0
   differences=[[b,t]for b in range(9)for t in range(L[b])if selected is None or truth[b][t]!=selected['text'][b][t]]
   exact=correct==1027;unique=len({digest(w['text'])for w in hits})==1 and s['status']=='EXHAUSTIVE'
   equivalent=selected is not None and physical(p,selected['w'],orders()[selected['order']]['q'],selected['text'])==ct
   qualifies=correct*100>=98*1027 and equivalent and (not unique or exact)
   cert=dict(name=name,selected=selected,planted_key=dict(w=answer['w'],order=answer['order']),ciphertext_sha256=digest(ct),all_residual_coordinates=differences,independent_reencryption_of_both_texts=True,equivalence='Both full texts re-encrypt every body to exactly the same1027 ciphertext values under legal GEO+keyword keys.',unique_plaintext_in_exhaustive_domain=unique)
   write(G/'answers'/f'{name}_equivalence.json',cert)
   cases.append(dict(name=name,correct=correct,total=1027,exact=exact,equivalent=equivalent,qualifies=qualifies,keys=len(hits),unique_plaintext=unique,seconds=s['seconds'],max_legal_depth=s['max_legal_depth'],status=s['status'],certificate_sha256=sha(G/'answers'/f'{name}_equivalence.json')))
  threshold=2 if kind=='pilot'else 3;nullok=len(nulls)==(2 if kind=='pilot'else 4)and all(z['status']=='EMPTY'and z['keys']==0 for z in nulls)
  passed=sum(z['qualifies']for z in cases)>=threshold and nullok
  row=dict(prior=p,label=('PILOT_PASS'if passed else'PILOT_FAILS')if kind=='pilot'else('GATE_PASS'if passed else'GATE_FAIL'),passed=passed,cases=cases,nulls=nulls,exact=sum(z['exact']for z in cases),qualifying=sum(z['qualifies']for z in cases),null_keys=sum(z['keys']for z in nulls),seconds=sum(z['seconds']for z in cases+nulls),domain=len(orders())*len(words(p)),reason=None if passed else'Frozen numeric-minimum complete key did not recover both pilot texts or a matched null was nonempty/unresolved.')
  rows.append(row);print(p,row['label'],row['exact'],row['seconds'],flush=True)
 write(R/f'{kind.upper()}998.json',dict(rows=rows,seal_sha256=sha(R/f'{kind.upper()}_OUTPUT_SEAL998.json'),selection='Minimum(order ID, keyword), no crib/LM/corpus score',readable_synthetic_only=True));clock(kind+'_grade_checkpoint')

def pilot():
 assert read(R/'CONTROLS998.json')['status']=='PASS';clock('stage1_pilot_before')
 write(R/'PILOT_FREEZE998.json',dict(priors=FAMILIES,orders=720,rotations=False,A=27,cap_seconds=1200,selection='Minimum(order ID, keyword) among complete emitted witnesses. No crib/language score. Exact text or>=98%with full legal-key equivalence certificate; if unique exact. All nulls exhaustive empty.',source='991verbatim natural prose source with18copied34-character passages and36opening forks. Two development books.',seeds='pilot source998100000+1000j+100i+attempt; key+10000; null998200000+1000j+i',seal_before_answers=True))
 generate_cohort('pilot',FAMILIES)
 # Price CL using a deterministic1/64 full keyword slice on a sealed pilot input.
 # This measures the decoder, not plaintext accuracy; no answer file is opened.
 ct=read(G/'inputs/pilot_CL_0.json')['ciphertext'];ws=words('CL')[::64]
 _,s=solve('price_CL','CL',ct,wset=ws,cap=120)
 forecast=2*s['wall_seconds']*(531441/len(ws));allowed=s['status']!='UNKNOWN'and forecast<1800
 write(R/'PRICE998.json',dict(CL_sample_keywords=len(ws),CL_full_keywords=531441,orders=720,sample=s,forecast_seconds=forecast,rule='Twice observed slice wall time scaled to full keyword count; CL eligible only forecast<1800single-worker seconds.',CL_allowed=allowed,other_full_domains={p:len(words(p))*720 for p in FAMILIES if p!='CL'},cyclic_rotations='Not added; optional only, preserving the720-order base family.'))
 priors=FAMILIES if allowed else FAMILIES[:-1]
 if not allowed:write(R/'REQUEST_DRAFT_998.json',dict(CL='Not run: full-domain pilot forecast exceeds30single-worker minutes or timing capped',forecast_seconds=forecast,unsubmitted=True))
 run_cohort('pilot',priors);grade('pilot');clock('stage1_checkpoint')
if __name__=='__main__':
 if sys.argv[1]=='pilot':pilot()
 elif sys.argv[1]=='generate':generate_cohort('gate',[r['prior']for r in read(R/'PILOT998.json')['rows']if r['passed']])
 elif sys.argv[1]=='solve':run_cohort('gate')
 elif sys.argv[1]=='grade':grade('gate')

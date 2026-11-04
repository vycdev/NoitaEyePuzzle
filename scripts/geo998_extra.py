"""Separately frozen A30 ports and requested six-arithmetic-prior fallback."""
from geo998_common import *
from geo998_search import FAMILIES,words,orders
import geo998_port_search as P
import geo998_arithmetic as S
from geo998_port_source import packet,provenance
from geo998_nulls import generate as null_generate,independent_blocks

def api(branch):return P if branch=='A30'else S
def priors(branch):return FAMILIES if branch=='A30'else S.IDS
def alphabet(branch,p):return 30 if branch=='A30'else S.ALPHA[p]
def domain(branch,p):return 720*(len(words(p,30))if branch=='A30'else 82*83*83)
def stem(branch,kind):return f'{branch}_{kind.upper()}'
def settings(branch,pilot=False):
 return dict(branch=branch,priors=priors(branch),orders=720,geo_sha256=sha(R/'GEO_ORDERS998.json'),rotations=False,domains={p:domain(branch,p)for p in priors(branch)},alphabet={p:alphabet(branch,p)for p in priors(branch)},alphabet_strings={'A27':ABC,'A30':'abcdefghijklmnopqrstuvwxyzäöå '},workers=1,cap_seconds=1200,selection='Minimum(orderID,keyword) forA30; minimum(orderID,m,q,b) forARITH. No crib/LM/corpus scoring.',model='A30:83cards, canonical reader sitesfloor83a/30. Same991actionlaws generalized to30letters;A1retains15shiftclasses. CLuses30letter/30keywordvalues and30/53reader/complement banks.'if branch=='A30'else'GEOreplaces996numeric naming: scalarstate x startsq and updates x+=m*step(a)mod83 before emitGEOorder[x]+b mod83; m1..82,q/b0..82. QW squares,TDtriangular,RJreciprocal,LRlinear,GJGray+1,QRdiscrete-log subgroup steps;QRindependentphysicalcheck multiplies inF167. Originalcubic/reciprocal/LFSR/bit-reversal/residue-rank outputnamings are replaced, not composed. No arbitrary names.',framing='Pinned933, all1027values after droppingoriginalc0, per-bodyreset, no crib. Verbatim991sourcewith18copied34-character passages and36checkedopeningforks.',gate='At least3of4fresh plants>=98%correct with every residual certifiedciphertext-equivalent by complete legal-key physicalreencryption ofbothtexts; uniqueplaintext mustbeexact. All4matchednulls exhaustiveempty. Alloutputssealedbeforeanswers. CapsUNKNOWN. No retry or regrade.',pilot='Two developmentplants exact or>=98%with exactequivalencecertificate; bothmatchednullsempty. CLruns only full-domainprice<1800single-worker seconds.',source=dict(A27=read(R/'FRESHNESS998.json'),A30=read(R/'FRESHNESS_A30_998.json')),identifiability='ARITHunrestrictedq allows a common firstletter change inall9bodies, with q_new=q+m*(step(old)-step(new))mod83; allpost-firststatesidentical. Fullreencryptioncertifies everyselectedalternative; noexactplaintextuniquenessclaim for thisnontrivialclass.'if branch=='ARITH'else'Exhaustive distinctplaintextcensus reports uniqueness; legalkeyaliases arephysicallychecked.',nulls='Unchangedm62/759kernel plus strict959independentblockdetector/certifier. Synthetic18copiesprotected. No seedreplacement.',seeds='A30pilotsource998510000+1000j+100i+attempt;gate998530000+1000j+100i+attempt;keybase+10000;nullpilot998550000+1000j+i,gatenull998560000+1000j+i. ARITHpilotsource998610000+1000j+100i+attempt;gate998650000+1000j+100i+attempt;keybase+10000;nullpilot998630000+1000j+i,gatenull998670000+1000j+i.',eye='Oneexhaustivewhole-domainEye search perpassedprior,after4certifiedparentnulls. Neverrerun; legalityonly andexactphysicalreencryption. Printalllegaltext; readabletextstopsresearch. Depthreport-only.',eye_null_seeds='998900000+4j+i; j5..9=A30A4,A1,K1,G1,CL; j10..15=ARITHQW,TD,RJ,LR,GJ,QR.',packet933=read(R/'PINS998.json')['packet933_from_metadata_only'],engine_sha256=sha(G/('engine'if branch=='A30'else'arithmetic')),files={str(p.relative_to(ROOT)):sha(p)for p in [ROOT/'scripts'/name for name in ['geo998_common.py','geo998_search.py','geo998_models.py','geo998_physical.py','geo998_port_source.py','geo998_nulls.py','geo998_extra.py']+(['geo998_engine.cpp','geo998_port_models.py','geo998_port_physical.py','geo998_port_search.py']if branch=='A30'else['geo998_arithmetic.cpp','geo998_arithmetic.py'])]},pilot_only=pilot)

def source(alpha,book,seed):
 failures=[]
 for attempt in range(100):
  try:
   x=packet(alpha,book,seed+attempt);provenance(x);x.update(source_attempt=attempt,source_only_failures=failures);return x
  except AssertionError as exc:failures.append(str(exc))
 raise RuntimeError(('SOURCE_FEASIBILITY_CAP',alpha,book,seed,failures))

def generate(branch,kind,eligible):
 tag=stem(branch,kind);assert not(R/f'{tag}_GENERATED998.json').exists(),'NO_COHORT_RETRY'
 if kind=='gate':assert(R/f'{branch}_FREEZE_PUSHED998.json').exists()
 clock(tag+'_generation_before');module=api(branch);n=2 if kind=='pilot'else 4;plan=[];certs=[]
 for p in eligible:
  j=priors(branch).index(p);A=alphabet(branch,p);alpha=f'A{A}';sources=read(R/('FRESHNESS_A30_998.json'if A==30 else'FRESHNESS998.json'));books=sources['pilot_books'if kind=='pilot'else'gate_books']
  for i in range(n):
   base=(998510000 if kind=='pilot'else 998530000)if branch=='A30'else(998610000 if kind=='pilot'else 998650000)
   seed=base+1000*j+100*i;src=source(alpha,books[i]['book'],seed);rng=random.Random(seed+10000)
   if branch=='A30':
    w=[rng.randrange(30)for _ in range(4)]if p=='CL'else list(rng.choice(words(p,30)));o=rng.choice(orders());key=(w,o['q'])
    ct=module.physical(p,w,o['q'],src['plaintext']);assert module.encode(p,w,o['q'],src['plaintext'])==ct;answer=dict(w=w,order=o['id'],source=src)
   else:
    key=(rng.randrange(720),rng.randrange(1,83),rng.randrange(83),rng.randrange(83));ct=module.physical(p,key,src['plaintext']);assert module.encode(p,key,src['plaintext'])==ct;answer=dict(key=list(key),source=src)
   validate_framing(ct);assert len(set(flatten(ct)))==83 and all(a!=b for row in ct for a,b in zip(row,row[1:]));assert all(pattern(ct[b][s:s+k])==pattern(ct[c][t:t+k])for b,s,c,t,k in src['pairs'])
   name=f'{branch.lower()}_{kind}_{p}_{i}';write(G/'inputs'/f'{name}.json',dict(ciphertext=ct));write(G/'answers'/f'{name}.json',answer)
   nullbase=(998550000 if kind=='pilot'else 998560000)if branch=='A30'else(998630000 if kind=='pilot'else 998670000)
   null,cert=null_generate(ct,nullbase+1000*j+i,extra_pairs=src['pairs']);assert cert['label']=='NULL_CERTIFIED'
   nullname=name+'_null';write(G/'inputs'/f'{nullname}.json',dict(ciphertext=null));certs.append(dict(name=nullname,certificate=cert));plan +=[dict(name=name,prior=p,kind='plant'),dict(name=nullname,prior=p,kind='null')]
 write(R/f'{tag}_GENERATED998.json',dict(plan=plan,priors=eligible,input_hashes={x['name']:sha(G/'inputs'/f'{x["name"]}.json')for x in plan},answer_hashes={x['name']:sha(G/'answers'/f'{x["name"]}.json')for x in plan if x['kind']=='plant'},forks_checked_before_solving=36,copied_passages_checked_before_solving=18));write(R/f'{tag}_NULL_CERTIFICATES998.json',dict(rows=certs));clock(tag+'_generation_checkpoint',calls=len(plan))

def solve_cohort(branch,kind,eligible=None):
 tag=stem(branch,kind);clock(tag+'_solve_before');module=api(branch);gen=read(R/f'{tag}_GENERATED998.json');calls=[]
 for x in gen['plan']:
  if eligible is not None and x['prior']not in eligible:continue
  assert elapsed()+1250<12000,'MACHINE_BUDGET_RESERVE'
  w,s=module.solve(x['name'],x['prior'],read(G/'inputs'/f'{x["name"]}.json')['ciphertext'],cap=1200);calls.append(s);write(R/f'{tag}_PROGRESS998.json',dict(calls=calls));print(x['name'],s['status'],s['hits'],s['keys'],s['wall_seconds'],flush=True)
 write(R/f'{tag}_OUTPUT_SEAL998.json',dict(rows=[dict(name=s['name'],sha256=s['output_sha256'])for s in calls],all_outputs_sealed_before_answers=True,procedural_separation_only=True));clock(tag+'_solve_checkpoint',calls=len(calls))

def grade(branch,kind):
 tag=stem(branch,kind);clock(tag+'_grade_before');module=api(branch);assert not(R/f'{tag}998.json').exists(),'NO_REGRADE'
 seal=read(R/f'{tag}_OUTPUT_SEAL998.json');assert all(sha(G/'outputs'/f'{x["name"]}.jsonl')==x['sha256']for x in seal['rows']);gen=read(R/f'{tag}_GENERATED998.json');rows=[]
 for p in gen['priors']:
  cases=[];nulls=[]
  for x in gen['plan']:
   if x['prior']!=p:continue
   name=x['name'];op=G/'outputs'/f'{name}.jsonl'
   if not op.exists():continue
   out=[json.loads(s)for s in op.read_text().splitlines()];hits=out[:-1];s=out[-1];ct=read(G/'inputs'/f'{name}.json')['ciphertext']
   for z in hits:module.replay_witness(p,z,ct)
   if x['kind']=='null':nulls.append(dict(name=name,status=s['status'],keys=len(hits),seconds=s['seconds'],max_legal_depth=s['max_legal_depth']));continue
   ans=read(G/'answers'/f'{name}.json');truth=ans['source']['plaintext'];provenance(ans['source'])
   if branch=='A30':assert module.physical(p,ans['w'],orders()[ans['order']]['q'],truth)==ct
   else:assert module.physical(p,ans['key'],truth)==ct
   keyfunc=(lambda z:(z['order'],z['w']))if branch=='A30'else(lambda z:(z['order'],z['m'],z['q'],z['b']))
   selected=min(hits,key=keyfunc)if hits else None;correct=sum(a==b for a,b in zip(flatten(truth),flatten(selected['text'])))if selected else 0;unique=len({digest(w['text'])for w in hits})==1 and s['status']=='EXHAUSTIVE';equiv=selected is not None
   diffs=[[b,t]for b in range(9)for t in range(L[b])if selected is None or selected['text'][b][t]!=truth[b][t]]
   cert=dict(name=name,selected=selected,planted_key={k:v for k,v in ans.items()if k!='source'},ciphertext_sha256=digest(ct),residual_coordinates=diffs,independent_full_reencryption_of_both_texts=True,unique_plaintext=unique)
   write(G/'answers'/f'{name}_equivalence.json',cert)
   if branch=='ARITH':
    o,m,q,b=ans['key'];old=truth[0][0];new=(old+1)%alphabet(branch,p);jump=S.steps(p);altkey=[o,m,(q+m*(jump[old]-jump[new]))%83,b];alt=[r[:]for r in truth]
    for r in alt:assert r[0]==old;r[0]=new
    assert S.physical(p,altkey,alt)==ct
   cases.append(dict(name=name,correct=correct,exact=correct==1027,equivalent=equiv,unique_plaintext=unique,qualifies=correct*100>=98*1027 and equiv and(not unique or correct==1027),keys=len(hits),seconds=s['seconds'],status=s['status'],max_legal_depth=s['max_legal_depth'],certificate_sha256=sha(G/'answers'/f'{name}_equivalence.json')))
  n=2 if kind=='pilot'else 4;threshold=2 if kind=='pilot'else 3;passed=len(cases)==n and sum(x['qualifies']for x in cases)>=threshold and len(nulls)==n and all(x['status']=='EMPTY'and x['keys']==0 for x in nulls)
  row=dict(prior=p,alphabet=alphabet(branch,p),label=('PILOT_PASS'if passed else'PILOT_FAILS')if kind=='pilot'else('GATE_PASS'if passed else'GATE_FAIL'),passed=passed,exact=sum(x['exact']for x in cases),qualifying=sum(x['qualifies']for x in cases),cases=cases,nulls=nulls,domain=domain(branch,p),seconds=sum(x['seconds']for x in cases+nulls));rows.append(row);print(branch,p,row['label'],row['exact'],[x['correct']for x in cases],flush=True)
 write(R/f'{tag}998.json',dict(rows=rows,seal_sha256=sha(R/f'{tag}_OUTPUT_SEAL998.json')));clock(tag+'_grade_checkpoint')

def pilot(branch):
 clock(branch+'_pilot_before');assert read(R/('CONTROLS_A30998.json'if branch=='A30'else'CONTROLS_ARITH998.json'))['status']=='PASS'
 write(R/f'{branch}_PILOT_FREEZE998.json',settings(branch,True));eligible=priors(branch);generate(branch,'pilot',eligible)
 if branch=='A30':
  ct=read(G/'inputs/a30_pilot_CL_0.json')['ciphertext'];ww=words('CL',30)[::64];_,s=P.solve('price30_CL','CL',ct,wset=ww,cap=120);forecast=2*s['wall_seconds']*810000/len(ww);allowed=s['status']!='UNKNOWN'and forecast<1800
  write(R/'PRICE_A30998.json',dict(sample=s,forecast_seconds=forecast,CL_allowed=allowed));eligible=eligible if allowed else eligible[:-1]
 solve_cohort(branch,'pilot',eligible);grade(branch,'pilot');clock(branch+'_pilot_checkpoint')

def freeze(branch):
 clock(branch+'_freeze_before');f=settings(branch);f['priors']=[x['prior']for x in read(R/f'{branch}_PILOT998.json')['rows']if x['passed']]
 write(R/f'{branch}_FREEZE998.json',f)
 for name in ['GATE','EYE_RUN']:(R/f'{name}_{branch}998.md').write_text('# Frozen'+branch+' '+name+'\n\n'+json.dumps(f,indent=2)+'\n')
 clock(branch+'_freeze_checkpoint',eligible=f['priors'])

def eye(branch):
 clock(branch+'_eye_before');f=read(R/f'{branch}_FREEZE998.json');proof=read(R/f'{branch}_FREEZE_PUSHED998.json');module=api(branch)
 subprocess.run(['git','merge-base','--is-ancestor',proof['commit'],'origin/main'],check=True)
 assert subprocess.check_output(['git','show',proof['commit']+f':results/glyph_orders_998_20261104/GATE_{branch}998.md'])==(R/f'GATE_{branch}998.md').read_bytes()
 assert sha(G/('engine'if branch=='A30'else'arithmetic'))==f['engine_sha256'];eligible=[x['prior']for x in read(R/f'{branch}_GATE998.json')['rows']if x['passed']]
 assert not(R/f'{branch}_EYE_ACCESS998.json').exists(),'NO_SECOND_EYE_ACCESS';write(R/f'{branch}_EYE_ACCESS998.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),eligible=eligible,freeze_commit=proof['commit']))
 packetpath=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/c1k1_eye_run_20261102/generated/EYE_INPUT.json');assert sha(packetpath)==f['packet933']['packet_sha256'];parent=read(packetpath)['ciphertext'];validate_framing(parent);blocks=independent_blocks(parent);rows=[];certs=[]
 for p in eligible:
  j=(5 if branch=='A30'else 10)+priors(branch).index(p);null_s=[]
  for i in range(4):
   assert elapsed()+1250<12000,'MACHINE_RESERVE'
   null,cert=null_generate(parent,998900000+4*j+i,hits=blocks);assert cert['label']=='NULL_CERTIFIED';certs.append(dict(prior=p,index=i,certificate=cert));write(R/f'{branch}_EYE_NULL_CERTIFICATES998.json',dict(rows=certs));name=f'{branch.lower()}_eye_{p}_null{i}';write(G/'inputs'/f'{name}.json',dict(ciphertext=null));w,s=module.solve(name,p,null,cap=1200);null_s.append(s)
   for z in w:module.replay_witness(p,z,null)
  write(R/f'{branch}_EYE_{p}_NULL_SEAL998.json',dict(rows=[dict(name=s['name'],sha256=s['output_sha256'])for s in null_s]));assert not(R/f'{branch}_EYE_STARTED_{p}998.json').exists(),'NEVER_REPEAT_EYE'
  write(R/f'{branch}_EYE_STARTED_{p}998.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),domain=domain(branch,p),allowance=1));w,s=module.solve(f'{branch.lower()}_eye_{p}',p,parent,cap=1200)
  alpha='abcdefghijklmnopqrstuvwxyzäöå 'if alphabet(branch,p)==30 else ABC;texts=[]
  for z in w:module.replay_witness(p,z,parent);texts.append([''.join(alpha[a]for a in b)for b in z['text']]);print('EYE_LEGAL',branch,p,json.dumps(texts[-1]),flush=True)
  if w:write(R/f'{branch}_EYE_LEGAL_{p}998.json',dict(witnesses=w,text=texts,independent_reencryption=True))
  verdict='EYE_LEGAL'if w else'EYE_EMPTY'if s['status']=='EMPTY'else'UNKNOWN';rows.append(dict(prior=p,verdict=verdict,keys=len(w),eye=s,nulls=null_s,text=texts,null_keys=sum(z['hits']for z in null_s)));write(R/f'{branch}_EYE998_RESULT.json',dict(rows=rows,depth_report_only=True));clock(branch+'_eye_prior_checkpoint',prior=p,verdict=verdict,eye_depth=s['max_legal_depth'],null_depths=[z['max_legal_depth']for z in null_s])
  if w:raise RuntimeError('EYE_LEGAL: inspect printed complete text before continuing')
 clock(branch+'_eye_checkpoint')

if __name__=='__main__':
 branch,stage=sys.argv[1:3]
 if stage=='pilot':pilot(branch)
 elif stage=='freeze':freeze(branch)
 elif stage=='generate':generate(branch,'gate',read(R/f'{branch}_FREEZE998.json')['priors'])
 elif stage=='solve':solve_cohort(branch,'gate')
 elif stage=='grade':grade(branch,'gate')
 elif stage=='eye':eye(branch)

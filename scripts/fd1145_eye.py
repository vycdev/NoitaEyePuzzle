"""Explicitly authorized exact legality only, never a gated Eye decoder."""
from fd1145_nullsupplement import *
import decimal

def random_packet(seed,conditioned=False):
 rng=random.Random(seed);ct=[[rng.randrange(83) for _ in range(n)] for n in L]
 if not conditioned:return ct
 for b in range(1,9):
  f=max(fork(i,b) for i in range(b));r=next(i for i in range(b) if fork(i,b)==f);ct[b][:f]=ct[r][:f];bad={ct[i][f] for i in range(b) if fork(i,b)==f};ct[b][f]=rng.choice([g for g in range(83) if g not in bad])
 for t,e in enumerate(MASK):
  if e:ct[1][t]=ct[0][t]
  elif ct[1][t]==ct[0][t]:ct[1][t]=rng.choice([g for g in range(83) if g!=ct[0][t]])
 assert all(lcp(ct[i],ct[j])==f for i,j,f in TREE)
 return ct

def exact_canonical_probability(N):
 # [34,37,11,1] are the exact counts of0,1,2,3zero digits in0..82.
 # Independent uniform glyphs give this polynomial /83at each position.
 coeff=[1]
 for i in range(N):
  out=[0]*(len(coeff)+3)
  for k,a in enumerate(coeff):
   for d,w in enumerate([34,37,11,1]):out[k+d]+=a*w
  coeff=out
 numerator=sum(coeff[N:]);denominator=83**N
 assert sum(coeff)==denominator
 with decimal.localcontext() as ctx:
  ctx.prec=70;p=decimal.Decimal(numerator)/decimal.Decimal(denominator);lg=p.log10()
 return dict(expression=f'sum_k>={N} [x^k](34+37x+11x^2+x^3)^{N} /83^{N}',numerator=str(numerator),denominator=str(denominator),probability_decimal=str(p),log10_decimal=str(lg),exact_integer_polynomial=True)

def calibration():
 clock('stage5_calibration_before');rows=[]
 for model in FAMILIES:
  iid=[];conditioned=[]
  for i in range(64):
   seed=1145250000+i;ct=random_packet(seed);cy=random_packet(seed,True)
   a=dispatch_solve(model,ct);b=dispatch_solve(model,cy)
   for c,o in [(ct,a),(cy,b)]:
    if o['status']=='SAT':assert dispatch_literal(model,o['key'],o['plaintext'])==c
   iid.append(a['status']=='SAT');conditioned.append(b['status']=='SAT')
  rows.append(dict(model=model,Hstar=1027,seeds=list(range(1145250000,1145250064)),iid_SAT=sum(iid),iid_trials=64,conditioned_SAT=sum(conditioned),conditioned_trials=64,iid=iid,conditioned=conditioned))
 p=exact_canonical_probability(sum(L));write(R/'HORIZON_CALIBRATION1145.json',dict(status='SYNTHETIC_BEFORE_EYE',rows=rows,canonical_digit_transposition_exact_iid_probability=p,named_probability='The empirical named rate above checks the exact sorted-count predicate. An exact expression is83^-N times the sum over83count histograms with sorted_dot>=N of N!/product count!. It is not asserted equal to the canonical polynomial probability.',pad_probabilities='Exactly1for every horizon: every83arytarget has27^NlegalA27plaintext/pad explanations.',conditioned_law='Sequential exact openingtree and49mask constructor; does not condition on no-doubles/histograms/copies and is not claimed uniform conditional.',correlations='The same64seeds are paired across3models, not192independentstrings. Strict Eye-parent nulls will also be dependent.'))
 clock('stage5_calibration_complete',rows=[dict(model=r['model'],iid=r['iid_SAT'],conditioned=r['conditioned_SAT']) for r in rows])

def freeze():
 clock('stage5_freeze_before');assert read(R/'OWNER_GATE1145.json')['Eye_decodes_authorized']==0
 write(R/'FREEZE1145.json',dict(status='FROZEN_BEFORE_SINGLE_EYE_IMPORT',route='EXACT_LEGALITY_ONLY_UNDER_OWNER_OTHERWISE_CLAUSE',quote='Run a gated full decode for gated families, otherwise an exact legality check to H* with its random-string SAT rate at the same horizon.',families=FAMILIES,Hstar=1027,decoded_Eye_outputs_authorized=0,recovery_gate='No family passed the pilot or COUNT; no fitted readable recovery or language optimization is authorized. Constructive SATtexts are legality witnesses only.',source='data/derived/messages.json',source_sha256='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',packet_sha256=PACKET_SHA,framing='Originalc1onward,c0discarded/unused. Placement E1,W1,E2,W2,E3,W3,E4,W4,E5; lengths98,102,117,101,136,123,118,119,113.',opening_tree=pin(R/'OPENINGTREE1145.json'),models=pin(R/'POWER_PROTOCOL1145.json'),owner_rule_sha256=read(R/'PINS1145.json')['owner_rule_sha256'],null_seeds=list(range(1145300000,1145300004)),null_law='First frozen1084four-cell-block rejection law, cap10000; if exhausted use pre-Eye-frozen diagnostic persistent-swap constructor, cap20000. Preserve lengths/histograms/forks/mask/no-doubles/detectedspansborders,>=30changes and changed globalequality. No power, mixing, exchangeability or pvalue credit.',source_alphabet_extension=pin(R/'INPUT_ALPHABET_EXTENSION1145.json'),prediction='Is maximum zero-digit count across every83!glyph relabelling at least1027? Exact same zero-count criterion covers every consecutive A25..A31source alphabet. It does not cover an unknown125-entry Polybius input alphabet, an unknown83of125numeric subset, compression or key-dependent value packing.',digit_transposition_bound='Canonical sigma requires observed zeros>=1027. Free83sigma requires sorted_dot(histogram,zero_weights)>=1027. These statements quantify all3081!digit permutations. Cauchy-Schwarz necessary boundchi>=1027*441/3626=124.90540540540546is also frozen; exactsortedcriterionremainsprimary.',transport_caveat='No detected passage is assumed to certify source copying; the legality test uses only digit counts and the declared embedding.',calibration=pin(R/'HORIZON_CALIBRATION1145.json'),readability=pin(R/'READABILITY1145.json'),runtime=[pin(ROOT/'scripts'/x) for x in ['fd1145_common.py','fd1145_models.py','fd1145_solve.py','fd1145_sources.py','fd1145_campaign.py','fd1145_nullsupplement.py','fd1145_eye.py','fd1145_readability.py']],percall_cap_seconds=10,stage_cap_seconds=1500,on_cap='UNKNOWN and REQUEST_DRAFT_1145_READY; neverrefutation.',claim='An exact UNSAT excludes only the complete stated source embedding/range/framing. A SAT only admits a legal explanation and conveys no recovered Eye plaintext. Random-string SAT rate is reported at the identical1027horizon.'))
 checkpoint('stage5 FREEZE1145 exact legality and random rates before one Eye import')

def import_once():
 clock('stage5_import_before');frozen(R/'FREEZE1145.json');assert not (R/'EYE_IMPORT_STARTED1145.json').exists(),'ONE_IMPORT_ONLY'
 rel=str(R.relative_to(ROOT))+'/FREEZE1145.json';commit=subprocess.check_output(['git','log','-1','--format=%H','--',rel],text=True).strip();subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main'],check=True)
 write(R/'EYE_IMPORT_STARTED1145.json',dict(freeze_commit=commit,utc=dt.datetime.now(dt.timezone.utc).isoformat(),original_file_reads=1))
 raw=(ROOT/'data/derived/messages.json').read_bytes() # Sole original Eye import.
 assert hashlib.sha256(raw).hexdigest()==read(R/'FREEZE1145.json')['source_sha256'];data=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[data[n]['values'][1:] for n in names]
 assert list(map(len,ct))==L and all(type(g)is int and 0<=g<83 for g in flatten(ct)) and len(set(flatten(ct)))==83
 assert not any(a==b for row in ct for a,b in zip(row,row[1:])) and all(lcp(ct[i],ct[j])==f for i,j,f in TREE)
 ip=G/'inputs/EYE_INPUT1145.json';write(ip,dict(ciphertext=ct));assert sha(ip)==PACKET_SHA;null_prepare();nulls=[]
 for i in range(4):
  seed=1145300000+i;fallback=False
  try:child,cert=null(ct,seed)
  except RuntimeError as e:child,cert=swap_null(ct,seed);cert['frozen_builder_failure']=str(e);fallback=True
  np_=G/f'inputs/EYE_NULL{i}_1145.json';cp=G/f'outputs/EYE_NULL{i}_CERT1145.json';write(np_,dict(ciphertext=child));write(cp,cert);nulls.append(dict(case=i,seed=seed,input=pin(np_),certificate=pin(cp),fallback=fallback))
 write(R/'EYE_INPUT_SEAL1145.json',dict(original_imports=1,packet=pin(ip),nulls=nulls,freeze_commit=commit,before_legality=True));clock('stage5_import_complete',Eye_imports=1);checkpoint('stage5 seal single Eye packet and four strict parent nulls')

def run():
 clock('stage5_calls_before');frozen(R/'EYE_INPUT_SEAL1145.json');I=read(R/'EYE_INPUT_SEAL1145.json');start=time.monotonic();calls=[];pending=[]
 for model in FAMILIES:
  for kind,i,p in [('Eye',None,I['packet'])]+[('null',r['case'],r['input']) for r in I['nulls']]:
   if time.monotonic()-start>=1500:pending.append(dict(model=model,kind=kind,case=i,reason='1500secondstagecap'));continue
   op=G/f'outputs/EYE_{model}_{kind}{i}.json';c=call(model,ROOT/p['path'],op);c.update(kind=kind,case=i,Hstar=1027);calls.append(c)
   if c['status']=='UNKNOWN':pending.append(c)
   print('EXACT_LEGALITY',model,kind,i,c['status'],flush=True)
 write(R/'EYE_OUTPUT_SEAL1145.json',dict(status='SEALED_BEFORE_READABILITY',calls=calls,seconds=time.monotonic()-start,pending=pending,no_gated_decoder=True))
 if pending:write(R/'REQUEST_DRAFT_1145_READY.json',dict(status='READY',pending=pending,freeze=pin(R/'FREEZE1145.json'),scope='UnresolvedexactcallsUNKNOWN; no automaticrerun or changedmodel.'))
 clock('stage5_outputs_complete',calls=len(calls),pending=len(pending));checkpoint('stage5 seal15exact legality outputs before report-only readout')

def independent_certificate(ct,out):
 from scipy.optimize import linear_sum_assignment
 N=sum(map(len,ct));counts=[sum(row.count(g) for row in ct) for g in range(83)];weights=[];zero=0
 for g in range(83):
  x=g;ds=[]
  for _ in range(3):ds.append(x%5);x//=5
  weights.append(sum(d==0 for d in ds));zero+=counts[g]*weights[-1]
 cost=-np.outer(np.array(counts,dtype=np.int64),np.array(weights,dtype=np.int64));rr,cc=linear_sum_assignment(cost);maximum=sum(counts[int(r)]*weights[int(c)] for r,c in zip(rr,cc));assert maximum==sum(x*y for x,y in zip(sorted(counts),sorted(weights)))
 assert (out['status']=='SAT')==(maximum>=N)
 if out['status']=='UNSAT':assert out['maximum_zero_digits_any83bijection']==maximum
 pearson=(83*sum(c*c for c in counts)-N*N)/N;cs_bound=N*441/3626
 return dict(status='INDEPENDENT_ASSIGNMENT_CHECK_PASS',N=N,canonical_zero_digits=zero,maximum_zero_digits_all83bijections=maximum,required=N,deficit=N-maximum,all_digit_permutations='3081!',all_glyph_bijections='83!',source_alphabets='ConsecutiveA25..A31, including EN27/FI30',pearson=pearson,Cauchy_Schwarz_necessary_Pearson=cs_bound,Cauchy_Schwarz_also_refutes=pearson<cs_bound,histogram=counts,zero_weights=weights,Hungarian_assignment=list(map(int,cc)),proof='Exact scalar digit counts plus independent83x83maximum-weight assignment; the exchange/rearrangement theorem certifies optimality over all83!bijections. Every input rank0..30contains0; all0..24available. No plaintext copy premise or language score.',zero_deficit_is_label_invariant=True)

def grade():
 from fd1145_readability import assess
 clock('stage5_readout_before');frozen(R/'EYE_OUTPUT_SEAL1145.json');rows=[];certs=[];accepted=0
 for c in read(R/'EYE_OUTPUT_SEAL1145.json')['calls']:
  o=read(ROOT/c['output']['path']);ct=read(ROOT/c['input']['path'])['ciphertext'];r={k:c[k] for k in ['model','kind','case','status','Hstar']}
  if c['model']=='DIGIT_TRANS_NAMED':
   cert=independent_certificate(ct,o);certs.append(dict(kind=c['kind'],case=c['case'],certificate=cert));r['exact_assignment_certificate']=cert
  if o['status']=='SAT':
   assert dispatch_literal(c['model'],o['key'],o['plaintext'])==ct;r['literal_reencrypts']=True;r['A27_v3']=assess(o['plaintext']);accepted+=int(r['A27_v3']['accepted_v3']);r['interpretation']='Arbitrary exact legality witness; no recovered Eye plaintext or gate authorization.'
  rows.append(r)
 assert not accepted,'Inspect report-only positive before any readable claim'
 write(R/'EYE_VERDICTS1145.json',dict(status='COMPLETE',calls=rows,returned_SAT_witnesses=sum(r['status']=='SAT' for r in rows),all_returned_keys_literal_reencrypt=True,A27_v3_accepts=accepted,readable_Eye_plaintexts=0,gated_decodes=0,random_rates=read(R/'HORIZON_CALIBRATION1145.json'),scope='Exact legality only. Parent/nulls share histograms, so the transposition result necessarily matches across all5. Identical padSATs and nullUNSATs are not independent anomaly evidence.'))
 write(R/'DIGIT_TRANS_CERTIFICATES1145.json',dict(status='PASS',rows=certs))
 clock('stage5_complete',readable_Eye=0,A27_accepts=accepted);checkpoint('stage5 checked exact class certificates and no readable Eye text')
if __name__=='__main__':globals()[sys.argv[1]]()

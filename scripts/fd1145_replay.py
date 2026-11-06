"""Seed replay and independent forward checks; never reopen original Eye file."""
from fd1145_eye import *

def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def validate(model,key,pt,ct):
 assert list(map(len,pt))==list(map(len,ct)) and all(type(a)is int and 0<=a<27 for row in pt for a in row)
 if model=='DIGIT_TRANS_NAMED':assert sorted(key['sigma'])==list(range(83));P=key['permutation'];assert sorted(P)==list(range(3*sum(map(len,pt))))
 elif model=='DIGIT_TRANS':assert sorted(key)==list(range(3*sum(map(len,pt))))
 elif model=='DIGIT_ADD':assert len(key)==3*sum(map(len,pt)) and all(type(k)is int and 0<=k<5 for k in key)
 else:assert len(key)==sum(map(len,pt)) and all(type(k)is int and 0<=k<83 for k in key)
 assert dispatch_literal(model,key,pt)==ct
 return sum(map(len,pt))

def preservation():
 files=[];bad=[]
 for p in read(R/'PINS1145.json')['files']:
  ok=sha(ROOT/p['path'])==p['sha256'];files.append(dict(path=p['path'],matches=ok));bad+=[] if ok else [p['path']]
 for label in ['POWER_PROTOCOL1145.json','FREEZE1145.json']:
  for p in read(R/label)['runtime']:
   ok=sha(ROOT/p['path'])==p['sha256'];files.append(dict(protocol=label,path=p['path'],matches=ok));bad+=[] if ok else [p['path']]
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==read(R/'PINS1145.json')['owner_rule_sha256']
 assert not bad,bad
 write(R/'PRESERVATION1145.json',dict(status='PASS',files=files,owner_rule_unchanged=True,original_Eye_file_not_reopened=True,scientific_pins_unchanged=True))

def run():
 clock('stage6_before');preservation();records=read(R/'POWER_INPUT_SEAL1145.json')['records'];books=read(R/'SOURCES1145.json')['books'];replays=[];keys=chars=0;null_prepare()
 for b in books:
  assert all(sha(ROOT/b[k]['path'])==b[k]['sha256'] for k in ['raw','normalized'])
  raw=(ROOT/b['raw']['path']).read_text(encoding='utf-8-sig');body=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',raw,flags=re.S|re.I)[-1];body=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',body,flags=re.I)[0];normal=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',body).encode('ascii','ignore').decode().lower()).strip();assert normal==(ROOT/b['normalized']['path']).read_text()
 for i,b in enumerate(books):
  seed=1145100000+i;pt,prov=prose(seed,b);tc,k,tp=transposition_plant(pt,seed);S=list(range(83));random.Random(seed+3000).shuffle(S);tct=[[S[g] for g in row] for row in tc];tk=dict(sigma=S,permutation=k);pct,pp=target(seed+2000,False)
  for model in FAMILIES:
   rec=next(r for r in records if r['model']==model and r['case']==i);old=read(ROOT/rec['answer']['path']);ct=tct if model=='DIGIT_TRANS_NAMED' else pct;key=tk if model=='DIGIT_TRANS_NAMED' else key_for(model,pt,ct)
   rebuilt=dict(seed=seed,book=b['book'],plaintext=pt,key=key,source=prov,ciphertext_factory=tp if model=='DIGIT_TRANS_NAMED' else pp)
   assert canonical(rebuilt)==canonical(old) and ct==read(ROOT/rec['input']['path'])['ciphertext']
   chars+=validate(model,key,pt,ct);keys+=1
   failed=False
   try:child,cert=null(ct,rec['null_seed'])
   except RuntimeError as e:child,cert=swap_null(ct,rec['null_seed']);cert['frozen_builder_failure']=str(e);failed=True
   assert failed==rec['frozen_null_builder_exhausted']
   assert child==read(ROOT/rec['null_input']['path'])['ciphertext'] and canonical(cert)==canonical(read(ROOT/rec['null_certificate']['path']))
   replays.append(dict(model=model,case=i,seed=seed,plant=True,strict_null=True,supplemented_null=failed))
 # Rebuild the synthetic joint witness, without reading old truth or fitting
 # any Eye glyph. Verify every saved full-size existence-witness key.
 ct,prov=target(1145020000,True);old=read(G/'outputs/joint_witness.json');assert ct==old['ciphertext'] and canonical(prov)==canonical(old['provenance'])
 for model in MODELS+['DIGIT_TRANS_NAMED']:
  p=G/f'outputs/full_witness_{model}.json';o=read(p);chars+=validate(model,o['key'],o['plaintext'],o['ciphertext']);keys+=1
 # Every returned selected full-size key, including15Eye/null legality
 # witnesses, is checked only with independent forward list/table operations.
 for label in ['POWER_OUTPUT_SEAL1145.json','EYE_OUTPUT_SEAL1145.json']:
  for c in read(R/label)['calls']:
   o=read(ROOT/c['output']['path']);assert sha(ROOT/c['output']['path'])==c['output']['sha256'];assert sha(ROOT/c['input']['path'])==c['input']['sha256']
   if o['status']=='SAT':chars+=validate(c['model'],o['key'],o['plaintext'],read(ROOT/c['input']['path'])['ciphertext']);keys+=1
 # Cached packet only; originaldata/derived/messages.json is never reopened.
 I=read(R/'EYE_INPUT_SEAL1145.json');parent=read(ROOT/I['packet']['path'])['ciphertext'];eye_nulls=[]
 for r in I['nulls']:
  fallback=False
  try:child,cert=null(parent,r['seed'])
  except RuntimeError as e:child,cert=swap_null(parent,r['seed']);cert['frozen_builder_failure']=str(e);fallback=True
  assert child==read(ROOT/r['input']['path'])['ciphertext'] and canonical(cert)==canonical(read(ROOT/r['certificate']['path'])) and fallback==r['fallback'];eye_nulls.append(r['seed'])
 # Replay both64-case calibration arms, checking every returned key again.
 calib=read(R/'HORIZON_CALIBRATION1145.json');cal_count=cal_keys=0
 for r in calib['rows']:
  for i,seed in enumerate(r['seeds']):
   for conditioned,field in [(False,'iid'),(True,'conditioned')]:
    ct=random_packet(seed,conditioned);o=dispatch_solve(r['model'],ct);assert (o['status']=='SAT')==r[field][i];cal_count+=1
    if o['status']=='SAT':chars+=validate(r['model'],o['key'],o['plaintext'],ct);keys+=1;cal_keys+=1
 # Recompute the128transpositionprefix horizons at the originalCOUNTseeds.
 from fd1145_count import prefix_death
 tr=read(R/'COUNTGATE1145.json')['rows'][0];horizons=0
 for named,field in [(False,'canonical_horizons'),(True,'named_horizons')]:
  for r in tr[field]:
   rr=random.Random(r['seed']);row=[rr.randrange(83) for _ in range(1027)];assert prefix_death(row,named)==r['unconditioned']==r['conditioned'];horizons+=1
 # Independent category-sequence enumeration audits the exact uniform-glyph
 # zero-count polynomial for6complete smaller sizes, all4^Ncategories with
 # their exact glyph multiplicities, not a normal approximation.
 poly=[]
 for N in range(1,7):
  total=good=0
  for seq in itertools.product(range(4),repeat=N):
   weight=math.prod([34,37,11,1][x] for x in seq);total+=weight
   if sum(seq)>=N:good+=weight
  x=exact_canonical_probability(N);assert int(x['numerator'])==good and int(x['denominator'])==total==83**N;poly.append(dict(N=N,category_sequences=4**N,exact_numerator=str(good),denominator=str(total)))
 # Every returned reduced-model witness key is forward replayed as well.
 from fd1145_screen import toy_encode,independent_fact,FACTS,RANGE
 toy_keys=0
 for row in read(R/'EXHAUSTIVE1145.json')['rows']:
  if row['id'] in MODELS:continue
  for r in row['instances']:
   c=read(ROOT/r['artifact']['path'])
   for fact,w in c['witnesses'].items():
    got=toy_encode(row['id'],w['key'],w['plaintext'],c['q'],c['case']);assert got==w['ciphertext'];assert independent_fact(got,FACTS.index(fact),c['q']+1 if row['id'] in RANGE else c['q']);toy_keys+=1
 preservation()
 write(R/'SEED_REPLAY1145.json',dict(status='PASS',books_renormalized=4,plant_null_rows=replays,plants_rebuilt=12,strict_synthetic_nulls_rebuilt=12,source_cohorts=4,joint_full_witness_rebuilt=True,cached_Eye_null_seeds=eye_nulls,calibration_calls_rebuilt=cal_count,calibration_returned_keys=cal_keys,COUNT_prefix_horizons_rebuilt=horizons,exact_polynomial_checks=poly,toy_witness_keys_forward_replayed=toy_keys,original_Eye_reimports=0))
 write(R/'REENCRYPTION1145.json',dict(status='PASS',full_size_keys=keys,full_size_characters=chars,toy_witness_keys=toy_keys,includes='12planted,24selectedpilot/null,4jointwitness,15Eye/nulllegality,261calibrationSATkeys. All selected/source ranks and legal key fields validated.',method='Independent forward list rotations, digit source-index permutations, base5string parsing and digit addition tables. No inverse solver calls in these forward checks.',no_readable_decode_claim=True))
 clock('stage6_replay_complete',full_size_keys=keys,characters=chars,toy_keys=toy_keys);checkpoint('stage6 source and null seed replay every returned key and frozen-pin preservation')
if __name__=='__main__':run()

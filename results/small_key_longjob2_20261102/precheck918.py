from common918 import *
from replay_native917 import Native,ENC,D904,S
checkpoint('stage0_before');t=time.monotonic();pins=[]
for p in read(D917/'PINS.json')['files']:
 path=D917/p['copy'];assert sha(path)==p['sha256'];pins.append(dict(path=str(path.relative_to(ROOT)),sha256=sha(path),bytes=path.stat().st_size))
f=read(D917/'READABILITY_FREEZE.json');assert sha(D917/'READABILITY_V3.md')=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
for name,h in f['source_pins'].items():assert sha(D917/name)==h
for path in [D917/'READABILITY_V3.md',D917/'READABILITY_FREEZE.json',D917/'PINS.json',D917/'common917.py',D917/'replay_native917.py',Path('/Users/vycdev/eyeloop/LONGJOB.md')]+[D917/x for x in f['source_pins']]:
 pins.append(dict(path=str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),sha256=sha(path),bytes=path.stat().st_size))
counts=collections.Counter();decisions=[]
with (D917/'generated/heldout.jsonl').open() as inp:
 for line in inp:
  r=json.loads(line);k=r['kind']
  if r['A']!=27 or k not in ['NATURAL','WORD_SALAD','NUMBERS'] or counts[k]>=64:continue
  ff=features_v3(r['plaintext'],27);a=accepts_v3(ff,RULE,27);assert a==r['accepted'];counts[k]+=1;decisions.append(dict(kind=k,index=r['index'],accepted=a,plaintext_hash=digest(r['plaintext'])))
assert sum(counts.values())==192
q=read(D904/'pilot_sealed_answers/pilot_0_PLANT.json');p=natural(27,SETS[27]['P'][0],904400000);k=ENC.key(random.Random(904400001),27)
assert p=={x:q[x] for x in p} and k==q['key'];cipher=ENC.encode(p['plaintext'],**k);assert cipher==q['ciphertext']
i=read(D904/'pilot_inputs/pilot_0_PLANT.json');expected=read(D904/'pilot_outputs/pilot_0_PLANT.json');n=Native();ls,lr=n.labels(cipher,27);s=n.search(cipher,27,i['fixed'],cap=60,labelset=ls)
keys=['found','best_key','plaintext','score','tested_words','legal_above_both','failed_words','capped','word_prunes','completed_token_checks'];assert all(s[x]==expected[x] for x in keys)
c=load('physical918',S/'checker898.py');assert c.physical(p['plaintext'],k)==cipher and c.physical(cipher,k,True)==p['plaintext']
write(R/'PINS.json',dict(files=pins,A27_rule=RULE,A27_rule_sha256=f['rule_sha256'],base_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),raw_eye_reads=0,private_reads=0))
write(R/'CONTROL.json',dict(label='PASS',rescored_counts=counts,decisions=decisions,replay_native_fields=keys,replay_tested_words=s['tested_words'],physical_roundtrip=True,seconds=time.monotonic()-t))
charge('stage0',time.monotonic()-t);checkpoint('stage0_complete',label='PASS',rescored=192)

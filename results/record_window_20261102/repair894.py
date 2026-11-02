"""Repair round1: enforce the already-declared all-Newton book selector.
Original scientific files remain pinned. Fresh source/null tags and fresh keys.
"""
import run894 as R
from run894 import *
from fast894 import fast_i,fast_k
import runtime894 as RT
verify_freeze();clock('repair1_before')
assert not (D/'CONFIRM_UNTOUCHED.json').exists(),'DO_NOT_OVERWRITE_CONFIRMATION'
# Preserve the entire incomplete build0 attempt, including its fresh key batch.
for name in ['untouched_keys','untouched_packets.jsonl','untouched_sources.jsonl','untouched_rows.jsonl','untouched.log']:
 p=G/name
 if p.exists():p.rename(G/name.replace('untouched','untouched_build0',1))
p=D/'UNTOUCHED_ADAPTER_FREEZE.json'
if p.exists():p.rename(D/'UNTOUCHED_ADAPTER_BUILD0_FREEZE.json')
e=read(D/'INVERSE_EQUIVALENCE.json');assert e['passed']
for name,h in e['pins'].items():assert sha(D/name)==h
assert sha(G/'inverse_fast894.dylib')==e['native_sha']
RT.decodeI=fast_i;RT.decodeK=fast_k
# The previous alternating language picker had no Finnish book. The stated law
# supplies Newton English to ALL positions and indices, including odd indices.
F.book_for=lambda index:F.BOOKS[0]
R.use_books(True)
for i in range(6):
 b=F.book_for(i);assert b['language']=='en'and b['book']=='newton_ms28_english_tablet'
 s=F.generate(SPEC,seed('repair1-reader-precheck',i),i);assert s['language']=='en'and s['A']==27
oldseed=R.seed;R.seed=lambda *tags:oldseed('repair1',*tags)
oldkey=R.key;R.key=lambda trial,A,m:oldkey(trial+100000,A,m)
oldrun=R.subprocess.run
def fresh_keys(args,**kwargs):
 assert args[-2]==str(G/'untouched_keys/jobs.json'),'UNEXPECTED_CHILD'
 jobs=read(args[-2])
 for q in jobs:q['trial']+=100000
 write(args[-2],jobs)
 return oldrun(args,**kwargs)
R.subprocess.run=fresh_keys
write(D/'UNTOUCHED_ADAPTER_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),repair_round=1,pins={n:sha(D/n)for n in ['repair894.py','fast894.py','inverse_fast894.cpp']},inverse_equivalence=sha(D/'INVERSE_EQUIVALENCE.json'),original_freeze=sha(D/'FREEZE.json'),source_seed_namespace='894|repair1|untouched|...',key_trials='894800000..894801023',fix='book_for(index) always returns the single declared Newton English book; no alternating FI lookup',scientific_rules_changed=False,failed_attempt_preserved='generated/untouched_build0*'))
cells={}
for c,st in read(D/'SELECTION.json')['selected'].items():cells.setdefault(st,[]).append(c.rsplit('__',1)[1])
R.run('untouched',cells,1024,untouched=True)

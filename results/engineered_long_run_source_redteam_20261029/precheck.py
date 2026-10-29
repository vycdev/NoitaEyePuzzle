import json,random,pathlib,hashlib,datetime,itertools
from core import *
R=pathlib.Path(__file__).parent
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl')
assert hashlib.sha256(P.read_bytes()).hexdigest()=='5b09b19d5a186161110146529c8820e58c90ce779bd105424292aacb67ac74a3'
plans=[]
for line in P.open():
 q=json.loads(line)
 if q['id']!='TB3' or q.get('control',False):continue
 assert digest(q['pt'])==q['source_hash']
 assert tuple(lcp(a,b) for a,b in itertools.combinations(q['pt'],2))==PREFIX
 plans.append(q)
assert len(plans)==256 and len({q['trial'] for q in plans})==256
r=random.Random(243000001); by={l:sorted([q for q in plans if q['language']==l],key=lambda q:q['trial']) for l in ('en','fi')}
prod={l:r.sample(by[l],16) for l in ('en','fi')}; used={q['trial'] for x in prod.values() for q in x}
pilot={l:r.sample([q for q in by[l] if q['trial'] not in used],4) for l in ('en','fi')}
selection={s:[dict(trial=q['trial'],language=q['language'],source_hash=q['source_hash'],book=q['book']) for pair in zip(*[groups[l] for l in ('en','fi')]) for q in pair] for s,groups in [('production',prod),('pilot',pilot)]}
(R/'SELECTION.json').write_text(json.dumps(selection,indent=2)+'\n')
# The historical saved packet file is used solely for four physical witnesses,
# and no saved score, aggregate or numerical cohort result is inspected here.
p='/Users/vycdev/code/NoitaEyePuzzle-lane4/results/thirteen_run_theory_20261029/generated/pilot_packets.jsonl'
witness=[]
for line in open(p):
 q=json.loads(line)
 if q['id'] not in ('TB3','Q4') or q['control']:continue
 if any(z['id']==q['id'] and z['language']==q['language'] for z in witness):continue
 k=q['key'];legal(k)
 assert [encode(k,w) for w in q['pt']]==q['S']
 assert [decode(k,w) for w in q['S']]==q['pt']
 witness.append(dict(id=q['id'],language=q['language'],uid=q['uid'],chars=sum(map(len,q['pt']))))
 if len(witness)==4:break
assert len(witness)==4
(R/'PRECHECK.json').write_text(json.dumps(dict(status='PASS',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),library_sha256=hashlib.sha256(P.read_bytes()).hexdigest(),source_digests=len(plans),openings=len(plans),saved_witnesses=witness),indent=2)+'\n')
print('source plans and witnesses pass',len(plans),len(witness))

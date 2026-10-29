import hashlib,json,itertools,random,time,pathlib
from core import digest,lcp,PREFIX,source
from detector import detect
R=pathlib.Path(__file__).parent
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl')
assert hashlib.sha256(P.read_bytes()).hexdigest()=='5b09b19d5a186161110146529c8820e58c90ce779bd105424292aacb67ac74a3'
plans=[]
for ordinal,line in enumerate(P.open()):
 q=json.loads(line)
 if q['id']!='TB3' or q.get('control',False):continue
 assert digest(q['pt'])==q['source_hash']
 assert tuple(lcp(a,b) for a,b in itertools.combinations(q['pt'],2))==PREFIX
 A=len(q['key']['read']);assert A==(27 if q['language']=='en' else 30)
 assert all(0<=a<A for w in q['pt'] for a in w)
 
 for law in ('single_fork','two_four_substitutions'):
  changed=source(q,law)
  assert changed[1][:25]==q['pt'][1][:25] and changed[1][98:]==q['pt'][1][98:]
  assert changed[0]==q['pt'][0] and changed[2:]==q['pt'][2:]
  for t in range(25,98):
   expect=(q['pt'][0][t]+(1 if law=='two_four_substitutions' and (25<=t<28 or 32<=t<36) else 0))%A
   assert changed[1][t]==expect
 plans.append((ordinal,q))
assert len(plans)==256 and len({q['trial'] for _,q in plans})==256
sel={};r=random.Random(247000001)
for lang in ('en','fi'):
 arr=[(i,q) for i,q in plans if q['language']==lang]
 sel[lang]=[dict(ordinal=i,trial=q['trial'],source_hash=q['source_hash'],book=q['book']) for i,q in r.sample(arr,20)]
(R/'SELECTION.json').write_text(json.dumps(sel,indent=2)+'\n')
checks=[]; witness=None
for _,q in plans[:8]:
 H=detect(q['S']); actual=sorted(H,key=lambda h:(h['i'],h['j'],h['start'],h['other_start']))
 expected=sorted(q['H'],key=lambda h:(h['i'],h['j'],h['start'],h['other_start']))
 diffs=[(a,b) for a,b in zip(actual,expected) if a!=b]
 checks.append(dict(trial=q['trial'],expected=len(expected),actual=len(actual),differences=len(diffs)))
 if q['trial']==121200003:
  witness=next(h for h in actual if (h['i'],h['j'],h['start'],h['end'],h['other_start'])==(2,7,78,110,31))
  assert witness['literal_equalities']==3 and sum(x==y for x,y in witness['arrows'])==2
 if len(actual)!=len(expected) or diffs:
  (R/'DEVELOPMENT.json').write_text(json.dumps(dict(status='FAIL',checks=checks,first_difference=diffs[:1]),indent=2)+'\n');raise AssertionError('saved packet mismatch')
(R/'DEVELOPMENT.json').write_text(json.dumps(dict(status='PASS',library_count=len(plans),checks=checks,witness=witness),indent=2)+'\n')
print('development packet comparison passes',checks)

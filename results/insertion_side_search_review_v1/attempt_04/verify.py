import json, hashlib, math, collections
from pathlib import Path
ROOT=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
SRC=ROOT/'results/insertion_side_eye_exploration_v1'
OUT=ROOT/'results/insertion_side_search_review_v1/attempt_02'
ALLOWED=['STARTED.json','EXECUTION.json','REPRESENTATION.json','RESULT.json','coefficients.txt','inventory_20.json','inventory_26.json','inventory_30.json']
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
# Freeze actual verifier and input/source pins before computation. Source files are hash-read only.
source=OUT/'verify.py'
source.write_text(Path(__file__).read_text(encoding='utf-8-sig'),encoding='utf-8')
started=json.loads((SRC/'STARTED.json').read_text(encoding='utf-8-sig'))
input_pins={n:sha(SRC/n) for n in ALLOWED}
source_pins={}
for rel,expected in started['pins'].items():
 p=ROOT/Path(rel.replace('\\','/'))
 source_pins[rel]={'expected':expected,'actual':sha(p)}
started_review={'purpose':'Independent reconstruction of saved first-eight repeated-event rank rows and three side-bit menus; no optimizer execution','allowed_inputs':ALLOWED,'input_sha256':input_pins,'source_sha256_hash_only':source_pins,'verifier_sha256':sha(source),'calculation_started_after_freeze':True}
(OUT/'STARTED.json').write_text(json.dumps(started_review,indent=2)+'\n',encoding='utf-8')
(OUT/'EXECUTION.json').write_text(json.dumps({'input_sha256':input_pins,'verifier_sha256':sha(source),'calculation_started_after_freeze':True},indent=2)+'\n',encoding='utf-8')
# Now calculation begins. Re-read frozen input set and reject drift.
assert all(sha(SRC/n)==h for n,h in input_pins.items())
assert sha(source)==started_review['verifier_sha256']
rep=json.loads((SRC/'REPRESENTATION.json').read_text(encoding='utf-8-sig'))
res=json.loads((SRC/'RESULT.json').read_text(encoding='utf-8-sig'))
source_started=json.loads((SRC/'STARTED.json').read_text(encoding='utf-8-sig'))
exec_saved=json.loads((SRC/'EXECUTION.json').read_text(encoding='utf-8-sig'))
assert exec_saved['pins']==source_started['pins']
assert rep['actual_input_sha256']==source_started['expected_input_sha256']==res['actual_input_sha256']
assert all(v['actual']==v['expected'] for v in source_pins.values())
body_rows=rep['body_rows']; labels=rep['side_tag_labels']; assert labels==[x for x in range(83) if x!=66]
# Independently route owners per saved body. Emit a row on every repeated ciphertext event.
rows=[]; event_count=0
for body,cb in body_rows:
 assert len(cb)>0 and cb[0]==66
 owner={x:x for x in labels}; owner[66]=None; last={66:0}; pivot=66
 for t,c in enumerate(cb):
  if t>0:
   if c==pivot:
    a=0; b=[1]*82
   elif c in last:
    S=[owner[x] for x,when in last.items() if x!=pivot and x!=c and when>last[c] and owner[x] is not None]
    o=owner[c]; assert o is not None
    a=1+len(S); b=[1]*82
    for x in S: b[labels.index(x)]-=1
    b[labels.index(o)]-=len(S)+2
   else:
    a=b=None
   if b is not None:
    rows.append((tuple(b),[body,t,c],a)); event_count+=1
  oldpivot=pivot
  owner[oldpivot],owner[c]=owner[c],owner[oldpivot]
  pivot=c; last[c]=t
# Coalesce rows preserving first-seen vertex order and verify full event coverage.
groups={}
for b,e,a in rows:
 if b not in groups: groups[b]=[]
 groups[b].append(e)
vertices=rep['vertices']; assert len(groups)==len(vertices)==406
assert event_count==419
saved={tuple(v['coefficients']):v['events'] for v in vertices}
assert len(saved)==len(vertices)==len(groups)
assert set(saved)==set(groups)
assert all(groups[k]==saved[k] for k in groups)
assert [v for v in groups.values()]==[v['events'] for v in vertices]
# Check coefficient text includes exact same vectors and header.
lines=(SRC/'coefficients.txt').read_text(encoding='utf-8-sig').splitlines()
head=list(map(int,lines[0].split())); assert head==[83,41,406]
assert len(lines)==407
assert [list(map(int,l.split())) for l in lines[1:]]==[v['coefficients'] for v in vertices]
# Constants are independently recomputed with centered coefficients; verify integrality.
constants=[]
for v in vertices:
 b=v['coefficients']; n=82-sum(b); assert n%2==0; constants.append(n//2)
case_checks=[]
for m in (20,26,30):
 inv=json.loads((SRC/f'inventory_{m}.json').read_text(encoding='utf-8-sig'))
 case=next(c for c in res['cases'] if c['inventory']==m)
 bits=inv['side_bits']; assert len(bits)==82 and set(bits)<={0,1} and sum(bits)==41
 ranks=[a+sum(x*y for x,y in zip(v['coefficients'],bits)) for a,v in zip(constants,vertices)]
 assert ranks==case['ranks_by_vertex']
 bins=collections.Counter(ranks); support=len(bins); top_m_coverage=sum(sorted(bins.values(),reverse=True)[:m]); uncovered=406-top_m_coverage
 assert support==case['support']==inv['best_support']
 assert uncovered==case['uncovered_rows']
 assert case['status']=='UNKNOWN_NO_WITNESS_FOUND'
 case_checks.append({'m':m,'seed':case['seed'],'bits':len(bits),'ones':sum(bits),'distinct_rank_support':support,'top_m_covered_rows':top_m_coverage,'uncovered_rows':uncovered,'status':case['status'],'ranks_match_saved':True})
result={'status':'PASS','input_pins_verified':True,'source_and_executable_pins_verified_hash_only':True,'body_count':len(body_rows),'body_event_lengths':[len(x[1]) for x in body_rows],'variable_labels':len(labels),'repeated_event_rows_reconstructed':event_count,'distinct_coefficient_rows_reconstructed':len(groups),'saved_vertex_coefficients_and_event_coverage_match':True,'coefficients_txt_matches':True,'cases':case_checks,'conclusion':'All three saved k=41 forward-only heuristic menus remain UNKNOWN; none covers all repeated-event rows within its m rank bins. This is not an exclusion or proof that no palette exists at m=20,26,30.'}
with (OUT/'RESULT.json').open('x',encoding='utf-8') as f: json.dump(result,f,indent=2); f.write('\n')


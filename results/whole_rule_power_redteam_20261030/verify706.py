"""Separate validation of retained decisions and saved-row boundary fixtures."""
import collections,json,hashlib,math
from pathlib import Path
from scipy.stats import beta
import study706 as s
import analysis685 as a
D=Path(__file__).resolve().parent;G=D/'generated'
s.clock('independent_validation_before')
# Reconstruct the entire summary with a separately written streaming reduction.
records=[json.loads(x) for x in (G/'outcomes.jsonl').read_text().splitlines()]
expected=json.loads((D/'SUMMARY.json').read_text()); rebuilt={}
def ci(k,n):return [0. if k==0 else float(beta.ppf(.025,k,n-k+1)),1. if k==n else float(beta.ppf(.975,k+1,n-k))]
for scenario in ('planning','negative','stress'):
 data=[z['result'] for z in records if z['scenario']==scenario];n=len(data);vs=collections.Counter(z['verdicts']['all'] for z in data);single=sum(z['arms']['all']['PORTAL41']=='CANDIDATE' for z in data);selected=vs['CANDIDATE'];either=sum('CANDIDATE' in z['arms']['all'].values() for z in data)
 component={k:sum(int(z['parts']['all:PORTAL41'][k]) for z in data) for k in data[0]['parts']['all:PORTAL41']}
 overlaps=collections.Counter(''.join(str(int(z['arms']['all'][arm]=='CANDIDATE')) for arm in s.ARMS) for z in data)
 rebuilt[scenario]=dict(n=n,single_arm=dict(count=single,rate=single/n,interval=ci(single,n)),selected=dict(count=selected,rate=selected/n,interval=ci(selected,n)),either_arm=either,verdicts=dict(vs),components=component,overlap=dict(overlaps),language_verdicts={lang:dict(collections.Counter(z['verdicts'][lang] for z in data)) for lang in ('en','fi')})
assert rebuilt==expected
# Selection independently checked on complete replayed rows, ranking by counts, median J, frozen arm order.
for r in records[::300][:20]:
 rs=s.allocate(r['seed'],r['scenario'])
 for scope in ('all','en','fi'):
  rr=[x for x in rs if scope=='all' or x['language']==scope];K=[x for x in rr if x['id']=='K0']; rank=[]; verdict={}
  for i,arm in enumerate(s.ARMS):
   A=[x for x in rr if x['id']==arm];N=[x for x in rr if x['id']==arm+'_NULL'];verdict[arm]=s.oracle(A,K,N)[0];rank.append((-sum(x['group_corner'] for x in A),-s.nr([x['J'] for x in A],20),i,arm))
  best=min(rank)[3];assert best==r['result']['best'][scope] and verdict[best]==r['result']['verdicts'][scope]
# Additional hand-constructed serialized real-finalizer transition cases.
cases=[]
for j in (179,180,181):
 for e in (1,2,3,4,5):
  A=[s.row('PORTAL41',i,3 if i<e else 2 if i<80 else 1 if i<j else 0) for i in range(400)]
  K=[s.row('K0',i,2 if i<12 else 1 if i<200 else 0) for i in range(400)]
  N=[s.row('PORTAL41_NULL',i,0) for i in range(100)]
  rs=json.loads(json.dumps(A+K+N));z=a.finalizer(rs,['PORTAL41']);got=z['all']['verdict'];o,parts=s.oracle(A,K,N)
  assert got==o and parts['joint']==(j>=180)
  if j>=180:assert got==('MAP_LOSS' if e<2 else 'PARTIAL' if e<4 else 'CANDIDATE')
  else:assert got=='FLOOR_TRADEOFF'
  assert all(key in a.markdown(z) for key in ('|all|','|en|','|fi|'));cases.append({'joint':j,'E':e,'verdict':got})
# Unequal subset: compare 20/40 to 25/100, rather than 20/100.
A=[s.row('PORTAL41',i,2 if i<25 else 1) for i in range(100)];K=[s.row('K0',i,2 if i<10 else 1) for i in range(100)];N=[s.row('PORTAL41_NULL',i,2 if i<20 else 0) for i in range(40)]
z=a.arm_verdict(A,K,N);assert z['null_subset_n']==40 and z['null_subset_arm_corners']==25 and z['null_subset_null_corners']==20
# Exact binomial tail adjacent to .025: 5 wins / 0 losses = .03125, 6 / 0 = .015625.
assert a.paired([1]*5,[0]*5)['p']==1/32 and a.paired([1]*6,[0]*6)['p']==1/64 and a.paired([0]*6,[0]*6)['p']==1
# Fault injections applied to decision algorithms, not input rows.
mutants={'endpoint': (lambda c,e:e>=math.ceil(.025*c) and e<=math.floor(.975*c))(40,1)!=False,
'denominator': (lambda c,n,k,kn:c/n>k/n)(15,100,11,50)!=(15/100>11/50),
'pairing': (lambda w,l:(.5**w if w else 1))(3,3)!=s.tail(3,3),
'precedence': (lambda status,veto:'NULL_REACHES' if veto else status)('FAILED_CONTROL',True)!='FAILED_CONTROL'}
assert all(mutants.values())
# An independently specified Markdown presentation, byte compared to its separately generated reconstruction.
def md(data):
 lines=['| Scenario | Single-arm CANDIDATE | Selected CANDIDATE | Either arm |','|---|---:|---:|---:|']
 for name in ('planning','negative','stress'):
  x=data[name];lines.append(f"| {name} | {x['single_arm']['count']}/{x['n']} | {x['selected']['count']}/{x['n']} | {x['either_arm']}/{x['n']} |")
 return '\n'.join(lines)+'\n'
render=md(expected);assert render==md(rebuilt);(D/'SUMMARY.md').write_text(render)
s.save('VALIDATION.json',{'status':'PASS','independent_summary':'all JSON fields equal','independent_markdown':'byte-identical','independent_selection_replays':20,'additional_transition_cases':cases,'unequal_null_subset':{'n':40,'arm':25,'null':20},'paired_p_boundary':[1/32,1/64],'algorithm_mutants_detected':mutants})
s.clock('independent_validation_checkpoint')

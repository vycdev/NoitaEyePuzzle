import copy,json,os,time
from instrument693 import *
from analysis693 import *
from bootstrap693 import sample_matrices,intervals
from check_full693 import independent_tables,check_vectors

def rec(t,a,fail=0,q=True,eligible=True,lang='en',book=1):
 return dict(trial=t,id=a,language=lang,book=book,source_hash='x'+str(t),q=q,eligible=eligible,fail=fail,reasons=[] if eligible else ['unknown_closure'])
# Each of the 10 classes has one all-pass, eight single failures and one multi failure.
rows=[rec(t,a,0 if t==0 else (1<<(t-1) if t<=8 else 3)) for t in range(10) for a in ARMS]
expected=[dict(trial=r['trial'],id=r['id']) for r in rows]
z=tables(rows,expected)
assert z==independent_tables(rows);assert check_vectors(rows)
for a in ARMS:
 c=z['cells']['all'][a];assert (c['allocated'],c['eligible'],c['Q'],c['C'],c['E'],c['Q_and_not_C_eligible'])==(10,10,10,1,1,9)
 assert list(c['new_E'].values())==[1]*8 and list(c['new_C'].values())==[1]*8
 for i in range(8):assert c['Q_failure_patterns'][f'{1<<i:08b}']==1
for a in ARMS[1:]:
 for v in z['paired']['all'][a].values():assert (v['00'],v['01'],v['10'],v['11'],v['undefined'],v['difference']) in [(9,0,0,1,0,0),(8,0,0,2,0,0)]
assert z['cells']['fi']['K0']['allocated']==0 and z['cells']['fi']['K0']['recovered_fraction']['s2'] is None
falsecopy=[dict(r,q=False) for r in rows];assert all(x['E']==0 and sum(x['new_E'].values())==0 for x in tables(falsecopy)['cells']['all'].values())
for damaged in (rows[:-1],rows+[rows[0]], [dict(r,id=('R_6_3' if r['id']=='K0' else 'K0' if r['id']=='R_6_3' else r['id'])) if r['trial']==0 else r for r in rows]):
 try:
  consume(damaged,expected)
 except ValueError:pass
 else:raise AssertionError('identity mutant survived')
# Same correct fixture passed through actual wrong-role consumer: R63 replaced by a different arm.
mutant=copy.deepcopy(rows);[r.update(fail=0) for r in mutant if r['id']=='R_8_0'];base=tables(mutant,expected)
wrong=[dict(r,id=('R_6_3' if r['id']=='R_8_0' else 'R_8_0' if r['id']=='R_6_3' else r['id'])) for r in mutant]
assert tables(wrong)['paired']['all']['R_6_3']!=base['paired']['all']['R_6_3']
# Deterministic no-effect resampling; each block identical, so every interval is degenerate.
same=[rec(t,a) for t in range(8) for a in ARMS];start=time.monotonic();boot=intervals(sample_matrices(same));assert boot['all']['arms']['K0']['E_count']=={'lo':8.0,'hi':8.0,'defined':2000};assert boot['all']['paired']['R_6_3']['E']['difference']=={'lo':0.0,'hi':0.0,'defined':2000}
assert boot['fi']['arms']['K0']['recovered_fraction_s2']['defined']==0
encoded=json.dumps(z,sort_keys=True);assert json.loads(encoded)==z
assert render(z).startswith('| Scope | Arm | Allocated')
print(json.dumps({'status':'PASS','patterns':10,'arms':5,'q_false':50,'paired_roles':4,'same_trial_swap':'rejected against ordered authenticated identities','mutant_wrong_role':'detected by actual paired consumer','resamples':2000,'seconds':time.monotonic()-start}))
# Actual serialized allocation-sized consumer; integer counts derived directly from job identities.
jobs=json.load(open('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/generated/main/jobs.json'))
trials=list(dict.fromkeys(j['trial'] for j in jobs));index={t:i for i,t in enumerate(trials)}
full=[rec(j['trial'],j['id'],0 if index[j['trial']]%10==0 else (1<<(index[j['trial']]%10-1) if index[j['trial']]%10<=8 else 3),q=index[j['trial']]%20<10,lang='en' if j['trial']%2 else 'fi',book=j['trial']%9) for j in jobs]
full=json.loads(json.dumps(full));z=tables(full,jobs)
for arm in ARMS:
 js=[j for j in jobs if j['id']==arm];n0=sum(index[j['trial']]%20==0 for j in js)
 c=z['cells']['all'][arm];assert c['E']==n0
 for i,g in enumerate(GATES):assert c['new_E'][g]==sum(index[j['trial']]%20==i+1 for j in js)
for a in ARMS[1:]:
 for p in z['paired']['all'][a].values():assert p['01']==p['10']==0
assert z==independent_tables(full);assert check_vectors(full)
print(json.dumps({'full_serialized_allocation':len(full),'independent_tables':'PASS','single_gate_expected_counts':'PASS','same_role_pairs':'zero differences'}))
from check_full693 import independent_resamples,independent_intervals,independent_render
import numpy as np
m=sample_matrices(same);n=independent_resamples(same)
assert all(np.array_equal(m[k],n[k]) for k in m)
assert intervals(m)==independent_intervals(n)
assert render(z)==independent_render(independent_tables(full))
print(json.dumps({'bootstrap_independent_reconstruction':'PASS','markdown_independent_render':'PASS','rounding':'8 decimal places; nearest-rank 2.5% and 97.5%'}))
# Denominator and exclusion/undefined distinction on the actual table and bootstrap consumers.
fixture=[rec(90,'K0'),rec(91,'K0',fail=1),rec(92,'K0',fail=1,eligible=False),rec(93,'K0',fail=1,eligible=False)]
fixture[2]['reasons']=['doubles'];fixture[3]['reasons']=['unknown_closure']
c=tables(fixture)['cells']['all']['K0'];assert (c['Q'],c['E'],c['Q_and_not_C'],c['Q_and_not_C_eligible'],c['ineligible'],c['undefined'],c['Q_pattern_undefined'])==(4,1,3,1,2,1,1)
assert c['new_E']['s2']==1 and c['recovered_fraction']['s2']==1/3 and c['eligible_recovered_fraction']['s2']==1
assert c['Q_failure_patterns']['00000001']==2 and c['Q_eligible_failure_patterns']['00000001']==1
assert tables(fixture)==independent_tables(fixture)
m=sample_matrices(fixture);n=independent_resamples(fixture);assert all(np.array_equal(m[k],n[k]) for k in m) and intervals(m)==independent_intervals(n)
print(json.dumps({'reporting_repair_controls':'PASS','Q_not_C':3,'eligible_Q_not_C':1,'excluded':2,'undefined':1,'gain':1}))
# Real alternate consumer implementations operate on the same correct fixture, not altered input.
roles=[rec(100,a,0 if a=='R_8_0' else 1) for a in ARMS]
blocks=list(consume(roles).values())
def mutant_wrong_role_consumer(blocks,requested):
 selected='R_8_0' if requested=='R_6_3' else requested
 return pair(blocks,selected)
correct=pair(blocks,'R_6_3');wrong=mutant_wrong_role_consumer(blocks,'R_6_3')
assert (correct['E']['00'],correct['E']['01'],correct['E']['10'],correct['E']['11'])==(1,0,0,0)
assert (wrong['E']['00'],wrong['E']['01'],wrong['E']['10'],wrong['E']['11'])==(0,1,0,0)
def mutant_wrong_fraction_consumer(rows):
 c=cell(rows);return c['new_E']['s2']/c['Q'] if c['Q'] else None
assert cell(fixture)['recovered_fraction']['s2']==1/3 and mutant_wrong_fraction_consumer(fixture)==1/4
# Full-size graphs exactly at and just outside each joint boundary.
def graph_for_sizes(sizes):
 out=[];p=0
 for n in sizes:
  out.extend((p+i,p+i+1) for i in range(n-1));p+=n
 return out
edges0=graph_for_sizes([4]*30+[3]*81);assert uf(1027,edges0)==bfs(1027,edges0)==T
variants=[(edges0[:-1],(362,111,251)),(edges0+[(0,4)],(363,110,253)),([e for e in edges0 if e!=(1,2)],(363,112,251))]
for es,answer in variants:
 assert uf(1027,es)==bfs(1027,es)==answer
 assert not all(a>=b for a,b in zip(answer,T))
print(json.dumps({'actual_wrong_role_consumer':'detected on unmodified fixture','actual_wrong_denominator_consumer':'detected on unmodified fixture','graph_Q_boundaries':'PASS'}))

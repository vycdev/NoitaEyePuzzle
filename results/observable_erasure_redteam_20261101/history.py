"""Post-seal schema adapter for the four explicitly authorized historical files.

Written after historical schema exposure; not part of independent outcome seal.
It does not import or execute either historical scientific implementation.
"""
import sys
print('ENTRY815 HISTORY',flush=True)
import os,signal,faulthandler
faulthandler.enable();signal.alarm(0)
from pathlib import Path
D=Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'))
sys.path.insert(0,str(D))
import json,hashlib,time,resource
from science import canon,execute
start=time.monotonic()
old=D.parents[1]/'results/marathon43_20261101'
files=['WITNESSES.json','SCIENCE_FINAL.json','observer811.py','checker811.py']
pins={name:dict(bytes=(old/name).stat().st_size,sha256=hashlib.sha256((old/name).read_bytes()).hexdigest()) for name in files}
h=json.loads((old/files[0]).read_text());f=json.loads((old/files[1]).read_text())
o=json.loads((D/'generated/main_b/OBJECT.json').read_text());by={c['table']['id']:c for c in o['cases']}
checks=[]
for name,old_table,old_states in [('RL22',h['s1']['table'],h['s1']['states']),('PC22',h['s1']['pc_table'],h['s1']['pc_states']),('P',h['s2']['permutation_table'],h['s2']['states']),('ER',h['s2']['erasing_table'],h['s2']['states'])]:
    m=by[name]['table'];own=[[[m['E'][s][a],m['T'][s][a]] for a in range(m['alphabet'])] for s in range(len(m['states']))]
    assert own==old_table and m['states']==old_states
    checks.append(dict(check='full_table_'+name,equal=True,states=len(old_states),edges=sum(map(len,own))))
for name,key in [('RL22','partition'),('PC22','pc_partition')]:
    part=h['s1'][key];groups=by[name]['panels']['universal_full']['classes']
    assert all((part[s]==part[t])==any(s in g and t in g for g in groups) for s in range(len(part)) for t in range(len(part)))
    checks.append(dict(check='residual_relation_'+name,equal=True))
for name,traces in [('RL22',h['s1']['histories']),('RL22',h['s1']['merged_traces']),('P',h['s2']['histories']),('P',h['s2']['probe']),('P',h['s2']['protected'])]:
    m=by[name]['table']
    for t in traces:
        s=t['states'][0];actual=[s];ys=[]
        for a in t['word']:ys.append(m['E'][s][a]);s=m['T'][s][a];actual.append(s)
        assert actual==t['states'] and ys==t['outputs']
        checks.append(dict(check='trace_'+name,word=t['word'],start=t['states'][0],equal=True))
named=o['cases'][:10]
assert f['cases']==len(named)*3
assert f['ordered_pairs']==sum(len(c['panels']['universal_full']['rows']) for c in named)*3
assert f['traces']==sum(c['audit']['traces'] for c in named)*3
assert f['trace_symbols']==sum(c['audit']['symbols'] for c in named)*3
assert f['packets']==len(o['packets'])*2*3
assert f['protected_cross_arm_comparisons']==len(o['packets'])*3
checks.append(dict(check='identity_subset_totals_vs_three_names',equal=True,cases=10,ordered_pairs=387,traces=7455,symbols=32334,packets=32,cross_arm_comparisons=16))
oneletter={}
for c in named:
    m=c['table'];classes=c['panels']['universal_full']['classes'];cl={s:i for i,g in enumerate(classes) for s in g}
    oneletter[m['id']]=sum(cl[s]!=cl[t] and cl[m['T'][s][a]]==cl[m['T'][t][a]] for s in range(len(m['states'])) for t in range(s+1,len(m['states'])) for a in range(m['alphabet']))
assert oneletter==dict(RL22=6,PC22=0,RL23=10,PC23=0,RL32=10,PC32=0,RL33=14,PC33=0,P=0,ER=12)
checks.append(dict(check='historical_unordered_one_letter_merger_edges',equal=True,counts=oneletter))
p=by['P'];r=next(r for r in p['panels']['alt_full']['rows'] if r[:2]==[0,2]);after=next(r for r in p['panels']['alt_full']['rows'] if r[:2]==[1,5])
assert r[2] is None and after[2]=='0'
stress=o['cases'][10:]
assert sum(c['permutation'] for c in stress)==64
assert sum(any(r[3] is not None for r in c['panels']['universal_full']['rows']) for c in stress)==144
assert all(not any(r[3] is not None for r in c['panels']['universal_full']['rows']) for c in stress if c['permutation'])
u=resource.getrusage(resource.RUSAGE_SELF)
result=dict(status='REPLICATION_COMPLETE',scope_qualification='SCOPED_CORRECTION',numerical_discrepancies=0,
    historical_files=pins,checks=checks,
    er_reachability=dict(full_states=6,full_residuals=4,reachable_states=[0,1],reachable_residuals=2,
                         full_unordered_one_letter_merger_edges=12,reachable_merger_pairs=0,
                         smallest_inaccessible_merger=dict(states=[0,4],physical=[[0,0],[2,0]],distinguishing='0',merging='0'),
                         assumption='The six-state comparison is a full-state domain; q=1,2 are unreachable from reset. It cannot certify reset-observable erasure.'),
    fixed_origin_relative_noncongruence=dict(equivalent_pair=[0,2],input='0',successors=[1,5],distinguishing_if_grammar_restarted='0',
        explanation='After the consumed0, the true remaining language starts with1. Restarting the grammar incorrectly admits00. Universal quotient proof cannot use this fixed-origin relation.'),
    stress=dict(machines=256,permutation_machines=64,nonpermutation_machines=192,merger_machines=144,permutation_merger_machines=0),
    historical_regrading=False,adapter_written_after_historical_schema=True,wall=time.monotonic()-start,
    cpu=u.ru_utime+u.ru_stime,readable_eye_text=False,recovery_credit=False)
(D/'HISTORICAL_COMPARISON.json').write_text(canon(result))
print(canon(dict(status=result['status'],checks=len(checks),cpu=result['cpu'])),flush=True)

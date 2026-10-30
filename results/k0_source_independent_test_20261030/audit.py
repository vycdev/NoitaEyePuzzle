"""Post-stop audit. Does not draw new groups or open any Eye input."""
import collections
import itertools
import json
import math
import os
from common import *

def independent_scores(S):
    distinct=[]
    for face in S[0]:
        if face not in distinct:distinct.append(face)
        if len(distinct)==3:break
    x,y,z=distinct
    permutation=tuple(sorted(range(3),key=lambda i:distinct[i]))
    orders=sorted(itertools.permutations(range(3)))
    return [x,int(x<y),orders.index(permutation)]

def quantile(x,p):
    s=sorted(x);index=p*(len(s)-1);lo=math.floor(index);hi=math.ceil(index)
    return s[lo]+(index-lo)*(s[hi]-s[lo])

def main():
    clock('post-stop audit before')
    priority={}
    try:priority={'requested_own_nice':10,'result':os.nice(10)}
    except OSError as e:priority={'requested_own_nice':10,'denied':str(e)}
    pins=json.loads((O/'PILOT_SEAL.json').read_text())['files']
    for q in pins:assert pin(ROOT/q['path'])==q
    inputs=json.loads((O/'INPUTS.json').read_text())['files']
    for q in inputs:assert pin(ROOT/q['path'])==q
    results=json.loads((O/'PILOT.json').read_text());assert results['verdict']=='UNPOWERED' and results['selected']==[] and results['Eye_read'] is False
    calibration=[];evaluation=[];trials=set();family_counts=collections.Counter();book_counts=collections.Counter();rechecked=0
    for phase,rows in [('calibration',calibration),('evaluation',evaluation)]:
        expected=json.loads((G/(phase+'_scores.json')).read_text())
        packets=[]
        with (G/(phase+'_packets.jsonl')).open() as f:
            for line in f:
                q=json.loads(line);v=independent_scores(q['S']);rows.append(v);packets.append(q)
                assert q['trial']>=379000000 and q['trial'] not in trials;trials.add(q['trial'])
                family_counts[phase+':'+q['family']]+=1
                if q['source']=='heavy':book_counts[phase+':TC'+str(q['prior'])+':'+('en' if q['trial']%9<3 else 'fi')]+=1
                assert v==expected[len(rows)-1]['values'];rechecked+=1
        assert len(rows)==len(expected)
        io=json.loads((G/(phase+'_packets.jsonl.IO.json')).read_text())['files']
        assert all(Path(p).resolve().is_relative_to(ROOT) for p in io)
        assert not any('/data/derived/messages.json' in p or '/scratch/' in p for p in io)
    regions=[];ideal_rejection=[]
    for j,support in enumerate([range(83),range(2),range(6)]):
        region=[quantile([v[j] for v in calibration],p) for p in (.025,.975)]
        assert all(abs(x-y)<1e-12 for x,y in zip(region,results['candidates'][j]['region']))
        regions.append(region);ideal_rejection.append(sum(v<region[0] or v>region[1] for v in support)/len(support))
    # Verify reused factory extraction: only path adaptations, no source-law edits.
    original=(ROOT/'results/marathon18_late_resync_20261029/source.cjs').read_text()
    adapted=original.replace("require('./tc109.cjs')", "require(ROOT+'/results/marathon18_late_resync_20261029/tc109.cjs')").replace("require('/Users/vycdev/code/NoitaEyePuzzle/scripts/b_decomposition_20261029.cjs')", "require(ROOT+'/scripts/b_decomposition_20261029.cjs')")
    assert adapted==(O/'source_271.cjs').read_text()
    # The actual frozen decision is completely reproduced from closed score files.
    from pilot import finish
    ca=json.loads((G/'calibration_scores.json').read_text());ev=json.loads((G/'evaluation_scores.json').read_text())
    assert finish(ca,ev)==results
    save('FINAL_AUDIT.json',dict(status='PASS',own_process_priority_audit_only=priority,pilot_scientific_priority='default; no other-process scheduling changes',sealed_files_unchanged=len(pins),historical_runtime_inputs_unchanged=len(inputs),independently_rescored_packets=rechecked,family_counts=dict(family_counts),heavy_source_balance=dict(book_counts),unique_trials=len(trials),ideal_conditional_rejection_probabilities=ideal_rejection,source_copy_only_path_adaptations=True,full_finalizer_reproduction=True,no_stage3_draw=True,no_Eye_access=True))
    clock('post-stop audit checkpoint')

if __name__=='__main__':main()

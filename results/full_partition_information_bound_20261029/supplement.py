"""Post-census descriptive tables, capacity bounds, entropy cross-check and manifest.

No prior, observation, target or main-enumeration rule is changed here.
"""
import collections
import hashlib
import itertools
import json
import math
from fractions import Fraction

from census import ROOT, clock, save


def rgs(length, prefix=(0,)):
    if len(prefix)==length:
        yield prefix
    else:
        for v in range(min(5, max(prefix)+2)):
            yield from rgs(length,prefix+(v,))


def run():
    clock('supplement_before')
    s=json.loads((ROOT/'SUMMARY.json').read_text()); total=s['mass_denominator']
    restricted=[q for q in rgs(8) if q[0]==q[4] and q[1]!=q[5]
                and all(q[i]!=q[i+1] for i in (0,1,2,4,5,6))]
    full=s['observations']['Q']['cells']
    assert {tuple(r['observation']) for r in full} <= set(restricted)
    fibers=collections.Counter(); r_fibers=collections.Counter(); by_r=collections.Counter()
    for row in full:
        q=row['observation'];m=(1,int(q[2]==q[6]),int(q[3]==q[7]))
        fibers[m]+=1;r_fibers[(1,sum(m[1:]))]+=1
        by_r[max(q)+1]+=row['mass_numerator']
    # Recompute entropy using H(Y)=log2(D)-sum n log2(n)/D.
    # Compute H(Y,X) and H(X|Y)=H(X,Y)-H(Y), unlike the primary per-cell sum.
    checks={}; collision_hist={}
    for mode,row in s['observations'].items():
        h=math.log2(total)-math.fsum(c['mass_numerator']*math.log2(c['mass_numerator']) for c in row['cells'])/total
        joint=[v for c in row['cells'] for v in c['plaintext_numerators'].values()]
        hj=math.log2(total)-math.fsum(v*math.log2(v) for v in joint)/total
        hp=hj-h
        assert abs(h-row['entropy_bits'])<1e-12
        assert abs(hp-row['targets']['plaintext']['conditional_entropy_bits'])<1e-12
        collision_hist[mode]=dict(sorted(collections.Counter(c['posterior_support'] for c in row['cells']).items()))
        checks[mode]={'H_observation_bits':h,'H_plaintext_and_observation_bits':hj,'H_plaintext_given_observation_bits':hp}
    model=json.loads((ROOT/'generated/MODEL.json').read_text())
    # Exact class mass is summed over both names; no maximization over physical keys.
    assert len(model['sources'])==64 and len(model['plaintext_classes'])==32
    q=s['observations']['Q']['targets']['plaintext']['bayes_success']
    m=s['observations']['M']['targets']['plaintext']['bayes_success']
    diff=Fraction(q['numerator'],q['denominator'])-Fraction(m['numerator'],m['denominator'])
    save('BOUNDS_AND_COLLISIONS.json',{'descriptive_supplement_after_frozen_census':True,
        'restricted_partition_count':len(restricted),'restricted_partition_log2_upper_bits':math.log2(len(restricted)),
        'constraints':'N<=5 blocks; Q0=Q4; Q1!=Q5; within-body adjacent inequalities; no model-specific action constraints',
        'realized_partition_support':len(full),'realized_log2_support_upper_bits':math.log2(len(full)),
        'Q_fiber_sizes_over_M':{'/'.join(map(str,k)):v for k,v in sorted(fibers.items())},
        'Q_fiber_sizes_over_R':{'/'.join(map(str,k)):v for k,v in sorted(r_fibers.items())},
        'loss_information_upper_bound_bits':s['extra_observation_entropy_bits']['Q_over_M'],
        'maximum_fiber_log2_upper_bits':math.log2(max(fibers.values())),
        'distinct_labels_distribution_mass':dict(sorted(by_r.items())),
        'plaintext_collision_classes_observation_histogram':collision_hist,
        'Bayes_Q_minus_M':{'numerator':diff.numerator,'denominator':diff.denominator,'decimal':float(diff)},
        'independent_entropy_identity_checks':checks,
        'all_136_full_observations_have_multiple_plaintext_classes':all(c['posterior_support']>1 for c in full),
        'constant_negative_control_information_bits':0,
        'zero_prior_controls_mass':0})
    # Pin only exact allowlisted historical scientific inputs; never generated keys/answers.
    inputs=[
        'notes/EQUIVALENCE_CLASS_CRIB_SOLVER_20261029.md',
        'notes/SOFT_PRIOR_CRIB_SOLVER_20261029.md',
        'notes/DIFFERENTIAL_CRIB_SOLVER_20261029.md',
        'notes/DIFFERENTIAL_REJOIN_20261029.md',
        'notes/DIFFERENTIAL_INFORMATION_REDTEAM_20261029.md',
        'results/equivalence_class_crib_solver_20261029/CLASS_CALIBRATION.json',
        'results/equivalence_class_crib_solver_20261029/FINITE_GAPS.csv',
        'results/differential_crib_solver_20261029/model.py',
        'results/differential_rejoin_20261029/PROTOCOL.json',
        'results/differential_rejoin_20261029/TINY.json',
        'results/differential_information_redteam_20261029/PROTOCOL.json',
        'results/differential_information_redteam_20261029/COMPARISONS.json',
        'results/known_text_deck_rung_20261029/LAW.md',
        'results/known_text_deck_rung_20261029/INFORMATION.json']
    repo=ROOT.parents[1]
    save('PROVENANCE.json',{'historical_scientific_inputs':[{'path':name,'bytes':(repo/name).stat().st_size,
        'sha256':hashlib.sha256((repo/name).read_bytes()).hexdigest()} for name in inputs],
        'no_generated_historical_answers_or_keys_read':True,
        'input_review_deviations':[
            'Initial filename-only rg --files results discovery was broader than the exact-path rule; no scratch/private/raw/truth content was opened or hashed.',
            'The step170 common.py path/clock utility and PROTOCOL.json were read while locating the permitted step142 model; no generated packet, key or answer was opened. This utility was not imported or used for inference.',
            'A lookup of nonexistent soft-prior CALIBRATION_V2.json and the unavailable python alias failed without computation; subsequent commands use the explicit venv interpreter.'],
        'shared_ledgers_read_only':True,'other_clones_written':False,'subagents':0,
        'external_downloads_or_installs':0,'recovery_or_gate_runs':0,'worker_processes_max':1})
    freeze=json.loads((ROOT/'FREEZE.json').read_text())
    assert all(hashlib.sha256((ROOT/f['path']).read_bytes()).hexdigest()==f['sha256'] for f in freeze['files'])
    save('FREEZE_RECHECK.json',{'status':'PASS','frozen_files_unchanged':len(freeze['files']),
        'supplement':'Post-census reporting only; no finite prior or observation changed.'})
    save('SUPPLEMENT_CHECKPOINT.json',clock('supplement_checkpoint'))
    print(json.dumps({'restricted_partition_count':len(restricted),'fibers':{str(k):v for k,v in fibers.items()},
                      'collision_histograms':collision_hist,'frozen_files':'PASS'}))


def manifest():
    rows=[]
    for p in sorted((ROOT/'generated').rglob('*')):
        if p.is_file():rows.append({'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,
                                    'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    save('GENERATED_MANIFEST.json',{'files':rows,'file_count':len(rows),'total_bytes':sum(r['bytes'] for r in rows),
                                  'scope':'task-local synthetic outputs only; no historical answer/key artifacts'})


if __name__=='__main__':
    run();manifest()

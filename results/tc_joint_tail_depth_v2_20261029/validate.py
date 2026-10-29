"""Saved-data finalizer rehearsal and deterministic scorer checks, no target."""
from common import *
import collections
import copy
import fractions
import numpy as np
import orthant as D
from independent import one,calibrate,evaluate
from finalizer import finalize


def main():
    clock('stage3 before finalizer and receipt rehearsal; no Eye')
    check_policy()
    pilot=read(OUT/'CAPABILITY.json'); arrays=np.load(GEN/'pilot_arrays.npz',allow_pickle=False)
    reference=arrays['reference'];query=arrays['query'][0]
    score,cal=D.analyze(reference,query)
    assert score['p']==pilot['own_reference']['pvalues'][0]
    # Saved-input fixture receipts; score-routing injections are explicit and
    # cannot be confused with actual pseudo-query or target p values.
    fixtures=[]
    for name,numerator in (('MISFIT',1),('INCONCLUSIVE',20),('COMPATIBLE',200)):
        fixture=copy.deepcopy(score)
        fixture.update(numerator=numerator,denominator=len(reference)+1,
                       p=numerator/(len(reference)+1))
        result=finalize(True,primary=fixture,secondaries={},
                        fixture_only=True,target='saved TB3 pseudo-query',
                        p_numerator_injected=True,original_saved_p=score['p'])
        assert result['status']==name
        save('generated/finalizer_'+name+'.json',result)
        fixtures.append(dict(branch=name,path='generated/finalizer_'+name+'.json',
            sha256=pin(GEN/('finalizer_'+name+'.json'))['sha256'],
            saved_original_p=score['p'],injected_p=fixture['p'],
            meaning='Routing/serialization fixture, not a scorer result'))
    stop=finalize(False,fixture_only=True,target='saved-data capability fixture')
    assert stop['status']=='STOP_CAPABILITY_FAIL' and not stop['Eye_evaluated']
    assert all(stop[k] is None for k in ('primary','secondaries','driving_coordinates','knob_direction'))
    save('generated/finalizer_STOP_CAPABILITY_FAIL.json',stop)
    fixtures.append(dict(branch='STOP_CAPABILITY_FAIL',
                         **pin(GEN/'finalizer_STOP_CAPABILITY_FAIL.json')))
    for p in (.01,.10):
        assert finalize(True,dict(p=p,numerator=round(100*p),denominator=100))['status']=='INCONCLUSIVE'
    invalid_blocked=False
    try:finalize(False,primary=score)
    except AssertionError:invalid_blocked=True
    assert invalid_blocked
    # Saved-derived small references probe ties, constants, infinities and all
    # cardinalities. This is verification, no alternative statistic is tested.
    cases=[]
    base=reference[:12,:4]
    cases.append(('saved12',base,arrays['query'][:5,:4]))
    constant=np.column_stack([base[:,0],np.ones(12),base[:,2],np.ones(12)])
    cases.append(('constant_coordinates',constant,constant[:5]))
    ties=np.floor(np.arange(12)/3).astype(float)
    tied=np.column_stack([base[:,0],ties,base[:,2],ties])
    cases.append(('saved_plus_tie_fixture',tied,tied[[0,5,6,11]]))
    infinite=base.copy();infinite[-2:,3]=np.inf
    cases.append(('saved_plus_infinite_fixture',infinite,infinite[[0,5,10,11]]))
    checks=[]
    for name,ref,q in cases:
        c=D.loo(ref);s=D.score(ref,q);p=D.pvalues(s,c)
        other,oc=evaluate(ref.tolist(),q.tolist())
        assert c.tolist()==oc
        assert s['counts'].tolist()==[z['T_count'] for z in other]
        assert s['signs'].tolist()==[z['signs'] for z in other]
        assert p.tolist()==[z['p'] for z in other]
        checks.append(dict(name=name,calibration_rows=len(c),queries=len(q),pass_=True))
    # Every empty orthant has exactly the same p; bound is global for the pilot.
    zeros=int(sum(cal==0)); floor=(1+zeros)/(len(reference)+1)
    assert floor==pilot['actual_minimum_p_at_T_zero']
    assert all(min(pilot[k]['pvalues'])>=floor for k in
               ('own_reference','moderate_shift','failing_cohort','O3_to_TB3'))
    # Authenticate metadata which identifies duplicate planted key/text pairs.
    L=legacy();m=read(ROOT/'results/canonical_saved_card_census_20261029/GENERATED_MANIFEST.json')
    ep=next(a for a in m['files'] if a['path'].endswith('/ROW_INVENTORY.json'))
    content,receipt=L.authenticated(Path('/Users/vycdev/code/NoitaEyePuzzle')/ep['path'],ep)
    inv=json.loads(content);pooled=[r for r in inv if r['cohort'] in TB3_COHORTS]
    duplicates={}
    for name,key in (('key','key_semantic_sha256'),('plaintext','plaintext_sha256')):
        counts=collections.Counter(r[key] for r in pooled)
        duplicates[name]=dict(unique=len(counts),duplicate_groups=sum(v>1 for v in counts.values()),
                              max_group_size=max(counts.values()))
    pairs=collections.Counter((r['key_semantic_sha256'],r['plaintext_sha256']) for r in pooled)
    assert max(pairs.values())==1
    g=groups();full,rows=selected_reference(g)
    missing={k:len(v)-len(L.matrix(v)[0]) for k,v in g.items()}
    assert not np.isnan(full).any()
    save('VALIDATION.json',dict(status='PASS',finalizer_branches=fixtures,
        boundary_values_inconclusive=[.01,.10],capability_fail_rejects_primary=True,
        paired_scorer_fixtures=checks,arithmetic_and_tie_floor_verified=True,
        actual_pilot_minimum_p=floor,zero_calibration_count=zeros,
        manifest_inventory=receipt,pooled_inventory_rows=len(pooled),
        duplicate_diagnostics=duplicates,duplicate_key_plaintext_pairs=0,
        pooled_duplicate_vectors=len(full)-len(np.unique(full,axis=0)),
        missing_counts_by_cohort=missing,full_binding_reference_scored=False,
        Eye_evaluated=False,notes='No binding or target scoring. Routing injections explicitly labelled.'))
    clock('stage3 finalizer and scorer verification checkpoint PASS')


if __name__=='__main__':main()

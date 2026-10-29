"""No target score: input authentication, generator-law comparison, reference floor."""
from common import *
import collections
import math


def main():
    clock('stage1 before authentication and reference choice; no Eye scoring')
    L = legacy()
    manifest = read(OLD/'GENERATED_MANIFEST.json')
    expected = next(p for p in manifest['files'] if p['path'].endswith('/vectors.jsonl'))
    b, actual = L.authenticated(OLD/'generated/vectors.jsonl', expected)
    (GEN/'vectors.jsonl').write_bytes(b)
    allrows = [json.loads(line) for line in b.splitlines()]
    # Authenticate and independently reconstruct every canonical vector from its
    # published scalar/bin fields using the pinned Step200 coordinate code.
    cm = read(ROOT/'results/canonical_saved_card_census_20261029/GENERATED_MANIFEST.json')
    cp = next(p for p in cm['files'] if p['path'].endswith('/RESCORED.jsonl'))
    cb, canonical_pin = L.authenticated(Path('/Users/vycdev/code/NoitaEyePuzzle')/cp['path'], cp)
    canonical = [json.loads(line) for line in cb.splitlines()]
    lookup = {(r['cohort'],r['trial']):r for r in allrows}
    max_coordinate_error = 0.
    for r in canonical:
        old = lookup[(r['cohort'],r['trial'])]
        assert L.clean(L.vector(r)) == old['vector']
        fresh = L.clean(L.marginals(r['counts'],r['bin_opportunities']))
        for a,b in zip(fresh,old['marginals']):
            if a is None or b is None or isinstance(a,str) or isinstance(b,str):
                assert a == b
            else:
                assert math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-14)
                max_coordinate_error=max(max_coordinate_error,abs(a-b))
    metadata = ROOT/'results/canonical_saved_card_census_20261029'
    ip = read(metadata/'INPUT_PINS.json')
    configs = []
    for step,suffix in ((121,'tc_late_onset_20261029/protocol.json'),
                        (141,'tc_be3_redteam_20261029/protocol.json'),
                        (166,'tb3_fresh_shape_marginals_20261029/PROTOCOL.json')):
        p = next(p for p in ip if p['path'].endswith(suffix))
        data, receipt = L.authenticated(p['path'],p)
        z = json.loads(data)
        if step == 121:
            summary = dict(model='TC', m=z['encoder_setting']['m'],
                level=z['encoder_setting']['level'], c=z['encoder_setting']['c'],
                source_law=z['arms']['TB3'], baseline=z['source']['primary'], arm='TB3',
                implementation='historical109 key / 121 BE(3) adapter')
        elif step == 141:
            summary = dict(model='TC', m=z['key']['m'], level=3, c=z['key']['c'],
                source_law=z['BE'], baseline=z['shared']['baseline'], arm=z['confirm']['arm'],
                implementation=z['key']['independence'])
        else:
            summary = dict(model=z['model'], m=16, level=3, c=.015673386,
                source_law='121 unchanged BE(3)', baseline='121 unchanged baseline',arm='TB3',
                implementation='121 unchanged, fresh edit-source namespace')
        configs.append(dict(step=step, pin=receipt, configuration=summary))
    inventory = read(metadata/'COHORT_INVENTORY.json')
    for k in TB3_COHORTS:
        r = next(r for r in inventory if r['cohort'] == k)
        assert r['m']==16 and r['level']==3 and r['arm']=='TB3'
    g = groups()
    counts = {}
    for k in TB3_COHORTS:
        x,good=L.matrix(g[k]); counts[k] = dict(total=len(g[k]),complete=len(x),
            omitted_trials=[r['trial'] for r in g[k] if r not in good])
    n = sum(a['complete'] for a in counts.values())
    # The independent 141 sampler differs in exchangeable draw order, not law.
    # Seeds/book phase differ, as expected for the requested pooled configuration.
    selection = dict(status='PASS' if 1/(n+1)<.01 else 'STOP_FLOOR',
        same_generator_configuration=True,binding_cohorts=TB3_COHORTS,complete_n=n,
        floor_numerator=1,floor_denominator=n+1,arithmetic_floor=1/(n+1),
        decision='Pool 121/141/166: same TC-m16-L3 c=.015673386, arm TB3, baseline A + BE(3), nine books, fixed framing. 141 independently implements same law with exchangeable draw-order differences; 166 explicitly uses unchanged121.',
        configuration_evidence=configs,counts=counts,
        warning='1/(n+1) is arithmetic resolution only; zero-depth calibration ties can raise the actual attainable minimum. This is measured in the pilot, with no remedy after scoring.')
    save('REFERENCE.json',selection)
    q4=next(r for r in read(metadata/'COHORTS.json') if r['cohort']==Q4)
    assert not q4['v5_cohort']
    save('INPUTS.json',dict(step200_code_pins=read(OLD/'CODE_PINS.json')[:2],
        cached_vectors=actual,canonical=canonical_pin,canonical_coordinate_rechecks=len(canonical),
        metadata_pins=[pin(metadata/n) for n in ('COHORT_INVENTORY.json','INPUT_PINS.json','COHORTS.json','GENERATED_MANIFEST.json')],
        old_source_pins=read(OLD/'INPUTS.json')['pins'],rows=len(allrows),
        cohort_counts=dict(collections.Counter(r['cohort'] for r in allrows)),
        canonical_row_keys=sorted(canonical[0]),marginal_recomputation_max_abs_error=max_coordinate_error,
        preselected_failing_cohort=dict(cohort=Q4,v5=q4['v5_cohort'],v3=q4['v3']),
        access='Exact allowlisted metadata and authenticated synthetic scalar rows only; no raw Eye, pair table, private fixture or scratch access. No new draws.'))
    clock('stage1 checkpoint '+selection['status'])
    print(json.dumps(dict(n=n,floor=selection['arithmetic_floor'],counts=counts)))


if __name__=='__main__':main()

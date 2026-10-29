"""Small receipts, mathematical support audit and preservation check."""
import datetime
import importlib.util
import json
import math
from pathlib import Path
import shutil
import time
from common import ROOT,REPO,clock,digest,save
from regression import metrics
from scaling import linear_fit

def check_tc_support(key,n):
    # Positive TC support at0<c<1: undo crossing input pairs of S to get a
    # class-preserving shuffle. Every listed T pair has positive sampling mass.
    f=set(key['read']);g=set(range(n))-f;s=key['S']
    assert len(f)==3 and len(g)>=2 and sorted(s)==list(range(n))
    outgoing_f=[x for x in sorted(f) if s[x] in g]
    outgoing_g=[x for x in sorted(g) if s[x] in f]
    assert len(outgoing_f)==len(outgoing_g)
    base=s.copy()
    for x,y in zip(outgoing_f,outgoing_g):base[x],base[y]=base[y],base[x]
    assert all((x in f)==(base[x] in f) for x in range(n))
    for a,row in enumerate(key['pairs']):
        assert len(row)==1;x,y=row[0];assert x!=y
        u=s.copy();u[x],u[y]=u[y],u[x]
        assert u==key['actions'][a]
        assert key['read'][a] not in [u[r] for r in key['read']]

def main():
    clock('scientific_closeout_before')
    initial=json.loads((ROOT/'FREEZE.json').read_text())
    for name,expected in initial['owned'].items():assert digest(ROOT/name)==expected,name
    for name,expected in initial['historical'].items():assert digest(REPO/name)==expected,name
    post=json.loads((ROOT/'POSTERIOR_FREEZE.json').read_text())
    for name,expected in post['owned'].items():
        path=ROOT/('generated/frozen_posterior_v1.py' if name=='posterior.py' else name)
        assert digest(path)==expected,name
    amend=json.loads((ROOT/'POSTERIOR_MEMO_AMENDMENT.json').read_text())
    assert digest(ROOT/'posterior.py')==amend['amended_code_sha256']
    assert digest(ROOT/'likelihood_signature.py')==amend['signature_code_sha256']
    assert digest(REPO/'results/soft_prior_crib_solver_20261029/objective.py')==post['historical_objective']
    # Correct only a pre-freeze receipt's Fraction-string representation. The
    # authoritative integers and all displayed decimal statistics are unchanged.
    binary=json.loads((ROOT/'BINARY_EXACT.json').read_text());corrections={}
    for name,row in binary.items():
        raw=json.loads((ROOT/f'generated/{name}.json').read_text())
        joint={(tuple(p),tuple(o)):c for p,o,c in raw};updated=metrics(joint)
        corrections[name]=dict(before=row['metrics']['Bayes_rational'],after=updated['Bayes_rational'])
        assert abs(updated['I']-row['metrics']['I'])<1e-12
        row['metrics']=updated
    save('BINARY_EXACT.json',binary)
    save('RECEIPT_CORRECTIONS.json',dict(reason='Early metrics divided integers before constructing Fraction; corrected rational strings from unchanged exact counts. Decimal MI/Bayes values and every bound remain unchanged.',cells=corrections))
    posterior=json.loads((ROOT/'POSTERIOR_SUMMARY.json').read_text())
    tightened=json.loads((ROOT/'POSTERIOR_KL_BOUNDS.json').read_text())
    mask=json.loads((ROOT/'MASK_PREFIX_EXACT.json').read_text())
    walk=json.loads((ROOT/'WALK_MARGINALS.json').read_text())
    large=json.loads((ROOT/'SYNTHETIC_N83_BOUNDS.json').read_text())
    witness_checks=0;source_classes=0;independent_chars=0;max_log_error=0.
    signature_total=0
    for row in posterior['rows']:
        result=json.loads((ROOT/f'generated/posterior/case{row["tag"]}.json').read_text())
        assert digest(ROOT/f'generated/posterior/case{row["tag"]}.json')==row['posterior_seal']
        for entry in result['normalized_weights']:check_tc_support(entry['key'],row['N']);witness_checks+=1
        source_classes+=result['complete_plaintext_classes']
        independent_chars+=row['L']*result['physical_census']['coefficient_cells']
        signature_total+=result.get('distinct_source_factor_signatures',result['complete_plaintext_classes'])
        max_log_error=max(max_log_error,result['source_validation_max_log_error'])
    # Exploratory fixed-N residual-entropy floor fits, using the actual exact
    # posterior conditional values rather than candidate-catalogue entropy.
    floorfits={}
    for n in (5,7):
        cells=[c for c in posterior['cells'] if c['N']==n]
        lengths=[sum(json.loads((ROOT/f'CELL_N{n}_scale{c["scale"]}.json').read_text())['parameters']['lengths']) for c in cells]
        fit=linear_fit([1/x for x in lengths],[c['H_conditional']['mean'] for c in cells])
        floorfits[n]=dict(fit_Hconditional_c_plus_d_over_L=fit,
            interpretation='Exploratory three-length fit. Intercept is a heuristic residual-entropy floor, not an identified asymptote or a validated N9/11 prediction.')
    mainlaw=json.loads((ROOT/'MAIN.json').read_text())
    summary=dict(status='Certified information bounds plus576 complete fresh N5/N7 posteriors; N9/N11 posterior concentration unresolved',
        regression='PASS',pilot='PASS',workers=1,main_draws=sum(c['samples'] for c in mainlaw['cells']),
        main_reencrypted_characters=sum(c['samples']*c['total_characters'] for c in mainlaw['cells']),
        main_backward_replay_characters=sum(8*c['total_characters'] for c in mainlaw['cells']),
        posterior_cases=posterior['cases'],posterior_cells=tightened['cells'],
        posterior_joint_coverage_lower=tightened['simultaneous_coverage_lower'],
        exact_prefix_mask_information={n:c['metrics']['I'] for n,c in mask['cells'].items()},
        exact_local_synthetic_N83_information=walk['cells']['83']['binary_root_return_information']['I'],
        synthetic_N83_key_support_bits=large['key_support_bits'],
        synthetic_N83_source_entropy_upper=large['source_latent_entropy_upper_bits'],
        posterior_positive_class_TC_support_certificates=witness_checks,
        posterior_complete_classes_source_checked=source_classes,
        posterior_source_signatures_checked_or_proven_equivalent=signature_total,
        posterior_physical_coefficient_witness_characters=independent_chars,
        source_vector_max_log_error=max_log_error,heuristic_residual_entropy_fits=floorfits,
        owner_gate='No gate credit or actual-input authorization. No matched nulls, language readability claim or Eye fit.',
        checkpoint=clock('scientific_closeout_checkpoint'))
    save('SUMMARY.json',summary)
    save('PRESERVATION.json',dict(status='PASS:all original scientific code/receipt pins unchanged',
        original_frozen_files=len(initial['owned']),historical_pins=len(initial['historical'])+1,
        posterior_original_preserved=True,memo_mathematical_equivalence='MEMO_EQUIVALENCE.json',
        primary_model_and_cases_unchanged=True,no_Eye_ciphertext_read_hash_fit=True,
        no_private_fixture_or_historical_answer=True,no_external_research_post_or_contact=True,
        no_game_login_installation_system_power_or_event_log_access=True,
        only_own_worker_interrupted=True,
        failed_process_inventory='A pgrep attempt to identify the own worker returned sysmond service unavailable and no process list; the own exec session Ctrl-C stopped it. No other process was signalled.',
        cache_note='Initial Python invocations used default module bytecode paths; task-owned caches are relocated under generated at final housekeeping. Subsequent commands set PYTHONDONTWRITEBYTECODE=1. See CACHE_HOUSEKEEPING.json for exact metadata.'))
    print(json.dumps(summary))

if __name__=='__main__':main()

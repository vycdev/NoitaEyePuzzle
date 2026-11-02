"""Close the mandated failed-control branch; never initiate rival stages."""
from runtime913 import *


def close():
    clock('CLOSE_BEFORE')
    controls = json.loads((P/'CONTROLS.json').read_text())
    recount = json.loads((P/'RECOUNT.json').read_text())
    assert controls['status'] == recount['final_label'] == 'FAILED_CONTROL'
    assert recount['passed']
    reason = ('Stage 0 mandatory stop: ciphertext-augmented I_ARC control joint '
              '0/1024 is outside 903 reference95 [0.02254914907981826, '
              '0.0295514366520679]. Even MAPW & LATE5 & CMm5 without the '
              'passagewise condition is 0/1024. No rival stage is authorized.')
    stages = dict(status='NOT_RUN', reason=reason, proposals=0, genuinely_new=0,
                  personas=0, admitted=[], proof_transport_failures_by_family={},
                  pilot_cells={}, main_cells={}, stage_label='FAILED_CONTROL')
    save('NOVELTY_REVIEW.json', dict(**stages, review_performed=False,
                                   reason_not_reviewed='Stage 1 not reached; no IDEAS/map novelty search performed.'))
    save('POWER.json', dict(status='NOT_RUN', reason=reason,
                           pre_pilot_rule='At n=1024 test half the passing augmented I_ARC rate against its matched null at p<.01, and require the zero-count upper95 below that half-rate.',
                           caution='A half-rate power calculation from the legacy plaintext-MAPW joint would use the wrong endpoint.'))
    save('PILOT.json', dict(status='NOT_RUN', reason=reason, cells={}, packets=0))
    save('MAIN.json', dict(status='NOT_RUN', reason=reason, cells={}, packets=0,
                           machine_key_prices={}, second_book_not_opened=True))
    (P/'PROPOSALS.md').write_text('# Proposals: not reached\n\n'+reason+'\n\n'
        'Zero personas, zero proposals, zero novelty claims. The requested 12-proposal '
        'menu belongs to stage 1, after a passing control. No proposal is silently '
        'credited as new or transport-capable.\n')
    (P/'ADMISSION.md').write_text('# Admission: not reached\n\n'+reason+'\n\n'
        'No selection rule was applied and no machine was admitted. Forecasting or '
        'ranking rivals after this control failure would bypass the explicit stop.\n')
    (P/'TRANSPORT_FAILS.md').write_text('# Transport proofs: not reached\n\n'+reason+'\n\n'
        'No rival proposal was reviewed, so there are zero proof failures in every '
        'family. I_ARC\'s 0/1024 all-passage transport is an empirical result for this '
        'source/key prior, not a universal impossibility proof.\n')
    now = datetime.datetime.now(datetime.timezone.utc)
    elapsed = (now-START).total_seconds()
    files = []
    for p in sorted(G.rglob('*')):
        if p.is_file():
            files.append(dict(path=str(p.relative_to(ROOT)), bytes=p.stat().st_size, sha256=sha(p)))
    save('GENERATED_MANIFEST.json', dict(files=files, generated_bytes=sum(x['bytes'] for x in files)))
    own_code = {}
    for p in sorted(P.rglob('*')):
        if p.is_file() and G not in p.parents and p.suffix in {'.py', '.cpp', '.md'}:
            own_code[str(p.relative_to(P))] = sha(p)
    save('CODE_PINS.json', dict(captured_utc=now.isoformat(), scope='Post-run preservation hashes; not backdated pre-run commitments.', files=own_code))
    summary = dict(label='FAILED_CONTROL', reason=reason, proposals=0, new_proposals=0,
                   admitted=[], transport_proof_failures={},
                   control=controls, recount_passed=True,
                   stages_1_to_4='NOT_RUN_MANDATORY_STOP',
                   power='NOT_RUN', readable_unknown_plaintext=False,
                   numerical_stage_seconds=machine_seconds(),
                   conservative_numerical_seconds_upper_bound=elapsed,
                   numerical_upper_bound_rule='All elapsed awake time, including nonnumerical work and interpreter startup; one numerical worker at a time.',
                   elapsed_awake_seconds=elapsed, close_utc=now.isoformat())
    assert elapsed < 3600, 'This conservative numerical bound must remain below the 60m cap.'
    save('FINAL.json', summary)
    clock('CLOSE_CHECKPOINT', label=summary['label'], conservative_numerical_upper_bound=elapsed)
    print(canonical(dict(label=summary['label'], elapsed=elapsed, numeric_stage_seconds=machine_seconds())))


if __name__ == '__main__':
    close()

"""Replay all eight step-157 cases and all 512 control constructions."""
import importlib.util
import shutil
from common import *

def main():
    clock('before_stage0_replay')
    verify_historical()
    dest = ROOT / 'generated/stage0'
    dest.mkdir(parents=True, exist_ok=True)
    seal = json.loads((PREVIOUS / 'PROTOCOL_V2_SEAL.json').read_text())
    for name in ['PROTOCOL_V2.json', 'PROTOCOL_V2_SEAL.json'] + [r['path'] for r in seal['implementation']]:
        shutil.copyfile(PREVIOUS / name, dest / name)
    spec = importlib.util.spec_from_file_location('replay157', ROOT / 'historical_calibrate.py')
    replay = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(replay)
    replay.ROOT = dest
    replay.clock = clock
    replay.save = lambda name, value: save('generated/stage0/' + name, value)
    replay.verify_pins = verify_historical
    replay.main()
    actual = json.loads((dest / 'CALIBRATION.json').read_text())
    expected = json.loads((PREVIOUS / 'CALIBRATION.json').read_text())
    rows = json.loads((dest / 'CALIBRATION_CONTROLS.json').read_text())['rows']
    oldrows = json.loads((PREVIOUS / 'CALIBRATION_CONTROLS.json').read_text())['rows']
    counts = {'failed_decodes': sum(not r['full_decode'] for r in rows),
              'zero_probability': sum(r['full_decode'] and not r['source_positive'] for r in rows),
              'identical_plaintext_ties': sum(r['same_plaintext'] for r in rows),
              'different_text_positive': sum(r['source_positive'] and not r['same_plaintext'] for r in rows)}
    required = dict(failed_decodes=386, zero_probability=6,
                    identical_plaintext_ties=114, different_text_positive=6)
    checks = {'counts_exact': counts == required,
              'true_scores_exact': [r['true_score'] for r in actual['cases']] == [r['true_score'] for r in expected['cases']],
              'all_512_control_rows_exact': rows == oldrows,
              'case_summaries_exact': actual['cases'] == expected['cases'],
              'all_eight_input_answer_hashes_exact': actual['input_seals'] == expected['input_seals']}
    result = {'reading': 'PASS' if all(checks.values()) else 'STOP: MISMATCH',
              'checks': checks, 'counts': counts,
              'true_scores': [r['true_score'] for r in actual['cases']],
              'replayed_controls': len(rows), 'case_ids': [r['case'] for r in actual['cases']],
              'historical_threshold_min_true_minus_one': min(r['true_score'] for r in actual['cases']) - 1,
              'checkpoint': clock('stage0_replay_checkpoint')}
    save('STAGE0_REPLAY.json', result)
    assert all(checks.values()), result
    print(json.dumps(result), flush=True)

if __name__ == '__main__':
    main()

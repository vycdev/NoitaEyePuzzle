"""Fault injection on historical puzzle transcripts and final runner preflight."""
import sys
sys.dont_write_bytecode = True
import copy
import subprocess
from lj1050_common import ROOT, OUT, OLD, PYTHON, read, write, sha, utc
from lj1050_canonical import canonical_sha256, parse_raw

def main():
    frozen = read(OUT/'DETREPLAY1050.json')
    assert all(sha(ROOT/p) == h for p, h in frozen['code'].items())
    spec = read(ROOT/'results/tt1015_remainder_1045/generated/controls/REPLAY_LIST.json')
    path = next(ROOT/x['output_path'] for x in spec['calls'] if '_p0_m17' in x['source_name'])
    rows = parse_raw(path.read_text())
    h = next(i for i, row in enumerate(rows) if 'q' in row)
    baseline = canonical_sha256(rows)
    cases = []
    for name in ('key_letter','text_character','status','exhaustive_flag','witness','unlisted_non_timing_field'):
        changed = copy.deepcopy(rows)
        if name == 'key_letter':
            changed[h]['w'][0] = (changed[h]['w'][0]+1) % 27
        elif name == 'text_character':
            changed[h]['text'][0][0] = (changed[h]['text'][0][0]+1) % 27
        elif name == 'status':
            changed[-1]['status'] = 'FAULT_STATUS'
        elif name == 'exhaustive_flag':
            changed[-1]['exhaustive'] = not changed[-1]['exhaustive']
        elif name == 'witness':
            del changed[h]
        else:
            changed[-1]['unlisted_non_timing_field'] = 1050
        actual = canonical_sha256(changed)
        cases.append(dict(fault=name, baseline=baseline, changed=actual, caught=actual != baseline))
    measured = copy.deepcopy(rows)
    for row in measured:
        for name in ('seconds','joint_seconds'):
            if name in row:
                row[name] += 1050.0
    timings_only_equal = canonical_sha256(measured) == baseline
    write(OUT/'CANON_FAULTS1050.json', dict(utc=utc(), cases=cases,
          caught=sum(x['caught'] for x in cases), required=6,
          timing_only_changes_equal=timings_only_equal,
          passed=all(x['caught'] for x in cases) and timings_only_equal,
          canonicalizer_sha256=sha(ROOT/'scripts/lj1050_canonical.py')))
    # Test final preflight with a changed expected hash for one frozen menu.
    # No original input or pin is edited; the imported final runner reads a local fault copy.
    bad = OUT/'generated/wrong_menu'
    bad.mkdir(parents=True, exist_ok=True)
    manifest = read(OLD/'HASHES1015.json')
    target = next(x for x in manifest['files'] if x['path'].endswith('MENU_A27.json'))
    target['expected'] = '0'*64
    write(bad/'HASHES1015.json', manifest)
    harness = '''import sys
sys.path.insert(0, 'scripts')
import lj1050_tt1015 as runner
from pathlib import Path
runner.R=Path('results/longjob_refill_1050_20261105/generated/wrong_menu')
def forbidden(*args, **kwargs):
    raise RuntimeError('ENGINE_LAUNCH_ATTEMPTED')
runner.subprocess.Popen=forbidden
try:
    runner.main()
except ValueError as error:
    print(str(error))
    sys.exit(73)
'''
    proc = subprocess.run([PYTHON,'-B','-c',harness,'--resume'],cwd=ROOT,
                          capture_output=True,text=True)
    passed = proc.returncode == 73 and ('pinned file '+target['path']) in proc.stdout
    assert 'ENGINE_LAUNCH_ATTEMPTED' not in proc.stdout+proc.stderr
    write(OUT/'MENU_REFUSAL1050.json', dict(utc=utc(), passed=passed,
          target=target['path'], wrong_expected_sha256=target['expected'],
          returncode=proc.returncode, output=proc.stdout.strip(),
          engine_launch_attempted=False, original_files_unchanged=True,
          final_runner_sha256=sha(ROOT/'scripts/lj1050_tt1015.py')))
    assert passed and all(x['caught'] for x in cases) and timings_only_equal
    print('CANON_FAULTS1050 6/6; timing-only invariant; wrong-menu preflight refused')

if __name__ == '__main__':
    main()

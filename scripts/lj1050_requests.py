"""Write only explicitly authorized, authenticated Noita long-job requests."""
import sys
sys.dont_write_bytecode = True
import argparse
import json
import os
import subprocess
from lj1050_common import ROOT, OUT, BASE, OLD, PYTHON, check_files, read, sha, status, utc, write

REQUEST = ROOT/'results/longjob/generated/REQUEST.json'

def request(which):
    before = status('before_request_'+which)
    pins = read(OUT/'PINS1050.json')
    assert not REQUEST.exists(), 'Unaccepted REQUEST.json must never be overwritten'
    if which == '1015':
        assert any(' '+s in before for s in ('expired,','finished,','failed,','stopped,')) or before == 'long job: none', 'Slot is occupied'
        assert pins['allowed_1015']
        controls = read(OUT/'RUNNER_CONTROLS1050.json')
        assert controls['status'] == 'PASS' and controls['request_allowed']
        assert sha(ROOT/'scripts/lj1050_tt1015.py') == controls['runner_sha256']
        assert all(sha(ROOT/p) == h for p,h in controls['receipts'].items())
        frozen = read(OUT/'DETREPLAY1050.json')
        assert all(sha(ROOT/p) == h for p,h in frozen['code'].items())
        assert all(x['passed'] for x in check_files(read(OLD/'HASHES1015.json')['files'], 'submission_1015'))
        BASE.mkdir(parents=True, exist_ok=True)
        empty = list(BASE.iterdir())
        assert not empty, 'Production output directory must be empty and contain no control state'
        value = dict(name='tt1015_remainder_1050',step=1050,
            command=[PYTHON,'-B','scripts/lj1050_tt1015.py','--resume','--workdir',str(BASE.relative_to(ROOT))],
            workers=2,max_hours=34,
            purpose='Complete the 3,904 frozen gated tolerant-window1015 Eye and decoy calls; any legal key requires independent nine-body and matched-null review.')
        checks = dict(empty_output_directory=str(BASE.relative_to(ROOT)), entries=[],
                      final_runner_sha256=controls['runner_sha256'], canonical_rule_sha256=sha(OUT/'DETREPLAY1050.json'))
    else:
        assert pins['allowed_1009']
        checks09 = check_files(read(OLD/'READINESS1009.json')['files'], 'submission_1009_hash_only')
        write(OUT/'RECHECK1009.json', dict(utc=utc(), hash_only=True, files=checks09,
              passed=all(x['passed'] for x in checks09)))
        assert all(x['passed'] for x in checks09), 'HASH_MISMATCH_1009'
        draft = read(ROOT/'results/finnish_wordstart_1009_20261104/REQUEST_DRAFT_1009.json')
        value = {k:draft[k] for k in ('name','step','command','workers','max_hours','purpose')}
        assert value['workers'] == 2 and value['max_hours'] <= 44
        checks = dict(hash_checks=len(checks09), unchanged_command=True,
                      draft_sha256=sha(ROOT/'results/finnish_wordstart_1009_20261104/REQUEST_DRAFT_1009.json'))
    REQUEST.parent.mkdir(parents=True, exist_ok=True)
    # O_EXCL prevents even a racing writer from being overwritten.
    with REQUEST.open('x') as f:
        f.write(json.dumps(value,sort_keys=True,indent=2)+'\n')
        f.flush(); os.fsync(f.fileno())
    p = OUT/'REQUEST1050.json'
    history = read(p) if p.exists() else dict(requests=[])
    history['requests'].append(dict(utc=utc(), request=value, request_sha256=sha(REQUEST),
        git_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        status_before=before, checks=checks, accepted=False))
    write(p,history)
    print(json.dumps(value),flush=True)

def observe(stage):
    current = status(stage)
    p = OUT/'REQUEST1050.json'
    if not p.exists():
        return current
    history = read(p)
    accepted = REQUEST.with_name('REQUEST.json.accepted')
    accepted_hash = sha(accepted) if accepted.exists() else None
    for row in history['requests']:
        if row['request_sha256'] == accepted_hash:
            row['accepted'] = True
            row.setdefault('acceptance_observed_utc',utc())
            row['accepted_request_sha256'] = accepted_hash
        if 'long job: '+row['request']['name']+' ' in current:
            row['accepted'] = True
            row.setdefault('acceptance_observed_utc',utc())
            row['latest_slot_status'] = current
    write(p,history)
    return current

if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['1015','1009','observe']);p.add_argument('--stage',default='manual')
    a=p.parse_args()
    observe(a.stage) if a.action == 'observe' else request(a.action)

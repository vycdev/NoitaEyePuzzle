"""Freeze the long-budget practice plan and hand one request to the Mac runner."""
import argparse
import datetime as dt
import json
import math
import os
import subprocess
import time
from pathlib import Path

from lb1394_common import (
    BULK, RECEIPTS, ROOT, awake, free_disk, load, pin, utc, verify_pin, write,
)
from lb1394_prepare import FAIR, verify_old_copy
from lb1394_validate import staged_plan

NAME = 'longbudget_1394'
STEP = 1394
PLAN = RECEIPTS / 'PLAN.json'
RUNNER = Path.home() / 'eyeloop/longjob'
REQUEST = ROOT / 'results/longjob/generated/REQUEST.json'
PURPOSE = (
    'Test whether more search time lets the frozen 1378 puzzle decoder plus R2 recover the revealed '
    '7/16 English practice plants. Three English returns of at least 98%, a matching Finnish return '
    'and a clean null justify a fresh gate. Resume skips sealed cases and reruns each unfinished '
    'case from the top. The search order is deterministic, so a rerun uses a separate attempt.'
)


def clock(reserve=0):
    start = load(RECEIPTS / 'START.json')
    setup_offset = (dt.datetime.fromisoformat(start['clock_utc']) -
                    dt.datetime.fromisoformat(start['start_utc'])).total_seconds()
    elapsed = awake() - start['start_awake'] + setup_offset
    if elapsed + reserve > start['time_limit']:
        raise RuntimeError('Insufficient measured time remaining for this stage')
    return dict(utc=utc(), awake_seconds=elapsed, free_bytes=free_disk())


def freeze():
    if PLAN.exists():
        raise FileExistsError(PLAN)
    clock()
    stage = load(RECEIPTS / 'STAGE2_START.json')
    elapsed = awake() - stage['uptime']
    if elapsed > stage['cap_seconds']:
        raise RuntimeError('The pilot stage exceeded its 25-minute cap')
    pilot, resume, audit = [load(RECEIPTS / (name + '.json')) for name in ('PILOT', 'RESUME', 'R2_AUDIT')]
    assert all(receipt['status'] == 'PASS' for receipt in (pilot, resume, audit))
    write(RECEIPTS / 'STAGE2.json', dict(status='PASS', awake_seconds=elapsed, utc=utc(),
          receipts=[pin(RECEIPTS / (name + '.json')) for name in ('PILOT', 'RESUME', 'R2_AUDIT')]))

    before = clock()
    plan = staged_plan()
    budget = pilot['chosen_budget_seconds']
    hours = min(48, math.ceil(len(plan['order']) * budget / 3600 + 2))
    cutoff_requests = [1200, 3600, 7200, budget]
    historical = load(FAIR / 'GATE_FREEZE.json')
    by_name = {Path(item['path']).name: ROOT / item['path'] for item in plan['assets']}
    for original in (historical['binary'], *historical['tables']):
        verify_pin(original, by_name[Path(original['path']).name])
    plan.update(
        created_before_request=True, clock=before, job=NAME, step=STEP,
        purpose=PURPOSE, inputs_scope='Revealed synthetic development plants only',
        decoder='Unchanged 1378 frequent binary search as frozen by 1386 and used by 1389',
        runtime_flags=historical['flags'], search_mode=historical['experiment'],
        beam_width=historical['beam_width'], beam_bytes=historical['beam_bytes'],
        threads_per_child=historical['threads'], workers=2, max_hours=hours,
        budget_seconds=budget, requested_cutoffs_seconds=cutoff_requests,
        cutoffs_seconds=sorted({cutoff for cutoff in cutoff_requests if cutoff <= budget}),
        known_fraction='7/16', known_characters=449, total_characters=1027,
        fairness='Fixed original revealed inputs and one native wall-capped child per case',
        answers='Separate generated/lb1394/answers; job code never opens this directory',
        native_certificate_time='Inclusive elapsed seconds from the frozen native certificate stream',
        rule_freeze=historical['rule'], decoder_freeze=pin(FAIR / 'GATE_FREEZE.json'),
        budget_pilot=pin(RECEIPTS / 'PILOT.json'),
        decision=dict(
            R2='Stable descending S top 20, majority by character, nearest certificate, all within 2%, old4 >= -2.46',
            correct_required=1007, english_required=3,
            english_kept=sum(row['language'] == 'en' and row['case'] != '1389_null_en0' for row in plan['cases']),
            required_finnish='1389_fi1', null='1389_null_en0',
            pass_rule='At full inclusive budget at least three kept English plants and fi1 reach '
                      '1007 of 1027 with R2 and independent legal all-nine matches for both keys. '
                      'The null must have no R2 return and no native certificate at or above the -2.46 readability floor.',
            cap_without_return='Failure',
            limit='A successful revealed pilot justifies a new fresh long-budget gate. It gives no fresh-gate credit.',
        ),
        historical_cutoff_witnesses='Seal top-1000 witness snapshots around cutoffs. If a top-20 witness '
                                    'was evicted between snapshots, reconstruct only by matching the sealed '
                                    'certificate ordinals, scores and text hashes in a separately timed replay.',
        wall_capped_prefix_length_may_vary_by_load=True,
        dropped=load(RECEIPTS / 'STAGE1.json')['dropped'],
    )
    write(PLAN, plan)
    bulk = []
    for directory in ('assets', 'stage0', 'inputs', 'answers', 'pilot', 'resume_test', 'rss_crosscheck'):
        bulk.extend(pin(path) for path in sorted((BULK / directory).rglob('*')) if path.is_file())
    manifest = RECEIPTS / 'BULK_MANIFEST.json'
    write(manifest, dict(files=bulk, total_bytes=sum(item['bytes'] for item in bulk),
                         reproduce=pin(RECEIPTS / 'REPRODUCE.md')))
    write(RECEIPTS / 'STAGE3.json', dict(status='PASS', plan=pin(PLAN),
                                         bulk_manifest=pin(manifest), **clock()))
    print(f'Frozen {len(plan["cases"])} cases, {budget} s per case, {hours} h runner cap', flush=True)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()


def runner_state():
    path = RUNNER / 'current.json'
    state = (RUNNER / 'state').read_text().strip() if (RUNNER / 'state').is_file() else None
    try:
        return dict(current=load(path), state=state)
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        return dict(current=None, state=state, current_read_error=str(exc))


def submit():
    before = clock(reserve=925)
    old_copy = verify_old_copy()
    plan = load(PLAN)
    commit = git('rev-parse', 'HEAD')
    plan_path = str(PLAN.relative_to(ROOT))
    if git('show', f'HEAD:{plan_path}') != PLAN.read_text().strip():
        raise ValueError('The frozen plan differs from HEAD')
    subprocess.run(['git', 'merge-base', '--is-ancestor', commit, 'origin/main'], cwd=ROOT, check=True)
    if REQUEST.exists():
        raise FileExistsError(f'An earlier request is still pending: {REQUEST}')
    request = dict(name=NAME, step=STEP, workers=plan['workers'], max_hours=plan['max_hours'],
                   command=[str(Path.home() / 'eyeloop/venv/bin/python'), '-B', 'scripts/lb1394_job.py'],
                   purpose=plan['purpose'])
    temporary = BULK / 'REQUEST.ready'
    write(temporary, request)
    prior = runner_state()
    if (prior['current'] or {}).get('name') == NAME:
        raise ValueError('The runner has already accepted this job name')
    free_disk()
    submitted_utc = utc()
    os.link(temporary, REQUEST)
    deadline = awake() + 900
    write(RECEIPTS / 'STAGE4_SUBMITTED.json', dict(request=request, submitted_utc=submitted_utc,
          request_pin=pin(temporary), pushed_commit=commit, previous_copy=old_copy,
          prior_runner=prior, before=before))
    print(f'Submitted {NAME} at {submitted_utc}, waiting at most 15 minutes for acceptance', flush=True)
    while True:
        observed = runner_state()
        current = observed['current'] or {}
        accepted = (current.get('name') == NAME and current.get('step') == STEP and
                    current.get('source') == str(ROOT) and isinstance(current.get('accepted'), int))
        if accepted or awake() >= deadline:
            break
        time.sleep(min(25, max(0, deadline-awake())))
    receipt = dict(status='ACCEPTED' if accepted else 'NOT_ACCEPTED_WITHIN_15_MIN',
                   observed=observed, request_exists=REQUEST.exists(),
                   state_file=str(RUNNER/'current.json'), **clock())
    write(RECEIPTS / 'REQUEST_STATUS.json', receipt)
    print(json.dumps(receipt, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('freeze', 'submit'))
    args = parser.parse_args()
    {'freeze': freeze, 'submit': submit}[args.stage]()

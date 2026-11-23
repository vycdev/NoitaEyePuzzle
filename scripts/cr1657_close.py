"""Finish a checkpointed run and record compact practice and retention receipts."""
from collections import Counter
from pathlib import Path
import shutil
import sys

import cr1657_run as run
from cr1657_frontier import audit
from fm1577_common import GIB, ROOT, awake, read
from gp1581_runtime import pin

OUT, WORK = run.OUT, run.WORK


def finish_dispatch():
    """Repair the pilot receipt's duplicate status keyword using existing outputs."""
    original = run.checkpoint

    def checkpoint(tag, status, /, **fields):
        if tag == 'EN_PILOT' and 'status' in fields:
            return original(tag, status, result=fields)
        return original(tag, status, **fields)

    run.checkpoint = checkpoint
    run.main()


def retention(plan):
    retained = []
    for path in sorted((WORK/'outputs').glob('*.json')):
        retained.append(pin(path))
    erased = []
    for parent in (WORK/'tmp', WORK/'cache'):
        files = [p for p in parent.rglob('*') if p.is_file()]
        if sum(p.stat().st_size for p in files) > GIB:
            erased.extend(pin(p) for p in files)
            for path in files:
                path.unlink()
    _, checks = run.panels()
    return run.checkpoint('RETENTION', 'RECORDED',
                          ignored_outputs=retained, scratch_removed=erased,
                          ignored_output_bytes=sum(row['bytes'] for row in retained),
                          input_packets={lang: rows[2] for lang, rows in checks.items()},
                          preserved_answer_commitments=plan['answer_commitments'],
                          original_finnish_frontier=plan['restart_source'],
                          final_frontier=next((row for row in retained
                                               if Path(row['path']).name == 'fi_prefix.json'),
                                              plan['restart_source']),
                          retention_reason='Keep both synthetic panels and the explicit final cube assignments for a subsequent bounded practice run.',
                          regeneration='Use the CLI and frozen input pins in FREEZE.json and the per-worker RUN receipts. Replay the recorded 1654 search before restarting its open assignments.')


def close():
    plan = read(OUT/'FREEZE.json')
    exact = read(OUT/'STAGE1.json')
    fi = read(OUT/'STAGE2.json') if (OUT/'STAGE2.json').exists() else {}
    shuffles = read(OUT/'STAGE3.json') if (OUT/'STAGE3.json').exists() else {}
    fi_attempt = bool(fi.get('prefix_worker', {}).get('launched'))
    fi_read = fi.get('status') == 'READ'
    en_shuffle = shuffles.get('english_shuffle', 'UNATTEMPTED')
    fi_shuffle = shuffles.get('finnish_shuffle', 'UNATTEMPTED')
    promoted = fi_read and en_shuffle == fi_shuffle == 'COMPLETED_SILENT'
    children = run.runs()
    # The development-only tiny dry run preceded the official metered tiny run.
    run.checkpoint('TRACKED_ROW', 'RECORDED', date='2026-11-23', step=1657, cards=31,
                   solver='Resumed recursive cube-and-conquer, width four, floor readers, stock ending and C1',
                   supplied_letters=899, step_reads=int(fi_read), step_plants_attempted=int(fi_attempt),
                   panel_reads=1+int(fi_read), panel_plants_attempted=1+int(fi_attempt),
                   prior_english_prefix=read(run.PREV/'RUN_en31_prefix.json')['awake_seconds'],
                   budget_seconds=dict(english_1654=1920, english_shuffle_1657=1500,
                                       finnish_resume_1657=run.CAPS['finnish'],
                                       finnish_resume_effective=fi.get('effective_cap_awake_seconds'),
                                       finnish_shuffle_1657=run.CAPS['shuffle']),
                   sealed=dict(finnish_resume_output=(OUT/'FI_SEAL.json').exists(),
                               english_plant_output_1654=True),
                   opened=dict(english_before_this_step=True, finnish=fi.get('answer_opened', False)),
                   shuffles=dict(english=en_shuffle, finnish=fi_shuffle),
                   development_frontier_cards=31 if promoted else 29, owner_gate_credit=0,
                   stage1=exact['status'])
    snapshot_file = WORK/'outputs/fi_prefix.json'
    explicit = None
    if snapshot_file.exists():
        snapshot = read(snapshot_file)
        opened, roots, depths = audit(snapshot)
        explicit = dict(roots=roots, depths=depths, open_leaves=len(opened),
                        snapshot_status=snapshot['status'], output=pin(snapshot_file))
    retention(plan)
    run.checkpoint('RESOURCES', 'RECORDED',
                   dispatch_awake_seconds=sum(row['awake_seconds'] for row in children),
                   worker_cpu_seconds=sum(row['cpu_seconds'] for row in children),
                   owned_children=sum(row['launched'] for row in children),
                   all_owned_children_reaped=all(row.get('reaped') for row in children if row['launched']),
                   largest_peak_rss_bytes=max((row.get('peak_rss_bytes', 0) for row in children), default=0),
                   final_free_disk_bytes=shutil.disk_usage(WORK).free,
                   stage_statuses=Counter(row['status'] for row in children),
                   explicit_final_frontier=explicit, hard_limit_met=awake() < run.end())


if __name__ == '__main__':
    if sys.argv[1:] == ['close']:
        close()
    else:
        finish_dispatch()

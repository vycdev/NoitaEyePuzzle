"""Additive receipts for the unsandboxed completion; never launch research.

Reuse the frozen collector with redirected outputs and a historical manifest
wrapper normalization, preserving earlier blocked-attempt receipts. Commands: record,
collect, docs, manifest. Run after the owner's exact finish-controller command.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import inspect
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    'frozen_finish', ROOT / 'scripts/rng_seeded_decks_finish_20261025.py')
finish = importlib.util.module_from_spec(spec)
spec.loader.exec_module(finish)
DEST = finish.OUT / 'completion'
read, save, pin = finish.read, finish.save, finish.pin


def record():
    tracked = subprocess.check_output(
        ['git', 'ls-files', 'results/rng_seeded_decks_finish_20261025'],
        cwd=ROOT, text=True).splitlines()
    prior_errors = [
        'LAUNCH_PROCESS_ERROR_20261025.json',
        'PROCESS_SETUP_RETRIES_20261025T081829Z.json',
        'PROCESS_SETUP_RETRIES_20261025T082609Z.json',
        'sandbox_setup_failure_20261025T080707Z.json',
    ]
    baseline = [pin(ROOT / p) for p in tracked]
    baseline += [pin(finish.OUT / p) for p in prior_errors]
    events = [json.loads(line) for line in
              (finish.GEN / 'events.jsonl').read_text().splitlines()]
    first = next(e for e in events if e.get('tag') == 'cal_k0_r0_f0'
                 and e['type'] == 'packet_clock')
    save(DEST / 'LAUNCH.json', dict(
        utc=finish.utc().isoformat(), clock=finish.sample(),
        command='python -X utf8 scripts/rng_seeded_decks_finish_20261025.py run',
        first_calibration_start=first['before'],
        process_creation='Earlier sandbox setup-refresh errors are resolved in '
                         'this owner-selected unsandboxed session. Direct '
                         'exec_command returned running session 98572.',
        automatic_approval='No rejection on the direct launch in this session. '
                           'No bypass or alternate research launch occurred.',
        authorization='Current owner/orchestrator prompt expressly directs '
                      'this frozen completion and committing the Standing '
                      'owner authorization section in AGENTS.md.',
        controller=pin(ROOT / 'scripts/rng_seeded_decks_finish_20261025.py'),
        plan=pin(finish.OUT / 'PLAN.json'),
        budget='Retain existing conservative start_clock and 14400-second '
               'sleep-excluding awake elapsed limit, including preparation '
               'and orchestration. No deadline reset or extension.',
        historical_completion_receipts=baseline,
        report_prefix=pin(ROOT / 'notes/RNG_SEEDED_DECKS_20261024.md'),
        owned=['scripts/rng_seeded_decks_finish_closeout_20261025.py',
               'results/rng_seeded_decks_finish_20261025/completion/**'],
        shared_edits=['AGENTS.md', 'notes/IDEAS.md',
                      'notes/RNG_SEEDED_DECKS_20261024.md', 'README.md'],
        input_allowlist='Inherited exact finish SCOPE.json read_allowlist; '
                        'current direct finish packet receipts/hits, named '
                        'prior error receipts, and repository Git metadata.',
        safety='One worker, 16 native threads, no subagents, no installs, '
               'downloads, game process, login, contact, external post, power '
               'settings, power/event logs, private fixture, historical answer, '
               'unknown-key fit or original-key gate change/credit.'))
    print('Launch and preservation baseline recorded.', flush=True)


def collect():
    # Four output JSON files, two CSV files, and two generated JSON files are
    # redirected. The historical manifest wrapper is normalized below. Every
    # receipt selector, range assertion, score and timing check remains frozen.
    source = inspect.getsource(finish.collect)
    assert source.count("save(OUT/'") == 4
    source = source.replace("save(OUT/'", "save(DEST/'")
    for name in ['TRIALS.csv', 'CELLS.csv']:
        old = f"(OUT/'{name}')"
        assert source.count(old) == 1
        source = source.replace(old, f"(DEST/'{name}')")
    for name in ['PRESERVED_GENERATED.json', 'SCORED_SURVIVORS.json']:
        old = f"GEN/'{name}'"
        assert source.count(old) == 2
        source = source.replace(old, f"DEST/'{name}'")
    # Large listings/displays belong in ignored generated storage.
    source = source.replace("DEST/'PRESERVED_GENERATED.json'",
                            "DEST/'generated/PRESERVED_GENERATED.json'")
    source = source.replace("DEST/'SCORED_SURVIVORS.json'",
                            "DEST/'generated/SCORED_SURVIVORS.json'")
    old = "pins=read(listing);pinned={v['path']:v for v in pins}"
    assert source.count(old) == 1
    source = source.replace(old, "pins=read(listing);pins=pins['files'] if isinstance(pins,dict) else pins;pinned={v['path']:v for v in pins}")
    namespace = dict(finish.__dict__, DEST=DEST)
    exec(compile(source, '<frozen-collector-output-redirection>', 'exec'), namespace)
    namespace['collect']()
    launch = read(DEST / 'LAUNCH.json')
    for row in launch['historical_completion_receipts']:
        assert pin(ROOT / row['path']) == row, row['path']
    assert pin(ROOT / launch['controller']['path']) == launch['controller']
    report = (ROOT / launch['report_prefix']['path']).read_bytes()
    prefix = launch['report_prefix']
    assert hashlib.sha256(report[:prefix['bytes']]).hexdigest() == prefix['sha256']
    save(DEST / 'PRESERVATION.json', dict(
        utc=finish.utc().isoformat(),
        earlier_completion_receipts_preserved=len(launch['historical_completion_receipts']),
        frozen_controller_unchanged=True, frozen_plan_unchanged=(
            pin(finish.OUT / 'PLAN.json') == launch['plan']),
        prior_report_preserved_as_exact_byte_prefix=True,
        collection='Prepared collector with output destinations redirected '
                   'into completion/ and the historical manifest files wrapper '
                   'normalized; large listings remain ignored.'))


def manifest():
    paths = sorted(p for p in finish.GEN.iterdir() if p.is_file())
    paths += sorted(p for p in (DEST / 'generated').iterdir()
                    if p.is_file() and p.name != 'MANIFEST.json')
    listing = DEST / 'generated/MANIFEST.json'
    save(listing, [pin(p) for p in paths])
    save(DEST / 'MANIFEST.json', dict(
        utc=finish.utc().isoformat(), files=len(paths),
        bytes=sum(p.stat().st_size for p in paths), listing=pin(listing),
        controller=pin(ROOT / 'scripts/rng_seeded_decks_finish_20261025.py'),
        closeout=pin(Path(__file__).resolve()),
        dependencies='Retained local Python 3.12, native Clang/MSVC/Windows '
                     'build and frozen assets; no installs or downloads.',
        regeneration='Research: original finish PLAN.json and unchanged '
                     'controller run command, only under new owner direction '
                     'with a new output directory and active-time scope. '
                     'Closeout: this script record, collect, docs, then manifest. '
                     'Never overwrite historical receipts.'))
    print('Completion manifest recorded.', flush=True)


def docs():
    s = read(DEST / 'SUMMARY.json')
    c = read(finish.OUT / 'CALIBRATION.json')
    t = read(DEST / 'TIMING.json')
    assert not s['remaining_packets'] and not s['opening_survivors']
    assert not s['remaining_caps'] and t['within_four_hour_budget']
    link = '../results/rng_seeded_decks_finish_20261025/completion/'
    anchor = 'october-25-2026-unsandboxed-completion-of-the-frozen-rng-menu'
    next_task = ('Audit the public source behind the alleged Eye '
                 '"false solution" clue, checking the original context.')
    gaps = t['sleep_gaps']
    sleep = ('No sleep gaps above the five-second detection threshold were '
             'observed in the UTC/performance/awake-clock samples.' if not gaps
             else f'{len(gaps)} sleep gaps were recorded and excluded; see the timing receipt.')
    family_names = {'0': 'Distinct-site XGAK', '4': 'Independent-permutation XGAK',
                    '1': 'Shared-class shuffles', '2': 'In-faro cut-conjugate',
                    '3': 'All 2,359 magician banks'}
    table = '\n'.join(
        f"| {family_names[k]} | {v['packets']:,} | {v['seeds']:,} | "
        f"{v['seed_bank_settings']:,} | 0 / 0 |"
        for k, v in sorted(s['families'].items()))
    report = f'''

## October 25, 2026 unsandboxed completion of the frozen RNG menu

**No readable Finnish or English appeared. All 243 remaining cells /486 packets are complete, with zero opening survivors and zero caps.** The owner's current orchestrator prompt authorized this completion. The earlier sandbox process-creation errors are resolved in the owner-selected unsandboxed session: the exact command `python -X utf8 scripts/rng_seeded_decks_finish_20261025.py run` launched directly, with no automatic approval rejection in this session and no bypass. The standing owner authorization section in AGENTS.md is included in this closeout. Earlier approval blocks and setup-error receipts remain historical, unchanged records. [Launch and preservation baseline]({link}LAUNCH.json).

The existing controller, 50 RNG streams, 2,268-cell menu, seed intervals and supplements, banks, shuffles, alphabets, frames, opening filter and scorer remain unchanged. One worker used sixteen native threads and no subagents. Two independent physical-deck plants per RNG/family were checked before target release: **{c['plants']}/70 plants and {c['full_physical_reencryptions']}/630 full-message physical re-encryptions pass**. Both full-range replicates and standard/removal variants are retained. This is retention/re-encryption capability, not unique original-key recovery or original-key gate credit. [Calibration](../results/rng_seeded_decks_finish_20261025/CALIBRATION.json), [frozen plan](../results/rng_seeded_decks_finish_20261025/PLAN.json), [live active-deadline probe](../results/rng_seeded_decks_finish_20261025/DEADLINE_PROBE.json).

| Family | Completed packets | New seed executions | New declared seed/bank settings | Survivors / caps |
| --- | ---: | ---: | ---: | ---: |
{table}

New credited coverage is **{s['new_seed_executions']:,} seed executions /{s['new_seed_bank_settings']:,} declared seed/bank settings**. Combined coverage is **{s['combined_seed_executions']:,} /{s['combined_seed_bank_settings']:,}**, with **{s['combined_complete_cells']:,}/2,268 cells complete**, no remaining packets or cells, and no unresolved caps. The quarantined 1,048,576-seed packet is re-executed as `finish_0000` and credited once; its earlier unreceipted result remains excluded. The 243 cells comprise 44 distinct-site XGAK, 45 independent-permutation XGAK, 88 shared-class, 44 in-faro and 22 magician-bank cells. Exact intervals are independently rebuilt across all historical and new receipts, checking contiguous coverage and supplements with zero duplicated credit. [Summary]({link}SUMMARY.json), [new packet rows]({link}TRIALS.csv), [all-cell interval audit]({link}CELLS.csv), [verification]({link}VERIFICATION.json).

There are **zero target opening survivors, full target outputs, scoring candidates or manual reading items**. No target text exists to decrypt, score or read. The prepared collector retains the fixed equal-message-mean Finnish/English add-one bigram/trigram scorer for any hit; synthetic calibration hits are excluded from target counts. [Survivor/reading receipt]({link}SURVIVORS.json).

The budget retains the original conservative start **{t['start_clock']['utc']}**, including five minutes of initial preparation and all subsequent awake orchestration. Completion accounting at **{t['finish_clock']['utc']}** measures **{t['active_elapsed_seconds']:.3f} awake seconds**, below 14,400; there is no deadline reset or extension. {sleep} Every controller/native process retains its temporary SetThreadExecutionState request and resets it at exit. The native startup/chunk deadline and packet/fallback limits use QueryUnbiasedInterruptTime, so sleep does not consume compute budget or expire an in-flight packet. Each completed packet has a synced immutable receipt followed by an atomic checkpoint. No power settings or power/event logs were accessed. [Timing]({link}TIMING.json).

The earlier blocked-attempt compact receipts, original research sources and historical receipt/asset pins are unchanged. The detailed report's prior contents remain an exact byte prefix. The additive closeout helper redirects the prepared collection outputs into `completion/`, preserving earlier zero-count summaries. The prepared collector initially expected a list where the historical continuation manifest wraps its list in a `files` field; it stopped after writing summary/packet metadata. Those partial outputs and the failing helper version are preserved in ignored storage with hashes. Normalizing that metadata wrapper in the additive helper permits the full preservation and interval audit to finish; no research reruns or search changes occur. New native files, plants, bulk clock logs, complete manifest listings and any displays remain ignored with SHA-256/size manifests. [Metadata correction]({link}COLLECTION_CORRECTION.json), [preservation]({link}PRESERVATION.json), [manifest/regeneration]({link}MANIFEST.json).

This is a complete negative for the frozen finite menu, not an exclusion of other RNGs, seeds, reseeding rules, banks, alphabets, framing or cipher families. No unknown-key fit, original-key gate credit/change, private fixture, historical answer, game process, Steam login, download, contact or external post occurred. No Tier 2 promotion or new research-map node is warranted. Sparse width-one remains retired.

Single proposed next agent-only task: **{next_task}** It requires the next owner/orchestrator direction and is not started here.
'''
    path = ROOT / 'notes/RNG_SEEDED_DECKS_20261024.md'
    assert '## October 25, 2026 unsandboxed completion' not in path.read_text(encoding='utf8')
    with path.open('ab') as out:
        out.write(report.encode('utf8'))
    daily = f'''On October 25, 2026, we completed all 243 remaining settings in the frozen random-seed deck menu.
The 486 packets added {s['new_seed_executions']:,} seed executions; all 2,268 settings now have complete coverage.
No opening survivor, unresolved cap or readable Finnish or English appeared; the original-key gate is unchanged.
The direct unsandboxed launch worked within the existing four-hour awake-time budget; {len(gaps)} sleep gaps and no new approval block were recorded.
The next proposed task audits the original public context of the alleged Eye "false solution" clue.

## RNG-seeded decks - October 25 frozen completion

Owner/orchestrator-authorized Tier 1. [Dated report](RNG_SEEDED_DECKS_20261024.md#{anchor}), [summary]({link}SUMMARY.json), [packets]({link}TRIALS.csv), [cells]({link}CELLS.csv), [timing]({link}TIMING.json), [preservation]({link}PRESERVATION.json).

| Tier 1 hypothesis | Expected observation/test | Result and numerical line |
| --- | --- | --- |
| Frozen seeded XGAK decks reveal natural text. | Complete only the 44 distinct-site and 45 independent-permutation cells; readable messages with exact re-encryption. | **NOTHING:** {s['families']['0']['seeds'] + s['families']['4']['seeds']:,} new seed/settings; 0 survivors/caps. |
| Frozen shared-class seeded shuffles reveal natural text. | Complete the remaining 88 cells under fixed/seeded class assignments. | **NOTHING:** {s['families']['1']['seeds']:,} new seed/settings; 0 survivors/caps. |
| Frozen seeded in-faro cuts reveal natural text. | Complete the remaining 44 cells under unchanged reset/read/framing rules. | **NOTHING:** {s['families']['2']['seeds']:,} new seed/settings; 0 survivors/caps. |
| Frozen seeded magician decks reveal natural text. | Complete the remaining 22 cells against all 2,359 declared banks. | **NOTHING:** {s['families']['3']['seeds']:,} new seed executions /{s['families']['3']['seed_bank_settings']:,} seed/bank settings; 0 survivors/caps. |
| Required plants and timing/checkpoint controls retain capability. | Two plants per RNG/family, physical re-encryption, live deadline stop, synced packet receipts and full interval audit. | **PASS for implementation:** 70 plants /630 physical re-encryptions; 486 checkpoints; all 2,268 cells complete; no gate credit. |

Numerical line: **486/486 packets;243/243 remaining cells;{s['new_seed_executions']:,} new seed executions /{s['new_seed_bank_settings']:,} new seed/bank settings;0 survivors/full target outputs/readings/caps;0 fits/gate credit/change**. Combined: **{s['combined_seed_executions']:,} seed executions /{s['combined_seed_bank_settings']:,} seed/bank settings;2,268/2,268 complete cells**. The quarantined packet was re-executed and credited once. Frozen sources/definitions and all earlier compact receipts remain unchanged. Process creation works unsandboxed; no new approval rejection or bypass occurred. {sleep} No power settings/logs, private fixture, historical answer, game process, login, download, contact or external post occurred. Finite negative only; sparse width-one remains retired.

Single proposed next agent-only task: **{next_task}** Not started here.

## Previous daily summary: blocked completion preparation

'''
    ideas = ROOT / 'notes/IDEAS.md'
    ideas.write_bytes(daily.encode('utf8') + ideas.read_bytes())
    brief = (f'**Unsolved; the frozen random-seed deck menu is complete.** '
             f'The [October 25 completion](notes/RNG_SEEDED_DECKS_20261024.md#{anchor}) '
             f'finished all 243 remaining cells and 486 packets, adding '
             f'{s["new_seed_executions"]:,} seed executions. Combined coverage is '
             f'{s["combined_seed_executions"]:,} seed executions /'
             f'{s["combined_seed_bank_settings"]:,} declared seed/bank settings '
             f'across all 2,268 cells. No opening survivor, unresolved cap or '
             f'readable text appeared. The direct unsandboxed launch worked '
             f'within the retained four-hour awake-time budget. Historical '
             f'receipts and the original-key gate remain unchanged. Next '
             f'proposed task: audit the original public context of the alleged '
             f'Eye "false solution" clue, after new direction.')
    path = ROOT / 'README.md'
    text = path.read_text(encoding='utf8')
    start = text.index('**Unsolved;')
    end = text.index('\n\n', start)
    path.write_text(text[:start] + brief + text[end:], encoding='utf8')
    agents = ROOT / 'AGENTS.md'
    text = agents.read_text(encoding='utf8')
    marker = '# Prepared but launch blocked:'
    status = f'''# Completed: frozen RNG-seeded deck menu, October 25, 2026.

Owner/orchestrator-directed Tier 1 completion launched directly in the owner's
unsandboxed session; earlier process-creation errors are resolved. No new
automatic approval rejection or bypass occurred. All 486 packets /243 remaining
cells finish: {s['new_seed_executions']:,} new seed executions /{s['new_seed_bank_settings']:,}
new declared seed/bank settings. Combined coverage is {s['combined_seed_executions']:,}
seed executions /{s['combined_seed_bank_settings']:,} seed/bank settings;2,268/2,268
complete cells. Zero opening survivors, caps, full target outputs or readable
text. All70 plants /630 physical re-encryptions pass before target release.
The quarantined1,048,576-seed packet is re-executed and credited once; its old
unreceipted result remains excluded. Active elapsed accounting is
{t['active_elapsed_seconds']:.3f} seconds under the unchanged14,400-second budget;
{len(gaps)} sleep gaps are recorded. Temporary per-process sleep requests and synced
checkpoints remain. No power settings or power/event logs were accessed.
Frozen definitions/controller, historical sources/receipts and the original-key
gate remain unchanged; no private fixture, historical answer, game process,
Steam login, download, contact or external post occurred. Detailed appendage
and additive completion receipts are in notes/RNG_SEEDED_DECKS_20261024.md and
results/rng_seeded_decks_finish_20261025/completion/. Finite menu negative only.
Single proposed next agent-only task: {next_task}
It requires new direction; do not start another research task in this run.
Contact remains ruled out and sparse width-one remains retired.

'''
    assert marker in text and '# Completed: frozen RNG-seeded deck menu' not in text
    agents.write_text(text.replace(marker, status + marker, 1), encoding='utf8')
    save(DEST / 'DOCUMENTATION.json', dict(
        utc=finish.utc().isoformat(),
        report_appended=True, prior_report_prefix=read(DEST / 'LAUNCH.json')['report_prefix'],
        tier1_rows=5, plain_english_daily_summary_lines=5,
        standing_owner_authorization_included=True,
        next_task=next_task,
        next_task_source=pin(ROOT / 'notes/AGENT_ONLY_DIRECTIONS_20261024.md'),
        closeout_read_scope_addendum='The exact named directions note was read '
            'only to select the next proposed task, beyond the inherited '
            'computation input allowlist. No proposed test, audio access, '
            'transcription, external lookup or new cipher experiment followed.',
        research_map='Tier 1 finite-menu completion; no new node or Tier 2 promotion.'))
    print('Report appended, Tier 1 rows/daily brief and current status updated.', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['record', 'collect', 'docs', 'manifest'])
    globals()[parser.parse_args().stage]()

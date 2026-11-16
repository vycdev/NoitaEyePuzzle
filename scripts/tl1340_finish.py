"""Compact closeout for the TRAJLAZY1340 STOP branch; no puzzle input reads."""
import os
import sys
sys.dont_write_bytecode = True
import csv
import datetime as dt
import hashlib
import json
import shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/tl1340'
R = ROOT/'results/trajlazy_1340_20261116'
START = dt.datetime.fromisoformat('2026-11-16T21:59:18+00:00')

def read(p):
    return json.loads(Path(p).read_text())

def write(p, value):
    p = Path(p)
    temp = G/'tmp'/('finish_'+hashlib.sha256(str(p).encode()).hexdigest())
    temp.write_text(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False)+'\n')
    temp.replace(p)

def pin(path):
    p = Path(path)
    digest = hashlib.sha256()
    with p.open('rb') as f:
        while chunk := f.read(1024*1024):
            digest.update(chunk)
    return dict(path=str(p.relative_to(ROOT)), bytes=p.stat().st_size,
                sha256=digest.hexdigest())

def fold_pending():
    ledger = ROOT/'notes/IDEAS.md'
    text = ledger.read_text()
    folded = []
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        item = pin(p)
        marker = '<!-- FOLDED1340 '+item['path']+' '+item['sha256']+' -->'
        if marker not in text:
            # The pending files sit one directory below their report targets.
            body = p.read_text().replace('](../', '](')
            text += '\n\n'+marker+'\n'+body.rstrip()+'\n'
        folded.append(item)
    ledger.write_text(text)
    for item in folded:
        (ROOT/item['path']).unlink()
    previous = read(R/'LEDGER_FOLD.json') if (R/'LEDGER_FOLD.json').exists() else []
    write(R/'LEDGER_FOLD.json', previous+folded)

def finish():
    now = dt.datetime.now(dt.timezone.utc)
    elapsed = (now-START).total_seconds()
    assert elapsed < 14400
    stage = read(R/'STAGE1.json')
    checks = read(R/'CORRECTNESS.json')
    assert stage['status'] == 'STOP' and not stage['go']
    assert checks['status'] == 'PASS'
    rows = stage['rows']
    assert len(rows) == 8
    child_events = [json.loads(line) for line in (R/'CHILDREN.jsonl').read_text().splitlines()]
    active = {}
    max_active = 0
    launched = reaped = 0
    for item in child_events:
        if item['event'] == 'launch':
            assert item['pid'] not in active
            active[item['pid']] = item
            launched += 1
            max_active = max(max_active, len(active))
        else:
            assert item['pid'] in active
            active.pop(item['pid'])
            reaped += 1
    assert not active and max_active <= 2 and launched == reaped
    clocks = [json.loads(line) for line in (R/'CLOCK.jsonl').read_text().splitlines()]
    min_free = min(v['free_bytes'] for v in clocks)
    assert min_free >= 6*1024**3
    growth = []
    for language in ('en', 'fi'):
        cells = {str(v['k']): v for v in rows if v['language'] == language}
        for left, right in [('3', '8'), ('8', '14'), ('14', 'all')]:
            a, b = cells[left], cells[right]
            growth.append(dict(language=language, from_k=left, to_k=right,
                node_ratio=b['nodes']/a['nodes'] if a['nodes'] else None,
                elapsed_ratio=b['elapsed_seconds']/a['elapsed_seconds'],
                both_exhaustive=a['exhaustive'] and b['exhaustive'],
                caveat='Capped counts measure observed work, not complete trees; zero-node ratios undefined; all-row budget is4x longer.'))
    write(R/'GROWTH.json', growth)
    skipped = dict(stage2='SKIPPED_RULE', stage3='SKIPPED_RULE',
        reason='Stage1 GO requires EN and FI k14 plus at least one all-row cell; it failed.',
        dev_certificates=0, dev_attempts=0, fresh_certificates=0, fresh_attempts=0,
        null_attempts=0, null_readability='NOT_RUN; no claim about null behavior',
        readable='No new readable plaintext decoded; prose was supplied in synthetic controls only.',
        eye_access=False, family_exclusion=False, owner_gate_credit=False)
    write(R/'SKIPPED.json', skipped)
    next_task = ('Test inverse and trajectory-state MRV branching against the fixed lazy order '
                 'on the English fourteen-row development cell.')
    tracked = dict(date='2026-11-16', step=1340, solver='TRAJLAZY v2',
        family_version='L1249,p43,A27,T0 identity,supplied readers,unknown bijective names',
        known_letters_needed='Unestablished;766/1027 supplied in development',
        budget='300s/cell for3/8/14;1200s/cell for all24EN/19FI prefix-used rows;2workers',
        result='Stage0PASS;Stage1STOP;no new qualifying recovery number', next=next_task)
    write(R/'TRACKED.json', tracked)
    write(R/'AUDIT.json', dict(utc=now.isoformat(), charged_awake_seconds=elapsed,
        limit_seconds=14400, minimum_free_bytes=min_free,
        launched=launched, reaped=reaped, maximum_workers=max_active,
        final_free_bytes=shutil.disk_usage(ROOT).free,
        peak_v2_ladder_worker_rss_bytes=max(v['peak_rss_bytes'] for v in rows),
        peak_recorded_native_rss_bytes=max([v['peak_rss_bytes'] for v in rows]+
            [v['summary']['peak_rss_bytes'] for v in read(R/'V1_LADDER.json')['files']]),
        synthetic_only=True, bulk_writes='generated/tl1340 only',
        venv_edits=False, no_game_or_system_changes=True,
        protected_inputs_unread=True, source_clone_read_only=True))
    # CSV retains exact full-key counts, including independent-row multiplicity.
    fields = ['language', 'k', 'outcome', 'nodes', 'elapsed_seconds', 'first_seconds',
              'root_fixed', 'new_root_move_fixes', 'root_name_fixes',
              'solution_count', 'full_feasible_key_count', 'independent_rows',
              'exhaustive', 'budget_seconds', 'launch_to_reap_seconds']
    with (R/'LADDER.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row[k] for k in fields})
    table = ['|Blank rows|Language|Nodes|Seconds|Root moves + names|Result|Feasible full keys|',
             '|---|---|---:|---:|---:|---|---:|']
    for row in rows:
        count = f"{row['full_feasible_key_count']:,}" if row['exhaustive'] else str(row['full_feasible_key_count'])+' found'
        table.append(f"|{row['k']}|{row['language'].upper()}|{row['nodes']:,}|{row['elapsed_seconds']:.3f}|"
                     f"{row['root_fixed']} + {row['root_name_fixes']}|{row['outcome']}|{count}|")
    tiny_trials = sum(v['naming_trials'] for v in checks['tiny'])
    en3 = checks['en3']
    control = stage['control']
    fi14 = next(v for v in rows if v['language'] == 'fi' and v['k'] == 14)
    note = f'''# TRAJLAZY — step1340, lane1

**No English certificate: the trajectory-pruned lazy search fails the predeclared ladder gate.**
Stage0 **PASS**; Stage1 **STOP**. Stronger propagation solves the eight-row cells, but the larger English and all-row cells do not satisfy GO. Stage2 development decoding and Stage3 fresh plants/null are **SKIPPED_RULE**, each0/0; no new readable plaintext was decoded. Capped searches remain UNKNOWN for family exclusion. Synthetic development only; no Eye read/hash/fit, owner-gate credit or recovery-frontier advance.

The port uses64-bit forward/inverse permutation domains, composition filters and matching/SCC all-different pruning from1335. The unknown reset naming is itself a bijective forward/inverse permutation. L1249 permits only identity, one3-cycle or two disjoint swaps, with row0 identity and the unchanged reader no-double rule. Exact shape existence is checked; when at least two support vertices are required, all compatible shapes contribute to domain pruning. Only the766 known prefix emissions enter the model. The1333 clock/body order and lazy backward move-entry choices remain; every branch invokes trajectory propagation.

Correctness compares complete key sets at5/6/7cards: **72/30/9** solutions, plus the inherited seven-card **4/17,161** move tuples, over **{tiny_trials:,}** independent move/naming trials. All **10,000** identical1333 partials agree (**5,118** extendable/**4,882** inconsistent). Both true43-card keys survive all **116,272** forward root entries; **4,999,696** forward/inverse edge-pair checks establish the inverse mirror. Independent known-key round trips pass **18messages/2,054characters**. English k3 exhausts **15** full keys in **{en3['elapsed_seconds']:.3f}s/{en3['nodes']}nodes**, including the exact old first key. The four-tuple denominator belongs to the seven-card toy, not the43-card English case.

At each cell, the named1333 subset is blank and all other move rows are supplied; “all” means24EN or19FI prefix-used rows.

{chr(10).join(table)}

Root counts are fixed move entries out of1161, including supplied rows, plus fixed names out of43; they precede independent-row completion. Nodes count visited entry-choice children. Every solved rung is exhausted, not just stopped at its first key. Rows absent from every prefix transition factor independently: exact legal completion counts multiply the representative count. English k8 is **15×13,776=206,640** full keys; Finnish k14 has **{fi14['full_feasible_key_count']:,}** full keys from one representative. The tiny factor check matches **672** brute-force keys as **12×56**. Unused rows earn no suffix or language credit. EN node work rises227.2× from k8 to the k14 cap; this does not estimate complete-tree growth. [Ladder/root fixes](../results/trajlazy_1340_20261116/LADDER.csv), [growth](../results/trajlazy_1340_20261116/GROWTH.json), [Stage1](../results/trajlazy_1340_20261116/STAGE1.json).

The unchanged1333 English k3 rerun visits exactly **{control['nodes']:,}nodes** and returns the identical old key in **{control['seconds']:.3f}s** (historical1.130s). Historical1333 k8/14 cells all capped at300s. The new eight-row gain does not meet the required English k14 plus all-row GO. No suffix beam, fresh gate, null readability claim or actual-puzzle run is authorized by these results.

Resource correction: the first English k8 run exhausts206,640keys but stores a689MB receipt and spends141.03s through reaping; its controller was interrupted during redundant Python replay, after all native children exited. Those outputs/source/receipts are preserved. The bounded v2 stores at most256 examples and counts independent unused-row completions, matching that exact206,640 total; the scientific constraints are unchanged. [Correction](../results/trajlazy_1340_20261116/RESOURCE_CORRECTION.json).

|Date|Step|Solver / family version|Known letters needed|Budget / tracked result|
|---|---|---|---|---|
|2026-11-16|1340|TRAJLAZY v2;L1249,p43,A27,readers supplied,names unknown|Unestablished;766/1027 supplied (75%)|300s3/8/14;1200sall;Stage1STOP;no new qualifying recovery number|

Start **2026-11-16T21:59:18Z**; report checkpoint **{now.isoformat()}**, **{elapsed:.1f}/14,400** conservatively charged awake seconds. Initial disk111.77GiB; minimum **{min_free/1024**3:.2f}GiB**; no launch below6GiB. At most **{max_active}** single-thread background workers, **{launched}/{reaped}** children launched/reaped. Task bulk/temp/cache stays under generated/tl1340; the lane2 predecessor clone and other named generated directories were read only. No installation, game/account/contact/post, unrelated-process intervention or system/power/log change. AGENTS and historical receipts remain unchanged; lane1 pending ledger rows are folded and map/artifact checks accompany closeout. [Checks](../results/trajlazy_1340_20261116/CORRECTNESS.json), [audit](../results/trajlazy_1340_20261116/AUDIT.json), [regeneration/bulk](../results/trajlazy_1340_20261116/BULK_MANIFEST.json).

NEXT: {next_task}
'''
    # Keep the compact scientific notation while separating prose and numbers.
    for before, after in [
        ('Stage0', 'Stage 0'), ('Stage1', 'Stage 1'), ('Stage2', 'Stage 2'), ('Stage3', 'Stage 3'),
        ('Stage 1STOP', 'Stage 1 STOP'),
        ('each0/0', 'each 0/0'), ('uses64-bit', 'uses 64-bit'), ('from1335', 'from 1335'),
        ('one3-cycle', 'one 3-cycle'), ('row0', 'row 0'), ('the766', 'the 766'),
        ('The1333', 'The 1333'), ('at5/6/7cards', 'at 5/6/7 cards'),
        ('identical1333', 'identical 1333'), ('true43-card', 'true 43-card'),
        ('18messages/2,054characters', '18 messages / 2,054 characters'),
        ('s/18nodes', ' s / 18 nodes'), ('the43-card', 'the 43-card'),
        ('named1333', 'named 1333'), ('means24EN or19FI', 'means 24 EN or 19 FI'),
        ('out of1161', 'out of 1,161'), ('out of43', 'out of 43'),
        ('rises227.2', 'rises 227.2'), ('unchanged1333', 'unchanged 1333'),
        ('123,485nodes', '123,485 nodes'), ('historical1.130s', 'historical 1.130 s'),
        ('Historical1333', 'Historical 1333'), ('at300s', 'at 300 s'),
        ('exhausts206,640keys', 'exhausts 206,640 keys'), ('a689MB', 'a 689 MB'),
        ('spends141.03s', 'spends 141.03 s'), ('at most256', 'at most 256'),
        ('exact206,640', 'exact 206,640'), ('disk111.77GiB', 'disk 111.77 GiB'),
        ('GiB**', ' GiB**'), ('below6GiB', 'below 6 GiB'),
        ('L1249,p43,A27,readers supplied,names unknown', 'L1249; p=43; A27; readers supplied; names unknown'),
        ('300s3/8/14;1200sall;', '300 s for 3/8/14; 1,200 s for all; '),
    ]:
        note = note.replace(before, after)
    (ROOT/'notes/TRAJLAZY_20261116.md').write_text(note)
    fold_pending()
    ledger = ROOT/'notes/IDEAS.md'
    text = ledger.read_text()
    marker = '<!-- BEGIN_TRAJLAZY_1340 -->'
    if marker not in text:
        text += f'''\n\n{marker}
### TRAJLAZY — step1340

|Date / Tier1 / ID|Hypothesis, expected observation and test|Result and numerical scope|
|---|---|---|
|2026-11-16 /1340-CORRECT|Trajectory pruning with unknown bijective names preserves exactly the L1249 prefix-puzzle keys.|PASS:tiny full sets72/30/9/4;4/17161 toy tuples;10000 partials5118/4882;18messages/2054characters;EN3all15keys;116272 root entries and4999696 mirror pairs.|
|2026-11-16 /1340-POWER|Pruning every lazy entry choice should solve both k14 cells and at least one all-row cell, admitting suffix decoding.|UNCLEAR / STOP:EN3/8exhaust15/206640full keys;FI3/8/14exhaust;larger English/all-row cells failGO at300/1200s. Stage2/fresh/null0/0, no certificate/readable decode or qualifying recovery number. Caps UNKNOWN for exclusion.|
|2026-11-16 /1340-FACTOR|Unread move rows can be counted independently without retaining duplicate prefix explanations.|PASS:672tiny keys=12×56;v2EN8count206640matches preserved full v1 enumeration15×13776. This is a counting/storage correction, not language recovery.|

Tracked row:2026-11-16/1340;TRAJLAZYv2,L1249,p43,A27,readers supplied,names unknown;766/1027known;300s3/8/14,1200sall,2workers;Stage1STOP,frontier unchanged. [Report](TRAJLAZY_20261116.md).

NEXT: {next_task}
<!-- END_TRAJLAZY_1340 -->
'''
    daily = '''<!-- BEGIN_DAILY_STEP1340 -->
## Daily summary — November 16, 2026, step1340

We tested a solver that tracks each card through practice messages with three quarters of the letters supplied.
The small checks matched exhaustive counting, and the saved English case with three missing moves has fifteen possible keys.
The stronger pruning completed the eight-move tests, but the larger searches did not meet the rule for further decoding.
The declared rule stopped development decoding and fresh trials, so no new readable answer or recovery milestone appeared.
The real puzzle stayed untouched, and the next useful experiment is to change which unresolved card relation the solver tries first.
<!-- END_DAILY_STEP1340 -->

'''
    if '<!-- BEGIN_DAILY_STEP1340 -->' not in text:
        text = daily+text
    ledger.write_text(text)
    manifest = dict(utc=now.isoformat(), dependencies=['Python3.12 standard library', 'Apple clang++ C++17', 'node for map tests'],
        regeneration=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/tl1340_run.py build',
                      '/Users/vycdev/eyeloop/venv/bin/python -B scripts/tl1340_run.py checks',
                      '/Users/vycdev/eyeloop/venv/bin/python -B scripts/tl1340_run.py ladder',
                      '/Users/vycdev/eyeloop/venv/bin/python -B scripts/tl1340_finish.py'],
        seeds=dict(tiny=1340001, factor=1340002, extension='1333000+n', old_lazy=1333001),
        caveat='v1 storage-heavy diagnostic outputs preserved; v2 regenerates the same counts without redundant keys. Historical developer inputs must remain at the allowlisted paths.',
        sources=[pin(ROOT/'scripts'/s) for s in ('tl1340_solver.cpp', 'tl1340_oracle.cpp', 'tl1340_run.py', 'tl1340_finish.py')],
        bulk=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()])
    write(R/'BULK_MANIFEST.json', manifest)
    write(R/'CLOSE.json', dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        stage0='PASS', stage1='STOP', stage2='SKIPPED_RULE', stage3='SKIPPED_RULE',
        next=next_task, native_children_reaped=True))
    print(json.dumps(dict(stage0='PASS', stage1='STOP', elapsed=elapsed,
                          children=launched, peak_workers=max_active,
                          note_words=len(note.split()), next=next_task)), flush=True)

if __name__ == '__main__':
    finish()

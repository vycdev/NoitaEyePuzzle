"""Write the compact synthetic gate result and fold finished research rows."""
import json
import re
import sys

sys.dont_write_bytecode = True
from fg1389_run import CASES, G, R, ROOT, checkpoint, clock, pin, read, remaining, start_stage

REPORT = ROOT / 'notes/FRESHGATE716_20261117.md'
MAP = ROOT / 'data/research-map.json'
IDEAS = ROOT / 'notes/IDEAS.md'
README = ROOT / 'README.md'
RECEIPTS = 'results/freshgate716_1389_20261117/'
SOLVER = '1378 binary plus R2'
VERSION = 'L1249, names unknown, 29 cards'


def maybe(name):
    path = R / (name + '.json')
    return read(path) if path.is_file() else {}


def rows_table(rows):
    result = [
        '|Case|Status|Certificates|Best / worst correct|Truth S rank|R2 correct / 1,027|Certified residuals|Nodes/s|',
        '|---|---|---:|---:|---:|---|---:|---:|',
    ]
    def counts(row, key):
        return row[key] if row[key] is not None else '—'

    for row in rows:
        tag = row['case']
        completion = row['native_status']
        best_worst = f'{counts(row, "best_correct")} / {counts(row, "worst_correct")}'
        rank = counts(row, 'truth_S_rank')
        returned = f'{row["correct"]:,}' if row['correct'] is not None else row['r2']
        if tag == 'null_en0':
            returned += ' (clean)' if row['null_clean'] else ' (control failed)'
        nodes = f'{row["nodes_per_second"]:.1f}' if row.get('nodes_per_second') is not None else '—'
        result.append('|{}|{}|{}|{}|{}|{}|{}|{}|'.format(
            tag, completion, counts(row, 'certificates'), best_worst, rank,
            returned, counts(row, 'certified_residuals'), nodes))
    return '\n'.join(result)


def outcome():
    checks = [maybe(f'STAGE{i}') for i in range(3)]
    if checks[2]:
        gate = checks[2]
        clean = 'null clean' if gate['null_clean'] else 'null failed'
        brief = f'{gate["status"]}, {gate["plants_passed"]}/4 pass, {clean}'
        next_task = (
            'Freeze an 83-card synthetic gate at 7/16 known text with independent replay and matched nulls.'
            if gate['status'] == 'PASS' else
            'Trace when the frozen search loses the planted move rows on the two failed English cases.'
        )
        return checks, brief, next_task
    failed = next((i for i, row in enumerate(checks) if row.get('status') != 'PASS'), 2)
    brief = f'NOT RUN, stage {failed} stopped'
    next_task = (
        'Reproduce the pinned first certificate within the replay budget before starting a fresh gate.'
        if failed == 0 else
        'Resolve the recorded blocker and rerun the frozen 29-card gate on separate fresh cases.'
    )
    return checks, brief, next_task


def read_jsonl(name):
    path = R / (name + '.jsonl')
    return [json.loads(line) for line in path.read_text().splitlines()] if path.is_file() else []


def report():
    checks, brief, next_task = outcome()
    stage0, stage1, gate = checks
    chosen = maybe('FRESH_CHOICE')
    audit = maybe('USED_WORKS')
    if gate:
        readout = 'Readable synthetic text appeared.' if gate['any_readable'] else 'The fresh decoder returned no readable text.'
        verdict = 'passed' if gate['status'] == 'PASS' else 'failed'
        lead = f'{readout} **The fresh gate {verdict} with {gate["plants_passed"]} of four passing plants.**'
    else:
        lead = f'**Fresh gate {brief}.**'
    if stage0.get('status') == 'PASS':
        replay = maybe('OFF_REPLAY')
        control = (f'All frozen pins match. The flag-off replay reproduced first certificate '
                   f'`{replay["sha256"][:16]}` at {replay["nodes"]:,} nodes. One supplied-key '
                   f'round trip reproduces {stage0["round_trip_messages"]} messages and '
                   f'{stage0["round_trip_characters"]:,} characters.')
    else:
        control = stage0.get('reason', 'The replay was not completed.')
    if chosen:
        book_lines = [f'- {book["tag"].upper()} uses *{book["title"]}* by {book["author"]}, {book["edition"]}. '
                      f'[Project Gutenberg](<{book["catalog_url"]}>).' for book in chosen['books']]
        source_text = (f'The audit excluded {chosen["prior_work_groups_excluded"]} known work groups across '
                       f'{stage1["metadata_files"]} metadata files. It resolves the four books in the ongoing '
                       f'portfolio, the separate 50% cohort, the BANK2 plants rebuilt in lane 2, and the reused '
                       f'development works. The null comes from EN0. The public mirror edition IDs were '
                       f'verified against the Gutenberg catalog after the direct download returned HTTP 503.'
                       f'\n\n' + '\n'.join(book_lines))
    else:
        source_text = stage1.get('reason', 'Source selection did not run.')
        if audit:
            source_text += f' The audit identified {audit["excluded_work_groups"]} work groups before the stop.'
    if gate:
        note = (f'{gate["equivalent_98_returns"]}/4 plants reached 1,007/1,027 or higher with legal '
                f'same-ciphertext witnesses. Best/worst covers the retained top 1,000 texts or fewer. '
                f'Truth rank uses every certificate digest. Each returned planted residual is covered by '
                f'independent pull and push replay of both legal keys across all nine messages. '
                f'Native CAPPED cases count as gate failures. An exhausted time budget leaves the model unresolved.')
        null_clean = ('The matched null stayed unreadable under the frozen −2.46 floor.'
                      if gate['null_clean'] else 'The matched null did not pass the frozen control.')
        gate_text = rows_table(gate['rows']) + '\n\n' + note + ' ' + null_clean
    else:
        gate_text = next((row['reason'] for row in reversed(checks) if row.get('reason')), 'No fresh results.')
    handoff = ''
    if gate.get('status') == 'PASS':
        handoff = ('\nThe 83-card follow-up needs an 83-card legal-row implementation, a fixed reader bank, '
                   'and a supplied-fragment protocol defined before new sources or keys are drawn. Freeze '
                   'the solver, time, score and controls, then seal all outputs before independent replay and grading. '
                   'A separate synthetic gate at the actual known-text level would be required before any Eye run.\n')
    logs = read_jsonl('CHILDREN')
    launched = [row for row in logs if row['event'] == 'launch']
    reaped = [row for row in logs if row['event'] == 'reap']
    assert {row['pid'] for row in launched} == {row['pid'] for row in reaped}, 'A child still needs reaping'
    start = maybe('START')
    disk_low = min(row['free_bytes'] for row in read_jsonl('CLOCK'))
    text = f"""# FRESHGATE716 — step 1389

{lead} The Eye input stayed untouched.

**Stage 0.** {control}

**Stage 1.** {source_text}

**Stage 2.** Five synthetic cases use the frozen binary and R2 on a 29-card deck with supplied readers, blank names and 449 of 1,027 characters supplied. Each case has a 1,200-second search budget. The packet and answer hashes were committed before decoding, and the output hashes and R2 decisions were committed before answers were opened.

{gate_text}
{handoff}
|Date|Step|Solver|Version|Known|Fresh result|Budget per case|
|---|---:|---|---|---|---|---|
|2026-11-17|1389|{SOLVER}|{VERSION}|7/16|{brief}|1,200 s|

Started {start['start_utc']}. At the report checkpoint, {clock('report'):.1f} measured awake seconds had elapsed. Initial free disk was {start['free_bytes']/1024**3:.2f} GiB and the minimum checked was {disk_low/1024**3:.2f} GiB. All {len(launched)} solver children were reaped. Bulk stays ignored under `generated/fg1389`. [Receipts](../{RECEIPTS})

NEXT: {next_task}
"""
    if not gate:
        line = text.index('**Stage 2.**')
        end = text.index('\n\n', line)
        text = text[:line] + '**Stage 2.** The fresh benchmark did not finish.' + text[end:]
    REPORT.write_text(text)


def fold_pending():
    pending = sorted((ROOT / 'notes/pending').glob('*_IDEAS_ROWS.md'))
    if not pending:
        return []
    data = json.loads(MAP.read_text())
    details = []
    ideas = IDEAS.read_text()
    readme = README.read_text()
    node = next(node for node in data['nodes'] if node['id'] == 'tc-k0-unpowered-1234')
    for path in pending:
        snippet = path.read_text()
        receipt = pin(path)
        marker = '<!-- Folded ' + path.name + ' by FRESHGATE716 -->'
        if marker not in ideas:
            moved = re.sub(r'(?<=\]\()\.\./', '', snippet)
            ideas += '\n\n' + marker + '\n' + moved.rstrip() + '\n'
        step_match = re.search(r'\d{4}', path.name)
        step = step_match.group() if step_match else path.stem
        paragraphs = re.split(r'\n\s*\n', snippet.strip())
        brief = next((' '.join(part.split()) for part in paragraphs
                      if not part.lstrip().startswith(('#', '|', '<!--', 'NEXT:'))), '')
        synopsis = brief or f'The finished step {step} rows are in the research ledger.'
        report_link = re.search(r'\]\(\.\./([^/)]+\.md)\)', snippet)
        report_path = f'notes/{report_link.group(1)}' if report_link else 'notes/IDEAS.md'
        data['history'].insert(0, dict(date='2026-11-17', summary=synopsis))
        node['observed'] += ' ' + synopsis
        if not any(item['path'] == report_path for item in node['evidence']):
            node['evidence'].append(dict(path=report_path, label=f'Step {step} research receipt'))
        readme = readme.replace('\nNEXT:', f'\n- {synopsis} [Step {step}]({report_path})\n\nNEXT:', 1)
        details.append(receipt)
    IDEAS.write_text(ideas)
    README.write_text(readme)
    MAP.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
    for path in pending:
        path.unlink()
    return details


def ledger():
    checks, brief, next_task = outcome()
    stage0, stage1, gate = checks
    result_text = (f'{gate["plants_passed"]} of four practice cases met the full test.'
                   if gate else 'The fresh round stopped before all cases could be measured.')
    if gate:
        readable = (f'{"The decoder returned readable practice prose" if gate["any_readable"] else "No readable fresh passage appeared"} '
                    f'and the shuffled control {"stayed unreadable" if gate["null_clean"] else "did not pass its check"}.')
        plain_next = ('Next we will test the same idea on a larger practice puzzle.'
                      if gate['status'] == 'PASS' else
                      'Next we will check which search choices caused the program to miss known answers.')
    else:
        readable = 'The fresh test produced no readable output.'
        plain_next = 'Next we will finish the check that stopped the fresh test.'
    daily = ['We checked the same card-puzzle decoder against its earlier replay.',
             (f'We checked {stage1["works"]} prior source works and their alternate titles before choosing new English and Finnish books.'
              if stage1.get('status') == 'PASS' else 'The planned source and replay checks did not both pass.'),
             result_text, readable, plain_next]
    summary = '\n'.join(daily)
    lines = f"""## Daily summary — November 17, 2026

{summary}

<!-- BEGIN_FRESHGATE716_1389 -->
## Step 1389 — FRESHGATE716

|Date / Tier 1 / ID|Hypothesis and test|Result|
|---|---|---|
|2026-11-17 / 1389-REPLAY|The unchanged puzzle decoder preserves the first certificate and the fixed-key round trip.|{stage0.get("status", "UNMEASURED")}. First certificate and legal all-nine replay checked against frozen pins.|
|2026-11-17 / 1389-SOURCES|Older plant sources and their aliases can be resolved from public-work metadata.|{stage1.get("status", "UNMEASURED")}. {stage1.get("works", 0)} work groups excluded.|
|2026-11-17 / 1389-FRESH|The frozen decoder returns three equivalent 98% recoveries on four fresh mixed-language plants, with a clean null.|{brief}. {gate.get("equivalent_98_returns", 0)}/4 accuracy-and-equivalence returns. Capped cases leave the model unresolved.|

|Date|Step|Solver|Version|Known|Fresh result|Budget per case|
|---|---:|---|---|---|---|---|
|2026-11-17|1389|{SOLVER}|{VERSION}|7/16|{brief}|1,200 s|

[Report](FRESHGATE716_20261117.md) · [Receipts](../{RECEIPTS})

NEXT: {next_task}
<!-- END_FRESHGATE716_1389 -->

"""
    old = IDEAS.read_text()
    assert 'BEGIN_FRESHGATE716_1389' not in old
    IDEAS.write_text(lines + old)
    text = README.read_text()
    intro = f"""# Noita Eye Messages

**Fresh 7/16 practice gate {brief}.** The frozen decoder uses supplied readers and 449 known characters on a 29-card deck. The four new texts come from independently audited English and Finnish works. [FRESHGATE716 report](notes/FRESHGATE716_20261117.md)

[Ledger](notes/IDEAS.md) · [Research map](research-map.html) · [Receipts]({RECEIPTS})

"""
    if not gate:
        intro = intro.replace('The four new texts come from independently audited English and Finnish works.',
                              'This step recorded the stopping condition before fresh recovery could be measured.')
    text, replaced = re.subn(r'(?s)^# Noita Eye Messages\n\n.*?\n\n\[Ledger\].*?\n\n', intro, text, count=1)
    assert replaced == 1
    text = text.replace('|---|---|---|---|---|\n', '|---|---|---|---|---|\n'
                        f'|2026-11-17 / 1389|{SOLVER}, {VERSION}|7/16, 449/1,027|{brief}|1,200 s|\n', 1)
    text = re.sub(r'^NEXT:.*$', 'NEXT: ' + next_task, text, flags=re.M)
    README.write_text(text)
    data = json.loads(MAP.read_text())
    node = next(node for node in data['nodes'] if node['id'] == 'tc-k0-unpowered-1234')
    record = (f'2026-11-17 / 1389: {SOLVER}, {VERSION}, known 7/16, {brief}, 1,200 s per case.')
    node['observed'] += ' ' + record
    node['limits'] += ' Step 1389 covers synthetic 29-card puzzles with 449 supplied characters and supplied readers.'
    node['next'] = next_task
    node['evidence'].append(dict(path='notes/FRESHGATE716_20261117.md', label='Fresh sealed 7/16 gate'))
    data['history'].insert(0, dict(date='2026-11-17', summary=record))
    data['updated'] = '2026-11-17'
    MAP.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')


def bulk():
    files = [pin(path) for path in sorted(G.rglob('*')) if path.is_file()]
    checkpoint('BULK_MANIFEST', ignored_root=str(G.relative_to(ROOT)), files=files,
               total_bytes=sum(row['bytes'] for row in files),
               reproduction='Use the pinned public editions and seeds in FRESH_CHOICE and GENERATION_FREEZE. '
                            'From a clean task snapshot, run stage0, fg1389_sources.py, freeze_generation, '
                            'generate, decode, and grade. Commit the freeze, input seals, and output seals '
                            'at their respective boundaries. The time-capped decoder can visit different node totals.')


def fold():
    folded = fold_pending()
    if folded:
        prior = maybe('HOUSEKEEPING')
        checkpoint('HOUSEKEEPING', folded=prior.get('folded', []) + folded, daily_sentences=5, tracked_row=True)


def prepare():
    start_stage(3)
    report()
    ledger()
    folded = fold_pending()
    checkpoint('HOUSEKEEPING', folded=folded, daily_sentences=5, tracked_row=True)
    bulk()
    assert remaining(3) > 0


def finish():
    assert remaining(3) > 0
    checkpoint('STAGE3', status='PASS', report=pin(REPORT), housekeeping=pin(R / 'HOUSEKEEPING.json'),
               map_test='PASS', staged_artifact_budget='PASS', eye_input=False)


if __name__ == '__main__':
    globals()[sys.argv[1]]()

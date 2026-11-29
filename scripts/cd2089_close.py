"""Close the synthetic stop branch and record the finite crib-screen result."""

from collections import Counter
import json
import re
import shutil
import subprocess

from ft1578_runtime import ROOT, environment, pin, read, write
from cd2089_audit import close_audit, read_rows
from cd2089_banks import OUT, WORK
from cd2089_run import BUILD, checkpoint

DAY = '2026-11-29'
REPORT = 'notes/CRIBDRAG_20261129.md'
MAP = ROOT / 'data/research-map.json'
LEDGER = ROOT / 'notes/IDEAS.md'
NODE = 'cribdrag-2089-short-refutation'


def launch_statistics():
    labels = read(OUT / 'PILOT_PACKETS.json')['labels']
    thirty = {r['tag']: r for r in read_rows(WORK / 'pilot30.jsonl')}
    longer = {r['tag']: r for r in read_rows(WORK / 'pilot120.jsonl')}
    result = {}
    for cap, rows in ((30, thirty), (120, thirty | longer)):
        if not rows or (cap == 120 and not longer):
            continue
        result[cap] = dict()
        for target, kind, name in (('plant', 'bank', 'bank'), ('plant', 'near', 'near'),
                                   ('plant', 'true', 'true'), ('shuffle', None, 'null')):
            states = Counter()
            for tag, meta in labels.items():
                if meta['target'] != target or (kind is not None and meta['kind'] != kind):
                    continue
                row = rows.get(tag, {})
                if row.get('key'):
                    states['KEY'] += 1
                elif cap == 120 and tag not in longer and row.get('status') == 'CAPPED':
                    states['UNMEASURED_AT_120'] += 1
                else:
                    states[row.get('status', 'UNRUN')] += 1
            result[cap][name] = dict(states)
    write(OUT / 'REFUTATION_COUNTS.json', dict(by_cap=result,
          calls_120=len(longer), outcomes_120_native=dict(Counter(r['status'] for r in longer.values()))))
    return result, len(longer)


def retention():
    files = [p for p in WORK.rglob('*') if p.is_file() and not p.is_symlink()]
    total = sum(p.stat().st_size for p in files)
    removed = []
    transient = WORK / 'tmp'
    if total > (1 << 30) and transient.is_dir():
        ignored = subprocess.run(['git', 'check-ignore', str(transient)], cwd=ROOT,
                                 stdout=subprocess.DEVNULL, check=False, timeout=20)
        assert ignored.returncode == 0
        removed = [str(transient.relative_to(ROOT))]
        shutil.rmtree(transient)
        files = [p for p in files if not p.is_relative_to(transient)]
    write(OUT / 'RETAINED.json', dict(bytes=sum(p.stat().st_size for p in files), files=len(files), removed=removed,
          build=[pin(BUILD / f) for f in ('js2005-v1', 'mf1956_vm.dylib')],
          sealed_packets=pin(OUT / 'PILOT_PACKETS.json'), protocol=pin(OUT / 'PILOT_PLAN.json'),
          bank_order=pin(OUT / 'SCREENED_PATTERNS.json'), bank_arrays=pin(WORK / 'BANK_PATTERNS.json'),
          replay_clock=pin(OUT / 'START.json'), raw_journals=[pin(p) for p in sorted(WORK.glob('pilot*.jsonl'))],
          included_directories=[str(p.relative_to(ROOT)) for p in sorted(WORK.iterdir()) if p.is_dir()]))


def pending(text):
    prior = read(OUT / 'LEDGER_FOLD.json') or dict(folded=[])
    files = sorted((ROOT / 'notes/pending').glob('*_IDEAS_ROWS.md'))
    for p in files:
        item = pin(p)
        body = p.read_text().strip().replace('(../../results/', '(../results/').replace('(../notes/', '(')
        body = re.sub(r'\(\.\./([^/()]+\.md)(?=[)#])', r'(\1', body)
        if item['sha256'] not in text:
            text += f"\n\n<!-- Folded in step 2089 · {item['path']} · {item['sha256']} -->\n\n{body}\n"
        if item not in prior['folded']:
            prior['folded'].append(item)
    tree = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', 'origin/main', 'notes/pending'],
                                   cwd=ROOT, timeout=20, text=True).splitlines()
    asked = [f'notes/pending/step{step}_IDEAS_ROWS.md' for step in (2087, 2088)]
    prior['requested_missing_on_origin'] = [p for p in asked if p not in tree and
                                           p not in {x['path'] for x in prior['folded']}]
    write(OUT / 'LEDGER_FOLD.json', prior)
    return text, files


def update_ledger(observed, daily, budget):
    text, folded = pending(LEDGER.read_text())
    start, end = '<!-- Step 2089 daily entry -->', '<!-- End step 2089 daily entry -->'
    if start in text:
        left, body = text.split(start, 1)
        _, right = body.split(end, 1)
        text = left + right.lstrip('\n')
    entry = f'''{start}

## Daily summary on November 29, 2026 UTC for step 2089

{daily}

| Step / tier | Hypothesis | Test | Result |
| --- | --- | --- | --- |
| 2089 / 1 | Thirty opening equality cells per body can rule out wrong recorded guesses quickly and preserve the true opening. | Eight practice sheets, 20 recorded guesses and 20 near misses each, paired tree-preserving shuffles and the frozen js2005-v1 reader. | **PILOT STOP.** {observed} [Report](CRIBDRAG_20261129.md) |

| Date | Step | Solver | Setting | Cells per body | Result | Budget |
| --- | --- | --- | --- | --- | --- | --- |
| {DAY} | 2089 | js2005-v1 | Exact width 16, equality-only | 30 | {observed} | {budget} [Tracked row](../results/cribdrag_2089_20261129/TRACKED_ROW.json) |

{end}

'''
    LEDGER.write_text(entry + text)
    for p in folded:
        p.unlink()


def update_map(observed, next_task):
    content = MAP.read_text()
    record = dict(id=NODE, parent='deck-shuffles', kind='test', status='inconclusive',
                  title='Thirty-cell Separator opening-guess pilot',
                  entryCondition='Only synthetic glyph sheets and the first 30 equality cells per message. Exact width-16 reader.',
                  rule='Require at least 90% of wrong openings proved impossible, no false keys and no true crib refuted before a sealed gate.',
                  observed=observed, description='Tier 1 step 2089 on November 29, 2026.',
                  limits='Replay and refutation evidence comes from eight practice sheets. The target and its matched shuffles stayed gated.',
                  next=next_task, revisitWhen='A synthetic calibration clears the refutation threshold and the full blind gate passes.',
                  evidence=[dict(label='Step 2089 report', path=REPORT),
                            dict(label='Refutation counts', path='results/cribdrag_2089_20261129/REFUTATION_COUNTS.json')])
    if NODE in content:
        assert record in json.loads(content)['nodes']
        return
    cut = content.rfind('\n  ]')
    assert cut > 0 and json.loads(content)['nodes']
    node_text = '\n'.join('    ' + line for line in json.dumps(record, ensure_ascii=False, indent=2).splitlines())
    MAP.write_text(content[:cut] + ',\n' + node_text + content[cut:])


def close():
    stage = read(OUT / 'STAGE1.json')
    assert stage['status'] == 'FAIL'
    audit = close_audit()
    stats, longer = launch_statistics()
    short = stats[30]
    fit = stats.get(120, short)
    bank = read(OUT / 'BANKS.json')
    total = bank['totals']['qualifying']
    short_n = sum(short[name].get('KEYLESS', 0) for name in ('bank', 'near'))
    long_n = sum(fit[name].get('KEYLESS', 0) for name in ('bank', 'near'))
    control_keys = fit['null'].get('KEY', 0)
    null_proved = fit['null'].get('KEYLESS', 0)
    actual_120_caps = sum(fit[name].get('CAPPED', 0) for name in ('bank', 'near')) if longer else 0
    truth_keys = fit['true'].get('KEY', 0) + sum(r['key'] for r in stage['true_second_pass'].values())
    wrong_keys = sum(fit[name].get('KEY', 0) for name in ('bank', 'near'))
    practice_reads = [r for r in audit['true_by_sheet'].values() if r.get('read')]
    next_task = ('Have lane 3 finish a longer, synthetic-only refutation run on the saved near misses before any new gate.'
                 if actual_120_caps > 32 else
                 'Test an 8–16 move-size union on fresh practice cribs before proposing any Eye screen.'
                 if stage.get('decisive_stop', '') and 'true practice' in stage['decisive_stop'] else
                 'Use the saved synthetic counterexamples to test why the short exact-width reader cannot safely reject wrong openings.')
    cause = stage.get('decisive_stop') or 'Neither tested cap met all pilot conditions within the run budget.'
    checkpoint('STAGE2', status='GATED', reason=cause, fresh_plants=0, calls=0, cpu_seconds=0)
    checkpoint('STAGE3', status='GATED', reason='Stage 2 was not entered.', eye_files_opened=0, eye_attempted=0,
               eye_keys=0, eye_nulls_attempted=0, unscreened_patterns=total, cpu_seconds=0)
    observed = (f'{short_n}/320 wrong cribs proved keyless at 30 CPU s. '
                + (f'{long_n}/320 proofs established by 120 CPU s before stop. ' if longer else '')
                + f'{wrong_keys} wrong-crib keys and {control_keys} shuffle keys. No cap qualified. Zero Eye calls.')
    budget = f'30 and 120 CPU s, two workers, 12,600 awake seconds, {stage["child_cpu_seconds"]:,.2f} pilot CPU s.'
    write(OUT / 'TRACKED_ROW.json', dict(date=DAY, step=2089, solver='js2005-v1',
          setting='Separator16, exact 16-card space move, equality pattern only', cells_per_body=30,
          result=observed, budget=budget, actual_eye=dict(screened=0, keys=0, shuffles=0, remaining=total)))
    daily = ('We checked which recorded guesses cover the opening of all nine puzzle messages.\n'
             f'We found {total:,} distinct patterns long enough for the reader.\n'
             f'The reader ruled out {short_n} of 320 wrong guesses on practice sheets within half a minute each.\n'
             'The practice test fell short of the rule for going on to the test with hidden answers.\n'
             'The original puzzle stayed closed and no readable Eye text appeared.')
    update_ledger(observed, daily, budget)
    update_map(observed, next_task)
    price = audit['price'][0]
    p30 = stage['cap30']['by_group']
    p120 = stage['cap120']['by_group'] if stage['cap120'] else None
    p30_min, p30_max = (p30['plant/near']['proof_cpu_s'][edge] for edge in ('min', 'max'))
    near_120 = fit['near'].get('KEYLESS', 0)
    truth_caps = fit['true'].get('CAPPED', 0)
    null_caps = short['null'].get('CAPPED', 0)
    extended = (f'At 120 CPU seconds, {long_n}/320 wrong cribs had proofs, including {near_120}/160 near misses. '
                f'The extension launched {longer} additional calls. {cause}\n\n' if longer else f'{cause}\n\n')
    if p120 and p120['plant/near']['proof_cpu_s']:
        proof_120 = p120['plant/near']['proof_cpu_s']
        extended += f'Near-miss proofs at either cap took {proof_120["min"]:.2f}–{proof_120["max"]:.2f} CPU seconds.\n\n'
    extra = audit['smoke_completed_cpu_s'] + audit['holdout_correction']['excluded_cpu_s']
    opener = (f'**Readable practice text appeared on {len(practice_reads)} true cribs.** ' if practice_reads else '')
    table = '\n'.join(f'| {row["bank"]} | {row["counts"]["qualifying"]:,} | {row["counts"]["too_short"]:,} |'
                      for row in bank['banks'] if row['recorded'])
    note = f'''# Separator crib drag · Step 2089

{opener}**Neither cap met the pilot rule.** The sealed gate stayed closed, and all {total:,} recorded patterns remain untested on the original puzzle. The practice reader found {wrong_keys} replaying keys on wrong cribs. [Pilot](../results/cribdrag_2089_20261129/STAGE1.json) · [Eye disposition](../results/cribdrag_2089_20261129/STAGE3.json)

## Recorded guesses

The reader needs 30 cells after the frame in each of nine bodies. The eligible patterns satisfy every shared prefix and fork. There were zero eligible-length tree failures, alphabet failures or duplicate patterns. A legal separated bank and its space move ensure different adjacent glyphs even when the plaintext repeats a letter. The step 1583, 1589 and 1613 reports describe practice material and publish no Eye guess bank. [Inventory](../results/cribdrag_2089_20261129/BANKS.json)

| Bank | Eligible | Short |
| --- | ---: | ---: |
{table}

Step 980 preserves the longer candidates behind some step 1129 cuts. Step 1132's full menu was regenerated byte for byte from archived forms. The 400 step 980 decoys are identified separately in the saved order. [Ordered pattern manifest](../results/cribdrag_2089_20261129/SCREENED_PATTERNS.json)

## Practice test

The frozen launcher, guard and SAT backend matched their hashes. A new known-key sheet replayed all nine bodies. The eight trial sheets had move sizes 8–16 and held-out books relative to the archived reader panels, while the reader retained its frozen exact size 16. Each sheet and its glyph shuffle received the same 41 cribs. At 30 CPU seconds the recorded guesses went keyless {short['bank'].get('KEYLESS', 0)}/160 and near misses {short['near'].get('KEYLESS', 0)}/160. Near-miss proofs took {p30_min:.2f}–{p30_max:.2f} CPU seconds. At the final attempted cap, {truth_caps}/8 true cribs timed out and {truth_keys} gave legal keys. The shuffles yielded {control_keys} keys in 328 calls at 30 CPU seconds, with {null_proved} proofs and {null_caps} timeouts. [Refutation counts](../results/cribdrag_2089_20261129/REFUTATION_COUNTS.json) · [Input packets](../results/cribdrag_2089_20261129/PILOT_PACKETS.json)

{extended}The {price['plant_bank_sample_n']} timing samples from the recorded step 980 bank averaged {price['mean_cpu_s']:.3f} CPU seconds. At that rate a short pass over {total:,} patterns costs about {price['short_pass_point_cpu_s']:,.0f} CPU seconds. That is {price["short_pass_point_cpu_s"] / 7200:.2f} hours at ideal two-worker utilization. The estimate uses practice sheets and excludes second-pass costs, target shuffles and any timing difference for the step 1132 forms. [Price audit](../results/cribdrag_2089_20261129/AUDIT.json)

Started 13:14:56 UTC with 78 GiB free. The primary pilot used {stage['child_cpu_seconds']:,.2f} CPU seconds. Setup and source-overlap corrections add {extra:,.2f} measured child CPU seconds plus at most 181.5 seconds across three interrupted batches. {audit['holdout_correction']['carried_exact_calls']} completed rows carried forward on identical input hashes. The initial file-name listing exceeded the intended receipt scope. Content reads used named public data and receipts. The frozen build, protocol, packets, ordered manifest and corrected pilot traces were retained. [Corrections](../results/cribdrag_2089_20261129/HOLDOUT_TIMING.json) · [Retained files](../results/cribdrag_2089_20261129/RETAINED.json)

NEXT: {next_task}
'''
    (ROOT / REPORT).write_text(note)
    retention()
    checkpoint('CLOSEOUT', status='COMPLETE', stage1_cpu_seconds=stage['child_cpu_seconds'],
               measured_excluded_cpu_seconds=extra, interrupted_cpu_ceiling_s=181.5,
               cap30_proofs=short_n, cap120_proofs=long_n if longer else None,
               frozen_cap=None, eye_calls=0, remaining_patterns=total, next=next_task)


if __name__ == '__main__':
    environment(WORK / 'tmp')
    close()

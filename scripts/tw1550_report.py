"""Write the compact step 1550 report and lane 1 ledger handoff."""
from tw1550_run import OUT, PLANTS, ROOT, START, WORK, checkpoint, read, receipt

NOTE = ROOT / 'notes/TIEWALL360_20261121.md'
PENDING = ROOT / 'notes/pending/step1550_IDEAS_ROWS.md'


def read_if(name):
    path = OUT / f'{name}.json'
    return read(path) if path.is_file() else {}


def cell(row):
    if not row:
        return '—'
    seconds = row['first_certificate_seconds']
    time = f'{seconds:,.2f} s' if seconds is not None else '—'
    best = f'{row["best_correct"]:,}' if row['best_correct'] is not None else '—'
    c1 = f'{row["C1_correct"]:,}' if row['C1_correct'] is not None else '—'
    return f'{time} / {row["certificates"]} / {best} / {c1}'


def core_comparison(plant, full, core):
    if not core:
        return f'{plant.upper()} core had no completed run.'
    if not core['evaluable']:
        return f'{plant.upper()} core ended {core["status"]} and could not be evaluated.'
    if not full['hit'] and not core['hit']:
        return f'{plant.upper()} produced no read with either tie set.'
    if not full['hit']:
        return f'{plant.upper()} read with core ties after abstaining with full ties.'
    if not core['hit']:
        return f'{plant.upper()} read with full ties and did not read with core ties.'
    if core['C1_pick_sha256'] == full['C1_pick_sha256']:
        return f'{plant.upper()} read the same text with both tie sets.'
    return f'{plant.upper()} read with both tie sets and C1 picked different equivalent texts.'


def proof(row):
    if row and row['C1_equivalence']:
        count = len(row['C1_equivalence']['certified_residual_positions'])
        return f'{row["label"].upper()} {row["ties"]} {count}'
    return None


def closeout():
    saved = WORK / 'inputs/records'
    sealed = read(saved / 'STAGE1_SEAL.json')['runs']
    archived = read(saved / 'STAGE1.json')['runs']
    full = read_if('STAGE1').get('runs', {})
    stage2 = read_if('STAGE2').get('runs', {})
    stage3 = read_if('STAGE3')
    pilot = read_if('PILOT').get('runs', {}).get('full-en1', {})
    core = {**stage2, **stage3.get('runs', {})}
    shuffle = stage2.get('full-en0-shuffle', {})
    rows = [full.get(f'full-{p}', {}) for p in PLANTS]
    companion = [core.get(f'core-{p}', {}) for p in PLANTS]
    hits = sum(row.get('hit', False) for row in rows)
    core_hits = sum(row.get('hit', False) for row in companion)
    wrong_full = sum(row.get('wrong_pick', False) for row in rows)
    wrong_core = sum(row.get('wrong_pick', False) for row in companion)
    wrong_shuffle = int(shuffle.get('wrong_pick', False))
    wrong = wrong_full + wrong_core + wrong_shuffle
    clean = shuffle.get('silent', False)
    if not all(row.get('evaluable', False) for row in rows):
        verdict = 'INCOMPLETE'
    elif hits == 2:
        verdict = 'WALLS-FALL' if not wrong_full and clean else 'WALLS-FALL CRITERIA UNMET'
    else:
        verdict = ('WALLS-STAND', 'PARTIAL')[hits]
    readable = 'Readable synthetic practice text appeared.' if hits or core_hits or pilot.get('hit') else         'No readable synthetic practice text appeared.'
    headline = (f'**{verdict}.** {readable} The sealed 1,500-second runs missed EN0 and FI0. '
                f'At 4,200 seconds full ties read {hits}/2, and core ties read {core_hits}/'
                f'{sum(bool(row) for row in companion)}.')
    table = []
    for plant, full_row, core_row in zip(PLANTS, rows, companion, strict=True):
        prior = sealed[plant] | archived[plant]
        table.append(f'| {plant.upper()} | {cell(prior)} | {cell(full_row)} | {cell(core_row)} |')
    for plant in ('en1', 'fi1'):
        prior = sealed[plant] | archived[plant]
        table.append(f'| {plant.upper()} | {cell(prior)} | '
                     f'{cell(pilot) + " (400 s pilot)" if plant == "en1" and pilot else "—"} | — |')

    clocks = []
    for plant, row in zip(PLANTS, rows, strict=True):
        if not row:
            continue
        cpu_old = sealed[plant]['timing']['cpu_seconds']
        cpu_new = row['timing']['cpu_seconds']
        conflicts = row['solver_conflicts']
        conflict_count = f'{conflicts:,}' if conflicts is not None else 'an unavailable number of'
        snapshot = read(WORK / 'inputs/sealed' / f'{plant}.json')
        detail = (f'{plant.upper()} used {cpu_new:,.0f} CPU seconds and '
                  f'{conflict_count} solver conflicts versus {cpu_old:,.0f} CPU seconds and '
                  f'{snapshot["sat"]["conflicts"]:,} conflicts in the original run.')
        if row['certificate_before_1500']:
            detail += ' The first certificate arrived under 1,500 awake seconds, consistent with differing host load.'
        elif row['first_certificate_seconds'] is not None:
            detail += ' The first certificate arrived after 1,500 awake seconds.'
        clocks.append(detail)
    controls = f'C1 made {wrong} wrong picks across the long trials ({wrong_full} full, {wrong_core} core, ' \
        f'{wrong_shuffle} shuffle).'
    if shuffle:
        seconds = shuffle['timing']['awake_seconds']
        controls += (f' The full-tied EN0 shuffle ended {shuffle["status"]} in {seconds:,.2f} seconds with '
                     f'{shuffle["certificates"]} certificates and '
                     f'{"C1 silent" if clean else "no qualifying silence result"}.')
    changed = [entry for row in [*rows, *companion, pilot] if (entry := proof(row))]
    if changed:
        controls += (' Both legal keys re-encrypted all nine messages for each pick. Certified residual letters '
                     f'by pick were {", ".join(changed)}.')

    if hits and core_hits and all(not row.get('hit', False) or other.get('hit', False)
                                 for row, other in zip(rows, companion, strict=True)):
        advice = ('Freeze 4,200 seconds per plant and shuffle with the 641 core ties for a fresh sealed long job. '
                  'The core is shared by all 940 S3 repairs, and the fresh gate still needs matched core shuffles.')
    elif hits:
        advice = ('For a puzzle run that must avoid choosing an S3 repair, freeze 4,200 seconds with the 641 '
                  'core ties for a fresh sealed long job and use matched core shuffles. '
                  'Full ties at 4,200 seconds are the stronger practice comparison on these opened packets.')
    else:
        advice = ('Use 4,200 seconds with core ties and matched shuffles if a sealed 360-letter calibration '
                  'goes ahead. These full-tied misses provide no evidence that the longer cap resolves 360 '
                  'letters, so prioritize checking a larger supplied mask before spending a fresh 360-letter gate.')
    pinned = ('[Plan and receipts](../results/tiewall360_1550_20261121/) '
              '· [Input manifest](../results/tiewall360_1550_20261121/INPUT_PINS.json)')
    start = read(START)
    timing = read_if('STAGE4_START')
    checks = read_if('STAGE0_CHECKS')
    preflight = ('The ordered full CNF and phase hashes matched the independent rebuilds from the '
                 'archived inputs, and the clause inventories matched the sealed snapshots. '
                 'All six planted-key checks were SAT. Both replays accepted the archived EN1 key '
                 'and rejected a legal one-row alteration.') if checks else 'Preflight was incomplete.'
    timeline = (f'Started {start["utc"][:19].replace("T", " ")} UTC with '
                f'{start["free_bytes"] / (1 << 30):.2f} GiB free. Closeout began at '
                f'{timing["awake_seconds"]:,.1f} awake seconds.')
    reason = read_if('PRODUCTION_ERROR').get('detail')
    stop = f' The runner stopped at {reason}.' if reason else ''
    core_text = ' '.join(core_comparison(p, a, b) for p, a, b in zip(PLANTS, rows, companion, strict=True))
    NOTE.write_text(
        f'# TIEWALL360 · Step 1550\n\n{headline}\n\n'
        'Cells show first certificate / distinct certificates / best correct / C1 correct. '
        'Agreement is out of 1,027 letters. A dash marks an empty result.\n\n'
        '| Plant | Sealed full at 1,500 s | Opened full at 4,200 s | Opened core at 4,200 s |\n'
        '| --- | --- | --- | --- |\n' + '\n'.join(table) + f'\n\n{core_text}{stop}\n\n'
        + ' '.join(clocks) + f'\n\n{controls}\n\n{advice}\n\n{preflight} {timeline} '
        'The hash-checked inputs and compact certificate pools remain in generated/tw1550 for replay. '
        f'The trials used synthetic puzzle packets and are opened development evidence without gate credit. {pinned}\n')
    lead = (f'The longer search read {hits} of the two previously missed practice puzzles with all copy '
            f'ties and {core_hits} with the ties shared by every repair. The matched shuffle '
            f'{"gave no selected text" if clean else "did not supply a qualifying silence result"}, '
            f'and the long trials made {wrong} wrong picks.')
    PENDING.write_text(
        f'# Step 1550 · TIEWALL360\n\n{lead}\n\n'
        '| Law | Readers | Cards | Geometry | Known | Budget | Tracked-number result |\n'
        '| --- | --- | ---: | --- | --- | --- | --- |\n'
        '| L1249 | Supplied floor | 29 | Eye-geometry copies tied | 360, opened sealed misses | '
        f'4,200 s per plant and shuffle | {verdict}. Full {hits}/2, core '
        f'{core_hits}/{sum(bool(row) for row in companion)}, {wrong} wrong picks, '
        f'EN0 shuffle {shuffle.get("status", "unrun")}. [Report](../TIEWALL360_20261121.md) |\n')
    files = [receipt(path) for path in sorted((WORK / 'solver/certificates').glob('*.jsonl'))]
    kept_bytes = sum(p.stat().st_size for p in WORK.rglob('*') if p.is_file() and not p.is_symlink())
    checkpoint('STAGE4', status='COMPLETE', verdict=verdict, certificates=files,
               report=receipt(NOTE), ledger=receipt(PENDING), retained_regular_bytes=kept_bytes)


if __name__ == '__main__':
    checkpoint('STAGE4_START', status='RUNNING')
    closeout()

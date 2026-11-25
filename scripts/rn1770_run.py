"""Run and checkpoint the frozen reset-name puzzle pilot."""

from hashlib import sha256
import json
from random import Random
from statistics import median
import subprocess
import sys
from time import process_time
from unittest.mock import patch

from fm1577_common import decrypt, encrypt, legal
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from rn1770_audit import audit_eye_inputs, audit_packet, finite_matching_checks
from rn1770_measure import ARMS, WINDOWS, measure
from rr1769_measure import IDENTITY, N, SITES, geometry, occurrences, rotation
import rr1769_run as previous

OUT = ROOT / 'results/resetname_1770_20261125'
WORK = ROOT / 'generated/resetname_1770'
OUT_REL = OUT.relative_to(ROOT)
SPECS = tuple((t, arm) for t in WINDOWS for arm in ARMS)
SETTINGS = tuple(f'{t}/{arm}' for t, arm in SPECS)
FEATURES = ('empty', 'deficit')
POSITIVE = tuple(cell for cell in previous.CELLS if cell.split('/')[1] in previous.POSITIVE)
NULL = tuple(cell for cell in previous.CELLS if cell.split('/')[1] in previous.NULL)
L1249 = ('en/L1249', 'fi/L1249')
DEPENDENCIES = (*previous.DEPENDENCIES, 'scripts/rn1770_audit.py', 'scripts/rn1770_measure.py',
                'scripts/rn1770_run.py', 'scripts/zr1750_data.py', 'scripts/cz1760_rule.py',
                'scripts/cz1760_runtime.py', 'scripts/lb1394_common.py')


def elapsed():
    start = read(OUT / 'START.json')
    seconds = awake() - start['start_awake']
    if not 0 <= seconds < start['hard_awake_seconds']:
        raise TimeoutError(f'Awake time outside 0–9,000 seconds: {seconds:.3f}')
    return round(seconds, 3)


def record(name, **fields):
    path = OUT / f'{name}.json'
    if path.exists():
        raise FileExistsError(path)
    row = dict(utc=utc(), awake_seconds=elapsed(), cpu_seconds=round(process_time(), 3), **fields)
    write(path, row)
    print(name, row.get('status', ''), row['awake_seconds'], flush=True)
    return row


def begin(stage, **fields):
    return record(f'{stage}_START', status='RUNNING', free_bytes=free_disk(), **fields)


def git(*args, allowed=(0,)):
    result = subprocess.run(['git', *args], cwd=ROOT, timeout=45, text=True, capture_output=True)
    if result.returncode not in allowed:
        raise RuntimeError(f'git {args}: {result.stderr.strip()}')
    return result.stdout.strip()


def seed(label):
    return int.from_bytes(sha256(f'RESETNAME_1770/{label}'.encode()).digest()[:8], 'big')


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


class Practice(previous.Practice):
    """Use the 1769/1766 source and row laws, retaining complete synthetic keys."""

    def draw_source(self, label, book, draw_seed):
        with patch.object(previous, 'seed', draw_seed):
            return self.source(label, book)

    def draw(self, law, text, label, draw_seed):
        from cz1759_model import physical_windows, prefix_lengths
        import sq1764_run

        readers = SITES
        key_seed = draw_seed(label + '/key')
        if law == 'GENERIC':
            rng = Random(draw_seed(label + '/readers'))
            while True:
                elapsed()
                readers = tuple(rng.sample(range(N), len(SITES)))
                if (readers[0] - 1) % N not in readers:
                    break
            self.generic_scope['readers'] = lambda n, a: readers
            key, _ = self.generic_scope['keygen'](key_seed, N)
            assert all(legal(row, letter, readers, 'L1249', N)
                       for letter, row in enumerate(key['T']))
            cipher = encrypt(text, key['q'], key['T'], readers)
        elif law == 'pure':
            key = dict(q=Random(key_seed).sample(range(N), N), T=[IDENTITY] * len(SITES))
            cipher = encrypt(text, key['q'], key['T'], readers)
        else:
            with patch.object(sq1764_run, 'SITES', list(SITES)):
                packet, key, _ = self.plants.plant('free' if law == 'C0nd' else law, text, key_seed)
            assert packet['sites'] == list(readers)
            cipher = packet['ciphertext']
        assert list(map(len, cipher)) == self.frame['lengths']
        assert prefix_lengths(cipher) == self.pairs
        assert all(g != h for body in cipher for g, h in zip(body, body[1:]))
        assert encrypt(text, key['q'], key['T'], readers) == cipher
        assert decrypt(cipher, key['q'], key['T'], readers) == text
        key.update(plaintext=text, readers=readers)
        assert not physical_windows(dict(n=N, ciphertext=cipher), key, self.plants.copies)
        return cipher, key


def stage0():
    begin('STAGE0', eye_reads=0, fresh_pilot_draws=0)
    practice = Practice()
    nodes = geometry(practice.pairs, max(WINDOWS))
    checks = []
    pure_cells = 0
    previous_seed = previous.seed
    for language in previous.LANGUAGES:
        for index in range(2):
            label = f'control/{language}/{index}'
            prose, _ = practice.draw_source(label, f'{language}{index}', previous_seed)
            for law in (*previous.LAWS, 'pure'):
                elapsed()
                tag = f'{label}/{law}'
                cipher, key = practice.draw(law, prose, tag, previous_seed)
                # Recover the archived 1769 synthetic control packet exactly.
                reference = practice.plant(law, prose, tag)
                assert (cipher, key['q']) == reference
                scored = audit_packet(cipher, nodes, practice.grid, key['q'], previous_seed(tag + '/rename'))
                if law == 'pure':
                    for body, tokens in zip(cipher, prose, strict=True):
                        for t, (glyph, letter) in enumerate(zip(body, tokens, strict=True)):
                            true_site = (SITES[letter] + t) % N
                            assert key['q'][true_site] == glyph
                            assert true_site in practice.grid[t % N]
                            pure_cells += 1
                    assert all(row['matching_feasible'] and not row['empty'] and not row['wrong']
                               for row in scored)
                checks.append(dict(control=tag, cipher_sha256=digest(cipher), settings=scored))
    record('STAGE0', status='PASS', eye_reads=0, fresh_pilot_draws=0,
           scope='Archived step 1769 control seeds only. Full supplied-key round trips and exact replay of 1769 controls.',
           ledger_commit=git('rev-parse', 'HEAD'),
           prior_review={
               'IDEAS.md, EYE_FACTS.md facts 43, 61–65, 76, research map': 'No exact prior reset-name accuracy test under these restrictions found.',
               'READERSTEP, SHORTGAP, LAWPLACE, LAWPLACE2 (November 11–16)': 'Within-body return-gap counts. Fact 43 uses equal clocks.',
               'PHASEPOS (November 11)': 'Glyph phase/Fourier statistics. Pure dense control equates entire occurrence masks on every reader, including absences. No perturbed early-domain naming validation.',
               'RETURNPHASE83 (November 22)': 'Sighting domains and allowed movement in selected windows, no early reset-name accuracy grades.',
               'TRIPLERETURN83 and MATCHTOUCH83 (November 22)': 'Intersect shifted sites and use Hall deficits for conditional touch cuts. Bank floor(83*a/27) differs at 13 readers, and no reset-name accuracy, matching projection or one-miss naming pilot was reported.',
               'RESETRES (November 25)': 'Pair fraction plus an unused residue-vote handoff, no exact-site naming pilot.',
               'clocked-83-cycle-small-codebook': 'Translate occurrence supports and minimize a codebook union over unknown coordinates, no fixed-bank early naming.'},
           dense_rotation_cells=N * len(SITES), pull_advance=practice.advance,
           pure_rotation_cases=4, pure_rotation_cells=pure_cells,
           supplied_key_cells=len(checks) * sum(practice.frame['lengths']),
           independently_checked_graphs=finite_matching_checks(),
           repeat_only_glyph_relabelling_settings=len(checks)*len(SETTINGS), controls=checks)


def freeze():
    from sq1764_run import HISTORY

    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    begin('STAGE1', eye_reads=0, fresh_pilot_draws=0)
    archived = read(ROOT / 'results/oraclewidth2_1766_20261125/PROTOCOL.json')
    books = read(HISTORY / 'SOURCES.json')['books']
    assert books == archived['books']
    for book in books.values():
        verify(book['raw'])
    record('PROTOCOL', status='FROZEN', task='RESETNAME_1770', windows=WINDOWS,
           arms=ARMS, worker_count=1, hard_awake_seconds=9000,
           readers=SITES, books=books, dependencies=[pin(ROOT / p) for p in DEPENDENCIES],
           framing='Step 1766 lengths, five-node opening tree and 18 copy windows using step 1769 floor layout, source and turn laws. Emit before move; clock 0 starts after the marker; pure advance resets site to (reader + clock) mod 83.',
           domains='For glyphs with at least two distinct prefix-trie emissions by clocks [0,T), keep sites with all votes (strict) or at most one missing vote (one_miss). A shared opening node contributes once; distinct branches at the same clock count separately. Singlets and unseen glyphs start unconstrained; report any restrictions induced by global bijection. Keep precisely edges in at least one perfect matching. With no full matching use raw domains to count restricted glyphs and errors, give zero globally named, record raw singleton count, and leave bits undefined. Empty domains are wrong restrictions.',
           naming_bits='Let D be number of perfect matchings of the projected graph. Bits = log2(83!/D). Bound below via the Bregman–Minc permanent upper bound product((d!)^(1/d)); bound above by log2(83!/product(k!)) for equal-domain group sizes k, since permuting sites assigned in one matching yields at least product(k!) distinct decks. Undefined if D=0. Require the lower bound to clear 20 for admission; this certifies at least 20 bits even if the interval is loose.',
           error='Restricted means domain size below 83. Error is excluded planted reset sites over all restricted glyphs. Use integer arithmetic for <=1%; absent when none restricted.',
           laws={'L1249': 'Step 1769 floor L1249 and pinned identity first row.',
                 'W4': 'Step 1769 floor W4 and pinned identity first row.',
                 'GENERIC': 'Step 1769 random ordered bank, conditioned on missing reader 0 predecessor; L1249 moves.',
                 'C0nd': 'Step 1769 floor bank and free moves conditioned on universal no doubles.'},
           seeds='First unsigned big-endian 64 bits of SHA-256(RESETNAME_1770/<label>). Source label pilot/<language>/<ordinal>/text and same source for all four laws; key and generic layout append /<law>/key and /<law>/readers to the base without /text. Relabel appends /<law>/rename. Alternate the two pinned books within each language by ordinal 0..9. No score-conditioned redraws.',
           cells=previous.CELLS, plants_per_cell=10,
           primary='A setting passes when at least 8/10 L1249 plants in each language individually have a matching, conservative naming bits >=20, and at most one percent wrong restricted glyphs. W4 and both nulls are reported alongside. Choose smallest T, then strict before one_miss among passes.',
           secondary='For each setting and feature (raw number of empty sets, then full 83-card maximum matching deficit), take the largest 8th-smallest value in the four L1249/W4 language cells. A packet is called floor-like at or below that cutoff. Require at most 1/10 floor-like in each of the four null cells. This tunes and grades a single cutoff on the same pilot, descriptive only. If no usable naming setting but a secondary passes, use the first passing setting in smallest-T, strict-before-one_miss, empty-before-deficit order. If neither passes, stop before Eye access and use T=12 one_miss as a fixed descriptive reference only.',
           eye=dict(path=previous.EYE_PATH, sha256=previous.EYE_SHA, framed_sha256=previous.FRAMED_SHA,
                    names=previous.EYE_NAMES, input_reads_if_admitted=1,
                    prior='Published lengths, message order, marker framing and common opening tree, copy windows for practice only; the present early reset-site domains, pruning and bit bounds have not been computed for Eyes in these priors.',
                    placement='At the single selected setting count practice values below/equal/above Eye per cell for empties, deficit, matching feasibility, named glyphs and both naming bit bounds. Give no Eye truth-error claim. Flag a conditional conflict if a passing secondary cutoff at the chosen setting is exceeded or the Eye count exceeds the maximum of all four positive cells for empties or deficit.',
                    export='Only if the selected setting passes primary, write EYE_HINTS.json, including predictive practice error and each restricted glyph’s allowed reset sites with per-site support, or an empty list marked withheld if matching is infeasible. Export no assignment or recovered key. Secondary-only permission measures conflict and gives no hints.'),
           regeneration='After the freeze is published, run PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B scripts/rn1770_run.py replay from repo root with pinned inputs. The replay regenerates only the 80 practice packets in memory and verifies the full recorded scores and digests. It never reads Eyes.')


def mark_pushed(commit):
    git('fetch', 'origin', 'main')
    remote = git('rev-parse', 'FETCH_HEAD')
    git('merge-base', '--is-ancestor', commit, remote)
    assert git('show', f'{commit}:{OUT_REL}/PROTOCOL.json') == (OUT / 'PROTOCOL.json').read_text().strip()
    record('STAGE1', status='PASS', freeze_commit=commit, remote_main_seen=remote,
           eye_reads=0, fresh_pilot_draws=0, protocol=pin(OUT / 'PROTOCOL.json'))


def pushed():
    receipt = read(OUT / 'STAGE1.json')
    assert receipt and receipt['status'] == 'PASS'
    commit = receipt['freeze_commit']
    git('merge-base', '--is-ancestor', commit, receipt['remote_main_seen'])
    verify(receipt['protocol'])
    assert git('show', f'{commit}:{OUT_REL}/PROTOCOL.json') == (OUT / 'PROTOCOL.json').read_text().strip()
    frozen = read(OUT / 'PROTOCOL.json')
    assert frozen['windows'] == list(WINDOWS) and frozen['arms'] == list(ARMS)
    for spec in frozen['dependencies']:
        verify(spec)
    return commit


def qualifies(row):
    return (row['bits'] is not None and row['bits'][0] >= 20
            and row['restricted'] > 0 and 100 * row['wrong'] <= row['restricted'])


def band(values):
    available = [v for v in values if v is not None]
    return dict(defined=len(available), min=min(available), median=median(available), max=max(available)) if available else dict(defined=0)


def cell_band(rows):
    return dict(primary_hits=sum(map(qualifies, rows)),
                feasible=sum(row['matching_feasible'] for row in rows),
                **{f: band([row[f] for row in rows])
                   for f in ('error', 'named', 'raw_named', 'empty', 'deficit', 'restricted')},
                bits_lower=band([row['bits'][0] if row['bits'] else None for row in rows]),
                bits_upper=band([row['bits'][1] if row['bits'] else None for row in rows]),
                total_wrong=sum(row['wrong'] for row in rows),
                total_restricted=sum(row['restricted'] for row in rows))


def grade(samples):
    catalog = {}
    possible_secondary = []
    possible_primary = []
    for setting in SETTINGS:
        rows = {cell: [packet['scores'][setting] for packet in cases]
                for cell, cases in samples.items()}
        cells = {cell: cell_band(packet_scores) for cell, packet_scores in rows.items()}
        usable = all(cells[cell]['primary_hits'] >= 8 for cell in L1249)
        if usable:
            possible_primary.append(setting)
        secondary = {}
        for feature in FEATURES:
            cutoff = max(sorted(row[feature] for row in rows[cell])[7] for cell in POSITIVE)
            counts = {cell: sum(row[feature] <= cutoff for row in group) for cell, group in rows.items()}
            passes = all(counts[cell] <= 1 for cell in NULL)
            if passes:
                possible_secondary.append((setting, feature))
            secondary[feature] = dict(passes=passes, cutoff=cutoff, floor_like=counts)
        catalog[setting] = dict(usable=usable, secondary=secondary, cells=cells)
    if possible_primary:
        selected, admission = possible_primary[0], 'NAMING'
    elif possible_secondary:
        selected, admission = possible_secondary[0][0], 'SECONDARY_ONLY'
    else:
        selected, admission = '12/one_miss', 'STOP'
    return dict(selected=selected, admission=admission, passing_primary=possible_primary,
                passing_secondary=possible_secondary, catalog=catalog)


def practice_pilot(collect=False):
    practice = Practice()
    nodes = geometry(practice.pairs, max(WINDOWS))
    samples = {cell: [] for cell in previous.CELLS}
    packets = []
    for language in previous.LANGUAGES:
        for i in range(10):
            elapsed()
            label = f'pilot/{language}/{i}'
            book = f'{language}{i % 2}'
            text, offsets = practice.draw_source(label, book, seed)
            for law in previous.LAWS:
                tag = f'{label}/{law}'
                cipher, key = practice.draw(law, text, tag, seed)
                rows = audit_packet(cipher, nodes, practice.grid, key['q'], seed(tag + '/rename'))
                packed = dict(tag=tag, ciphertext=cipher, key=key)
                if collect:
                    packets.append(packed)
                packet = dict(tag=tag, book=book, offsets=[int(v) for v in offsets],
                              packet_sha256=digest(packed),
                              scores=dict(zip(SETTINGS, rows, strict=True)))
                samples[f'{language}/{law}'].append(packet)
    return samples, packets


def stage2():
    commit = pushed()
    begin('STAGE2', freeze_commit=commit, eye_reads=0)
    samples, packets = practice_pilot(collect=True)
    write(OUT / 'SCORES.json', samples)
    result = grade(samples)
    manifest = None
    if result['admission'] == 'NAMING':
        path = WORK / 'PRACTICE.json'
        write(path, packets)
        manifest = pin(path)
    record('STAGE2', status='COMPLETE', freeze_commit=commit, eye_reads=0,
           packets=len(packets), supplied_key_cells=len(packets)*1027,
           independently_checked_settings=len(packets)*len(SETTINGS),
           scores=pin(OUT / 'SCORES.json'), retained_plants=manifest, **result)


def replay():
    commit = pushed()
    begin('REPLAY', freeze_commit=commit, eye_reads=0)
    stage = read(OUT / 'STAGE2.json')
    verify(stage['scores'])
    samples, _ = practice_pilot()
    assert samples == read(OUT / 'SCORES.json')
    for name, value in grade(samples).items():
        assert json.loads(json.dumps(value)) == stage[name]
    record('REPLAY', status='PASS', freeze_commit=commit, eye_reads=0,
           regenerated_packets=80, matching_settings=800, round_trip_cells=80*1027)


def placement(observed, samples, setting):
    def fields(row):
        return dict(**{k: row[k] for k in ('restricted', 'named', 'empty', 'deficit', 'matching_feasible')},
                    bits_lower=row['bits'][0] if row['bits'] else None,
                    bits_upper=row['bits'][1] if row['bits'] else None)

    result = {}
    for cell, cases in samples.items():
        rows = [fields(case['scores'][setting]) for case in cases]
        by_feature = {}
        for feature, value in fields(observed).items():
            data = [row[feature] for row in rows if row[feature] is not None]
            relations = ([sum(x < value for x in data), sum(x == value for x in data),
                          sum(x > value for x in data)] if value is not None else None)
            by_feature[feature] = dict(below_equal_above=relations,
                                       practice_band=band(data))
        result[cell] = by_feature
    return result


def stage3():
    commit = pushed()
    stage = read(OUT / 'STAGE2.json')
    assert stage['freeze_commit'] == commit and stage['status'] == 'COMPLETE'
    verify(stage['scores'])
    samples = read(OUT / 'SCORES.json')
    result = grade(samples)
    assert result['admission'] == stage['admission'] and result['selected'] == stage['selected']
    setting = result['selected']
    begin('STAGE3', freeze_commit=commit, setting=setting, admission=result['admission'])
    if result['admission'] == 'STOP':
        record('STAGE3', status='NO_NAMING_HINTS', reason='Both pilot comparisons failed.',
               eye_reads=0, deck_solver_runs=0, hints_written=False)
        return

    from cz1759_model import prefix_lengths
    from sq1764_run import HISTORY

    window, arm = SPECS[SETTINGS.index(setting)]
    framing = read(HISTORY / 'PROTOCOL.json')['framing']
    pairs = [tuple(row) for row in framing['opening_pairs']]
    grid, _ = rotation()
    nodes = geometry(pairs, window)
    elapsed()
    raw_file = (ROOT / previous.EYE_PATH).read_bytes()
    assert sha256(raw_file).hexdigest() == previous.EYE_SHA
    messages = json.loads(raw_file)['messages']
    cipher = [messages[name]['values'][1:] for name in previous.EYE_NAMES]
    framed = (json.dumps(dict(ciphertext=cipher), sort_keys=True, indent=2) + '\n').encode()
    assert sha256(framed).hexdigest() == previous.FRAMED_SHA
    assert list(map(len, cipher)) == framing['lengths'] and prefix_lengths(cipher) == pairs
    assert all(type(g) is int and 0 <= g < N for body in cipher for g in body)
    counts, raw, kept, support, emissions = measure(occurrences(cipher, nodes), window, arm, grid)
    audit_eye_inputs(cipher, nodes, grid, window, arm, raw)
    distribution = placement(counts, samples, setting)
    scores = result['catalog'][setting]
    conflicts = []
    for feature in FEATURES:
        max_positive = max(scores['cells'][cell][feature]['max'] for cell in POSITIVE)
        secondary = scores['secondary'][feature]
        if (counts[feature] > max_positive or
                (secondary['passes'] and counts[feature] > secondary['cutoff'])):
            conflicts.append(feature)
    hints = None
    if scores['usable']:
        hints = [dict(glyph=g, allowed_reset_sites=sorted(row),
                      support_count={s: support[g][s] for s in sorted(row)},
                      independent_emissions=emissions[g], constrained_directly=len(raw[g]) < N)
                 for g, row in enumerate(kept or []) if len(row) < N]
        record('EYE_HINTS', status='RETRACTABLE' if kept is not None else 'WITHHELD_INFEASIBLE',
               setting=setting, bits=counts['bits'], hints=hints,
               premise='Fixed readers 0,3,...,78, common reset and advance, with empirically limited early departures.',
               practice_error=scores['cells'])
    record('STAGE3', status='MEASURED', eye_reads=1, deck_solver_runs=0,
           setting=setting, raw_sha256=previous.EYE_SHA, framed_sha256=previous.FRAMED_SHA,
           counts=counts, placement=distribution, conditional_conflicts=conflicts,
           hints_written=hints is not None, hint_rows=len(hints or []), readable_eye_text=False)


def closeout():
    begin('CLOSEOUT')
    total = sum(read(OUT / f'{name}.json')['cpu_seconds'] for name in
                ('STAGE0', 'PROTOCOL', 'STAGE1', 'STAGE2', 'REPLAY', 'STAGE3'))
    stage = read(OUT / 'STAGE2.json')
    if stage['retained_plants']:
        verify(stage['retained_plants'])
    scratch = [p for p in WORK.iterdir() if p.is_file()]
    assert all(p.name == 'PRACTICE.json' for p in scratch)
    record('CLOSEOUT', status='COMPLETE', recorded_stage_cpu_seconds=round(total, 3),
           eye_reads=read(OUT / 'STAGE3.json')['eye_reads'],
           retained_practice=stage['retained_plants'],
           scratch_bytes=sum(p.stat().st_size for p in scratch),
           scope='No other clone files, protected inputs, system settings or concurrent job files accessed. No Eye key fit or recovery gate.')


if __name__ == '__main__':
    environment(WORK / 'cache')
    elapsed()
    actions = dict(check=stage0, freeze=freeze, mark=mark_pushed, pilot=stage2, eye=stage3,
                   replay=replay, closeout=closeout)
    actions[sys.argv[1]](*sys.argv[2:])

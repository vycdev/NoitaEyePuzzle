"""Freeze, calibrate and conditionally measure the near-reset Eye statistic."""

from collections import Counter
from fractions import Fraction
from hashlib import sha256
from math import ceil
import json
from random import Random
import random
import subprocess
import sys
from time import process_time
from unittest.mock import patch

from fm1577_common import decrypt, encrypt, legal
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from rr1769_measure import (IDENTITY, N, SITES, WINDOWS, geometry, hints, independent,
                           measure, naming_bits, occurrences, pure_checks, rotation, value)

OUT = ROOT / 'results/resetres_1769_20261125'
WORK = ROOT / 'generated/resetres_1769'
POSITIVE = ('L1249', 'W4')
NULL = ('GENERIC', 'C0nd')
LAWS = POSITIVE + NULL
LANGUAGES = ('en', 'fi')
CELLS = tuple(f'{language}/{law}' for language in LANGUAGES for law in LAWS)
REFERENCE = 499
PILOT = 10
ALPHA_PER_WINDOW = Fraction(1, 20 * len(WINDOWS))
EYE_PATH = 'data/derived/messages.json'
EYE_NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
FRAMED_SHA = '92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
DEPENDENCIES = (
    'scripts/rr1769_run.py', 'scripts/rr1769_measure.py', 'scripts/sq1764_run.py',
    'scripts/fm1577_common.py', 'scripts/ft1578_runtime.py', 'scripts/tq1283_common.py',
    'scripts/wd1259_model.py', 'scripts/w83_1758_common.py', 'scripts/cz1759_packets.py',
    'scripts/cz1759_sources.py', 'scripts/cz1760_packets.py', 'scripts/cz1759_model.py',
    'scripts/ls1748_data.py', 'scripts/eg1279_generator.py', 'scripts/cr1413_common.py',
    'scripts/jp1746_model.py', 'results/commtrim_1761_20261125/PROTOCOL.json',
    'results/commtrim_1761_20261125/SOURCES.json', 'results/oraclewidth2_1766_20261125/PROTOCOL.json',
)


def elapsed():
    start = read(OUT / 'START.json')
    spent = awake() - start['start_awake']
    if not 0 <= spent < start['hard_awake_seconds']:
        raise TimeoutError(f'Step 1769 awake clock out of range: {spent:.3f}')
    return round(spent, 3)


def record(name, **fields):
    path = OUT / f'{name}.json'
    if path.exists():
        raise FileExistsError(path)
    row = dict(utc=utc(), awake_seconds=elapsed(), cpu_seconds=round(process_time(), 3), **fields)
    write(path, row)
    print(name, row.get('status', ''), row['awake_seconds'], 'awake seconds', flush=True)
    return row


def begin(stage, **fields):
    return record(f'{stage}_START', status='RUNNING', free_bytes=free_disk(), **fields)


def seed(label):
    return int.from_bytes(sha256(f'RESETRES_1769/{label}'.encode()).digest()[:8], 'big')


def digest_rows(rows):
    return sha256(b''.join(map(bytes, rows))).hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, timeout=30, text=True).strip()


class Practice:
    """Reuse step 1766's source, reset and move laws with one reader-layout null."""

    def __init__(self):
        from cr1413_common import definitions
        from cz1759_sources import read_body
        import sq1764_run

        self.archived_sites = tuple(sq1764_run.SITES)
        self.plants = sq1764_run.Plants()
        self.frame = self.plants.frame
        self.pairs = self.plants.pairs
        self.grid, self.advance = rotation()
        self.nodes = geometry(self.pairs, max(WINDOWS))
        self.corpora = {b['id']: read_body(b) for b in self.plants.books.values()}
        self.generic_scope = dict(random=random)
        definitions(ROOT / 'scripts/tq1283_common.py', {'defect', 'legal', 'keygen'},
                    self.generic_scope)

    def source(self, label, book):
        import cz1759_packets
        import sq1764_run

        with patch.object(sq1764_run, 'seed', seed), patch.object(
                cz1759_packets, 'read_body', lambda spec: self.corpora[spec['id']]):
            return self.plants.source(label, book)

    def plant(self, law, text, label):
        from cz1759_model import physical_windows, prefix_lengths
        import sq1764_run

        key_seed = seed(label + '/key')
        readers = SITES
        if law == 'GENERIC':
            rng = Random(seed(label + '/readers'))
            while True:
                readers = tuple(rng.sample(range(N), len(SITES)))
                if (readers[0] - 1) % N not in readers:
                    break
            self.generic_scope['readers'] = lambda n, a: readers
            key, _ = self.generic_scope['keygen'](key_seed, N)
            rows = key['T']
            assert all(legal(row, letter, readers, 'L1249', N)
                       for letter, row in enumerate(rows))
            cipher = encrypt(text, key['q'], rows, readers)
            assert prefix_lengths(cipher) == self.pairs
            assert not physical_windows(dict(n=N, ciphertext=cipher), dict(key, plaintext=text),
                                        self.plants.copies)
        elif law == 'pure':
            key = dict(q=Random(key_seed).sample(range(N), N), T=[IDENTITY] * len(SITES))
            cipher = encrypt(text, key['q'], key['T'], readers)
            assert prefix_lengths(cipher) == self.pairs
        else:
            # Step 1766 used floor(83*a/27). This task pins sites at 3*a.
            with patch.object(sq1764_run, 'SITES', list(SITES)):
                packet, key, _ = self.plants.plant(
                    'free' if law == 'C0nd' else law, text, key_seed)
            assert tuple(packet['sites']) == SITES
            cipher = packet['ciphertext']
        assert list(map(len, cipher)) == self.frame['lengths']
        assert all(g != h for body in cipher for g, h in zip(body, body[1:]))
        assert decrypt(cipher, key['q'], key['T'], readers) == text
        return cipher, key['q']


def stage0():
    practice = Practice()
    checks = []
    for language in LANGUAGES:
        for index in range(2):
            elapsed()
            label = f'control/{language}/{index}'
            text, _ = practice.source(label, f'{language}{index}')
            for law in (*LAWS, 'pure'):
                tag = f'{label}/{law}'
                cipher, reset = practice.plant(law, text, tag)
                by_glyph = occurrences(cipher, practice.nodes)
                counts = measure(by_glyph, WINDOWS)
                mapping = Random(seed(tag + '/rename')).sample(range(N), N)
                renamed = [[mapping[g] for g in body] for body in cipher]
                assert counts == independent(cipher, WINDOWS) == independent(renamed, WINDOWS)
                assert counts == measure(occurrences(renamed, practice.nodes), WINDOWS)
                check = dict(tag=tag, counts=counts, roundtrip=True, relabel_invariant=True)
                if law == 'pure':
                    nodes, wraps, raw_wrap_disagreements = pure_checks(
                        by_glyph, reset, text, practice.grid, practice.advance)
                    assert raw_wrap_disagreements == [total - same for same, total in counts]
                    assert len(practice.plants.copies) == 18
                    check.update(checked_nodes=nodes, wrapped_emissions=wraps,
                                 raw_wrap_disagreements=raw_wrap_disagreements,
                                 wrapped_rule_violations=[0] * len(WINDOWS))
                checks.append(check)

    # An exhaustive site/clock probe gives a witness even if a prose draw misses it.
    witnesses = [(t, u, g) for t, level in enumerate(practice.grid[:max(WINDOWS)])
                 for u in range(t + 1, max(WINDOWS)) if (u - t) % 3
                 for g in sorted(set(level) & set(practice.grid[u]))]
    t, u, glyph = min(witnesses, key=lambda witness: (witness[1], witness[0], witness[2]))
    assert (t, u, glyph) == (0, 5, 0)
    assert sum(map(len, practice.grid)) == 83 * 27
    record('STAGE0', status='PASS', eye_reads=0, solver_runs=0,
           ledger_commit=git('rev-parse', 'HEAD'),
           reviewed={
               'notes/IDEAS.md and data/research-map.json': 'No exact prior cross-message unequal-clock prefix pair fraction found.',
               'notes/EYE_FACTS.md facts 25, 43, 61–65': 'Within-body return identity and gap summaries, or equal-clock comparisons.',
               'notes/READERSTEP_20261111.md and notes/SHORTGAP_20261116.md':
                   'Within-body forbidden-gap depletion; shared-prefix duplicates removed.',
               'notes/LAWPLACE_20261116.md and notes/LAWPLACE2_20261116.md':
                   'Within-body F/G2/G3/R, not cross-message pairs.',
               'notes/PHASEPOS_20261111.md': 'Related glyph-pooled phase statistics and exact wrap control, different pair estimand.',
               'notes/RETURNPHASE83_20261122.md': 'Cross-body phase links for short-window width feasibility, different statistic.',
           },
           convention=dict(emit='before move', pull_advance=practice.advance,
                           glyph_motion=-practice.advance, reset_site='(reader + t) mod 83',
                           dense_checks=83 * 27,
                           first_raw_wrap_witness=dict(times=[t, u], reset_site=glyph,
                               readers=[SITES[practice.grid[x].index(glyph)] for x in (t, u)])),
           layout=dict(task_sites=SITES, step1766_sites=practice.archived_sites,
                       differing_sites=sum(a != b for a, b in zip(
                           SITES, practice.archived_sites, strict=True)),
                       pre_freeze_setup_correction='Initial 1766 key round trip used its original sites against task sites. Override sites in memory before all scored draws.'),
           class_nodes=[sum(map(len, practice.nodes[:T])) for T in WINDOWS],
           pure_rotation_plants=4, controls=checks,
           plant_roundtrip_chars=len(checks) * sum(practice.frame['lengths']))


def freeze():
    from sq1764_run import HISTORY

    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    begin('STAGE1', calibration_draws=0, pilot_draws=0, eye_reads=0)
    archive = read(ROOT / 'results/oraclewidth2_1766_20261125/PROTOCOL.json')
    books = read(HISTORY / 'SOURCES.json')['books']
    assert books == archive['books']
    for book in books.values():
        verify(book['raw'])
    record('PROTOCOL', status='FROZEN', task='RESETRES_1769', windows=WINDOWS, books=books,
           workers=1, hard_awake_seconds=9000, signed_override=None,
           framing='Step 1766 lengths, 36 opening depth pairs, five-node opening tree, and 18 copy windows on A27 prose. For floor laws supply the requested 3*a readers in memory in place of the archived floor(83*a/27) bank.',
           statistic='Clock 0 begins at values[1]. Collapse observations only within the same opening-trie node. Cross-message means disjoint original message membership sets. Count each unordered same-glyph pair at unequal clocks once, within [0,T). Give M/P, M for clocks equal mod 3 and P total. Keep P as a separate placement statistic. P=0 has undefined R and is ranked below defined R; an undefined query never detects.',
           convention='Pre-move emission; pull by +1, glyph motion -1. Exact pure-rotation reset site (reader+t) mod 83; wraps can disagree with raw time mod 3 and remain in R. The code fixes the direction and mirroring has no effect on time congruence.',
           laws={'L1249': 'Step 1766 floor-reader L1249, original rejection and identity row 0.',
                 'W4': 'Step 1766 floor-reader exact width 4 on nonzero rows, pinned identity row 0.',
                 'GENERIC': 'Same L1249 sampler with ordered uniform 27 distinct reader sites conditional on predecessor of reader 0 being absent, for its identity row.',
                 'C0nd': 'Step 1766 free-move law: floor readers, uniform full rows conditioned on universal no doubles.'},
           generation='Four pinned step 1766 books, alternating by ordinal within language; each source draw shared across laws. Separate control/reference/pilot SHA-256 namespaces. First unsigned big-endian 64 bits of SHA-256(RESETRES_1769/<fold>/<language>/<ordinal>/text), same with /<law>/key or /<law>/readers for the respective independent draws. No redraws on scores; use original law-conditioned rejection only. All full packet key round trips prior to scoring.',
           reference_per_cell=REFERENCE, pilot_per_cell=PILOT, cells=CELLS,
           placement='Every empirical tail is (1 + inclusive extreme count)/(n + 1). Central 90% uses inclusive nearest-rank .05/.95. Undefined scores sort below finite R; report number undefined. Pair count gets descriptive bands and tied rank only.',
           detection='Per T take maximum R upper-tail p across the four independent null references (both languages and laws). Flag defined R if max p <= .05/6 = 1/120 with ties extreme. Bonferroni over the six windows; no binomial pair-independence assumption.',
           selection='Use the smallest T with >=8/10 detections for both positives in each language and <=1/10 for both nulls in each language. If none, report no near-reset verdict with zero Eye reads.',
           outcomes={'A': 'At chosen T, the same detection threshold passes and R is central in at least one positive cell.',
                     'B': 'Defined R is central in at least one null cell and the maximum inclusive lower-tail p across all four positive cells is <=.05/6. This is conditional on the sampled laws, source and common reset.',
                     'C': 'All other placements, including undefined R.'},
           hints='A only. Each opening-trie node votes for all reset residues realizable by an exact pure-rotation reader at that clock. A glyph gets a retractable hint if a unique highest residue vote is supported at >=2 distinct clocks. Report support, conflicts, all vote counts, and conditional combinatorial naming savings. Report errors against true reset slots in every practice pilot cell at chosen T.',
           eye=dict(path=EYE_PATH, sha256=EYE_SHA, framed_sha256=FRAMED_SHA, names=EYE_NAMES,
                    prior='Uses only the published dimensions, common-opening tree, framing, and past study findings. The cross-message unequal-time R(T) is unmeasured here.',
                    reads=1, only_if_pilot_passes=True, fitted_parameters=0, solver_calls=0),
           dependencies=[pin(ROOT / path) for path in DEPENDENCIES],
           controls=pin(OUT / 'STAGE0.json'), start=pin(OUT / 'START.json'))


def pushed():
    path = OUT / 'PROTOCOL.json'
    rel = path.relative_to(ROOT)
    assert git('rev-parse', f'origin/main:{rel}') == git('hash-object', str(rel))
    commit = git('log', '-1', '--format=%H', 'origin/main', '--', str(rel))
    protocol = read(path)
    for spec in (protocol['start'], protocol['controls'], *protocol['dependencies'],
                 *(book['raw'] for book in protocol['books'].values())):
        verify(spec)
    return commit


def mark_push():
    record('STAGE1', status='PUSHED', freeze_commit=pushed(), reference_draws=0,
           pilot_draws=0, eye_reads=0)


def as_floats(values):
    return [None if v < 0 else float(v) for v in values]


def band(values):
    ordered = sorted(values)
    return [ordered[ceil(f * len(ordered)) - 1] for f in (.05, .5, .95)]


def tail_counts(observed, reference):
    return (1 + sum(v <= observed for v in reference), 1 + sum(v >= observed for v in reference))


def cell_references(rows, field):
    return {cell: list(zip(*(tuple(field(entry) for entry in row) for row in rows[cell]),
                           strict=True)) for cell in CELLS}


def placement(r, pairs, refs, pair_refs, column):
    result = {}
    for cell in CELLS:
        values = refs[cell][column]
        totals = pair_refs[cell][column]
        lo, median, hi = band(values)
        low, high = tail_counts(r, values)
        below = sum(v < r for v in values)
        equal = sum(v == r for v in values)
        pair_below = sum(n < pairs for n in totals)
        pair_equal = sum(n == pairs for n in totals)
        result[cell] = dict(R_band=as_floats((lo, median, hi)), pairs_band=band(totals),
                            R_lower_count=low if r >= 0 else None,
                            R_upper_count=high if r >= 0 else None,
                            rank_denominator=len(values) + 1, R_undefined=values.count(-1),
                            R_midrank=(below + equal / 2) / len(values) if r >= 0 else None,
                            pairs_midrank=(pair_below + pair_equal / 2) / len(totals),
                            R_central=r >= 0 and lo <= r <= hi)
    return result


def in_cells(laws):
    return [cell for cell in CELLS if cell.split('/')[1] in laws]


def detected(row, refs, column):
    r = value(row)
    return r >= 0 and all(
        Fraction(tail_counts(r, refs[cell][column])[1], REFERENCE + 1) <= ALPHA_PER_WINDOW
        for cell in in_cells(NULL))


def stage2():
    commit = pushed()
    assert read(OUT / 'STAGE1.json')['freeze_commit'] == commit
    begin('STAGE2', freeze_commit=commit, eye_reads=0)
    practice = Practice()
    reference_rows = {cell: [] for cell in CELLS}
    pilot_rows = {cell: [] for cell in CELLS}
    pilot_hints = {cell: [[] for _ in WINDOWS] for cell in CELLS}
    source_hashes, cipher_hashes, pilot_seals = set(), set(), []
    independent_cases = 0
    for fold, count, results in [('reference', REFERENCE, reference_rows),
                                 ('pilot', PILOT, pilot_rows)]:
        for language in LANGUAGES:
            for index in range(count):
                elapsed()
                label = f'{fold}/{language}/{index}'
                book = f'{language}{index % 2}'
                text, offsets = practice.source(label, book)
                text_hash = digest_rows(text)
                assert text_hash not in source_hashes
                source_hashes.add(text_hash)
                for law in LAWS:
                    tag = f'{label}/{law}'
                    cipher, reset = practice.plant(law, text, tag)
                    cipher_hash = digest_rows(cipher)
                    assert cipher_hash not in cipher_hashes
                    cipher_hashes.add(cipher_hash)
                    by_glyph = occurrences(cipher, practice.nodes)
                    counts = measure(by_glyph, WINDOWS)
                    cell = f'{language}/{law}'
                    results[cell].append(counts)
                    if fold == 'pilot' or index == 0:
                        assert counts == independent(cipher, WINDOWS)
                        independent_cases += 1
                    if fold == 'pilot':
                        pilot_seals.append(dict(tag=tag, book=book, offsets=offsets,
                                                text_seed=seed(label + '/text'), text_sha256=text_hash,
                                                key_seed=seed(tag + '/key'), cipher_sha256=cipher_hash))
                        inverse = {g: s for s, g in enumerate(reset)}
                        for j, T in enumerate(WINDOWS):
                            suggested = hints(by_glyph, T, practice.grid)
                            wrong = sum(inverse[row['glyph']] % 3 != row['residue']
                                        for row in suggested)
                            pilot_hints[cell][j].append([wrong, len(suggested)])
            print(f'{fold} {language} complete', flush=True)

    vectors = OUT / 'SCORES.json'
    assert not vectors.exists()
    vectors.write_text(json.dumps(dict(reference=reference_rows, pilot=pilot_rows),
                                  separators=(',', ':'), allow_nan=False) + '\n')
    refs = cell_references(reference_rows, value)
    grades = {}
    passing = []
    for j, T in enumerate(WINDOWS):
        calls = {cell: [detected(row[j], refs, j) for row in pilot_rows[cell]]
                 for cell in CELLS}
        counts = {cell: sum(flags) for cell, flags in calls.items()}
        passed = (all(counts[cell] >= 8 for cell in in_cells(POSITIVE))
                  and all(counts[cell] <= 1 for cell in in_cells(NULL)))
        if passed:
            passing.append(T)
        grades[T] = dict(detections=counts, calls=calls, passed=passed,
                         pilot_undefined={cell: sum(not row[j][1] for row in pilot_rows[cell])
                                          for cell in CELLS})
    chosen = min(passing, default=None)
    hint_quality = None
    if chosen is not None:
        j = WINDOWS.index(chosen)
        hint_quality = {cell: dict(wrong=sum(wrong for wrong, _ in pilot_hints[cell][j]),
                                   proposed=sum(n for _, n in pilot_hints[cell][j]),
                                   per_packet=pilot_hints[cell][j])
                        for cell in CELLS}
    record('STAGE2', status='PASS' if passing else 'NO_NEAR_RESET_VERDICT', freeze_commit=commit,
           raw_scores=pin(vectors), windows=WINDOWS, grades=grades, passing_T=passing,
           chosen_T=chosen, eye_reads=0, solver_runs=0, unique_source_draws=len(source_hashes),
           unique_cipher_draws=len(cipher_hashes), reference_packets=REFERENCE * len(CELLS),
           pilot_packets=PILOT * len(CELLS), independent_statistic_replays=independent_cases,
           full_roundtrip_characters=len(cipher_hashes) * sum(practice.frame['lengths']),
           pilot_seals=pilot_seals, chosen_T_hint_checks=hint_quality)


def stage3():
    from cz1759_model import prefix_lengths
    from sq1764_run import HISTORY

    commit = pushed()
    prior = read(OUT / 'STAGE2.json')
    assert prior['freeze_commit'] == commit
    begin('STAGE3', freeze_commit=commit, pilot_status=prior['status'])
    if prior['status'] != 'PASS':
        record('STAGE3', status='SKIPPED', outcome=None, reason='No frozen T passed pilot.',
               eye_source_reads=0, solver_runs=0)
        return

    T = prior['chosen_T']
    assert T == min(prior['passing_T']) and T in WINDOWS
    j = WINDOWS.index(T)
    verify(prior['raw_scores'])
    reference = read(OUT / 'SCORES.json')['reference']
    refs = cell_references(reference, value)
    pair_refs = cell_references(reference, lambda row: row[1])
    framing = read(HISTORY / 'PROTOCOL.json')['framing']
    pairs = list(map(tuple, framing['opening_pairs']))
    grid, _ = rotation()
    elapsed()
    raw = (ROOT / EYE_PATH).read_bytes()
    assert sha256(raw).hexdigest() == EYE_SHA
    messages = json.loads(raw)['messages']
    cipher = [messages[name]['values'][1:] for name in EYE_NAMES]
    framed = (json.dumps(dict(ciphertext=cipher), sort_keys=True, indent=2) + '\n').encode()
    assert sha256(framed).hexdigest() == FRAMED_SHA
    assert list(map(len, cipher)) == framing['lengths'] and prefix_lengths(cipher) == pairs
    by_glyph = occurrences(cipher, geometry(pairs, T))
    row = measure(by_glyph, (T,))[0]
    assert independent(cipher, (T,)) == [row]
    r = value(row)
    positions = placement(r, row[1], refs, pair_refs, j)
    null_upper = max(
        (positions[cell]['R_upper_count'] or REFERENCE + 1) for cell in in_cells(NULL))
    positive_lower = max(
        (positions[cell]['R_lower_count'] or REFERENCE + 1) for cell in in_cells(POSITIVE))
    if detected(row, refs, j) and any(positions[cell]['R_central'] for cell in in_cells(POSITIVE)):
        outcome = 'A'
    elif (r >= 0 and Fraction(positive_lower, REFERENCE + 1) <= ALPHA_PER_WINDOW
          and any(positions[cell]['R_central'] for cell in in_cells(NULL))):
        outcome = 'B'
    else:
        outcome = 'C'
    proposed = None
    if outcome == 'A':
        proposed = hints(by_glyph, T, grid)
        record('HINTS', status='RETRACTABLE', T=T, glyphs=proposed, proposed=len(proposed),
               naming_bits_if_all_correct=naming_bits(proposed),
               pilot_validation=prior['chosen_T_hint_checks'])
    record('STAGE3', status='MEASURED', outcome=outcome, T=T, pair_count=row[1],
           agreeing_pairs=row[0], R=None if r < 0 else float(r), placement=positions,
           worst_null_upper_tail=[null_upper, REFERENCE + 1] if r >= 0 else None,
           worst_positive_lower_tail=[positive_lower, REFERENCE + 1] if r >= 0 else None,
           residue_hints=len(proposed) if proposed is not None else 0,
           eye_source_reads=1, raw_sha256=EYE_SHA, framed_sha256=FRAMED_SHA, solver_runs=0)


if __name__ == '__main__':
    environment(WORK / 'cache')
    free_disk()
    elapsed()
    actions = {'check': stage0, 'freeze': freeze, 'mark-push': mark_push,
               'pilot': stage2, 'eye': stage3}
    actions[sys.argv[1]]()

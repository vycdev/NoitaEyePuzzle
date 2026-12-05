"""Census every different-site identity repair of an affine two-contact trade."""

from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from random import Random
from time import process_time

from settings384 import BULK, CHARTS, DIRECTIONS, FIT, FIT_ROWS, NOTE, P, RESERVE, RESULTS
from audit335 import explicit_projections
from catalogue384 import equalities, images, make_word
from chart_bound384 import discrepancies, formula, star_graph
from common import shifted
from model import CpuCap, cpu_cap, pin, write_json
from probe335 import ChartHistogram
from queries import optimum
from w335 import iter_bits, popcount
from w352_replay import repair_sequences
from wrongsite384 import verify

CENSUS_CPU = 420
AUDIT_CPU = 600
CASE_CPU = 12
MAX_CASES = 128
SEED = 2026120538408
PAIRS = tuple(combinations(FIT_ROWS, 2))


def forward_menu(trade_words):
    projected = defaultdict(dict)
    for i, word in enumerate(trade_words):
        for raw, charts in explicit_projections(word, P).items():
            projected[raw][i] = charts
    return projected


def scan_slope(slope, histogram, counts, accepted, examples):
    parent = [[(x+slope*y) % P for y in range(P)] for x in range(P)]
    clean = tuple(parent[x][y] for x, y in FIT)
    charted_clean = explicit_projections(clean, P)
    trade = [tuple(make_word(parent, FIT, pair)) for pair in PAIRS]
    equivalent_partitions = defaultdict(list)
    for i, word in enumerate(trade):
        equivalent_partitions[equalities(word)].append(i)
    projected = forward_menu(trade)
    for site, direction in product(range(len(FIT)), range(4)):
        cells = FIT[:site]+(shifted(FIT[site], DIRECTIONS[direction], P),)+FIT[site+1:]
        repair = 1+4*site+(direction ^ 1)
        variants = [tuple(parent[x][y] for x, y in variant) for variant in repair_sequences(cells)]
        assert variants[repair] == clean
        available = set(variants)
        charted_reported = explicit_projections(variants[0], P)
        fixed_chart_works = {i for i, word in enumerate(trade) if word in available}
        fault_x = FIT[site][0]
        for i, pair in enumerate(PAIRS):
            if fault_x in pair and variants[0][site] == trade[i][site]:
                other, = set(pair)-{fault_x}
                inverse_at_other = 1+4*FIT_ROWS.index(other)+(direction ^ 1)
                assert variants[inverse_at_other] == trade[i] and i in fixed_chart_works
                counts['opposite_steps_verified'] += 1
        for wrong in range(1, len(variants)):
            other, _ = divmod(wrong-1, 4)
            if other == site:
                continue
            counts['identity_repair_hypotheses'] += 1
            raw = variants[wrong]
            assert discrepancies(clean, raw) == sorted((site, other))
            assert discrepancies(variants[0], raw) == [other]
            compatible = histogram.word_filter(raw)
            uncorrected_mask = charted_reported.get(raw, 0)
            correct_mask = charted_clean.get(raw, 0)
            assert uncorrected_mask == compatible(variants[0])
            assert correct_mask == compatible(clean)
            if uncorrected_mask:
                counts['affine_at_reports'] += 1
                continue
            if correct_mask:
                counts['affine_at_true_repair'] += 1
                continue
            forward = {i: mask for i, mask in projected.get(raw, {}).items() if i not in fixed_chart_works}
            candidates = equivalent_partitions[equalities(raw)]
            inverse = {i: mask for i in candidates if i not in fixed_chart_works
                       if (mask := compatible(trade[i]))}
            assert forward == inverse
            counts['replayed_trade_placement_masks'] += len(PAIRS)
            if not forward:
                counts['no_hard_world'] += 1
                continue
            counts['hard_identity_repair_hypotheses'] += 1
            counts['hard_supports'] += len(forward)
            counts['hard_worlds'] += sum(map(popcount, forward.values()))
            assert all(popcount(mask) == 1 and not mask & 1 for mask in forward.values())
            literal_menu = explicit_projections(raw, P)
            masks = tuple(compatible(word) for word in variants)
            assert masks == tuple(literal_menu.get(word, 0) for word in variants)
            union = 0
            for mask in masks:
                union |= mask
            charts = tuple(CHARTS[j] for j in iter_bits(union))
            unseen, star = star_graph(raw, charts, range(P), raw[other])
            reserves = tuple(parent[x][y] for x, y in RESERVE)
            width = formula(reserves, unseen, star)
            assert width == len(optimum(charts, reserves, 8, P))
            for i, chart_mask in sorted(forward.items()):
                support = PAIRS[i]
                overlaps = len(set(support).intersection((fault_x, FIT_ROWS[other])))
                counts[f'contact_overlap_{overlaps}'] += 1
                chart = CHARTS[next(iter_bits(chart_mask))]
                record = {'key': (direction, site, other, slope), 'cells': cells, 'raw': raw, 'chart': chart,
                          'repair': repair, 'wrong_repair': wrong, 'minimum_reserve_names': width, 'pair': support}
                accepted.setdefault((slope, cells, raw), record)
                examples.setdefault(str(overlaps), record)


def run():
    assert not (RESULTS / 'all_repair_sites.json').exists()
    start = process_time()
    protocol = BULK / 'all_repair_sites_frozen.md'
    protocol.write_bytes(NOTE.read_bytes())
    assert '### Follow-up H' in protocol.read_text()
    histogram = ChartHistogram(P)
    transforms = images()
    counts = Counter()
    accepted, examples = {}, {}
    slopes = 0
    try:
        with cpu_cap(CENSUS_CPU):
            for slope in range(1, P):
                scan_slope(slope, histogram, counts, accepted, examples)
                slopes += 1
    except CpuCap:
        capped = True
    else:
        capped = False
    if not capped:
        assert counts['identity_repair_hypotheses'] == (P-1)*len(FIT)*4*(len(FIT)-1)*4
        assert counts['opposite_steps_verified'] == 2068
    census_seconds = process_time()-start
    eligible = [row for row in accepted.values() if row['minimum_reserve_names'] >= 7]
    rng = Random(SEED)
    selected = eligible if len(eligible) <= MAX_CASES else rng.sample(eligible, MAX_CASES)
    records = []
    audit_start = process_time()
    for row in selected:
        began = process_time()
        try:
            remaining = min(CASE_CPU, AUDIT_CPU-(began-audit_start))
            if remaining <= 0:
                raise CpuCap()
            with cpu_cap(remaining):
                result = verify(row, histogram, transforms)
        except CpuCap:
            result = {'status': 'capped'}
        records.append({'key': row['key'], 'repair': row['wrong_repair'], 'pair': row['pair'],
                        **result, 'cpu_seconds': process_time()-began})
    statuses = Counter(row['status'] for row in records)
    names = Counter(row['minimum_names'] for row in records if 'minimum_names' in row)
    receipt = {'source': pin(Path(__file__).resolve()), 'protocol': pin(protocol), 'seed': SEED,
               'slopes_completed': slopes, 'census_capped': capped, 'counts': counts,
               'distinct_identity_inputs': len(accepted),
               'minimum_reserve_names': Counter(row['minimum_reserve_names'] for row in accepted.values()),
               'eligible_for_cubic_audit': len(eligible), 'selected_for_cubic_audit': len(selected),
               'census_cpu_seconds': census_seconds, 'cubic_audit_cpu_seconds': process_time()-audit_start,
               'selected_statuses': statuses, 'outside_probe_counts': names, 'examples': examples, 'records': records}
    print('All repair sites SHA-256', write_json(RESULTS / 'all_repair_sites.json', receipt),
          counts, statuses, names, flush=True)


if __name__ == '__main__':
    run()

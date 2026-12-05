"""Score the first donor alone, then exhaust exact two-donor ambiguity bounds."""

import argparse
from collections import Counter
from itertools import product
from pathlib import Path
import sys
import time

from method import BULK, RESULTS, NOTE, ROOT, WIDTH, WINDOWS, check, pin, load, undertake
from packets import dump
from rank import MENUS, ORDERS, audit_decision, decision, grading, held_cells, training
from replay import naming_menu
from method import training_text
sys.path.insert(0, str(ROOT / 'scripts/work'))
from W380.run import checked, manifest, open_manifest, save, summary, write_manifest
from score import tables_for
from common import TOL


def grams(crop):
    return [crop[p:p + 4] for p in range(len(crop) - 3)]


def footprint(crop):
    return Counter(grams(crop))


def starts_after(first):
    return [(body, offset, start) for body, offset, start in WINDOWS
            if start + WIDTH <= first or start >= first + WIDTH]


def best_aliases(vectors, truth, first, hidden, deadline, independent=False):
    """Exhaust crop placements. A zero signed multiset difference is a score tie."""
    first_grams = {v: footprint(v[first:first + WIDTH]) for v in vectors}
    target_first = first_grams[truth]
    needed = {}
    if independent:
        for vector, counts in first_grams.items():
            target = target_first.copy()
            target.subtract(counts)
            needed[vector] = {gram: delta for gram, delta in target.items() if delta}
    best_match = best_any = None
    eligible = 0
    rows = {}
    checks = 0
    for body, offset, start in starts_after(first):
        if offset == 0:
            check(deadline)
        truth_crop = truth[start:start + WIDTH]
        if independent:
            target_second = footprint(truth_crop)
        else:
            target_second = target_first + footprint(truth_crop)
        aliases = 0
        profiles = set()
        baskets = {}
        for vector in vectors:
            crop = vector[start:start + WIDTH]
            if crop not in baskets:
                if independent:
                    tally = Counter(crop)
                    profile = tuple(sorted(tally[label] for label in hidden))
                else:
                    profile = tuple(sorted(crop.count(label) for label in hidden))
                baskets[crop] = profile, footprint(crop)
            profile, second_counts = baskets[crop]
            profiles.add(profile)
            if independent:
                difference = {gram: second_counts.get(gram, 0) - target_second.get(gram, 0)
                              for gram in second_counts.keys() | target_second.keys()
                              if second_counts.get(gram, 0) != target_second.get(gram, 0)}
                aliases += difference == needed[vector]
            else:
                aliases += first_grams[vector] + second_counts == target_second
        checks += len(vectors)
        assert aliases >= 1
        matched = len(profiles) == 1
        rank = (aliases, body, offset)
        if best_any is None or rank < best_any:
            best_any = rank
        if matched:
            eligible += 1
            if best_match is None or rank < best_match:
                best_match = rank
        rows[start] = (aliases, matched)
    return dict(best_matched=best_match, best_any=best_any, matched_starts=eligible,
                candidate_starts=len(rows), checks=checks), rows


def named_aliases(item, truth, chart, deadline):
    vectors = list(map(bytes.fromhex, item['vectors']))
    raw_charts = tables_for(item)[1]
    literal_charts = naming_menu(item)[1]
    starts = item['starts']
    gt = tuple(truth[at:at + WIDTH] for at in starts)
    wanted = sorted(g.translate(raw_charts[chart]) for crop in gt for g in grams(crop))
    literal_key = Counter(wanted)
    cache = {}
    matches = []
    for i, vector in enumerate(vectors):
        if i % 16 == 0:
            check(deadline)
        crops = tuple(vector[at:at + WIDTH] for at in starts)
        if crops not in cache:
            vgrams = [g for crop in crops for g in grams(crop)]
            forward = [n for n, table in enumerate(raw_charts)
                       if sorted(g.translate(table) for g in vgrams) == wanted]
            literal = [n for n, table in enumerate(literal_charts)
                       if Counter(bytes(table[p] for p in g) for g in vgrams) == literal_key]
            assert forward == literal
            cache[crops] = forward
        matches.extend([i, n] for n in cache[crops])
    return matches


def conditional(item, truth_hex, ring, report):
    sites, charts = naming_menu(item)
    assert len(sites) == 5
    gold_name, = (i for i, chart in enumerate(charts)
                  if all(chart[site] == ring['lambda_'][site] for site in item['sites']))
    gold_v = item['vectors'].index(truth_hex) if truth_hex in item['vectors'] else None
    cases = {}
    for order, menu in product(ORDERS, MENUS):
        table = report['grids']['main'][order]
        indices = list(range(len(table))) if menu == 'intact' else item['representatives']
        best = max(table[i][gold_name] for i in indices)
        v = [i for i in indices if best - table[i][gold_name] <= TOL]
        out = dict(vector_with_true_names=int(v == [gold_v]), vector_maxima=len(v), vector_gold_in_maxima=gold_v in v)
        if gold_v in indices:
            scores = table[gold_v]
            n = [i for i, score in enumerate(scores) if max(scores) - score <= TOL]
            out.update(names_with_true_vector=int(n == [gold_name]), name_maxima=len(n), name_gold_in_maxima=gold_name in n)
        cases.setdefault(order, {})[menu] = out
    return gold_name, cases


def first_only(item):
    return dict(item, starts=item['starts'][:1], unrelated=item['unrelated'][:1], shuffles=item['shuffles'][:1])


def score_stage():
    protocol = BULK / 'capacity_protocol.md'
    protocol.write_bytes(NOTE.read_bytes())
    frozen = write_manifest('capacity_freeze', source=pin(Path(__file__)), protocol=pin(protocol),
                            parent=pin(manifest('sealed')), primary=pin(RESULTS / 'primary.json'))
    primary = load(RESULTS / 'primary.json')
    dossiers = load(manifest('disclosures'))['inputs']
    model, projector = training(training_text())
    forecasts, rows = {}, primary['rows']
    for row in rows:
        packet = str(row['packet'])
        if 'grade' not in row.get('replay', {}):
            continue
        full = checked(dossiers[packet])
        first = first_only(full)
        result = undertake(row, 'first_donor_score',
                           lambda _: decision(first, model, projector, held=held_cells(full['starts'])))
        if result is not None:
            forecasts[packet] = save(row['packet'], 'one_donor', result)
    print(write_manifest('capacity_sealed', freeze=frozen, forecasts=forecasts, rows=rows)['sha256'], flush=True)


def audit_stage(digest):
    begun = time.monotonic()
    sealed = open_manifest('capacity_sealed', digest)
    frozen = checked(sealed['freeze'])
    assert frozen['source'] == pin(Path(__file__))
    planted = open_manifest('evaluator', load(manifest('disclosures'))['evaluator_commitment'])
    packets = load(manifest('disclosures'))['inputs']
    forecasts = checked(frozen['parent'])['forecasts']
    model, basis, _ = training(training_text(independent=True), independent=True)
    rows = []
    for previous in sealed['rows']:
        packet = str(previous['packet'])
        row = dict(packet=previous['packet'], cpu=previous['cpu'], status=previous['status'])
        rows.append(row)
        if packet not in planted['answers'] or 'replay' not in previous:
            continue
        answer = checked(planted['answers'][packet])
        item = checked(packets[packet])
        first = item['starts'][0]
        hidden = [s for s in item['sites'] if item['mapping'][s] < 0]
        vectors = list(map(bytes.fromhex, item['vectors']))
        truth = bytes.fromhex(answer['truth'])
        with_score = packet in sealed['forecasts']

        def work(deadline):
            outcome = dict(truth_carried=truth in vectors, menu=len(vectors))
            if truth in vectors:
                target = truth[first:first + WIDTH]
                outcome.update(first_raw_aliases=sum(v[first:first + WIDTH] == target for v in vectors),
                               first_gram_aliases=sum(footprint(v[first:first + WIDTH]) == footprint(target)
                                                     for v in vectors))
                bounds, grid = best_aliases(vectors, truth, first, hidden, deadline)
                independent, other_grid = best_aliases(vectors, truth, first, hidden, deadline, independent=True)
                assert bounds == independent and grid == other_grid
                outcome.update(bounds)
                if len(item['starts']) == 2:
                    outcome['selected_aliases'], valid = grid[item['starts'][1]]
                    assert valid
                outcome['unseen_hidden'] = [len(set(hidden).difference(*(set(truth[at:at + WIDTH]) for at in geometry)))
                                            for geometry in (item['starts'][:1], item['starts'])]
                chart, = (i for i, table in enumerate(naming_menu(item)[1])
                          if all(table[s] == answer['ring']['lambda_'][s] for s in item['sites']))
                outcome['named_alias_counts'] = [len(named_aliases(dict(item, starts=starts), truth, chart, deadline))
                                                 for starts in (item['starts'][:1], item['starts'])]
            if with_score:
                solo = checked(sealed['forecasts'][packet])
                pooled = checked(forecasts[packet])
                held = held_cells(item['starts'])
                first_arm = first_only(item)
                outcome.update(audit_decision(first_arm, solo, model, basis, held=held))
                outcome['grade'] = grading(first_arm, answer, solo, held=held)
                outcome['conditional_one'] = conditional(item, answer['truth'], answer['ring'], solo)[1]
                outcome['conditional_two'] = conditional(item, answer['truth'], answer['ring'], pooled)[1]
            return outcome

        result = undertake(row, 'capacity_replay', work)
        if result is not None:
            row['replay'] = result
        print('capacity', packet, row['status'], round(row['cpu']['capacity_replay'], 2), flush=True)
    dump(RESULTS / 'capacity.json', dict(rows=rows, first_donor_summary=summary(rows),
                                       seal=pin(manifest('capacity_sealed')), wall_seconds=time.monotonic() - begun))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['score', 'audit'])
    parser.add_argument('digest', nargs='?')
    args = parser.parse_args()
    if args.stage == 'score':
        score_stage()
    elif args.digest:
        audit_stage(args.digest)
    else:
        parser.error('the first-donor score seal digest is required')

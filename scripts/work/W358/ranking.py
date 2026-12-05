"""Score and independently replay the sealed W358 donor menus."""

from itertools import product
from math import fsum

from design import ALPHABET, LENGTHS, OFFSETS, TOL, WIDTH
from audit import basis_projection
from orders import indicator_bases
from replay import Literal, naming_menu
from score import Tetragrams, tables_for
from scoring import full_scores, pick, project, projections

CONTROLS = ("main", "unrelated", "shuffled")
ARMS = ("full", "pairwise")


def training(texts, independent=False):
    n = sum(max(0, len(text) - 3) for text in texts)
    assert n == 153_436
    if independent:
        bases, indicators, residual = indicator_bases(projections((1, 2, 3)))
        assert len(bases[2]) == 78 and indicators == 825
        return Literal(texts), bases[2], dict(rank=len(bases[2]), indicators=indicators, residual=residual)
    matrix = [[float(v) for v in row] for row in projections()[2]]
    return Tetragrams(texts, ALPHABET), matrix


def geometry(packet):
    start = OFFSETS[packet["body"]] + packet["offset"]
    assert packet["offset"] + WIDTH <= LENGTHS[packet["body"]]
    vectors = list(map(bytes.fromhex, packet["vectors"]))
    held = tuple(p for p in range(sum(LENGTHS)) if not start <= p < start + WIDTH)
    return start, vectors, held


def score_case(packet, model, projector):
    start, vectors, held = geometry(packet)
    _, tables = tables_for(packet)
    main = [v[start:start + WIDTH] for v in vectors]
    inputs = dict(main=main, unrelated=list(map(bytes.fromhex, packet["unrelated"])),
                  shuffled=[bytes(crop[i] for i in packet["shuffle"]) for crop in main])
    named = [[vector.translate(table) for table in tables] for vector in vectors]
    report = {}
    for tag, crops in inputs.items():
        full = [full_scores(crop, tables, model) for crop in crops]
        pairwise = [project(row, projector) for row in full]
        report[tag] = {arm: dict(grid=grid, **pick(grid, named, held))
                       for arm, grid in (("full", full), ("pairwise", pairwise))}
    return report


def audit_case(packet, report, literal, basis):
    _, charts = naming_menu(packet)
    start, vectors, held = geometry(packet)
    assert len(set(vectors)) == 10 and len(charts) == 120
    assert all(len(vector) == sum(LENGTHS) for vector in vectors)
    assert sorted(packet["shuffle"]) == list(range(WIDTH))
    source = [v[start:start + WIDTH] for v in vectors]
    errors = []
    checks = 0
    for tag in CONTROLS:
        rows = []
        for k, crop in enumerate(source):
            if tag == "unrelated":
                crop = bytes.fromhex(packet["unrelated"][k])
            elif tag == "shuffled":
                crop = tuple(crop[i] for i in packet["shuffle"])
            literal_rows = ["".join(ALPHABET[chart[c]] for c in crop) for chart in charts]
            rows.append([fsum(literal.weight(a + b + c + d)
                              for a, b, c, d in zip(row, row[1:], row[2:], row[3:])) / 29
                         for row in literal_rows])
        for arm in ARMS:
            audit_grid = rows if arm == "full" else [basis_projection(row, basis) for row in rows]
            old = report[tag][arm]
            ordered = sorted(((-value, v, n) for v, row in enumerate(audit_grid) for n, value in enumerate(row)))
            best = -ordered[0][0]
            winners = sorted([v, n] for negative, v, n in ordered if best + negative <= TOL)
            assert winners == old["winners"] and abs(best - old["best"]) < TOL
            cell_sets = [{charts[n][vectors[v][p]] for v, n in winners} for p in held]
            forecast = bytes(next(iter(seen)) if len(seen) == 1 else 255 for seen in cell_sets)
            assert forecast.hex() == old["calls"]
            assert len(old["grid"]) == len(audit_grid) and all(len(row) == len(charts) for row in old["grid"])
            errors.append(max(abs(value - earlier) for a, b in zip(audit_grid, old["grid"])
                              for value, earlier in zip(a, b)))
            checks += len(vectors) * len(charts)
    maximum = max(errors)
    assert maximum < TOL
    return dict(maximum_error=maximum, comparisons=checks, forecasts=len(held) * len(CONTROLS) * len(ARMS))


def grade(packet, answer, report, ring, truth):
    _, charts = naming_menu(packet)
    start, vectors, held = geometry(packet)
    truth_vector = vectors.index(truth)
    truth_names, = (i for i, chart in enumerate(charts) if all(chart[s] == ring["lambda_"][s] for s in packet["sites"]))
    assert truth_vector == answer["truth_slot"]
    expected = bytes(ring["lambda_"][truth[i]] for i in held)
    gold = [truth_vector, truth_names]
    result = {}
    for tag, arm in product(CONTROLS, ARMS):
        this = report[tag][arm]
        winners = this["winners"]
        calls = bytes.fromhex(this["calls"])
        assert len(calls) == len(expected)
        exact = winners == [gold]
        result.setdefault(tag, {})[arm] = dict(
            exact=int(exact), vector=int(all(v == truth_vector for v, _ in winners)),
            naming=int(all(n == truth_names for _, n in winners)),
            truth_in_tie=int(gold in winners), winners=len(winners),
            correct=sum(a == b for a, b in zip(calls, expected)),
            called=sum(c != 255 for c in calls), cells=len(expected),
            truth_margin=this["grid"][truth_vector][truth_names] - max(
                cell for v, row in enumerate(this["grid"]) for n, cell in enumerate(row) if [v, n] != gold),
        )
    return result

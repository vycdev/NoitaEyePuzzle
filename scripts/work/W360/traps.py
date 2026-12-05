"""Exact collision-plane counts and synthetic-only repeat obstructions."""

import json
import random
import time
from collections import Counter
from itertools import combinations, product

from scripts.work.W337.doubles import BOOKS, load_book, opening_shape, source_shuffle
from scripts.work.W360 import model, oracle, repeats, rotations, trial

Q = model.SIZE
CUT = repeats.CUT


def field_rank(equations):
    rows = [list(row) for row in equations]
    active = 0
    for column in range(3):
        pivot = next((i for i in range(active, len(rows)) if rows[i][column] % Q), None)
        if pivot is None:
            continue
        rows[active], rows[pivot] = rows[pivot], rows[active]
        scale = pow(rows[active][column] % Q, -1, Q)
        row = rows[active]
        for i in range(active + 1, len(rows)):
            factor = rows[i][column] * scale % Q
            rows[i] = [(x - factor * y) % Q for x, y in zip(rows[i], row)]
        active += 1
    return active


def difference(first, second):
    return tuple((a - b) % Q for a, b in zip(first, second))


def criterion(ordinal):
    matrices = [oracle.forward_matrix(3, model.coefficients(setting, ordinal), False)[0]
                for setting in rotations.OPTIONS]
    options = [(difference(matrix[0], matrix[1]), difference(matrix[1], matrix[2]))
               for matrix in matrices]
    subspaces = tuple(frozenset(equations) for equations in product(*options))
    exact_total = 0
    for size in range(1, len(subspaces) + 1):
        for spaces in combinations(subspaces, size):
            dimension = 3 - field_rank(frozenset.union(*spaces))
            exact_total += (-1) ** (size + 1) * Q ** dimension

    def repeats_under(plain, matrix):
        a, b, c = oracle.multiply(matrix, plain)
        return a == b or b == c

    base_inverse = oracle.inverse_matrix(matrices[0])
    all_candidates = {
        oracle.multiply(base_inverse, z)
        for a, b in product(range(Q), repeat=2)
        for z in ((a, a, b), (a, b, b))
    }
    assert len(all_candidates) == 2 * Q * Q - Q
    traps = sorted(p for p in all_candidates if all(repeats_under(p, matrix) for matrix in matrices[1:]))
    assert len(traps) == exact_total
    assert (0, 0, 0) in traps
    direction = None
    if len(traps) == Q:
        witness = next(point for point in traps if any(point))
        normalizer = pow(next(rank for rank in witness if rank), -1, Q)
        direction = tuple(rank * normalizer % Q for rank in witness)
        assert set(traps) == {tuple(rank * scale % Q for rank in direction) for scale in range(Q)}
    prose = [p for p in traps if max(p) < 30]
    return {
        "ordinal": ordinal, "full_field": len(traps), "uppercase_and_space": len(prose),
        "three_distinct_full_field": sum(len(set(p)) == 3 for p in traps),
        "line_direction_if_nontrivial": direction,
        "three_distinct_prose": [model.spell(p) for p in prose if len(set(p)) == 3],
        "prose_triples": [model.spell(p) for p in prose],
    }


def first_dead(tables, baseline):
    allowed = 1 << baseline
    for i, (pinned, edges) in enumerate(tables):
        next_mask = 0
        for following in ((baseline,) if pinned else range(3)):
            if any((allowed >> prev & 1) and not edges[prev][following] for prev in range(3)):
                next_mask |= 1 << following
        if not next_mask:
            return i
        allowed = next_mask
    return None


def certificate(series, end, marker, plain):
    for start in range(end, -1, -1):
        shorter = series[start:end + 1]
        tables = rotations.edge_tables(shorter, CUT, marker)
        if first_dead(tables, 0) is not None:
            break
    else:
        raise AssertionError("unreachable block has no window certificate")
    assert len(tables) == end - start + 1
    verify = rotations.exact_enumerate if len(tables) <= 8 else rotations.reverse_cost
    assert verify(tables, 0)[0] > 0
    if start < end:
        assert verify(rotations.edge_tables(series[start + 1:end + 1], CUT, marker), 0)[0] == 0
    assert verify(tables[:-1], 0)[0] == 0
    units = [segment[0] for segment in series[start:end + 1]]
    widths = [len(unit.emissions[0]) for unit in units]
    source = [model.spell(plain[unit.start - 1:unit.start - 1 + width]) for unit, width in zip(units, widths)]
    return {"start_cell": series[start][0].start, "end_block_cell": series[end][0].start,
            "length_blocks": len(tables), "block_widths": widths, "source_blocks": source,
            "crosses_native_seam": units[0].row != units[-1].row,
            "verification": "exhaustive" if len(tables) <= 8 else "reverse"}


def review_source(numeric, atlas, ids, chart, encoders, marker, independently):
    units = rotations.decoded_units(numeric, atlas, ids, chart, encoders, independently)
    shared_first = rotations.edge_tables(units["shared-row"][0][:1], 0, marker)
    first_accepts = {baseline for baseline in range(3) if first_dead(shared_first, baseline) is None}
    block_series = units["independent-block"]
    post = [rotations.edge_tables(panel, CUT, marker) for panel in block_series]
    failures = [first_dead(tables, 0) for tables in post]
    assert all(failures == [first_dead(tables, baseline) for tables in post] for baseline in (1, 2))
    example = None
    for panel_index, dead in enumerate(failures):
        if dead is not None:
            example = {"panel": trial.SHORT_NAMES[panel_index],
                       **certificate(block_series[panel_index], dead, marker, numeric[panel_index])}
            break

    if not first_accepts:
        whole = "fails_first_row"
    else:
        whole_tables = [rotations.edge_tables(panel, 0, marker) for panel in block_series]
        any_viable = any(all(first_dead(tables, baseline) is None for tables in whole_tables)
                         for baseline in first_accepts)
        whole = "whole_zero" if any_viable else "fails_after_first_row"
    return whole, example


def main():
    before, cpu = time.monotonic(), time.process_time()
    conditions = [criterion(i) for i in range(20)]
    raw, atlas, chart, ids, _ = trial.eye_input()
    lengths = [len(body) - 1 for body in raw]
    marker = chart.index(model.MARKER)
    shape = opening_shape(tuple(body[1:] for body in raw))
    encoders = tuple(repeats.Encoder(ids, setting) for setting in rotations.OPTIONS)
    rng = random.Random(rotations.SEED)
    prior = json.loads((model.RESULTS / "rotations.json").read_text(encoding="utf-8"))
    results = {}
    witness_files = []
    for name, path, first, last in BOOKS:
        text, metadata = load_book(path, first, last)
        filename = name.lower().replace(" ", "_") + "_repeats.json"
        saved = json.loads((model.GENERATED / filename).read_text(encoding="utf-8"))
        counts = {arm: Counter() for arm in ("natural", "shuffled")}
        examples = {arm: [] for arm in counts}
        for i, record in enumerate(saved[:rotations.N]):
            natural = rotations.source_packet(text, record["intervals"], shape, lengths)
            for arm, bodies in (("natural", natural), ("shuffled", source_shuffle(natural, rng))):
                whole, example = review_source(repeats.ranks(bodies), atlas, ids, chart,
                                               encoders, marker, i in (0, rotations.N - 1))
                counts[arm][whole] += 1
                if example is None:
                    counts[arm]["post_zero"] += 1
                else:
                    counts[arm][f'post_compound/{example["length_blocks"]}'] += 1
                    examples[arm].append({"case": i + 1, **example})
            if time.process_time() - cpu > 900:
                raise TimeoutError("Trap diagnosis CPU cap")
        for arm, count in counts.items():
            earlier = prior["scored"][name][arm]
            assert count["whole_zero"] == earlier["independent-block/0"]["zero_packets"]
            assert count["post_zero"] == earlier["independent-block/27"]["zero_packets"]
        results[name] = {"data": metadata, **counts}
        witness_files.append(trial.write_json(model.GENERATED / (name.lower().replace(" ", "_") + "_traps.json"),
                                              examples))
        print(name, counts, flush=True)
    receipt = {"cycle_ordinals": conditions, "full_blocks_in_row_reset": 8, "width": Q,
               "sources": results, "outputs": witness_files, "seconds": time.monotonic() - before,
               "cpu_seconds": time.process_time() - cpu}
    trial.write_json(model.RESULTS / "traps.json", receipt)


if __name__ == "__main__":
    main()

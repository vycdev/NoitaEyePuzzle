"""Find the longest common contiguous restriction of the registered copy cores."""

from collections import Counter, defaultdict
from itertools import combinations, product
from math import prod
import random
import resource
from time import monotonic, process_time
from typing import NamedTuple

from algebra import Arrow, cancel_witness, set_bits, xor_columns, xor_rows
from cell_repair import paired_possible
from frontier import bits_used, xor_graph
from inputs import GLYPHS, eyes, save

STATE_CAP = 150_000
CANDIDATE_CAP = 256


class Window(NamedTuple):
    row: int
    start: int
    ids: tuple
    moving_edges: tuple


def row_positions(arrows, count):
    return [tuple(i for i, a in enumerate(arrows) if a.row == m) for m in range(count)]


def local_moves(arrows, ids):
    unordered = {tuple(sorted((arrows[i].source, arrows[i].target))) for i in ids}
    moving = tuple(sorted((u, v) for u, v in unordered if u != v))
    if not moving:
        return ()
    if len(moving) != len(unordered):
        return None
    if len({v for edge in moving for v in edge}) != 2 * len(moving):
        return None
    return moving


def local_limits(arrows, physical, rows, glyph_count):
    maxima = []
    audit = 0
    for indices in rows:
        best = 0
        for start in range(len(indices)):
            for end in range(start + 1, len(indices) + 1):
                ids = indices[start:end]
                legal = local_moves(arrows, ids) is not None
                assert legal == (not xor_graph(physical, glyph_count, ids[::-1])[1])
                audit += 1
                if legal:
                    best = max(best, end - start)
        maxima.append(best)
    return maxima, audit


def choices_for(arrows, rows, length):
    options, domains = [], []
    for m, positions in enumerate(rows):
        layer = []
        for start in range(len(positions) - length + 1):
            ids = positions[start:start + length]
            moving = local_moves(arrows, ids)
            if moving is not None:
                layer.append(len(options))
                options.append(Window(m, start, ids, moving))
        layer.append(len(options))
        options.append(Window(m, -1, (), ()))
        domains.append(sum(1 << choice for choice in layer))
    return options, domains


def pairs_for(options, domains, physical=None, glyph_count=None):
    rows = len(domains)
    valid = [[0] * rows for _ in options]
    excludes, probe = 0, 0
    for p, q in combinations(range(rows), 2):
        for i, j in product(set_bits(domains[p]), set_bits(domains[q])):
            a, b = options[i], options[j]
            if a.start < 0 and b.start < 0:
                compatible = False
            elif physical is None:
                compatible = paired_possible(a.moving_edges, b.moving_edges)
            else:
                compatible = not xor_graph(physical, glyph_count, (a.ids + b.ids)[::-1])[1]
            probe += 1
            if compatible:
                valid[i][q] |= 1 << j
                valid[j][p] |= 1 << i
            else:
                excludes += 1
    return valid, probe, excludes


class StateCap(Exception):
    pass


def primary_choice(domains, allowed, nogoods, budget):
    def visit(remaining, chosen):
        budget[0] += 1
        if budget[0] > STATE_CAP:
            raise StateCap
        if not remaining:
            return tuple(set_bits(chosen))
        row, values = min(remaining.items(), key=lambda item: (bits_used(item[1]), item[0]))
        others = {r: v for r, v in remaining.items() if r != row}
        for candidate in set_bits(values):
            seen = chosen | (1 << candidate)
            if any(seen & constraint == constraint for constraint in nogoods):
                continue
            next_domains = {r: value & allowed[candidate][r] for r, value in others.items()}
            if all(next_domains.values()):
                witness = visit(next_domains, seen)
                if witness is not None:
                    return witness
        return None

    return visit(dict(enumerate(domains)), 0)


def independent_choice(domains, allowed, clauses):
    """Iterative leaf search with pair and nogood propagations from a separate table."""
    blocked = defaultdict(list)
    for clause in clauses:
        for i in set_bits(clause):
            blocked[i].append(clause ^ (1 << i))
    all_rows = (1 << len(domains)) - 1
    stack = [(all_rows, tuple(domains), 0)]
    visited = 0
    while stack:
        remaining, residual, selected = stack.pop()
        visited += 1
        if visited > STATE_CAP:
            raise StateCap
        if not remaining:
            return tuple(set_bits(selected)), visited
        row = min(set_bits(remaining), key=lambda r: (bits_used(residual[r]), -r))
        todo = remaining ^ (1 << row)
        for choice in set_bits(residual[row]):
            if any(selected & guard == guard for guard in blocked[choice]):
                continue
            narrow = list(residual)
            for successor in set_bits(todo):
                narrow[successor] &= allowed[choice][successor]
                if not narrow[successor]:
                    break
            else:
                stack.append((todo, tuple(narrow), selected | (1 << choice)))
    return None, visited


def full_conflict(primary, physical, glyph_count, ids):
    _, groups, traces = xor_rows(primary, glyph_count, ids)
    if not groups:
        return None
    supports = [(bits_used(a ^ b), i, j, a ^ b)
                for group, group_traces in zip(groups, traces)
                for (i, a), (j, b) in combinations(zip(group, [0, *group_traces]), 2)]
    _, first, last, choice = min(supports)
    incidence = list(set_bits(choice))
    cancel_witness(physical, set(ids), incidence, (first, last))
    return incidence, (first, last)


def raw_menu(rows, length):
    counts = [max(0, len(row) - length + 1) for row in rows]
    return prod(counts) + sum(prod(counts[:i] + counts[i + 1:]) for i in range(len(counts)))


def grades(primary, physical, rows, glyph_count, length):
    options, domains = choices_for(primary, rows, length)
    allowed, checks, pair_no = pairs_for(options, domains)
    domain_sizes = [bits_used(layer) - 1 for layer in domains]
    result = {"length": length, "raw_window_and_omission_menu": raw_menu(rows, length),
              "locally_legal_windows": domain_sizes, "pair_menu": checks,
              "pair_incompatibilities_including_double_omission": pair_no}
    budget = [0]
    clauses, evidence = set(), []
    candidate = None
    status = "unknown"
    blocked_temp = {}
    try:
        for _ in range(CANDIDATE_CAP):
            candidate = primary_choice(domains, allowed, clauses, budget)
            if candidate is None:
                independent, checks_again, no_again = pairs_for(options, domains, physical, glyph_count)
                assert (checks, pair_no, allowed) == (checks_again, no_again, independent)
                for proof in evidence:
                    verify_ids = {i for w in proof["window_choice_ids"] for i in options[w].ids}
                    cancel_witness(physical, verify_ids, proof["incidences"], proof["glyphs"])
                replayed, independent_n = independent_choice(domains, independent, clauses)
                assert replayed is None
                result["independent_states"] = independent_n
                status = "excluded"
                break

            ids = sorted(i for w in candidate for i in options[w].ids)
            by_row = {options[w].row: w for w in candidate}
            assert len(by_row) == len(rows) and sum(options[w].start < 0 for w in candidate) <= 1
            collision = full_conflict(primary, physical, glyph_count, ids)
            if collision is None:
                assert not xor_columns(physical, glyph_count, len(rows), ids[::-1])[1]
                status = "witnessed"
                result["witness_starts"] = [options[by_row[m]].start for m in range(len(rows))]
                result["witness_incidences"] = ids
                break

            support, pair = collision
            window_ids = sorted({by_row[physical[i].row] for i in support})
            nogood = sum(1 << w for w in window_ids)
            assert nogood not in clauses and len(window_ids) >= 3
            clauses.add(nogood)
            evidence.append({"window_choice_ids": window_ids, "incidences": support, "glyphs": pair})
            blocked_temp.update((w, list(options[w][:2])) for w in window_ids)
    except StateCap:
        pass

    result.update(status=status, higher_order_witnesses=evidence, recorded_window_choices=blocked_temp,
                  primary_states=budget[0])
    return result


def tiny_exhaustive(arrows, rows, glyph_count, length):
    options = [
        [indices[s:s + length] for s in range(len(indices) - length + 1)] + [None]
        for indices in rows
    ]
    tested = 0
    exists = False
    for choice in product(*options):
        if choice.count(None) <= 1:
            tested += 1
            ids = [i for window in choice if window for i in window]
            exists |= not xor_columns(arrows, glyph_count, len(rows), ids[::-1])[1]
    return exists, tested


def qualify():
    rng = random.Random(2026120429611)
    count = Counter()
    for packet in range(24):
        row_count = 3 + packet % 2
        arrows = []
        for m in range(row_count):
            size = rng.randint(3, 5)
            xs, ys = (rng.sample(range(6), size) for _ in range(2))
            arrows.extend(Arrow(m, j, x, y) for j, (x, y) in enumerate(zip(xs, ys)))
        rows = row_positions(arrows, row_count)
        local, _ = local_limits(arrows, arrows, rows, 6)
        for length in range(1, max(map(len, rows)) + 1):
            wanted, tested = tiny_exhaustive(arrows, rows, 6, length)
            result = grades(arrows, arrows, rows, 6, length)
            assert result["raw_window_and_omission_menu"] == tested
            assert result["status"] == ("witnessed" if wanted else "excluded"), (packet, length, result)
            if length > sorted(local)[1]:
                assert not wanted
            count["case_lengths"] += 1
            count["cartesian_combinations"] += tested
            count[result["status"]] += 1
    return dict(count)


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (300, 301))
    wall, cpu = monotonic(), process_time()
    q = qualify()
    passages, primary, physical, _ = eyes()
    rows = row_positions(primary, len(passages))
    local, audited = local_limits(primary, physical, rows, GLYPHS)
    upper = sorted(local)[1]
    cases = []
    for length in range(upper, 0, -1):
        decision = grades(primary, physical, rows, GLYPHS, length)
        cases.append(decision)
        if decision["status"] == "witnessed":
            break
    witnessed = max((d["length"] for d in cases if d["status"] == "witnessed"), default=0)
    bracket = [witnessed, max([witnessed, *(d["length"] for d in cases if d["status"] == "unknown")])]
    result = {
        "qualification": q, "individual_max_by_row": dict(zip([p.name for p in passages], local)),
        "individual_windows_checked": audited, "local_upper": upper,
        "decisions": cases, "verified_bracket": bracket,
        "time": {"seconds": monotonic() - wall, "cpu_seconds": process_time() - cpu},
    }
    save("boundaries.json", result)
    print(q, "local ceiling", upper, "bracket", bracket, result["time"])


if __name__ == "__main__":
    main()

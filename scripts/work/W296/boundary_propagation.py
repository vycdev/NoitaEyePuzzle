"""Incrementally project boundary choices against all previously selected rows."""

from collections import Counter
import json
import random
import resource
from time import monotonic, process_time

from algebra import Arrow, set_bits, xor_columns
from boundaries import choices_for, pairs_for, row_positions, tiny_exhaustive
from frontier import bits_used, xor_graph
from inputs import GLYPHS, RESULTS, eyes, save

SEED = 2026120429612
GREEDY_CAP = 60_000
SEARCH_CAP = 180_000


class ProjectionCap(Exception):
    pass


def quotient_projector(arrows, glyph_count, row_count):
    coefficients = [(a.source, a.target, glyph_count + a.row) for a in arrows]

    def project(forms, window):
        for i in window.ids:
            a, b, m = coefficients[i]
            extra = forms[a] ^ forms[b] ^ forms[m]
            if extra:
                low = extra & -extra
                forms = tuple(value ^ extra if value & low else value for value in forms)
        return forms if len(set(forms[:glyph_count])) == glyph_count else None

    return tuple(1 << i for i in range(glyph_count + row_count)), project


def forest_projector(physical, glyph_count):
    def project(ids, window):
        extended = ids + window.ids
        return None if xor_graph(physical, glyph_count, extended[::-1])[1] else extended

    return (), project


def solve(options, domains, allowed, initial, project, cap, rng=None, tries=1, reverse=False):
    projected = visited = 0

    def scan(active, state):
        nonlocal projected
        survivors, extended = {}, {}
        for row, available in active.items():
            kept = 0
            for i in set_bits(available):
                projected += 1
                if projected > cap:
                    raise ProjectionCap
                continuation = project(state, options[i])
                if continuation is not None:
                    kept |= 1 << i
                    extended[i] = continuation
            if not kept:
                return None, None
            survivors[row] = kept
        return survivors, extended

    def visit(active, state, selected):
        nonlocal visited
        visited += 1
        if not active:
            return selected
        viable, extended = scan(active, state)
        if viable is None:
            return None
        if rng is None:
            row = min(viable, key=lambda r: (bits_used(viable[r]), -r if reverse else r))
        else:
            row = min(viable, key=lambda r: (bits_used(viable[r]), rng.random()))

        other = {r: v for r, v in viable.items() if r != row}
        moves = []
        for i in set_bits(viable[row]):
            keep = {r: value & allowed[i][r] for r, value in other.items()}
            if all(keep.values()):
                guides = sum(bits_used(mask) for mask in keep.values())
                moves.append((i, keep, guides))

        if rng is not None and moves:
            moves.sort(key=lambda m: (-m[2], rng.random()))
            moves = [rng.choice(moves[:(len(moves) + 1) // 2])]
        elif reverse:
            moves.reverse()
        else:
            moves.sort(key=lambda m: (-m[2], m[0]))
        for candidate, narrow, _ in moves:
            end = visit(narrow, extended[candidate], (*selected, candidate))
            if end is not None:
                return end
        return None

    try:
        for _ in range(tries):
            answer = visit(dict(enumerate(domains)), initial, ())
            if answer is not None:
                return answer, "witnessed", projected, visited
    except ProjectionCap:
        return None, "unknown", projected, visited
    return None, "unknown" if rng is not None else "excluded", projected, visited


def decision(primary, physical, rows, glyph_count, length, greedy_trials=96):
    options, domains = choices_for(primary, rows, length)
    allowed, _, _ = pairs_for(options, domains)
    forms, add = quotient_projector(primary, glyph_count, len(rows))
    answer, status, checked, states = solve(
        options, domains, allowed, forms, add, GREEDY_CAP,
        rng=random.Random(SEED + length), tries=greedy_trials,
    ) if greedy_trials else (None, "unknown", 0, 0)
    result = {"length": length, "greedy_projections": checked, "greedy_states": states}
    if answer is None:
        answer, status, checked, states = solve(options, domains, allowed, forms, add, SEARCH_CAP)
        result.update(primary_projections=checked, primary_states=states)
        if status == "excluded":
            checked_allowed, pairs, _ = pairs_for(options, domains, physical, glyph_count)
            assert checked_allowed == allowed
            raw, independent = forest_projector(physical, glyph_count)
            witness, replay, n, s = solve(
                options, domains, checked_allowed, raw, independent, SEARCH_CAP, reverse=True
            )
            assert witness is None and replay != "witnessed"
            result.update(independent_projections=n, independent_states=s, verified_pair_choices=pairs)
            if replay != "excluded":
                status = "unknown"
    if answer is not None:
        windows = sorted((options[i] for i in answer), key=lambda w: w.row)
        assert [w.row for w in windows] == list(range(len(rows)))
        assert sum(w.start < 0 for w in windows) <= 1
        ids = sorted(i for window in windows for i in window.ids)
        assert not xor_graph(physical, glyph_count, ids)[1]
        assert not xor_columns(physical, glyph_count, len(rows), ids[::-1])[1]
        result.update(starts_by_row=[w.start for w in windows], kept_incidence_ids=ids)
    result["status"] = status
    return result


def qualify():
    rng = random.Random(SEED)
    controls = Counter()
    for trial in range(24):
        row_count = 3 + trial % 2
        arrows = []
        for row in range(row_count):
            length = rng.randrange(3, 6)
            a, b = [rng.sample(range(6), length) for _ in range(2)]
            arrows.extend(Arrow(row, offset, u, v) for offset, (u, v) in enumerate(zip(a, b)))
        rows = row_positions(arrows, row_count)
        for length in range(1, max(map(len, rows)) + 1):
            grade = decision(arrows, arrows, rows, 6, length, greedy_trials=0)
            valid, count = tiny_exhaustive(arrows, rows, 6, length)
            assert grade["status"] == ("witnessed" if valid else "excluded")
            controls["case_lengths"] += 1
            controls["cartesian_combinations"] += count
            controls[grade["status"]] += 1
    return dict(controls)


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (400, 401))
    wall, cpu = monotonic(), process_time()
    q = qualify()
    old = json.loads((RESULTS / "boundaries.json").read_text())["verified_bracket"]
    passages, primary, physical, _ = eyes()
    rows = row_positions(primary, len(passages))
    results = []
    for length in range(old[1], old[0], -1):
        case = decision(primary, physical, rows, GLYPHS, length)
        results.append(case)
        print(length, case["status"], {k: v for k, v in case.items() if "projections" in k}, flush=True)
        if case["status"] == "witnessed":
            break
    witnessed = max([old[0], *(x["length"] for x in results if x["status"] == "witnessed")])
    ceiling = max([witnessed, *(x["length"] for x in results if x["status"] == "unknown")])
    save("boundary_propagation.json", {
        "seed": SEED, "qualification": q, "initial_bracket": old, "verified_bracket": [witnessed, ceiling],
        "results": results, "timing": {"seconds": monotonic() - wall, "cpu_seconds": process_time() - cpu}
    })


if __name__ == "__main__":
    main()

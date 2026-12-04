"""Close-check the seven-cell zero-omission case and repeat-release symmetry."""

from collections import Counter
from itertools import product
import json
from math import prod
import random
import resource
from time import monotonic, process_time

from algebra import Arrow, set_bits, xor_columns
from boundaries import choices_for, pairs_for, row_positions
from boundary_propagation import GREEDY_CAP, SEARCH_CAP, forest_projector, quotient_projector, solve
from frontier import xor_graph
from inputs import GLYPHS, RESULTS, eyes, retained_ids, save
from repeat_repair import audit, equations, packet, upper

SEED = 2026120429615


def zero_case(primary, physical, rows, glyph_count, length, greedy):
    options, domains = choices_for(primary, rows, length)
    domains = [sum(1 << i for i in set_bits(old) if options[i].start >= 0) for old in domains]
    allowed, _, _ = pairs_for(options, domains)
    forms, add = quotient_projector(primary, glyph_count, len(rows))
    answer, status, projections, states = solve(
        options, domains, allowed, forms, add, GREEDY_CAP, rng=random.Random(SEED), tries=96,
    ) if greedy else (None, "unknown", 0, 0)
    result = {"greedy_projections": projections, "greedy_states": states}
    if answer is None:
        answer, status, projections, states = solve(options, domains, allowed, forms, add, SEARCH_CAP)
        result.update(primary_projections=projections, primary_states=states)
        if status == "excluded":
            independently, _, _ = pairs_for(options, domains, physical, glyph_count)
            assert independently == allowed
            raw, direct = forest_projector(physical, glyph_count)
            control, resolved, n, s = solve(
                options, domains, independently, raw, direct, SEARCH_CAP, reverse=True,
            )
            assert control is None and resolved != "witnessed"
            result.update(independent_projections=n, independent_states=s)
            if resolved != "excluded":
                status = "unknown"
    if answer is not None:
        choices = sorted((options[i] for i in answer), key=lambda w: w.row)
        assert [w.row for w in choices] == list(range(len(rows))) and all(w.start >= 0 for w in choices)
        ids = sorted(i for window in choices for i in window.ids)
        assert not xor_graph(physical, glyph_count, ids)[1]
        assert not xor_columns(physical, glyph_count, len(rows), ids[::-1])[1]
        result.update(witness_starts=[window.start for window in choices], witness_incidences=ids)
    result["status"] = status
    return result


def qualify_zero():
    rng = random.Random(SEED)
    controls = Counter()
    for trial in range(24):
        row_count = 3 + trial % 2
        arrows = []
        for m in range(row_count):
            n = rng.randint(3, 5)
            sources, targets = [rng.sample(range(6), n) for _ in range(2)]
            arrows.extend(Arrow(m, j, a, b) for j, (a, b) in enumerate(zip(sources, targets)))
        rows = row_positions(arrows, row_count)
        for length in range(1, max(map(len, rows)) + 1):
            branches = [[r[start:start + length] for start in range(len(r) - length + 1)] for r in rows]
            truth = False
            for menu in product(*branches):
                ids = [i for window in menu for i in window]
                truth |= not xor_columns(arrows, 6, row_count, ids[::-1])[1]
                controls["literal_window_combinations"] += 1
            r = zero_case(arrows, arrows, rows, 6, length, greedy=False)
            assert r["status"] == ("witnessed" if truth else "excluded")
            controls["case_lengths"] += 1
    return dict(controls)


def release_symmetry(passages, primary, catalogue):
    answer = {}
    for trim in (0, 4):
        ids = retained_ids(primary, passages, trim, -1)
        records = [(i, primary[i].row, [
            (c["panel"], c["body"], c["label"])
            for c in catalogue["incidences_by_id"][i]["cells"]
        ]) for i in ids]
        receipt = json.loads((RESULTS / f"repeat_trim{trim}.json").read_text())
        audit(records, len(passages), receipt)
        fixed, nodes, groups, optional = packet(records, len(passages))
        exact = set(receipt["released"])
        assert len(exact) == receipt["verified_lower"] == receipt["verified_upper"]
        by_id = {node: i for i, node in enumerate(optional)}
        original = equations(fixed, groups, optional, exact)
        exchange = []
        for label_group in groups:
            layer = {by_id[i] for i in label_group}
            unmarked = layer - exact
            assert unmarked, "restoring one isolated equality would contradict the minimum"
            if len(unmarked) == 1:
                keep = next(iter(unmarked))
                swapped = (exact | {keep}) - {min(layer - {keep})}
                assert equations(fixed, groups, optional, swapped) == original
                assert upper(fixed, groups, nodes, optional, swapped) == len(exact)
                exchange.append([nodes[i] for i in label_group])
        answer[trim] = {
            "multiplicity_lower_bound": prod(map(len, exchange)),
            "fully_exchangeable_repeat_groups": exchange,
            "replayed_representative_swaps": len(exchange),
        }
    return answer


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (300, 301))
    wall, cpu = monotonic(), process_time()
    q = qualify_zero()
    passages, primary, physical, catalogue = eyes()
    releases = release_symmetry(passages, primary, catalogue)
    threshold = json.loads((RESULTS / "boundary_propagation.json").read_text())["verified_bracket"]
    assert threshold == [7, 7]
    outcome = zero_case(primary, physical, row_positions(primary, len(passages)), GLYPHS, 7, greedy=True)
    data = {"zero_omission_qualification": q, "zero_omission_length_seven": outcome,
            "repeat_release_symmetry": releases, "timing": {"seconds": monotonic() - wall,
                                                           "cpu_seconds": process_time() - cpu}}
    save("close_checks.json", data)
    print(q, outcome["status"], {trim: x["multiplicity_lower_bound"] for trim, x in releases.items()},
          data["timing"])


if __name__ == "__main__":
    main()

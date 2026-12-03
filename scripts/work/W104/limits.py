"""Exhaust matched null support and unseen-label permutation orbits."""

import itertools
import math
from collections import Counter
from fractions import Fraction
from time import perf_counter

import common as c
from generate import swap_neighborhood
from grade import W049, packed_profiles


def one_body(body, phase, chart):
    report = W049.score_body([chart[x] for x in body], phase)
    valid = not report["invalid"] and all(a == b for _, _, a, b in report["links"])
    return valid, len(report["links"])


def rotations(body, start):
    output = []
    for offset in range(1, len(body) - start):
        transformed = body[:start] + body[start + offset:] + body[start:start + offset]
        if offset % 3 and transformed != body and all(a != b for a, b in zip(transformed, transformed[1:])):
            output.append((offset, transformed))
    return output


def cross_count(histograms):
    values = Counter({0: 1})
    for hist in histograms:
        merged = Counter()
        for left, count in values.items():
            for right, n in hist.items():
                merged[left + right] += count * n
        values = merged
    return sum(count for links, count in values.items() if links >= c.MIN_LINKS)


def support(bodies, truth, charts, selected, protect):
    phase, generating = truth["phase"], truth["chart"]
    minimum, swaps, all_swaps = swap_neighborhood(bodies, generating, phase, protect)
    recorded = truth["swap"].get("eligible_by_links", truth["swap"].get("menu"))
    assert all_swaps == {int(k): v for k, v in recorded.items()}
    assert minimum == truth["swap"].get("broken_links", truth["swap"].get("violations"))
    starts = truth["rotation"]["starts"]
    rotate_lists = [rotations(body, start) for body, start in zip(bodies, starts)]
    assert [len(row) for row in rotate_lists] == truth["rotation"]["eligible_per_body"]
    assert all(not rotations(body, start) for body, bound in zip(bodies, starts) for start in range(protect, bound))
    denoms = {"swap": len(swaps), "rotation": math.prod(map(len, rotate_lists))}
    result = {"support_size": denoms, "charts": {}, "witnesses": {}}
    preferred = sorted(charts, key=lambda a: (a != selected, a))
    for text in preferred:
        chart = tuple(map(int, text))
        baseline = [one_body(body, phase, chart) for body in bodies]
        swap_passes, swap_witness = 0, None
        for k, i, j in swaps:
            unchanged = [info for m, info in enumerate(baseline) if m != k]
            if not all(ok for ok, _ in unchanged):
                continue
            edited = bodies[k].copy()
            edited[i], edited[j] = edited[j], edited[i]
            allowed, links = one_body(edited, phase, chart)
            if allowed and sum(n for _, n in unchanged) + links >= c.MIN_LINKS:
                swap_passes += 1
                if swap_witness is None:
                    swap_witness = (k, i, j)
        rotation_hist, best_offsets = [], []
        for options in rotate_lists:
            legal = [(links, d) for d, body in options for ok, links in [one_body(body, phase, chart)] if ok]
            rotation_hist.append(Counter(n for n, _ in legal))
            best_offsets.append(max(legal)[1] if legal else None)
        rotation_passes = cross_count(rotation_hist)
        for arm, count, edit in (("swap", swap_passes, swap_witness), ("rotation", rotation_passes, best_offsets)):
            if count and arm not in result["witnesses"]:
                if arm == "swap":
                    body, i, j = edit
                    edited = [row.copy() for row in bodies]
                    edited[body][i], edited[body][j] = edited[body][j], edited[body][i]
                    location = {"body_local": body, "first": i, "second": j}
                else:
                    edited = [dict(rows)[d] for d, rows in zip(edit, rotate_lists)]
                    location = {"starts": starts, "offsets": edit}
                result["witnesses"][arm] = replay_edit(bodies, edited, phase, generating, chart, location, protect)
        result["charts"][text] = {"swap": swap_passes, "rotation": rotation_passes}
    if selected:
        result["selected"] = selected
        result["selected_null_probability"] = {
            k: str(Fraction(n, denoms[k])) for k, n in result["charts"][selected].items()
        }
    return result


def replay_edit(plant, edited, phase, true_chart, used_chart, edit, protect):
    for a, b in zip(plant, edited):
        assert len(a) == len(b) and Counter(a) == Counter(b)
        assert a[:protect] == b[:protect] and all(x != y for x, y in zip(b, b[1:]))
    outputs = {}
    for key, chart in (("generating", true_chart), ("witness", used_chart)):
        reports = W049.score_split([[chart[x] for x in body] for body in edited], phase)
        outputs[key] = {k: reports[k] for k in ("class_violations", "recurrence_violations", "link_count")}
    assert outputs["witness"]["class_violations"] == outputs["witness"]["recurrence_violations"] == 0
    assert outputs["witness"]["link_count"] >= c.MIN_LINKS
    return {"chart": "".join(map(str, used_chart)), "edit": edit, "scores": outputs}


def symmetry(training, plant, truth, charts):
    unseen = sorted(set(range(sum(c.SIZES))) - set(itertools.chain.from_iterable(training)))
    if len(unseen) > 7:
        return {"status": "permutation_cap", "unseen": unseen}
    chart, phase = truth["chart"], truth["phase"]
    reference = packed_profiles(plant, phase, chart)
    swap_names = [[(p, b, a, d) for p, a, b, d in body] for body in reference]
    reference_swap = [[list(row) for row in body] for body in swap_names]
    candidates = [tuple(map(int, text)) for text in charts]
    full_classes = Counter()
    count = 0
    for order in itertools.permutations(unseen):
        rename = dict(zip(unseen, order))
        direct = [rename.get(x, x) for x in range(len(chart))]
        renamed_chart = [None] * len(chart)
        for original, permuted in enumerate(direct):
            renamed_chart[permuted] = chart[original]
        new_ranks = [[direct[x] for x in ranked] for ranked in truth["ranks"]]
        assert all(renamed_chart[label] == k for k, group in enumerate(new_ranks) for label in group)
        assert all(direct[x] == x for body in training for x in body)
        changed = [[direct[x] for x in body] for body in plant]
        assert packed_profiles(changed, phase, renamed_chart) == reference
        canonical = c.prior.canonical(renamed_chart)
        assert canonical in candidates
        for label, guess in zip(charts, candidates):
            prediction = packed_profiles(changed, phase, guess)
            full_classes[label] += prediction == reference or prediction == reference_swap
        count += 1
    best = max(full_classes.values())
    return {"status": "complete", "unseen": unseen, "orbit": count, "best_exact": best,
            "ceiling": str(Fraction(best, count)), "best_charts": [k for k, n in full_classes.items() if n == best]}


def main():
    started, wall = c.utc(), perf_counter()
    rows = {}
    for cohort in ("main", "exact_rank"):
        packs = {}
        input_files = c.load(c.receipt(cohort, "inputs"))["files"]
        for stage in ("training", "holdout", "answers"):
            path = c.datafile(cohort, stage)
            c.verify(path, input_files[stage])
            packs[stage] = c.load(path)
        selection = c.load(c.receipt(cohort, "selection"))["packets"]
        if cohort == "main":
            closed = c.load(c.receipt("census", "charts"))["packets"]
        output = {}
        for key in packs["training"]:
            before = perf_counter()
            training, holdout, truth = (packs[stage][key] for stage in ("training", "holdout", "answers"))
            phase = truth["phase"]
            if cohort == "main":
                pick = selection[key]["selected"]
                assert closed[key]["status"] == "complete"
                charts = {"".join(map(str, ch)) for ch in closed[key]["extra"]}
                charts.update(selection[key]["phases"][phase]["legal"])
                charts.add("".join(map(str, c.prior.canonical(truth["chart"]))))
                protect = phase + 19
            else:
                exact = selection[key]["exact"]
                if exact["status"] != "complete" or exact["phase"] != phase:
                    continue
                pick = selection[key]["menus"]["exact_likelihood"]["selected"]
                charts = set(exact["legal"])
                protect = 21
            assert not pick or pick["phase"] == phase
            plant = holdout["plant"]
            result = support(plant, truth, sorted(charts), pick["chart"] if pick else None, protect)
            result["symmetry"] = symmetry(training, plant, truth, sorted(charts))
            result["wall_seconds"] = perf_counter() - before
            output[key] = result
        rows[cohort] = output
    c.save(c.receipt("limits", "audit"), {"started_utc": started, "ended_utc": c.utc(),
           "wall_seconds": perf_counter() - wall, "packets": rows})
    for cohort, packets in rows.items():
        print(cohort, {
            "swap_support": sum(x["support_size"]["swap"] for x in packets.values()),
            "rotation_support": sum(x["support_size"]["rotation"] for x in packets.values()),
            "swap_any": sum("swap" in x["witnesses"] for x in packets.values()),
            "rotation_any": sum("rotation" in x["witnesses"] for x in packets.values()),
            "selected_false_accept": sum(any(p != "0" for p in x.get("selected_null_probability", {}).values()) for x in packets.values()),
            "orbit_ceiling_lt_one": sum(x["symmetry"].get("ceiling", "1") != "1" for x in packets.values()),
        }, flush=True)


if __name__ == "__main__":
    main()

"""Fresh shared-offset calibration and stationary fixed-chart alias witnesses."""

import argparse
import hashlib
import json
import random
import time
from collections import Counter

import audit
from carriers import CASES, WIDTH, auxiliary_pairs, fill, pack_count, put, sample_pack, windows
from screen import GENERATED, NAMES, RESULTS, brief, read_inputs, score, starts_menu, write_json


def plans(cuts, menus):
    output = []
    for focal, (boundaries, allowed) in enumerate(zip(cuts, menus)):
        for donor, donor_starts in enumerate(menus):
            if focal == donor:
                continue
            aux = auxiliary_pairs(menus, focal, donor)
            if not aux:
                continue
            allowed_donor = set(donor_starts)
            offsets = sorted({j - i for i in allowed for j in donor_starts})
            for offset in offsets:
                aligned = [i for i in allowed if i + offset in allowed_donor]
                for cut in boundaries:
                    left = [i for i in aligned if i + WIDTH <= cut]
                    right = [i for i in aligned if i > cut]
                    if pack_count(tuple(left), 3)[0] and pack_count(tuple(right), 3)[0]:
                        output.append((focal, cut, donor, offset, left, right, aux))
    return output


def assemble(index, possible, menus, lengths):
    rng = random.Random(35326000 + index)
    focal, cut, main, offset, left, right, aux = rng.choice(possible)
    before, after = rng.choice(aux)
    starts = sample_pack(left, 3, rng) + sample_pack(right, 3, rng)
    schedule = [(i, main, start + offset) for i, start in enumerate(starts)]
    for donor, slots in ((before, (0, 2)), (after, (3, 5))):
        schedule.extend((i, donor, pos) for i, pos in zip(slots, sample_pack(menus[donor], 2, rng)))
    shared = rng.sample(range(83), 2)
    patterns = windows(shared, rng)
    charts = [rng.sample(range(83), 83) for _ in NAMES]
    opening = fill([66] + [None] * 23, rng)
    canonical = [[None] * n for n in lengths]
    for i, p in enumerate(starts):
        put(canonical[focal], p, patterns[i])
    for i, donor, p in schedule:
        put(canonical[donor], p, patterns[i])
    tape = canonical[focal]
    histogram = Counter(tape[cut:])
    poor = min(shared, key=lambda x: histogram[x])
    need = max(histogram[x] for x in shared) - histogram[poor]
    free = [i for i in range(cut + 1, len(tape)) if tape[i] is None]
    rng.shuffle(free)
    for i in free:
        if not need:
            break
        if tape[i - 1] != poor and (i == len(tape) - 1 or tape[i + 1] != poor):
            tape[i] = poor
            need -= 1
    assert need == 0
    for p, chart in enumerate(charts):
        inverse = {x: i for i, x in enumerate(chart)}
        put(canonical[p], 0, [inverse[x] for x in opening])
        fill(canonical[p], rng, {i: shared for i in range(cut, lengths[p])} if p == focal else {})
    stationary = [[charts[p][x] for x in tape] for p, tape in enumerate(canonical)]
    switched = [row[:] for row in stationary]
    u, v = [charts[focal][x] for x in shared]
    tx = {u: v, v: u}
    switched[focal][cut:] = [tx.get(x, x) for x in switched[focal][cut:]]
    arms = [switched, stationary]
    flag = rng.randrange(2)
    if flag:
        arms.reverse()
    return arms, {"case": index, "focal": focal, "cut": cut, "offset": offset, "main": main,
                  "aux_after": after, "charts": charts, "starts": starts, "switch_arm": flag,
                  "shared": shared, "donor_plan": schedule}


def generation():
    begin = time.perf_counter()
    tapes, cuts, masks = read_inputs()
    lengths = list(map(len, tapes))
    menus = starts_menu(lengths, masks)[WIDTH]
    possible = plans(cuts, menus)
    packs, truth = zip(*(assemble(i, possible, menus, lengths) for i in range(CASES)))
    data = {"packets": packs, "cuts": cuts, "masks": [sorted(x) for x in masks]}
    source = write_json(GENERATED / "aligned_inputs.json", data)
    answer = write_json(GENERATED / "aligned_truth.json", truth)
    plan_counts = Counter((p, cut, d) for p, cut, d, *_ in possible)
    write_json(RESULTS / "aligned_inputs.json",
               {"sha256": source, "truth_commitment": answer,
                "geometry": [(*key, n) for key, n in sorted(plan_counts.items())],
                "feasible_tuples": len(possible), "seconds": time.perf_counter() - begin})


def choice(evaluated, field):
    candidates = [e for e in evaluated if e[field]]
    return min(candidates, key=lambda e: (-min(e["counts"]), -sum(e["counts"]), e["panel"], e["cut"]),
               default=None)


def seal():
    begin = time.perf_counter()
    data = json.loads((GENERATED / "aligned_inputs.json").read_text())
    cuts = data["cuts"]
    masks = list(map(set, data["masks"]))
    scores = []
    for pair in data["packets"]:
        out = []
        for tapes in pair:
            starts = starts_menu(list(map(len, tapes)), masks)
            rows, counts, groups, evaluated = score(tapes, cuts, starts)
            item = brief(rows, groups, evaluated)
            selected = choice(evaluated, "common_offset")
            item.update(registry=rows, selected=selected, width_counts=counts)
            out.append(item)
        scores.append(out)
    path = GENERATED / "aligned_scored.json"
    h = write_json(path, scores)
    write_json(RESULTS / "aligned_seal.json",
               {"sha256": h, "bytes": path.stat().st_size, "seconds": time.perf_counter() - begin})


def invert(chart):
    return {x: i for i, x in enumerate(chart)}


def diagnose_primary():
    seals = json.loads((RESULTS / "carrier_inputs.json").read_text())
    score_seal = json.loads((RESULTS / "carrier_seal.json").read_text())
    truth = audit.read_bulk("carrier_truth.json", seals["truth_commitment"])
    data = audit.read_bulk("carrier_inputs.json", seals["sha256"])
    scores = audit.read_bulk("carrier_scored.json", score_seal["sha256"])
    diagnosis = []
    for pair, answer, scored in zip(data["packets"], truth, scores):
        arm = 1 - answer["switch_arm"]
        tape = pair[arm]
        row = scored[arm]["selected"]
        if row is None:
            continue
        p = row["panel"]
        witness = row["witness"]
        d = witness["donor"]
        canons = [[invert(chart)[x] for x in line] for chart, line in zip(answer["charts"], tape)]
        planted = [[{} for _ in NAMES] for _ in range(6)]
        for slot, i in enumerate(answer["starts"]):
            planted[slot][answer["focal"]] = {i + j: j for j in range(8)}
        for slot, donor, i in answer["donor_plan"]:
            planted[slot][donor] = {i + j: j for j in range(8)}
        legs = []
        for x, y, w in witness["legs"]:
            equal = [canons[p][x + i] == canons[d][y + i] for i in range(w)]
            same_cells = sum(any(z[p].get(x + i, -1) == z[d].get(y + i, -2) for z in planted)
                             for i in range(w))
            legs.append({"same_latent_cells": sum(equal), "same_planted_addresses": same_cells,
                         "width": w, "latent_conflicts": [i for i, match in enumerate(equal) if not match]})
        assert any(z["latent_conflicts"] for z in (legs[0], legs[-1]))
        diagnosis.append({"case": answer["case"], "panel": p, "cut": row["cut"], "donor": d,
                          "offsets": witness["offsets"], "legs": legs})
    return diagnosis


def stationary_alias(tapes, truth):
    focal, main, after = truth["focal"], truth["main"], truth["aux_after"]
    charts = [row[:] for row in truth["charts"]]
    a, b = truth["shared"]
    swap = {a: b, b: a}
    original_inverse = invert(charts[focal])
    source = [original_inverse[x] for x in tapes[focal]]
    source_starts = truth["starts"][:]
    for slot in range(3, 6):
        lo = truth["starts"][slot]
        canonical = source[lo:lo + WIDTH]
        alternate = [swap.get(x, x) for x in canonical]
        bridge = next(x for x in range(83) if x not in (source[-1], alternate[0]))
        source.append(bridge)
        source_starts[slot] = len(source)
        source.extend(alternate)
    assert all(x != y for x, y in zip(source, source[1:]))
    # This auxiliary only copies post-cut. One fixed transposed chart lets
    # it retain the original focal source addresses.
    charts[after][a], charts[after][b] = charts[after][b], charts[after][a]
    carrier = []
    for p, chart in enumerate(charts):
        inverse = invert(chart)
        carrier.append([inverse[x] for x in tapes[p]])
    carrier[focal] = source[:len(tapes[focal])]
    alternate_cells = 0
    for slot, donor, at in truth["donor_plan"]:
        origin = source_starts[slot] if donor == main else truth["starts"][slot]
        canonical = source[origin:origin + WIDTH]
        assert carrier[donor][at:at + WIDTH] == canonical
        carrier[donor][at:at + WIDTH] = canonical
        alternate_cells += WIDTH * (origin != truth["starts"][slot])
    replay = [[charts[p][x] for x in row] for p, row in enumerate(carrier)]
    assert replay == tapes
    return {"source_length": len(source), "alternate_starts": source_starts[3:],
            "moved_donor_cells": alternate_cells, "replayed_cells": sum(map(len, replay))}


def check_pair_bindings(pair, truth, masks):
    switch_arm = truth["switch_arm"]
    stationary = pair[1 - switch_arm]
    switched = pair[switch_arm]
    focal, cut = truth["focal"], truth["cut"]
    canonical = []
    for p, chart in enumerate(truth["charts"]):
        assert len(set(chart)) == len(chart) == 83
        lookup = invert(chart)
        canonical.append([lookup[x] for x in stationary[p]])
        assert Counter(stationary[p]) == Counter(switched[p])
        if p != focal:
            assert stationary[p] == switched[p]
        assert all(x != y for tape in (stationary[p], switched[p]) for x, y in zip(tape, tape[1:]))
    v, w = [truth["charts"][focal][x] for x in truth["shared"]]
    rules = {v: w, w: v}
    assert switched[focal] == stationary[focal][:cut] + [rules.get(x, x) for x in stationary[focal][cut:]]
    for slot, donor, j in truth["donor_plan"]:
        i = truth["starts"][slot]
        assert canonical[focal][i:i + WIDTH] == canonical[donor][j:j + WIDTH]
        assert masks[focal].isdisjoint(range(i, i + WIDTH))
        assert masks[donor].isdisjoint(range(j, j + WIDTH))
        if donor == truth["main"]:
            assert j - i == truth["offset"]


def grade():
    begin = time.perf_counter()
    receipts = json.loads((RESULTS / "aligned_inputs.json").read_text())
    hashes = json.loads((RESULTS / "aligned_seal.json").read_text())
    data = audit.read_bulk("aligned_inputs.json", receipts["sha256"])
    truth = audit.read_bulk("aligned_truth.json", receipts["truth_commitment"])
    sealed = audit.read_bulk("aligned_scored.json", hashes["sha256"])
    cuts, masks = data["cuts"], list(map(set, data["masks"]))
    starts = {w: audit.allowed(masks, list(map(len, data["packets"][0][0])), w) for w in audit.WIDTHS}
    records = []
    for pair, answer, scored in zip(data["packets"], truth, sealed):
        check_pair_bindings(pair, answer, masks)
        for tapes, expected in zip(pair, scored):
            rows, counts, _, evaluated = audit.inspect_packet(tapes, cuts, starts, expected)
            assert [list(x) for x in rows] == expected["registry"] and counts == expected["width_counts"]
            peak = choice(evaluated, "common_offset")
            selected = expected["selected"]
            assert bool(peak) == bool(selected)
            if peak:
                assert dict(selected, witness=bool(selected["witness"])) == peak
        flag = answer["switch_arm"]
        hit, stationary = scored[flag], scored[1 - flag]
        selected = hit["selected"]
        target, actual = answer["focal"], answer["cut"]
        native = cuts[target]
        correct = bool(selected is not None and selected["panel"] == target
                       and abs(native.index(selected["cut"]) - native.index(actual)) <= 1)
        records.append({"case": answer["case"], "truth": [target, actual, answer["main"], answer["offset"]],
                        "positive_calls": hit["common_offsets"], "stationary_calls": stationary["common_offsets"],
                        "correct": correct, "alias": stationary_alias(pair[flag], answer)})
    correct = sum(row["correct"] for row in records)
    false = sum(bool(row["stationary_calls"]) for row in records)
    r = {"correct": correct, "false": false, "records": records, "qualified": correct >= 18 and false <= 2,
         "primary_stationary_diagnostics": diagnose_primary(), "independent_registries": 48,
         "independent_cut_counts": 48 * sum(map(len, cuts)), "seconds": time.perf_counter() - begin}
    write_json(RESULTS / "aligned.json", r)
    print(json.dumps({key: r[key] for key in ("correct", "false", "qualified", "seconds")}))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=("generate", "score", "grade"))
    {"generate": generation, "score": seal, "grade": grade}[p.parse_args().stage]()

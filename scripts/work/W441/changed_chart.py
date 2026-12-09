"""A shared interior with two exact, separately forecasting charts."""

import json
import random
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

import all_starts
import plants
import replay
import run
import screen
import stateful
from one_slot import filler

CUTS = range(12, 19)
GAPS = range(4)
DEV = set(range(6))
TRANSFER = set(range(6, 9))
VIEWS = ("unmasked", "masked")


def ranges(start, cut, gap):
    return range(start, start + cut), range(start + cut + gap, start + 30 + gap)


def training_profile(block):
    observed = set(block[:-5])
    return screen.signature(block), sum(glyph in observed for glyph in block[-5:])


def packed_profiles(body, mask, length):
    profiles = {}
    for panel, row in enumerate(body):
        for start in range(24, len(row) - length + 1):
            signature, forecasts = training_profile(row[start:start + length])
            if forecasts >= 2:
                clear = mask[panel].isdisjoint(range(start + length - 5, start + length))
                profiles[panel, start] = (signature, forecasts, clear)
    return profiles


def primary_groups(body, mask, cut):
    left = packed_profiles(body, mask, cut)
    right = packed_profiles(body, mask, 30 - cut)
    groups = defaultdict(list)
    for (panel, start), (a, a_n, a_clear) in left.items():
        for width in GAPS:
            other = right.get((panel, start + cut + width))
            if other is None or a_n + other[1] < 5:
                continue
            b, b_n, b_clear = other
            groups[a, b].append((panel, start, width, a_clear and b_clear))
    return groups


def alternate_groups(body, mask, cut):
    groups = defaultdict(list)
    for panel, row in enumerate(body):
        prefix = {}
        suffix = {}
        states = (prefix, suffix)
        for start, width in product(range(24, len(row) - 29), GAPS):
            if start + 30 + width > len(row):
                continue
            pieces = ranges(start, cut, width)
            profiles = []
            held_out = []
            forecasts = []
            for cache, piece in zip(states, pieces):
                if piece.start not in cache:
                    partition = replay.bits_by_label(row[piece.start:piece.stop])
                    training = len(piece) - 5
                    early = (1 << training) - 1
                    known = sum(bin(group >> training).count("1") for group in partition if group & early)
                    cache[piece.start] = partition, known
                partition, known = cache[piece.start]
                profiles.append(partition)
                forecasts.append(known)
                held_out.extend(piece[-5:])
            if min(forecasts) < 2 or sum(forecasts) < 5:
                continue
            clear = not any(clock in mask[panel] for clock in held_out)
            groups[tuple(profiles)].append((panel, start, width, clear))
    return groups


def retained_body(body, entry, cut):
    panel, start, width, _ = entry
    return body[panel][start:start + cut] + body[panel][start + cut + width:start + 30 + width]


def primary_selection(body, groups, cut):
    out = {k: set() for k in VIEWS}
    coverage = {k: set() for k in VIEWS}
    for group in groups.values():
        for view in VIEWS:
            active = [entry for entry in group if view == "unmasked" or entry[-1]]
            panels = {entry[0] for entry in active}
            n_dev, n_transfer = len(panels & DEV), len(panels & TRANSFER)
            if n_dev:
                coverage[view].add((n_dev, n_transfer))
            if n_dev < 4 or n_transfer < 2:
                continue
            full = defaultdict(set)
            for entry in active:
                full[screen.signature(retained_body(body, entry, cut))].add(entry[:3])
            keys = {entry: sig for sig, entries in full.items() for entry in entries}
            for entry, sig in keys.items():
                if entry[0] in DEV and any(other[0] != entry[0] and pat != sig for other, pat in keys.items()):
                    out[view].add((*entry, cut))
    return out, coverage


def alternate_selection(body, groups, cut):
    found = {k: set() for k in VIEWS}
    coverage = {k: set() for k in VIEWS}
    for group in groups.values():
        for view in VIEWS:
            active = {entry[:3] for entry in group if view == "unmasked" or entry[-1]}
            dev = {p for p, _, _ in active if p in DEV}
            transfer = {p for p, _, _ in active if p in TRANSFER}
            if dev:
                coverage[view].add((len(dev), len(transfer)))
            if len(dev) < 4 or len(transfer) < 2:
                continue
            groups30 = {}
            for p, s, gap in active:
                clocks = (*ranges(s, cut, gap)[0], *ranges(s, cut, gap)[1])
                groups30[p, s, gap] = replay.bits_by_label(body[p][i] for i in clocks)
            for p, s, gap in active:
                if p not in dev:
                    continue
                for other, pattern in groups30.items():
                    if other[0] != p and pattern != groups30[p, s, gap]:
                        found[view].add((p, s, gap, cut))
                        break
    return found, coverage


def direct_piece(a, b):
    forward = dict(zip(a[:-5], b[:-5]))
    backward = dict(zip(b[:-5], a[:-5]))
    assert len(forward) == len(backward) == len(set(zip(a[:-5], b[:-5])))
    bound_positions = [i for i in range(len(a) - 5, len(a)) if a[i] in forward]
    assert len(bound_positions) >= 2
    assert all(forward[a[i]] == b[i] and backward[b[i]] == a[i] for i in bound_positions)
    full = set(zip(a, b))
    assert len(full) == len(set(a)) == len(set(b))
    return sorted(forward.items()), bound_positions, sorted(full - set(forward.items()))


def piece_witnesses(physical, groups, cut):
    rows = []
    for group in groups.values():
        for r, s, width1, clear1 in group:
            if r not in DEV:
                continue
            for p, t, width2, clear2 in group:
                if p == r:
                    continue
                proofs = []
                left, right = [], []
                for a_sites, b_sites in zip(ranges(s, cut, width1), ranges(t, cut, width2)):
                    a = [physical[r][site][-1] for site in a_sites]
                    b = [physical[p][site][-1] for site in b_sites]
                    chart, pred, added = direct_piece(a, b)
                    proofs.append({"chart": chart, "new_bindings": added,
                                   "forecasts": [[a_sites[i], b_sites[i], a[i], b[i]] for i in pred]})
                    left.extend(a)
                    right.extend(b)
                assert sum(len(piece["forecasts"]) for piece in proofs) >= 5
                rows.append({"from": [r, s, width1], "to": [p, t, width2], "common_cut": cut,
                             "fit_one_chart": len(set(zip(left, right))) == len(set(left)) == len(set(right)),
                             "atlas_clear": clear1 and clear2, "pieces": proofs})
    return rows


def scan(body, mask=run.EMPTY_MASK, physical=None):
    selections = {name: set() for name in VIEWS}
    best = {name: set() for name in VIEWS}
    windows = Counter()
    verified = []
    for cut in CUTS:
        primary = primary_groups(body, mask, cut)
        replayed = alternate_groups(body, mask, cut)
        representations = [sorted(tuple(sorted(group)) for group in view.values()) for view in (primary, replayed)]
        assert representations[0] == representations[1]
        chosen, coverage = primary_selection(body, primary, cut)
        assert (chosen, coverage) == alternate_selection(body, replayed, cut)
        for name in VIEWS:
            selections[name].update(chosen[name])
            best[name].update(coverage[name])
        windows["unmasked"] += sum(len(group) for group in primary.values())
        windows["masked"] += sum(entry[-1] for group in primary.values() for entry in group)
        if physical is not None:
            verified.extend(piece_witnesses(physical, primary, cut))
    scores = {name: {"score": len({s[:2] for s in selections[name]}), "placements": len(selections[name]),
                     "forecast_eligible_windows": windows[name], "coverage_types": sorted(best[name]),
                     "max_panels": max((sum(counts) for counts in best[name]), default=0)} for name in VIEWS}
    return scores, selections, verified


def draw_piece(rng, length, known):
    middle = [0, *rng.sample(range(1, 83), length - 6)]
    old = rng.sample(middle[1:-1], known)
    new = iter(rng.sample(sorted(set(plants.LABELS) - set(middle)), 5 - known))
    positions = set(rng.sample(range(5), known))
    template = [None if pos in positions else next(new) for pos in range(5)]
    variants = []
    for shift in range(known):
        rotate = iter(old[shift:] + old[:shift])
        variants.append(middle + [next(rotate) if g is None else g for g in template])
    return variants


def names_at_start(rng, value):
    return [value, *rng.sample([g for g in plants.LABELS if g != value], 82)]


def draw_pair(case):
    rng = random.Random(f"W441|changed-chart|{case}")
    cut = CUTS[case % len(CUTS)]
    sharing = sorted(rng.sample(range(6), 4) + rng.sample(range(6, 9), 2))
    ref = rng.choice(sharing[:4])
    mix = [0, 1, 2, 3, 0, 1]
    rng.shuffle(mix)
    widths = [mix[sharing.index(p)] if p in sharing else rng.choice(GAPS) for p in range(9)]
    starts = [rng.randint(24, n - 30 - width) for n, width in zip(screen.LENGTHS, widths)]
    common_left = draw_piece(rng, cut, 2)[0]
    common_right = draw_piece(rng, 30 - cut, 3)
    packets = ([], [])
    source_charts = []
    for p, (n, start, width) in enumerate(zip(screen.LENGTHS, starts, widths)):
        if p in sharing:
            left = common_left
            rights = [common_right[0], common_right[sharing.index(p) % 3]]
        else:
            left = draw_piece(rng, cut, 2)[0]
            rights = [draw_piece(rng, 30 - cut, 3)[0]] * 2
        first_chart = rng.sample(plants.LABELS, 83)
        first = [first_chart[g] for g in left]
        right_zero = first_chart[0] if p == ref else rng.choice([g for g in plants.LABELS if g not in (first[0], first[-1])])
        second_chart = names_at_start(rng, right_zero)
        second = [[second_chart[g] for g in word] for word in rights]
        source_charts.append((first_chart, second_chart))
        assert first[-1] != right_zero
        gap = filler(rng, width, [first[-1]], [right_zero])
        prefix = [66, *plants.random_row(rng, start - 2, (66,))]
        prefix += plants.random_row(rng, 1, (prefix[-1], first[0]))
        suffix = plants.random_row(rng, n - start - 30 - width, {version[-1] for version in second})
        for packet, piece, tokens in zip(packets, second, rights):
            raw = [82, *prefix, *first, *gap, *piece, *suffix]
            native = replay.physical_triangles(plants.pack(raw))
            row = bytes(record[-1] for record in native[1:])
            assert list(row) == raw[1:] and len(row) == n and plants.no_double(row)
            first_sites, second_sites = ranges(start, cut, width)
            assert [first_chart.index(row[i]) for i in first_sites] == left
            assert [second_chart.index(row[i]) for i in second_sites] == tokens
            packet.append(row)
        assert sorted(packets[0][-1]) == sorted(packets[1][-1])
    for p in sharing:
        windows = [[bytes(packets[0][q][i] for i in span) for span in ranges(starts[q], cut, widths[q])]
                   for q in (ref, p)]
        for half, (left, right) in enumerate(zip(*windows)):
            chart, predictions, _ = direct_piece(left, right)
            expected = common_left if half == 0 else common_right[0]
            assert chart == sorted((source_charts[ref][half][g], source_charts[p][half][g]) for g in set(expected[:-5]))
            assert len(predictions) == 2 + half
        if p != ref:
            assert replay.bits_by_label(b"".join(windows[0])) != replay.bits_by_label(b"".join(windows[1]))
    return packets, (ref, starts[ref], widths[ref], cut), starts, widths, sharing


def qualify():
    start = run.tick()
    results = []
    for case in range(24):
        packets, anchor, starts, widths, sharing = draw_pair(case)
        positive, choices, _ = scan(packets[0])
        crossed = scan(packets[1])[0]
        success = (anchor in choices["unmasked"] and
                   all((p, starts[p], widths[p], anchor[-1]) in choices["unmasked"] for p in sharing if p in DEV))
        results.append({"case": case, "anchor": anchor, "starts": starts, "widths": widths, "sharing": sharing,
                        "sha256": [run.packet_digest(row) for row in packets], "registered": success,
                        "crossed_call": bool(crossed["unmasked"]["score"]), "positive": positive, "crossed": crossed})
    calls = sum(case["registered"] for case in results)
    crossed = sum(case["crossed_call"] for case in results)
    return {"cases": results, "registered_positive_calls": calls, "crossed_calls": crossed,
            "qualified": calls >= 18 and crossed <= 2, "runtime": run.elapsed(start)}


def geometry(body):
    windows = [sum(len(row) - 53 - gap for gap in GAPS) for row in body]
    return {"cuts": list(CUTS), "gaps": list(GAPS), "windows_per_panel_per_cut": windows,
            "placement_menu": len(CUTS) * sum(windows),
            "directed_leg_menu": len(CUTS) * sum(windows[a] * windows[b] for a in DEV for b in range(9) if a != b)}


def main():
    start = run.tick()
    qualified = qualify()
    print({k: v for k, v in qualified.items() if k != "cases"}, flush=True)
    if not qualified["qualified"]:
        run.save("changed_chart_qualification.json", qualified)
        raise RuntimeError("two-chart controls did not qualify, Eye evaluation withheld")
    supplied_key = stateful.evaluate()
    print({"supplied_key_forecast_opportunity": supplied_key["full_opportunity"]}, flush=True)
    body, physical = run.read_eyes()
    mask, _ = run.read_atlas(body)
    eye, selections, witness = scan(body, mask, physical)
    print({"eye": eye, "geometry": geometry(body), "witnesses": len(witness)}, flush=True)
    prior = json.loads((run.RESULTS / "all_starts.json").read_bytes())["controls"]
    sampler = [run.EulerSampler(row[run.PREFIX - 1:]) for row in body]
    controls = {}
    for arm in ("histogram", "euler", "atlas-fixed"):
        arm_started = run.tick()
        scores, hashes, depths, chances = defaultdict(list), [], defaultdict(Counter), defaultdict(list)
        for case in range(run.REPLICATES):
            draw = all_starts.null_draw(body, mask, arm, case, sampler)
            hashes.append(run.packet_digest(draw))
            result = scan(draw, mask)[0]
            for name in VIEWS:
                scores[name].append(result[name]["score"])
                depths[name][result[name]["max_panels"]] += 1
                chances[name].append(result[name]["forecast_eligible_windows"])
        assert prior[arm]["packets_sha256"] == run.digest(run.canonical_json(hashes))
        tails = {name: run.tail(eye[name]["score"], scores[name]) for name in VIEWS}
        controls[arm] = {"scores": scores, "tails": tails, "coverage_max_hist": depths,
                         "opportunity_counts": chances, "runtime": run.elapsed(arm_started)}
        print(arm, tails, depths, flush=True)
    signals = {name: bool(selections[name]) and all(arm["tails"][name]["p"] <= .05 for arm in controls.values())
               for name in VIEWS}
    protocol = run.REPORT.read_bytes().split(b"\n### Follow-up C", 1)[1].split(b"\n### Follow-up", 1)[0].split(b"\n## ", 1)[0]
    run.save("changed_chart.json", {"primary_commitments": run.commitments(), "runtime": run.elapsed(start),
                                    "sources_sha256": {path.name: run.digest(path.read_bytes()) for path in
                                                       (Path(__file__), Path(stateful.__file__))},
                                    "protocol_sha256": run.digest(protocol.rstrip()), "qualification": qualified,
                                    "supplied_key": supplied_key, "eye": eye, "geometry": geometry(body),
                                    "eye_witnesses": witness, "controls": controls, "signals": signals})


if __name__ == "__main__":
    main()

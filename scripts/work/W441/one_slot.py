"""One width-varying interior slot with one chart on the retained passage."""

import json
import random
from collections import Counter, defaultdict
from pathlib import Path

import all_starts
import plants
import replay
import run
import screen

CUTS = range(8, 23)
GAPS = range(4)
DEV = set(range(6))
TRANSFER = set(range(6, 9))
VIEWS = ("unmasked", "masked", "finite", "finite_masked")


def retained(row, start, cut, gap):
    return row[start:start + cut] + row[start + cut + gap:start + 30 + gap]


def groups_by_signature(body, mask, cut):
    groups = defaultdict(list)
    for panel, row in enumerate(body):
        cumulative = [0]
        for i in range(len(row)):
            cumulative.append(cumulative[-1] + (i in mask[panel]))
        for gap in GAPS:
            for start in range(24, len(row) - 30 - gap + 1):
                tape = retained(row, start, cut, gap)
                train = set(tape[:20])
                forecasts = sum(g in train for g in tape[20:])
                low = start + 20 + (gap if cut <= 20 else 0)
                overlaps = cumulative[start + 30 + gap] - cumulative[low]
                if cut > 20:
                    overlaps -= cumulative[start + cut + gap] - cumulative[start + cut]
                groups[screen.signature(tape)].append((panel, start, gap, forecasts, not overlaps))
    return groups


def groups_by_partition(body, mask, cut):
    groups = defaultdict(list)
    train_columns = (1 << 20) - 1
    holdout_columns = (1 << 30) - 1 ^ train_columns
    for panel, row in enumerate(body):
        protected = sum(1 << i for i in mask[panel])
        for start in range(24, len(row) - 29):
            for width in range(min(3, len(row) - start - 30) + 1):
                memberships = defaultdict(int)
                before, after = row[start:start + cut], row[start + cut + width:start + 30 + width]
                for position, glyph in enumerate(before + after):
                    memberships[glyph] |= 1 << position
                partition = frozenset(memberships.values())
                bound = sum(cell & holdout_columns for cell in partition if cell & train_columns)
                number_bound = bin(bound).count("1")
                physical_holdout = holdout_columns << (start + width)
                if cut > 20:
                    left = ((1 << cut) - 1) & holdout_columns
                    physical_holdout = ((holdout_columns ^ left) << (start + width)) | (left << start)
                groups[partition].append((panel, start, width, number_bound, not (physical_holdout & protected)))
    return groups


def view_options(name):
    return (0 if name.startswith("finite") else 5), (name in ("masked", "finite_masked"))


def group_results(groups, cut):
    mixed = {name: set() for name in VIEWS}
    same = {name: set() for name in VIEWS}
    coverage = {name: set() for name in VIEWS}
    for group in groups.values():
        forecasts = group[0][3]
        assert all(cell[3] == forecasts for cell in group)
        panel_bits = sum(1 << k for k in {row[0] for row in group})
        if panel_bits & 63 == 0:
            continue
        for name in VIEWS:
            min_bound, require_clear = view_options(name)
            if forecasts < min_bound:
                continue
            width_masks = [0, 0, 0, 0]
            entries = [cell for cell in group if cell[-1] or not require_clear]
            for panel, _, gap, _, _ in entries:
                width_masks[gap] |= 1 << panel
            union = width_masks[0] | width_masks[1] | width_masks[2] | width_masks[3]
            dev = bin(union & 63).count("1")
            transfer = bin(union >> 6).count("1")
            if dev:
                coverage[name].add((dev, transfer))
            if dev < 4 or transfer < 2:
                continue
            for panel, start, gap, _, _ in entries:
                if panel >= 6:
                    continue
                other_widths = 0
                for width in set(GAPS) - {gap}:
                    other_widths |= width_masks[width]
                if other_widths & ~(1 << panel):
                    mixed[name].add((panel, start, cut, gap))
                if bin(width_masks[gap] & 63).count("1") >= 4 and bin(width_masks[gap] >> 6).count("1") >= 2:
                    same[name].add((panel, start, cut, gap))
    return mixed, same, coverage


def independent_results(groups, cut):
    by_view = {name: [set(), set(), set()] for name in VIEWS}
    for group in groups.values():
        for name, result in by_view.items():
            floor, protect = view_options(name)
            if group[0][3] < floor:
                continue
            registered = {(p, start, width) for p, start, width, _, clear in group if clear or not protect}
            panels = {p for p, _, _ in registered}
            dev, transfer = len(panels & DEV), len(panels & TRANSFER)
            if dev == 0:
                continue
            result[2].add((dev, transfer))
            if dev < 4 or transfer < 2:
                continue
            for p, start, width in registered:
                if p not in DEV:
                    continue
                anchor = p, start, cut, width
                if any(q != p and w != width for q, _, w in registered):
                    result[0].add(anchor)
                one_width = {q for q, _, w in registered if w == width}
                if len(one_width & DEV) >= 4 and len(one_width & TRANSFER) >= 2:
                    result[1].add(anchor)
    return tuple({name: row[i] for name, row in by_view.items()} for i in range(3))


def explicit_chart(a, b):
    training = set(zip(a[:20], b[:20]))
    assert len(training) == len(set(a[:20])) == len(set(b[:20]))
    all_pairs = set(zip(a, b))
    assert len(all_pairs) == len(set(a)) == len(set(b))
    positions = [pos for pos in range(20, 30) if a[pos] in a[:20]]
    assert all((a[pos], b[pos]) in training for pos in positions)
    return sorted(training), positions, sorted(all_pairs - training)


def witnesses(body, mask, groups, cut, physical):
    output = []
    for group in groups.values():
        if group[0][3] < 5 or len({p for p, *_ in group}) < 2:
            continue
        for r, s, gap1, _, left in group:
            if r not in DEV:
                continue
            for p, t, gap2, _, right in group:
                if p == r:
                    continue
                sites_a = [s + i + (gap1 if i >= cut else 0) for i in range(30)]
                sites_b = [t + i + (gap2 if i >= cut else 0) for i in range(30)]
                a = [physical[r][site][-1] for site in sites_a]
                b = [physical[p][site][-1] for site in sites_b]
                assert a == list(retained(body[r], s, cut, gap1)) and b == list(retained(body[p], t, cut, gap2))
                assert (left and right) == (mask[r].isdisjoint(sites_a[20:]) and mask[p].isdisjoint(sites_b[20:]))
                train, pred, extensions = explicit_chart(a, b)
                assert len(pred) == group[0][3]
                output.append({"reference": [r, s, gap1], "target": [p, t, gap2], "cut": cut,
                               "atlas_clear": left and right, "training_chart": train,
                               "forecast_coordinates_and_values": [[sites_a[i], sites_b[i], a[i], b[i]] for i in pred],
                               "extension": extensions})
    return output


def screen_packet(body, mask=run.EMPTY_MASK, physical=None):
    collected = [{name: set() for name in VIEWS} for _ in range(3)]
    proof = []
    for cut in CUTS:
        first = groups_by_signature(body, mask, cut)
        choices = group_results(first, cut)
        second = groups_by_partition(body, mask, cut)
        assert choices == independent_results(second, cut)
        if physical is not None:
            both = [sorted(tuple(sorted(group)) for group in groups.values() if len({p for p, *_ in group}) > 1)
                    for groups in (first, second)]
            assert both[0] == both[1]
            proof.extend(witnesses(body, mask, first, cut, physical))
        for current, accumulated in zip(choices, collected):
            for name in VIEWS:
                accumulated[name].update(current[name])
    mixed, same, coverage = collected
    result = {}
    for name in VIEWS:
        anchors = {row[:2] for row in mixed[name]}
        equal_width = {row[:2] for row in same[name]}
        result[name] = {"score": len(anchors), "registered_configurations": len(mixed[name]),
                        "equal_width_only_anchors": len(equal_width - anchors),
                        "max_panels": max((sum(row) for row in coverage[name]), default=0),
                        "coverage_types": sorted(coverage[name])}
    return result, mixed, proof


def filler(rng, width, before, after):
    if not width:
        return []
    prefix = plants.random_row(rng, width - 1, set(before))
    forbidden = set(after) | ({prefix[-1]} if prefix else set(before))
    return prefix + plants.random_row(rng, 1, forbidden)


def draw_pair(case):
    rng = random.Random(f"W441|one-slot|{case}")
    cut = CUTS[case % len(CUTS)]
    sharing = sorted(rng.sample(range(6), 4) + rng.sample(range(6, 9), 2))
    reference = rng.choice(sharing[:4])
    widths = [rng.choice(GAPS) for _ in screen.LENGTHS]
    assigned = [0, 1, 2, 3, 0, 1]
    rng.shuffle(assigned)
    for p, gap in zip(sharing, assigned):
        widths[p] = gap
    starts = [rng.randint(24, n - 30 - width) for n, width in zip(screen.LENGTHS, widths)]
    train = plants.draw_training(rng)
    after = all_starts.tails(rng, train, 7)
    packets = ([], [])
    training_names = []
    for panel, (length, start, gap) in enumerate(zip(screen.LENGTHS, starts, widths)):
        if panel in sharing:
            variants = [train + after[0], train + after[sharing.index(panel) % 3]]
        else:
            train_other = plants.draw_training(rng)
            variants = [train_other + all_starts.tails(rng, train_other, 7)[0]] * 2
        gap_cells = filler(rng, gap, [row[cut - 1] for row in variants], [row[cut] for row in variants])
        prefix = [0, *plants.random_row(rng, start - 2, (0,))]
        prefix += plants.random_row(rng, 1, (prefix[-1], variants[0][0]))
        tail = plants.random_row(rng, length - start - 30 - gap, {v[-1] for v in variants})
        chart = [66, *rng.sample([g for g in plants.LABELS if g != 66], 82)]
        training_names.append(chart)
        for packet, fragment in zip(packets, variants):
            source = prefix + fragment[:cut] + gap_cells + fragment[cut:] + tail
            wire = [82, *(chart[token] for token in source)]
            physical = replay.physical_triangles(plants.pack(wire))
            labels = bytes(cell[-1] for cell in physical[1:])
            assert physical[0][-1] == 82 and len(physical) == length + 1 and plants.no_double(source)
            assert [chart.index(g) for g in labels] == source
            assert [chart.index(g) for g in retained(labels, start, cut, gap)] == fragment
            packet.append(labels)
        assert sorted(packets[0][-1]) == sorted(packets[1][-1])
    anchor = reference, starts[reference], cut, widths[reference]
    for panel in sharing:
        a = retained(packets[0][reference], starts[reference], cut, widths[reference])
        b = retained(packets[0][panel], starts[panel], cut, widths[panel])
        declared_chart = sorted((training_names[reference][g], training_names[panel][g]) for g in set(train))
        chart, forecasts, _ = explicit_chart(a, b)
        assert chart == declared_chart and len(forecasts) == 7
    return packets, anchor, starts, widths, sharing


def qualify():
    start = run.tick()
    # A null may have no window with five bound forecasts anywhere in a view.
    sparse = tuple(bytes(i % 83 for i in range(n)) for n in screen.LENGTHS)
    uninformative = screen_packet(sparse)[0]["unmasked"]
    assert uninformative["coverage_types"] == [] and uninformative["max_panels"] == uninformative["score"] == 0
    cases = []
    for case in range(24):
        packets, anchor, starts, widths, sharing = draw_pair(case)
        yes, planted_candidates, _ = screen_packet(packets[0])
        no, _, _ = screen_packet(packets[1])
        refined = (anchor in planted_candidates["unmasked"] and
                   all((p, starts[p], anchor[2], widths[p]) in planted_candidates["unmasked"]
                       for p in sharing if p < 6))
        cases.append({"case": case, "anchor": anchor, "starts": starts, "widths": widths, "sharing": sharing,
                      "yes": yes, "no": no, "sha256": [run.packet_digest(rows) for rows in packets],
                      "registered_positive": refined, "crossed_call": no["unmasked"]["score"] > 0})
    positive = sum(case["registered_positive"] for case in cases)
    crossed = sum(case["crossed_call"] for case in cases)
    result = {"positive_calls": positive, "crossed_calls": crossed, "qualified": positive >= 18 and crossed <= 2,
              "cases": cases, "runtime": run.elapsed(start)}
    print({"positive_calls": positive, "crossed_calls": crossed, "runtime": result["runtime"]}, flush=True)
    return result


def geometry(body):
    per_panel = [sum(len(row) - 53 - gap for gap in GAPS) for row in body]
    per_cut_legs = sum(per_panel[r] * per_panel[p] for r in DEV for p in range(9) if r != p)
    return {"cuts": list(CUTS), "gaps": list(GAPS), "windows_per_panel_per_cut": per_panel,
            "window_configurations": len(CUTS) * sum(per_panel), "directed_legs": len(CUTS) * per_cut_legs}


def main():
    start = run.tick()
    qualification = qualify()
    if not qualification["qualified"]:
        run.save("one_slot_qualification.json", qualification)
        raise RuntimeError("one-slot controls did not qualify, Eye evaluation withheld")
    body, physical = run.read_eyes()
    mask, _ = run.read_atlas(body)
    observed, _, witnesses_ = screen_packet(body, mask, physical)
    print({"eye": observed, "geometry": geometry(body), "replayed_forecast_legs": len(witnesses_)}, flush=True)
    prior = json.loads((run.RESULTS / "all_starts.json").read_bytes())["controls"]
    sampler = [run.EulerSampler(row[run.PREFIX - 1:]) for row in body]
    controls = {}
    for arm in ("histogram", "euler", "atlas-fixed"):
        arm_start = run.tick()
        scores, coverage, hashes = defaultdict(list), defaultdict(Counter), []
        for case in range(run.REPLICATES):
            null = all_starts.null_draw(body, mask, arm, case, sampler)
            hashes.append(run.packet_digest(null))
            views = screen_packet(null, mask)[0]
            for name in VIEWS:
                scores[name].append(views[name]["score"])
                coverage[name][views[name]["max_panels"]] += 1
            if (case + 1) % 100 == 0:
                print(f"{arm}: verified {case + 1}/{run.REPLICATES} packets", flush=True)
        assert prior[arm]["packets_sha256"] == run.digest(run.canonical_json(hashes))
        tails = {name: run.tail(observed[name]["score"], scores[name]) for name in ("unmasked", "masked")}
        controls[arm] = {"runtime": run.elapsed(arm_start), "tails": tails, "scores": scores,
                         "max_panels_histogram": {k: sorted(c.items()) for k, c in coverage.items()}}
        print(arm, tails, controls[arm]["max_panels_histogram"], flush=True)
    signal = {name: bool(observed[name]["score"]) and all(arm["tails"][name]["p"] <= .05 for arm in controls.values())
              for name in ("unmasked", "masked")}
    protocol = run.REPORT.read_bytes().split(b"\n### Follow-up B", 1)[1].split(b"\n### Follow-up", 1)[0].split(b"\n## ", 1)[0]
    run.save("one_slot.json", {"primary_commitments": run.commitments(), "runtime": run.elapsed(start),
                              "source_sha256": run.digest(Path(__file__).read_bytes()),
                              "protocol_sha256": run.digest(protocol.rstrip()), "qualification": qualification,
                              "geometry": geometry(body), "eye": observed, "eye_witnesses": witnesses_,
                              "controls": controls, "signal": signal})


if __name__ == "__main__":
    main()

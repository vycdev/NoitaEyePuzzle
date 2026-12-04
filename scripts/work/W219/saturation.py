"""Prove a full-size separated link while two queried role profiles remain legal."""
import itertools
import signal
from collections import Counter
from hashlib import sha256
from random import Random
from time import perf_counter, process_time

import shared as s
import check
import solve
from independent import role_profile
from experiment import canonical


def rng_for(case):
    seed = int.from_bytes(sha256(f"W219/saturation/{case}".encode()).digest()[:8], "big")
    return Random(seed)


def construct(case):
    rng = rng_for(case)
    glyphs = list(range(sum(s.SIZES)))
    rng.shuffle(glyphs)
    # Group order A, C, B is the doubled-class cycle in the training motifs.
    groups = [glyphs[:28], glyphs[28:56], glyphs[56:]]
    hidden_a, hidden_b = groups[0][-1], groups[2][-1]
    observed = [groups[0][:-1], groups[1], groups[2][:-1]]
    anchors = [row[0] for row in observed]
    removed = observed[1][-1]
    phase = (case + case // 3) % 3
    training = []
    for body, length in enumerate(s.LENGTHS[:6]):
        stream = rng.sample(anchors[1:], phase)
        scoped = [row[1:][body::6] for row in observed]
        complete = (length - phase) // 3
        for index in range(complete):
            cycle, group = divmod(index, 3)
            candidates = scoped[group]
            glyph = candidates[cycle - 1] if 1 <= cycle <= len(candidates) else anchors[group]
            stream.extend((glyph, anchors[group - 1], glyph))
        while len(stream) < length:
            stream.append(rng.choice([glyph for glyph in anchors if glyph != stream[-1]]))
        training.append(stream)
    query_groups = observed.copy()
    query_groups[1] = [glyph for glyph in observed[1] if glyph != removed]
    lefts, rights = map(set, zip(*s.PAIRS))
    holdout = []
    for length in s.LENGTHS[6:]:
        stream = rng.sample(anchors, phase)
        missing = 0
        complete = (length - phase) // 3
        for idx in range(complete):
            if idx in lefts:
                single = 2 if missing == 0 else 0
                pattern = [missing, single, missing]
                missing = 1
            elif idx in rights:
                assert missing == 1
                pattern = [1, None, 1]
                missing = 2
            else:
                pattern = [0, 1, 2]
                rng.shuffle(pattern)
            for value in pattern:
                if value is None:
                    stream.append(hidden_a)
                else:
                    stream.append(rng.choice([glyph for glyph in query_groups[value]
                                              if not stream or glyph != stream[-1]]))
        while len(stream) < length:
            stream.append(rng.choice([glyph for glyph in anchors if glyph != stream[-1]]))
        holdout.append(stream)
    exposed_variants = {
        "saturated": training,
        "exposure_removed": [[anchors[1] if glyph == removed else glyph for glyph in body] for body in training],
    }
    generating = [None] * sum(s.SIZES)
    for cls, row in enumerate(groups):
        for glyph in row:
            generating[glyph] = cls
    return phase, exposed_variants, holdout, [hidden_a, hidden_b], removed, generating


def chart_inventory(training, phase):
    """The first three repeats pin distinct anchors. The remaining recurrence pins each group."""
    groups = {}
    anchor_roles = None
    for body in training:
        triples = s.triplets(body, phase)
        first, second, third = triples[:3]
        anchors = (first[0], second[0], third[0])
        assert len(set(anchors)) == 3
        assert first == (anchors[0], anchors[2], anchors[0])
        assert second == (anchors[1], anchors[0], anchors[1])
        assert third == (anchors[2], anchors[1], anchors[2])
        if anchor_roles is None:
            anchor_roles = anchors
        assert anchors == anchor_roles
        for index, (left, single, right) in enumerate(triples):
            role = index % 3
            # Repeated endpoint plus predecessor anchor gives the same missing-class cycle.
            assert left == right and single == anchors[role - 1] and left != single
            assert left not in groups or groups[left] == role
            groups[left] = role
    unknown = sorted(set(range(sum(s.SIZES))).difference(groups))
    allowed = set()
    for names in itertools.permutations(range(3)):
        for values in itertools.product(range(3), repeat=len(unknown)):
            chart = dict(zip(unknown, values))
            chart.update({glyph: names[role] for glyph, role in groups.items()})
            value = tuple(chart[i] for i in range(sum(s.SIZES)))
            if check.balanced(value, s.SIZES) and check.is_canonical(value, s.SIZES):
                assert check.literal_legal_chart(s.SIZES, training, phase, value)
                allowed.add(value)
    return allowed, groups, unknown


def solver_check(training, phase, windows, method):
    start = process_time()
    labels, clauses, top = solve.sat_search.model(s.SIZES, training, phase)
    with solve.w149.solver_for(clauses) as solver:
        status, chart = solve.full_status(solver, labels, start + 10)
        row = {"phase": phase, "status": status, "witness": chart}
        if method == "direct":
            solve.direct(windows, labels, solver, top, row, start + 10)
        else:
            solve.census(windows, labels, solver, row, start + 10)
    return row


def compact_window_set(bodies, phase):
    return [tuple(triples[left:right + 1]) for body in bodies for triples in [s.triplets(body, phase)]
            for left, right in s.PAIRS]


def one_case(case):
    start = process_time()
    phase, training_arms, holdout, reserves, removed, generating = construct(case)
    windows = compact_window_set(holdout, phase)
    truth = canonical(generating)
    assert all(check.literal_link(truth, window) for window in windows)
    variants, witness_details = {}, {}
    for kind, training in training_arms.items():
        assert tuple(map(len, training + holdout)) == s.LENGTHS
        assert all(all(a != b for a, b in zip(body, body[1:])) for body in training + holdout)
        saturated = kind == "saturated"
        legal, exposed, unknown = chart_inventory(training, phase)
        expected = set(reserves) if saturated else {*reserves, removed}
        assert set(unknown) == expected
        assert len(legal) >= 2 and truth in legal
        assert check.literal_legal_chart(s.SIZES, training + holdout, phase, truth)
        histogram = Counter(exposed.values())
        assert tuple(histogram[i] for i in range(3)) == (27, 28 if saturated else 27, 26)
        alternate_count = 0
        for window in windows:
            feasible = [chart for chart in sorted(legal) if check.literal_link(chart, window)]
            if saturated:
                assert len(feasible) == len(legal)
                signatures = {role_profile(chart, window) for chart in feasible}
                assert len(signatures) >= 2
                alternate_count += 1
            else:
                false = sorted(set(legal).difference(feasible))
                assert false
                # Choose a failure due to the reserved singleton alone.
                assert any(chart[reserves[0]] == chart[window[-1][0]] for chart in false)
        exact = {}
        for mode in ("direct", "census"):
            row = solver_check(training, phase, windows, mode)
            forecast = solve.merged([row], len(windows))
            assert all(value in ("unknown", "forced" if saturated else "counterexample") for value in forecast)
            for witness in row["violations"]:
                chart = tuple(map(int, witness["chart"]))
                assert chart in legal
                assert all(not check.literal_link(chart, windows[i]) for i in witness["violates"])
            if row.get("census") == "complete":
                assert {tuple(map(int, witness)) for witness in row["charts"]} == legal
            exact[mode] = {"states": forecast, "census": row.get("census")}
        variants[kind] = {"legal_chart_count": len(legal), "role_ambiguous_forced": alternate_count,
                          "search": exact, "training_group_sizes": dict(histogram)}
        if case == 0:
            witness_details[kind] = [{"chart": "".join(map(str, chart)),
                                      "first_left_profile": check.profile(chart, windows[0][0]),
                                      "first_right_profile": check.profile(chart, windows[0][-1]),
                                      "first_link": check.literal_link(chart, windows[0])}
                                     for chart in sorted(legal)]
    return {"phase": phase, "variants": variants, "example": witness_details, "cpu_seconds": process_time() - start}


def solve_timeout(*_):
    raise TimeoutError("Matched-set CPU cap")


def main():
    start, wall = s.utc(), perf_counter()
    protocol = s.GENERATED / "saturation_protocol.md"
    with protocol.open("xb") as stream:
        stream.write(s.NOTE.read_bytes())
    s.save(s.RESULTS / "saturation_freeze.json", {"utc": s.utc(), "protocol": s.record(protocol),
           "source": s.record(s.HERE / "saturation.py")})
    cases = []
    signal.signal(signal.SIGPROF, solve_timeout)
    for case in range(12):
        signal.setitimer(signal.ITIMER_PROF, 60)
        try:
            cases.append(one_case(case))
        except TimeoutError:
            cases.append({"hard_cap": True, "case": case})
        finally:
            signal.setitimer(signal.ITIMER_PROF, 0)
    totals = Counter()
    for case in cases:
        if case.get("hard_cap"):
            totals["hard_caps"] += 1
            continue
        for name, row in case["variants"].items():
            totals[f"{name}_charts"] += row["legal_chart_count"]
            totals[f"{name}_role_ambiguous"] += row["role_ambiguous_forced"]
            for method, result in row["search"].items():
                for state, count in Counter(result["states"]).items():
                    totals[f"{name}_{method}_{state}"] += count
                totals[f"{name}_{method}_completed_census"] += result["census"] == "complete"
    s.save(s.RESULTS / "saturation.json", {"began": start, "ended": s.utc(),
           "wall_seconds": perf_counter() - wall, "totals": dict(totals), "cases": cases})
    print(dict(totals), flush=True)


if __name__ == "__main__":
    main()

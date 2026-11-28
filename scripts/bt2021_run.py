"""Reproduce the ceiling, audit schedule pruning, and run the step 2021 power pilot."""
from dataclasses import replace
from itertools import combinations, permutations
from math import ceil, log10
from statistics import mean
from subprocess import CalledProcessError, Popen, run
from sys import argv
from time import process_time

from bt2021_inputs import (
    BLOCK, CO, CONTROLS, DRAWS, DS, MD, OUT, PLANTS, POSITIONS, WB, WB_RESULTS,
    WORK, archive, extensions, make_sheet, prior, rng_for, sheets, tree_wire,
)
from ds2017_run import check_key, parse_key, parse_probe, wire
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from pc2016_phase import certificates, pairs, space_bits, trace, verify_physical
from wb2008_cases import seed as wb_seed
from wb2008_model import encode, replay
from wd2007_model import affine_distance

BUILD = ("clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror")
DFS_CAP = 300
STAGE1_SECONDS = 3600
CASES_CAP = 1800
DECK_PRICE = 191


def record(name, **fields):
    elapsed = awake() - read(OUT / "START.json")["start_awake"]
    result = dict(utc=utc(), awake_s=round(elapsed, 3), free_disk_bytes=free_disk(), **fields)
    write(OUT / f"{name}.json", result)
    print(name, result.get("status"), result["awake_s"], flush=True)
    return result


def check(deadline):
    if awake() >= deadline:
        raise TimeoutError("awake deadline reached")


def stage(number, cap):
    receipt = f"STAGE{number}_START"
    start = read(OUT / "START.json")
    hard = start["start_awake"] + start["hard_awake_seconds"]
    started = start["start_awake"] if number == 0 else awake()
    previous = read(OUT / f"{receipt}.json")
    deadline = previous["deadline_awake"] if previous else min(hard, started + cap)
    check(deadline)
    if not previous:
        record(receipt, status="RUNNING", deadline_awake=deadline)
    return deadline


def invoke(command, deadline, source=None):
    check(deadline)
    free_disk()
    try:
        return run(command, input=source, capture_output=True, text=True, check=True,
                   timeout=deadline - awake()).stdout
    except CalledProcessError as error:
        raise RuntimeError(f"{command[0]} exited with {error.returncode}: {error.stderr.strip()}") from error


def native(binary, request, stem, deadline):
    stem.with_suffix(".in").write_text(request)
    result = invoke([binary], deadline, request)
    stem.with_suffix(".out").write_text(result)
    return result


def build(deadline):
    derived = invoke(["patch", "-s", "-o", "-", "scripts/md2014_window.cpp"], deadline,
                     (ROOT / "scripts/ds2017_md2014.patch").read_text())
    (WORK / "ds2017_md2014.inc").write_text(derived)
    historical_probe = (ROOT / "scripts/ds2017_window.cpp").read_text().split("\nint main() {", 1)[0]
    (WORK / "ds2017_probe.inc").write_text(historical_probe + "\n")
    outputs = []
    for name, options in (("bt2021", ()), ("bt2021-toy", ("-DWB_CARDS=7", "-DWB_READERS=3"))):
        path = WORK / name
        invoke([*BUILD, "-I", "scripts", "-I", str(WORK), *options,
                "scripts/bt2021_tree.cpp", "-o", path], deadline)
        outputs.append(pin(path))
    return outputs


def parse_curve(output, windows):
    rows = iter(output.splitlines())
    result = []
    for _, candidates in windows:
        op, sites, phase, cpu = next(rows).split()
        assert op == "base"
        queries = []
        for _ in candidates:
            op, count, passed, elapsed, low, high = next(rows).split()
            assert op == "probe"
            mask = int(low) | int(high) << 64
            assert int(count) == mask.bit_count()
            queries.append(dict(sites=int(count), mask=mask, phase=bool(int(passed)),
                                cpu_s=float(elapsed)))
        result.append(dict(base_sites=int(sites), base_phase=bool(int(phase)),
                           base_cpu_s=float(cpu), queries=queries))
    op, cpu = next(rows).split()
    assert op == "curve_cpu"
    return float(cpu), result, rows


def toy_sheets():
    random = rng_for("toy-keys")
    n = 7
    for index in range(384):
        deck = random.sample(range(n), n)
        move = random.sample(range(n), n)
        banks = [(a, b, s) for a, b in combinations(range(n), 2) for s in range(n)
                 if len({a, b, s}) == 3 and
                 all((p + 1) % n not in (a, b, s) and move[p] != (s - 1) % n
                     for p in (a, b, s))]
        while not banks:
            move = random.sample(range(n), n)
            banks = [(a, b, s) for a, b in combinations(range(n), 2) for s in range(n)
                     if len({a, b, s}) == 3 and
                     all((p + 1) % n not in (a, b, s) and move[p] != (s - 1) % n
                         for p in (a, b, s))]
        bank = list(random.choice(banks))
        length = 5 if index < 12 else 10
        plain = [[random.randrange(3) for _ in range(length)] for _ in range(2)]
        if index % 2 == 0:
            shared = random.randrange(1, length - 1)
            plain[1][:shared] = plain[0][:shared]
        cipher = encode(plain, deck, move, bank)
        packet = dict(ciphertext=cipher, move=move, windows=[(0, length, 1, length, 0)])
        sheet = make_sheet(packet, [[26 if p == 2 else p for p in row] for row in plain], str(index))
        yield sheet, plain, deck, bank


def toy_audit(hazard, deadline):
    curve_input, tests = [], []
    brute_input, brute_tests = [], []
    truth_prefixes = physical_checks = 0
    for index, (sheet, plaintext, deck, bank) in enumerate(toy_sheets()):
        cipher, move = (sheet.packet[k] for k in ("ciphertext", "move"))
        clauses = certificates(cipher, pairs(list(map(len, cipher)), [], 7))
        text, displaced, phases = trace(cipher, dict(deck=deck, sites=bank,
                                                    moves=[list(range(7))] * 2 + [move]), 2)
        audit = verify_physical(clauses, text, displaced, phases, 2)
        assert text == plaintext and not audit["false_cancelled"]
        physical_checks += len(clauses)
        windows = [("", [sheet.reference[:d] for d in range(len(sheet.nodes) + 1)])]
        truth_prefixes += len(windows[0][1])
        tests.append((windows, bank[-1]))
        curve_input.append(tree_wire(sheet, hazard, "curve", 90, deadline, windows))
        if index >= 12:
            continue
        patterns = [format(mask, f"0{len(sheet.nodes)}b") for mask in range(1 << len(sheet.nodes))]
        exact = set()
        for p in permutations(range(7)):
            for space in range(7):
                result = replay(cipher, list(p), move, space, size=3)
                if result:
                    reads, _ = result
                    exact.add("".join(str(int(reads[bodies[0]][clock] == space))
                                      for clock, bodies in sheet.nodes))
        assert sheet.reference in exact
        brute_tests.append((sheet, patterns, clauses, exact))
        brute_input.extend([tree_wire(sheet, hazard, "audit", 180, deadline),
                            tree_wire(sheet, hazard, "curve", 180, deadline, [("", patterns)])])
    executable = WORK / "bt2021-toy"
    toy_cpu = 0.0
    result = native(executable, "".join(curve_input), WORK / "toy-true", deadline)
    rows = result.splitlines()
    cursor = 0
    for windows, site in tests:
        n = len(windows[0][1]) + 2
        cpu, (window,), _ = parse_curve("\n".join(rows[cursor:cursor+n]), windows)
        toy_cpu += cpu
        cursor += n
        for row in window["queries"]:
            assert row["phase"] and row["mask"] & (1 << site), ("false prefix reject", site, row)
    assert cursor == len(rows)
    result = native(executable, "".join(brute_input), WORK / "toy-exhaustive", deadline)
    rows = result.splitlines()
    cursor = exact_survivors = predicate_survivors = phase_comparisons = 0
    for sheet, patterns, clauses, exact in brute_tests:
        op, _, leaves = rows[cursor].split()
        assert op == "audit"
        n = len(patterns) + 2
        cpu, (window,), _ = parse_curve("\n".join(rows[cursor+1:cursor+1+n]), [("", patterns)])
        toy_cpu += cpu
        cursor += n + 1
        survived = set()
        for schedule, row in zip(patterns, window["queries"], strict=True):
            flags = sheet.flags(schedule)
            assert row["phase"] == all(clause.supported(space_bits(flags, 1)) for clause in clauses)
            if row["phase"] and row["sites"]:
                survived.add(schedule)
        assert len(survived) == int(leaves) and exact <= survived
        exact_survivors += len(exact)
        predicate_survivors += len(survived)
        phase_comparisons += len(patterns)
    assert cursor == len(rows)
    return dict(keys=len(tests), true_prefixes=truth_prefixes, physical_phase_clauses=physical_checks,
                exhaustive_sheets=len(brute_tests), exhaustive_phase_comparisons=phase_comparisons,
                exact_feasible_schedules=exact_survivors, predicate_survivor_schedules=predicate_survivors,
                tree_matches_flat=True, all_legal_schedules_survive=True, recorded_curve_cpu_s=toy_cpu)


def intake():
    deadline = stage(0, 1500)
    stage_cpu = process_time()
    builds = build(deadline)
    historical = [verify(item) for item in read(DS / "STAGE0.json")["builds"]]
    bank = ROOT / historical[-1]["path"]
    ceiling = ROOT / historical[0]["path"]
    archived = read(DS / "generated/prepared.json")["en2"]
    model = prior()
    write(OUT / "PRIOR.json", model)
    data, keys, specs = sheets()
    english = data["en2"]
    truth = keys["en2"]
    full = english.flags(english.reference)
    assert full == archived["flags"]["all"][0]
    assert sum(map(int, english.reference)) == archived["flags"]["all"][1]
    alternative = archived["wrong"]["all"][0]
    assert full != alternative
    good = parse_probe(native(bank, wire("probe", english.packet, full, 0, deadline, "bt2021/en2-true"),
                              WORK / "ceiling-true-probe", deadline).splitlines()[0])
    bad = parse_probe(native(bank, wire("probe", english.packet, alternative, 0, deadline, "bt2021/en2-wrong"),
                             WORK / "ceiling-wrong-probe", deadline).splitlines()[0])
    assert truth["sites"][-1] in good[1] and not bad[1]
    answer = native(ceiling, wire("ceiling", english.packet, full, 150, deadline, "en2",
                                 seed_value=wb_seed("ceiling/en2")),
                    WORK / "ceiling-exact", deadline).splitlines()
    key = parse_key(*answer[1:4])
    assert affine_distance(key["deck"], truth["q"])["transpositions"] == 0
    assert check_key(english.packet, full, key) == 9
    replayed = {}
    for case in PLANTS:
        planted = keys[case]
        cipher = encode(planted["plaintext"], planted["q"], planted["separator_row"], planted["sites"])
        assert cipher == data[case].packet["ciphertext"]
        replayed[case] = len(cipher)

    toy = toy_audit(model["hazard"], deadline)
    check(deadline)
    archive_paths = [DS / "STAGE0.json", DS / "generated/prepared.json", MD / "STAGE2_PACKETS.json",
                     CO / "results/cipheronly_2000_20261128/PROTOCOL.json",
                     WB / WB_RESULTS / "PROTOCOL.json"]
    record("STAGE0", status="PASS", builds=builds, historical_builds=historical, source_pins=specs,
           allowlist_pins=[pin(path) for path in archive_paths], replayed_bodies=replayed,
           en2=dict(affine_swaps=0, reencrypted_bodies=9, score=key["score"],
                    initializer_cpu_s=float(answer[0].split()[0]), true_bank_cpu_s=good[0],
                    wrong_bank_cpu_s=bad[0], true_bank_sites=good[1], wrong_bank_sites=bad[1]),
           toy=toy, controller_cpu_s=process_time() - stage_cpu)


def combined(row):
    return row["phase"] and bool(row["sites"])


def curve(native_case, sheet, hazard, deadline, points, mode="curve", include_universe=True,
          true_space=None):
    picks = [extensions(sheet, depth, width, hazard, f"{native_case}/{label}")
             for label, depth, width in points]
    groups = [(base, bits if include_universe else bits[:DRAWS+1]) for base, bits in picks]
    request = tree_wire(sheet, hazard, mode, 0, deadline, groups)
    output = native(WORK / "bt2021", request, WORK / f"curve-{native_case}", deadline)
    cpu, summaries, extra = parse_curve(output, groups)
    assert next(extra, None) is None
    entries = {}
    for (label, depth, width), summary, (_, candidates) in zip(points, summaries, groups, strict=True):
        given, *wrong = summary.pop("queries")
        sampled = wrong[:DRAWS]
        survived = sum(combined(row) for row in sampled)
        entries[label] = dict(depth=depth, width=width, sample_wrong=len(sampled),
                              rejected_wrong=len(sampled) - survived,
                              phase_rejects_wrong=sum(not row["phase"] for row in sampled),
                              bank_rejects_wrong=(sum(not row["sites"] for row in sampled)
                                                  if mode == "curve" else None),
                              survives_reference=combined(given),
                              planted_space_site_survives=(
                                  bool(given["mask"] & (1 << true_space)) if true_space is not None else None),
                              reference_sites=given["sites"] if mode == "curve" else None,
                              proposed_sites_before=summary["base_sites"] if mode == "curve" else None,
                              true_probe_cpu_s=given["cpu_s"], base_cpu_s=summary["base_cpu_s"],
                              mean_wrong_probe_cpu_s=mean(row["cpu_s"] for row in sampled),
                              tested_continuations=len(candidates),
                              tested_survivors=int(combined(given)) + sum(combined(row) for row in wrong),
                              mean_all_probe_cpu_s=mean(row["cpu_s"] for row in [given, *wrong]))
    return dict(native_cpu_s=cpu, model=mode, rows=entries, exhaustive_local_extensions=include_universe)


def estimate(sheet, summaries):
    anchors = sorted((row["depth"], row["tested_survivors"] / row["tested_continuations"],
                      row["mean_all_probe_cpu_s"], row["base_cpu_s"])
                     for row in summaries.values())

    def interpolate(depth, j):
        for left, right in zip(anchors, anchors[1:]):
            if left[0] <= depth <= right[0]:
                w = (depth - left[0]) / (right[0] - left[0])
                return (1 - w) * left[j] + w * right[j]
        return anchors[0 if depth < anchors[0][0] else -1][j]

    previous, parents, cpu, probes = 0, 1.0, 0.0, 0.0
    windows = []
    for depth in range(BLOCK, len(sheet.nodes) + BLOCK, BLOCK):
        depth = min(depth, len(sheet.nodes))
        legal = 1 << (depth - previous)
        fraction = interpolate(depth, 1)
        children = parents * legal * fraction
        probes += parents * legal
        cpu += parents * (interpolate(depth, 3) + legal * interpolate(depth, 2))
        windows.append(dict(depth=depth, legal_per_parent=legal, fraction=fraction,
                            expected_parents=parents, expected_survivors=children))
        previous, parents = depth, children
    deck_cpu = parents * DECK_PRICE
    return dict(estimated_complete_schedules=parents, log10_complete_schedules=log10(parents),
                estimated_candidate_probes=probes, estimate_probe_cpu_s=cpu, estimate_deck_cpu_s=deck_cpu,
                estimated_total_cpu_s=cpu + deck_cpu, windows=windows)


def parse_dfs(raw, sheet):
    output = raw.splitlines()
    _, cpu, capped, maximum, leaves, clauses, deepest = output[0].split()
    depth_rows = []
    first_leaves = []
    for row in output[1:]:
        operation, rest = row.split(maxsplit=1)
        if operation == "leaf":
            first_leaves.append(rest)
            continue
        assert operation == "depth"
        depth, visited, viable, phase, bank, frontier = map(int, rest.split())
        assert depth == len(depth_rows)
        depth_rows.append(dict(depth=depth, visited=visited, viable_children=viable,
                               phase_rejected=phase, bank_rejected=bank, frontier=frontier))
    assert len(depth_rows) == len(sheet.nodes) + 1
    maximum = int(maximum)
    return dict(cpu_s=float(cpu), capped=bool(int(capped)), max_depth=maximum,
                depth_fraction=maximum / len(sheet.nodes), total_depth=len(sheet.nodes), leaves=int(leaves),
                closed_phase_clauses=int(clauses), live_frontier=sum(row["frontier"] for row in depth_rows),
                deepest_path=deepest if deepest != "-" else "", first_leaves=first_leaves, depth_rows=depth_rows)


def paired_dfs(cases, data, hazard, deadline):
    children = []
    try:
        for case in cases:
            check(deadline)
            free_disk()
            stem = WORK / f"dfs-{case}"
            packet, output = stem.with_suffix(".in"), stem.with_suffix(".out")
            packet.write_text(tree_wire(data[case], hazard, "dfs", DFS_CAP, deadline))
            with packet.open("rb") as source, output.open("wb") as sink:
                worker = Popen([WORK / "bt2021"], stdin=source, stdout=sink)
            children.append((case, worker, output))
        for case, worker, output in children:
            status = worker.wait(timeout=max(1, deadline - awake()))
            if status != 0:
                raise RuntimeError(f"{case} DFS exited {status}")
            yield case, parse_dfs(output.read_text(), data[case])
    finally:
        for _, worker, _ in children:
            if worker.poll() is None:
                worker.kill()
                worker.wait()


def pilot():
    deadline = stage(1, STAGE1_SECONDS)
    controller_cpu = process_time()
    data, keys, specs = sheets()
    hazard = read(OUT / "PRIOR.json")["hazard"]
    record("STAGE1_PLAN", status="DECLARED", percent_depths=POSITIONS, minimum_depth="ceil(percent*cells/100)",
           block=BLOCK, wrong_sample_per_point=DRAWS, method="Prior-weighted sampling without replacement.",
           product_rule="Exact survival of all continuations at five measured points and root eight. "
                        "Interpolate local survival fractions and probe costs by depth at the other "
                        "windows. Multiply expected survivors across successive blocks. Add 191 CPU s "
                        "per predicted leaf. This conditions on the true parent.",
           dfs_rule="Single-cell depth-first search from ciphertext-only root, order by next-bit hazard. "
                    "Probe both children, stack only proven viable siblings, inherit feasible reader sites.",
           controls=CONTROLS, move_ablation="EN2 at 50%, 2014 12-card-overlap move and phase-only.",
           cpu_budget=dict(dfs_each=DFS_CAP, guide_total=2500, full_per_sheet=CASES_CAP, each_leaf=DECK_PRICE),
           worker_limit=2, gate="At least 3 of 4 with true path, projected <=1800 CPU s and DFS depth >=50%.")
    rows, engines = {}, {}
    for case, sheet in data.items():
        check(deadline)
        n = len(sheet.nodes)
        points = [(str(percent), ceil(n * percent / 100), BLOCK) for percent in POSITIONS]
        if case in PLANTS:
            points.insert(0, ("root", BLOCK, BLOCK))
        result = curve(case, sheet, hazard, deadline, points, include_universe=case in PLANTS,
                       true_space=keys[case]["sites"][-1] if case in PLANTS else None)
        engines[case] = result["native_cpu_s"]
        rows[case] = dict(cells=n, pre_window_ends=sheet.ends, reference=sheet.source, **result)
        if case in PLANTS:
            assert all(row["survives_reference"] and row["planted_space_site_survives"]
                       for row in result["rows"].values()), ("true pilot rejection", case)
            rows[case]["estimate"] = estimate(sheet, result["rows"])
        print("curves", case, round(result["native_cpu_s"], 3), flush=True)
    en2 = data["en2"]
    wrong = archive(specs["wrong"]["packet"])
    assert wrong["ciphertext"] == en2.packet["ciphertext"] and wrong["windows"] == en2.packet["windows"]
    moved_sites = lambda packet: {i for i, p in enumerate(packet["move"]) if i != p}
    assert len(moved_sites(wrong) & moved_sites(en2.packet)) == 12
    point = [("50", ceil(len(en2.nodes) / 2), BLOCK)]
    # Use precisely the same continuation order as the supplied move comparison.
    groups = [extensions(en2, point[0][1], BLOCK, hazard, "en2/50")]
    ablations = {}
    for label, sheet, mode in (("wrong-move", replace(en2, packet=wrong), "curve"),
                               ("move-withheld", en2, "phase")):
        matched = [(base, bits[:DRAWS+1]) for base, bits in groups]
        out = native(WORK / "bt2021", tree_wire(sheet, hazard, mode, 0, deadline, matched),
                     WORK / f"curve-{label}", deadline)
        cpu, (summary,), _ = parse_curve(out, matched)
        given, *queries = summary.pop("queries")
        ablations[label] = dict(native_cpu_s=cpu, base_sites=summary["base_sites"] if mode == "curve" else None,
                                phase_survival_reference=given["phase"], combined_survival_reference=combined(given),
                                rejected=sum(not combined(q) for q in queries),
                                bank_rejected=sum(not q["sites"] for q in queries) if mode == "curve" else None,
                                phase_rejected=sum(not q["phase"] for q in queries),
                                n=len(queries), mean_probe_cpu_s=mean(q["cpu_s"] for q in queries))
        engines[label] = cpu
    record("STAGE1_CURVES", status="COMPLETE", sheets=rows, ablations=ablations,
           native_cpu_s=sum(engines.values()))
    criteria = {}
    for first in range(0, len(PLANTS), 2):
        for case, search in paired_dfs(PLANTS[first:first+2], data, hazard, deadline):
            gates = dict(truth=all(q["survives_reference"] for q in rows[case]["rows"].values()),
                         budget=rows[case]["estimate"]["estimated_total_cpu_s"] <= CASES_CAP,
                         depth=search["depth_fraction"] >= .5)
            criteria[case] = dict(**gates, qualifies=all(gates.values()))
            engines[f"dfs-{case}"] = search["cpu_s"]
            record(f"DFS_{case.upper()}", status="CAPPED" if search["capped"] else "EXHAUSTED", **search)
    n = sum(checks["qualifies"] for checks in criteria.values())
    passed = n >= 3
    record("STAGE1", status="PASS" if passed else "FAIL", passing=n, criteria=criteria,
           curves="STAGE1_CURVES.json", native_cpu_s=sum(engines.values()), cpu_by_job=engines,
           controller_cpu_s=process_time()-controller_cpu,
           stage2="AUTHORIZED" if passed else "GATED",
           stage3="PENDING_G2" if passed else "GATED")


def main():
    environment(WORK / "tmp")
    interruptible()
    if len(argv) != 2 or argv[1] not in ("intake", "pilot"):
        raise SystemExit("usage: bt2021_run.py intake|pilot")
    if argv[1] == "pilot":
        assert read(OUT / "STAGE0.json")["status"] == "PASS"
        pilot()
    else:
        intake()


if __name__ == "__main__":
    main()

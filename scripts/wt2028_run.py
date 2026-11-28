"""Replay the retained practice sheets and measure matched window-tie probes."""

from collections import Counter
from dataclasses import replace
from itertools import combinations, groupby, permutations, product
from math import ceil
from pathlib import Path
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
from statistics import median
from subprocess import run
from time import process_time
import argparse
import shutil

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/windowtie_2028_20261128"
WORK = OUT / "generated"
environment(WORK / "tmp")

from bt2021_inputs import Sheet, tree_wire
from bt2021_run import parse_curve
from dr2012_model import replay
from fs1883_geometry import forks
from sr2025_pilot import alternatives
from sr2025_run import root_wire, parse_root, rows_wire, CLANG

PRICE = ROOT / "results/schedprice_2027_20261128"
REFUTE = ROOT / "results/schedrefute_2025_20261128"
BANK = ROOT.with_name("NoitaEyePuzzle") / "results/banktree_2021_20261128"
SCRIPTS = ROOT / "scripts"
BINARY = WORK / "wt2028-ties"
CARDS, READERS, SPACE = 83, 27, 26
CAP = 2.0
CUTS = (5, 10, 15, 20, 25, 35, 50, 75, 100)
PRIMARY = (10, 25)
TAGS = tuple(f"price-{lang}{i}" for lang in ("en", "fi") for i in range(1, 5))
ALIVE = {"survives", "cap"}


def clock(reserve=120):
    start = read(OUT / "START.json")
    deadline = start["uptime_seconds"] + start["hard_awake_seconds"]
    if awake() + reserve >= deadline:
        raise TimeoutError(f"Awake time before step 2028 work with {reserve}s reserve")
    return deadline - reserve


def checkpoint(name, **fields):
    path = OUT / f"{name}.json"
    if path.exists():
        raise FileExistsError(path)
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_seconds=round(awake() - start["uptime_seconds"], 6), **fields)
    write(path, row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)
    return row


def child_cpu():
    usage = getrusage(RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def command(argv, deadline, data=None, retain=None):
    free_disk()
    timeout = deadline - awake()
    if timeout <= 0:
        raise TimeoutError("No awake time for the owned child")
    before = child_cpu()
    result = run(argv, input=data, text=True, capture_output=True, timeout=timeout, check=True)
    cpu = child_cpu() - before
    if retain:
        if data is not None:
            retain.with_suffix(".in").write_text(data)
        retain.with_suffix(".out").write_text(result.stdout)
    return result.stdout, cpu


def prepared(spec):
    return ROOT / verify(spec)["path"]


def engines(deadline):
    historical = read(REFUTE / "STAGE0.json")
    reference = prepared(historical["bank"]["frozen_binary"])
    width = prepared(historical["bank"]["width_adapter_binary"])
    root = prepared(historical["sr2025_build"])
    for src in historical["bank"]["derived"]:
        prepared(src)
    toy = WORK / "wt2028-bt-toy"
    command([*CLANG, "-DWB_CARDS=5", "-DWB_READERS=2", "-I", SCRIPTS,
             "-I", BANK / "generated", SCRIPTS / "bt2021_tree.cpp", "-o", toy], deadline)
    toy_root = WORK / "wt2028-sr-toy"
    command([*CLANG, "-DMP_CARDS=5", SCRIPTS / "sr2025_v1.cpp", "-o", toy_root], deadline)
    command([*CLANG, SCRIPTS / "wt2028_ties.cpp", "-o", BINARY], deadline)
    # Copies leave the upstream builds available for independent parity checks.
    for source, label in ((reference, "bt2021"), (width, "bt-width"), (root, "sr2025")):
        shutil.copy2(source, WORK / label)
    return dict(bt=pin(WORK / "bt2021"), width=pin(WORK / "bt-width"), sr=pin(WORK / "sr2025"),
                toy_bt=pin(toy), toy_sr=pin(toy_root), tie=pin(BINARY))


def position_nodes(glyphs, ends):
    nodes = []
    for t in range(max(ends)):
        group = {}
        for b, end in enumerate(ends):
            if t < end:
                group.setdefault(tuple(glyphs[b][:t + 1]), []).append(b)
        nodes.extend((t, tuple(bodies)) for bodies in group.values())
    return tuple(nodes)


def schedule(glyphs, ends, plain, space, tag):
    nodes = position_nodes(glyphs, ends)
    bits = []
    for t, bodies in nodes:
        values = {int(plain[b][t] == space) for b in bodies}
        assert len(values) == 1
        bits.append(str(values.pop()))
    return Sheet({"ciphertext": glyphs}, nodes, "".join(bits), tag, ends)


def unique_pairs(windows):
    return {tuple(sorted(((a, s + k), (b, t + k))))
            for a, s, b, t, n in windows for k in range(n)}


def physical_copy_chart(glyphs, plain, move, sites, reset, windows):
    """Independently replay physical decks and compare the entire relabelling."""
    n = len(reset)
    decks = []
    for row, cipher in zip(plain, glyphs, strict=True):
        deck = reset[:]
        states = [deck]
        for letter, glyph in zip(row, cipher, strict=True):
            assert deck[sites[letter]] == glyph
            rotated = deck[1:] + deck[:1]
            deck = [rotated[i] for i in move] if letter == len(sites) - 1 else rotated
            states.append(deck)
        decks.append(states)
    for a, s, b, t, length in windows:
        assert plain[a][s:s + length] == plain[b][t:t + length]
        relabel = dict(zip(decks[a][s], decks[b][t], strict=True))
        assert len(set(relabel.values())) == n
        for k in range(length + 1):
            assert [relabel[g] for g in decks[a][s + k]] == decks[b][t + k]
        for k in range(length):
            assert relabel[glyphs[a][s + k]] == glyphs[b][t + k]
    return sum((length + 1) * n for _, _, _, _, length in windows)


def load_sheets():
    ties = read(PRICE / "TIES.json")
    stage1 = read(PRICE / "STAGE1.json")
    stage3 = read(PRICE / "STAGE3.json")
    assert stage1["status"] == stage3["status"] == "PASS"
    retained = {Path(spec["path"]).stem: spec for spec in read(PRICE / "RETAINED.json")["generated"]}
    windows = ties["trim_windows"]
    pairs = unique_pairs(windows)
    assert len(windows) == 18 and len(pairs) == 246
    assert pairs == {tuple(map(tuple, edge)) for edge in ties["trim_edges"]}
    evidence = dict(ties=pin(PRICE / "TIES.json"), historical_cut_receipt=pin(PRICE / "STAGE1.json"),
                    heldout_cut_receipt=pin(PRICE / "STAGE3.json"), sheets={})
    sheets = {}
    for tag in TAGS:
        row, = (row for row in stage3["rows"] if row["label"] == tag)
        spec = retained[tag]
        assert row["sheet"] == spec
        packed = read(prepared(spec))
        packet, answer = packed["packet"], packed["answer"]
        glyphs, plain = packet["ciphertext"], answer["plaintext"]
        ends = [max([0] + [s for a, s, _, _, _ in packet["windows"] if a == b]
                        + [t for _, _, right, t, _ in packet["windows"] if right == b])
                for b in range(len(glyphs))]
        assert ends == row["cuts"]
        assert packet["planted"] == ties["original_windows"]
        opening_depths = sorted({d for _, _, d in ties["opening_pairs"]})
        depth_map = dict(zip(opening_depths, packed["source"]["group"]["depths"], strict=True))
        assert forks(glyphs) == [(a, b, depth_map[d]) for a, b, d in ties["opening_pairs"]]
        assert all(a != b for line in glyphs for a, b in zip(line, line[1:]))
        move, sites, reset = (answer[name] for name in ("separator_row", "sites", "q"))
        assert sum(p != i for i, p in enumerate(move)) == 16
        assert replay(dict(physical=reset, advance=1, sites=sites, row=move), plain, glyphs) == list(map(len, glyphs))
        chart_checks = physical_copy_chart(glyphs, plain, move, sites, reset, windows)
        sheet = schedule(glyphs, ends, plain, SPACE, tag)
        saved = WORK / f"{tag}.json"
        shutil.copy2(prepared(spec), saved)
        evidence["sheets"][tag] = dict(input=spec, retained=pin(saved), cuts=ends,
                                        shared_decisions=len(sheet.nodes),
                                        copied_position_checks=chart_checks)
        sheets[tag] = (sheet, move, sites[-1])
    return windows, sheets, evidence


def tie_wire(sheet, windows, move, masks, deadline, n=CARDS, readers=READERS, cap=CAP):
    rows = [[n, deadline, cap, readers, 2, min(35, n), int(move is not None),
             len(sheet.ends), len(windows)]]
    if move is not None:
        rows.append(move)
    rows.extend([len(row), *row] for row in sheet.packet["ciphertext"])
    rows.extend(windows)
    rows.append([len(sheet.nodes)])
    rows.extend([len(bodies), *(x for b in bodies for x in (b, t))]
                for t, bodies in sheet.nodes)
    rows.append([len(masks)])
    rows.extend([int(t1_only), mask & ((1 << 64) - 1), mask >> 64, bits or "-"]
                for bits, mask, t1_only in masks)
    return rows_wire(rows)


def tie_probes(sheet, windows, move, queries, deadline, n=CARDS, readers=READERS, retain=None, cap=CAP):
    wire = tie_wire(sheet, windows, move, queries, deadline, n, readers, cap)
    output, cpu = command([BINARY], deadline, wire, retain)
    rows, chart = output.splitlines()[:-1], output.splitlines()[-1].split()
    assert len(rows) == len(queries) and chart[0] == "chart"
    result = []
    for row in rows:
        reason, elapsed, passes = row.split()
        result.append(dict(reason=reason, cpu_s=float(elapsed), passes=int(passes)))
    return result, bool(int(chart[1])), cpu


def bank_probes(binary, sheet, move, hazard, trials, deadline, retain=None):
    # Group queries by their original true parent, as in step 2025.
    numbered = {}
    for i, trial in enumerate(trials):
        parent = trial["parent"]
        numbered.setdefault(parent, []).append((i, trial["bits"][len(parent):]))
    groups = [(prefix, [bits for _, bits in items]) for prefix, items in numbered.items()]
    packet = sheet.packet | {"move": move}
    request = tree_wire(replace(sheet, packet=packet), hazard, "curve", CAP, deadline, groups)
    output, usage = command([binary], deadline, request, retain)
    _, parsed, tail = parse_curve(output, groups)
    assert next(tail, None) is None
    ordered = [None] * len(trials)
    for group, items in zip(parsed, numbered.values(), strict=True):
        for (i, _), result in zip(items, group["queries"], strict=True):
            result["cpu_s"] += group["base_cpu_s"]
            result["reason"] = ("cap" if result["cpu_s"] >= CAP else
                                "bank" if not result["mask"] else
                                "phase" if not result["phase"] else "survives")
            ordered[i] = result
    return ordered, usage


def move_free_probes(binary, sheet, trials, deadline, n=CARDS, readers=READERS, retain=None):
    glyphs = sheet.packet["ciphertext"]
    request = "".join(root_wire(glyphs, sheet.flags(t["bits"]), deadline, n=n, readers=readers,
                                low=2, high=min(35, n)) for t in trials)
    raw, cpu = command([binary], deadline, request, retain)
    result = [parse_root(line) for line in raw.splitlines()]
    assert len(result) == len(trials)
    return result, cpu


def toy_keys(n):
    keys = []
    for move in permutations(range(n)):
        if all(p == i for i, p in enumerate(move)):
            continue
        for ordinary, space in product(range(n), repeat=2):
            readers = (ordinary, space)
            if (ordinary == space or any((p + 1) % n in readers or
                                         (move[p] + 1) % n == space for p in readers)):
                continue
            keys.append((move, readers))
    return keys


def toy_plants(n, keys, rng):
    for i in range(24):
        move, sites = rng.choice(keys)
        reset = rng.sample(range(n), n)
        # A two-step copy chain at different clocks and a common two-cell opening.
        windows = [(0, 2 + i % 2, 1, 3 + i % 3, 3 + i % 2),
                   (1, 4, 2, 3 + i % 2, 4)]
        plain = [[rng.randrange(2) for _ in range(10)] for _ in range(3)]
        if i % 2 == 0:
            plain[0][0] = 1
        for row in plain[1:]:
            row[:2] = plain[0][:2]
        for a, s, b, t, length in windows:
            plain[b][t:t + length] = plain[a][s:s + length]
        glyphs = []
        for row in plain:
            line, deck = [], reset[:]
            for letter in row:
                line.append(deck[sites[letter]])
                rotated = deck[1:] + deck[:1]
                deck = [rotated[p] for p in move] if letter else rotated
            assert all(a != b for a, b in zip(line, line[1:]))
            glyphs.append(line)
        yield schedule(glyphs, [10, 10, 10], plain, 1, f"toy-{i:02}"), windows, move, plain, sites, reset


def exhaustive_toy(sheet, windows, target_move, keys, resets, n):
    """Decode each whole literal deck, with no chart or domain implementation."""
    glyphs = sheet.packet["ciphertext"]
    possible = {"A": set(), "B": set()}
    for move, sites in keys:
        # Rotation sets the unknown space site to zero without changing ciphertext.
        if sites[-1] and move != target_move:
            continue
        for reset in resets:
            plain = []
            for line in glyphs:
                deck, flags = reset, []
                for glyph in line:
                    if deck[sites[0]] == glyph:
                        value = 0
                    elif deck[sites[1]] == glyph:
                        value = 1
                    else:
                        break
                    flags.append(value)
                    deck = tuple(deck[(p + 1) % n] for p in move) if value else deck[1:] + deck[:1]
                else:
                    plain.append(flags)
                    continue
                break
            if len(plain) < len(glyphs) or any(plain[a][s:s + w] != plain[b][t:t + w]
                                               for a, s, b, t, w in windows):
                continue
            bits = "".join(str(plain[b[0]][t]) for t, b in sheet.nodes)
            if move == target_move:
                possible["A"].add(bits)
            if sites[-1] == 0:
                possible["B"].add(bits)
    return possible


def alternatives_toy(sheet, rng):
    truth = sheet.reference
    prefixes = {truth[:depth] for depth in range(len(truth) + 1)}
    for depth in range(1, 8):
        prefixes.update(format(i, f"0{depth}b") for i in range(1 << depth))
    for end in range(8, len(truth) + 1):
        for idx in {end - 1, rng.randrange(end), rng.randrange(end)}:
            prefixes.add(truth[:idx] + str(1 - int(truth[idx])) + truth[idx + 1:end])
    prefixes.add("1" * len(truth))
    return sorted(prefixes, key=lambda s: (len(s), s))


def oracle(builds, hazard, deadline):
    n, readers = 5, 2
    rng = Random(20281128)
    keys = toy_keys(n)
    resets = tuple(permutations(range(n)))
    totals, rows = Counter(), {}
    for sheet, windows, move, plain, sites, reset in toy_plants(n, keys, rng):
        if awake() >= deadline:
            raise TimeoutError("Toy oracle awake limit")
        assert physical_copy_chart(sheet.packet["ciphertext"], plain, move, sites, reset, windows)
        feasible = exhaustive_toy(sheet, windows, move, keys, resets, n)
        prefixes = alternatives_toy(sheet, rng)
        trials = [dict(bits=bits, parent="") for bits in prefixes]
        native = {}
        native["A"], _ = bank_probes(prepared(builds["toy_bt"]), sheet, move, hazard, trials, deadline)
        native["B"], _ = move_free_probes(prepared(builds["toy_sr"]), sheet, trials, deadline, n, readers)
        counts = Counter()
        for arm, supplied in (("A", move), ("B", None)):
            stats, chart, _ = tie_probes(sheet, windows, supplied,
                                         [(bits, (1 << n) - 1, False) for bits in prefixes],
                                         deadline, n, readers)
            assert chart and sheet.reference in feasible[arm]
            counts[f"{arm}_full_schedules"] = len(feasible[arm])
            extended = {plan[:k] for plan in feasible[arm] for k in range(len(plan) + 1)}
            for bits, base, tied in zip(prefixes, native[arm], stats, strict=True):
                truth = bits in extended
                assert base["reason"] != "cap" and tied["reason"] != "cap"
                if truth:
                    assert base["reason"] in ALIVE and tied["reason"] in ALIVE, (
                        sheet.source, arm, bits, base, tied)
                    counts[f"{arm}_possible_prefixes"] += 1
                if sheet.reference.startswith(bits):
                    counts[f"{arm}_true_prefixes"] += 1
                if tied["reason"] not in ALIVE:
                    assert not truth, (sheet.source, arm, bits, tied)
                    counts[f"{arm}_tie_rejected"] += 1
                    counts[f"{arm}_tie_{tied['reason']}"] += 1
                if base["reason"] not in ALIVE or tied["reason"] not in ALIVE:
                    assert not truth, (sheet.source, arm, bits, base, tied)
                    counts[f"{arm}_combined_rejected"] += 1
                if base["reason"] in ALIVE and tied["reason"] not in ALIVE:
                    counts[f"{arm}_tie_extra"] += 1
            counts[f"{arm}_key_candidates"] = len(resets) * sum(
                m == move if arm == "A" else s[-1] == 0 for m, s in keys)
        totals.update(counts)
        rows[sheet.source] = dict(queries_per_arm=len(prefixes), leading_space=plain[0][0] == 1,
                                 move_support=sum(i != p for i, p in enumerate(move)), **counts)
    return dict(seed=20281128, n=n, readers=readers, sheets=len(rows), counts=dict(totals), rows=rows)


def stage0():
    deadline = clock()
    cpu_start, child_start = process_time(), child_cpu()
    windows, sheets, inputs = load_sheets()
    builds = engines(deadline)
    prior = read(BANK / "PRIOR.json")["hazard"]
    checked = oracle(builds, prior, deadline)
    parity = 0
    for sheet, move, site in sheets.values():
        depths = [0, ceil(len(sheet.nodes) * .10), ceil(len(sheet.nodes) * .25), len(sheet.nodes)]
        trials = [dict(bits=sheet.reference[:k], parent="") for k in depths]
        base, _ = bank_probes(prepared(builds["bt"]), sheet, move, prior, trials, deadline)
        wider, _ = bank_probes(prepared(builds["width"]), sheet, move, prior, trials, deadline)
        assert [(b["mask"], b["phase"]) for b in base] == [(w["mask"], w["phase"]) for w in wider]
        assert all(r["reason"] == "survives" and r["mask"] & (1 << site) for r in base)
        parity += len(base)
        for row_move, mask in ((move, 1 << site), (None, 1)):
            probes = [(sheet.reference[:k], mask, False) for k in depths]
            truth, chart, _ = tie_probes(sheet, windows, row_move, probes, deadline)
            assert chart and all(r["reason"] == "survives" for r in truth), (sheet.source, row_move, truth)
    checkpoint("STAGE0", status="PASS", inputs=inputs, builds=builds, oracle=checked,
               native_width_parity=parity, practice_true_prefix_checks=2 * parity,
               controller_cpu_s=round(process_time() - cpu_start, 6),
               child_cpu_s=round(child_cpu() - child_start, 6))


def realign(sheet, windows, index):
    """Change alignments with coherent per-body shifts, preserving every overlap."""
    rng = Random(2028112800 + index)
    rows = sheet.packet["ciphertext"]
    bounds = [[-4, 4] for _ in rows]
    for a, s, b, t, length in windows:
        for body, start in ((a, s), (b, t)):
            bounds[body][0] = max(bounds[body][0], -start)
            bounds[body][1] = min(bounds[body][1], len(rows[body]) - start - length)
    for _ in range(100):
        shifts = [rng.randint(low, high) for low, high in bounds]
        if all(shifts[a] == shifts[b] for a, _, b, _, _ in windows):
            continue
        shifted = [[a, s + shifts[a], b, t + shifts[b], length] for a, s, b, t, length in windows]
        assert len(unique_pairs(shifted)) == len(unique_pairs(windows))
        return shifted, shifts
    raise ValueError("Could not realign windows")


def equality_profile(sheet, windows):
    """Join opening and copy bits, including those beyond the search stretch."""
    parent = {}

    def root(cell):
        trail = []
        while cell in parent:
            trail.append(cell)
            cell = parent[cell]
        for earlier in trail:
            parent[earlier] = cell
        return cell

    def connect(a, b):
        left, right = root(a), root(b)
        if left != right:
            parent[left] = right

    glyphs = sheet.packet["ciphertext"]
    for t, bodies in position_nodes(glyphs, list(map(len, glyphs))):
        for b in bodies[1:]:
            connect((bodies[0], t), (b, t))
    pairs = unique_pairs(windows)
    touched = set()
    for left, right in pairs:
        connect(left, right)
        touched.update((left, right))
    groups, eligible = [], []
    for depth, (t, bodies) in enumerate(sheet.nodes, 1):
        first_class = root((bodies[0], t))
        assert all(root((b, t)) == first_class for b in bodies)
        groups.append(first_class)
        if any((b, t) in touched for b in bodies):
            eligible.append(depth)

    repeat = next((i + 1 for i, value in enumerate(groups) if value in groups[:i]), None)
    details = dict(first_touch_depth=eligible[0] if eligible else None,
                   first_checkable_depth=repeat, total_nodes=len(groups),
                   stretch_pairs_touching=sum(any(t < sheet.ends[b] for b, t in pair) for pair in pairs),
                   stretch_pairs_both=sum(all(t < sheet.ends[b] for b, t in pair) for pair in pairs))
    return groups, details


def t1_refuted(groups, bits):
    assigned = {}
    for group, bit in zip(groups, bits):
        if assigned.setdefault(group, bit) != bit:
            return True
    return False


def case_plan(sheet, windows, hazard, index):
    shifted, shifts = realign(sheet, windows, index)
    groups, onset = equality_profile(sheet, windows)
    sham_groups, sham_onset = equality_profile(sheet, shifted)
    trials = []
    for cut in CUTS:
        trials.extend(trial for trial in alternatives(sheet.source, sheet, cut, hazard)
                      if trial["kind"] in ("truth", "block"))
    first = onset["first_checkable_depth"]
    if first is not None:
        prefix = sheet.reference[:first - 1]
        flipped = prefix + str(1 - int(sheet.reference[first - 1]))
        assert not t1_refuted(groups, prefix) and t1_refuted(groups, flipped)
        onset["first_wrong_decision"] = dict(depth=first, clock_0=sheet.nodes[first - 1][0],
                                             tied_earlier_depth=groups.index(groups[first - 1]) + 1)
        trials.append(dict(cut=None, kind="onset", bits=flipped, parent=prefix))
    for trial in trials:
        trial["real_T1"] = t1_refuted(groups, trial["bits"])
        trial["realigned_T1"] = t1_refuted(sham_groups, trial["bits"])
    return dict(shifted=shifted, shifts=shifts, onset=onset, realigned_onset=sham_onset, trials=trials)


def freeze():
    deadline = clock()
    intake = read(OUT / "STAGE0.json")
    assert intake["status"] == "PASS"
    builds = intake["builds"]
    for spec in builds.values():
        prepared(spec)
    _, sheets, inputs = load_sheets()
    assert inputs == intake["inputs"]
    prior = BANK / "PRIOR.json"
    hazard = read(prior)["hazard"]
    ties = read(PRICE / "TIES.json")["trim_windows"]
    plan = {tag: case_plan(sheets[tag][0], ties, hazard, i) for i, tag in enumerate(TAGS)}
    assert all(len(p["trials"]) in (26 * len(CUTS), 26 * len(CUTS) + 1) for p in plan.values())
    assert awake() < deadline
    path = WORK / "PILOT_PLAN.json"
    if (OUT / "FREEZE.json").exists():
        raise FileExistsError("Step 2028 gate is already frozen")
    write(path, plan)
    checkpoint(
        "FREEZE", status="FROZEN", case_plan=pin(path), bank_prior=pin(prior), hazard=hazard,
        scripts=[pin(SCRIPTS / source) for source in ("wt2028_run.py", "wt2028_ties.cpp",
                   "sr2025_pilot.py", "sr2025_run.py", "bt2021_run.py", "bt2021_inputs.py")],
        builds={name: builds[name] for name in ("bt", "sr", "tie")}, inputs=inputs,
        primary_cut_percent=PRIMARY, diagnostic_cut_percent=CUTS, wrong_per_case_and_cut=25,
        depth="Ceiling of the percentage of clock-ordered shared opening nodes. Same retained cut per sheet.",
        sampling="Step 2025 weighted exponential race. Fix true parent. Select first 25 distinct wrong "
                 "eight-bit continuations, plus the true continuation. Freeze exact requests as a packet.",
        arms=dict(A="bt2021 bank and phase, supplied Separator16 move; intersect its available space "
                    "sites with the shared chart probe",
                  B="sr2025 root, move withheld with legal support 2 to 35; independent joint chart "
                    "and reader propagation in coordinates with the space reader at zero"),
        variants=dict(baseline="Identical native queries and parents, with no window ties.",
                      real="T1 with transitive equality closure and T2 with a shared transitive chart, "
                           "common reader bank and reversible actions. Keep unresolved probes.",
                      realigned="Same windows and unique pair count, random coherent shifts in [-4,4] "
                                "per body within legal extents. Shifts chosen without glyph values or "
                                "answers. Static chart failures and rejection of truth are reported.",
                      augmented_no_ties="Run the chart propagator with zero windows on baseline survivors "
                                        "where real rejects. This measures ordinary bank/path strengthening "
                                        "on the actual gains, and adds no gate condition."),
        gate=dict(qualifying_sheets=6, out_of=8, rejection_percent=90, depth_percent=25,
                  all_real_truths_survive=True, max_check_cpu_s=CAP,
                  score="A cutoff counts only proved rejection under the per-check budget. A real "
                        "arm must qualify on six sheets and retain truth at all cuts. The control must "
                        "not account for its improvement: a truth-preserving realignment reaching at "
                        "least the real rate on six qualifying sheets would veto it. Raw sham "
                        "rejections that also reject truth supply no qualifying improvement.",
                  stage2="Only passing arms. Four new 2 EN/2 FI legal practice sheets; size 2–35; "
                         "one FI leading space. Reveal flags through the fifth shared space node. "
                         "At most 1,200 CPU seconds per case, truth among at most 64 complete "
                         "survivors on >=3/4. Arm A continues to the supplied-move mf2023 deck and "
                         "co2000-v1 reader, >=98% on >=3/4; B stops at schedules. "
                         "W4, ciphertext shuffle and wrong-window controls require 0/3."))


def combined(base, tie):
    if base["reason"] == "cap" or tie["reason"] == "cap" or base["cpu_s"] + tie["cpu_s"] >= CAP:
        return dict(reason="cap", cpu_s=base["cpu_s"] + tie["cpu_s"])
    return dict(reason=base["reason"] if base["reason"] != "survives" else tie["reason"],
                cpu_s=base["cpu_s"] + tie["cpu_s"])


def variants(arm, sheet, move, windows, plan, native, deadline):
    trials = plan["trials"]
    queued = [i for i, row in enumerate(native) if row["reason"] == "survives"]
    masks = [row["mask"] if arm == "A" else 1 for row in native]
    cap = max(0, CAP - max((native[i]["cpu_s"] for i in queued), default=0))
    stats, cpu = {}, {}
    for variant, charts in (("real", windows), ("realigned", plan["shifted"])):
        label = WORK / f"{sheet.source}-{arm}-{variant}"
        rows, valid, used = tie_probes(sheet, charts, move, [(trials[i]["bits"], masks[i], False)
                                       for i in queued], deadline, retain=label, cap=cap)
        if variant == "real":
            assert valid
        values = [dict(reason="survives", cpu_s=0) for _ in native]
        for i, row in zip(queued, rows, strict=True):
            values[i] = row
        stats[variant] = [combined(base, tie) for base, tie in zip(native, values, strict=True)]
        cpu[variant] = dict(child_cpu_s=used, static_chart_injective=valid, probed=len(queued))
    audit_ids = [i for i in queued if stats["real"][i]["reason"] not in ALIVE]
    augmented, _, audit_cpu = tie_probes(
        sheet, [], move, [(trials[i]["bits"], masks[i], False) for i in audit_ids],
        deadline, retain=WORK / f"{sheet.source}-{arm}-no-window-audit", cap=cap)
    cpu["no_window_audit"] = dict(child_cpu_s=audit_cpu, probed=len(audit_ids))
    stats["baseline"] = native
    stats["real_T1_only"] = [combined(base, dict(reason="T1" if trial["real_T1"] else "survives", cpu_s=0))
                             for base, trial in zip(native, trials, strict=True)]
    stats["realigned_T1_only"] = [
        combined(base, dict(reason="T1" if trial["realigned_T1"] else "survives", cpu_s=0))
        for base, trial in zip(native, trials, strict=True)]
    stats["no_window_audit"] = {i: combined(native[i], result)
                                for i, result in zip(audit_ids, augmented, strict=True)}
    return stats, cpu


def summary(rows):
    times = [r["cpu_s"] for r in rows]
    return dict(rejected=sum(r["reason"] not in ALIVE for r in rows),
                attempts=len(rows), reasons=dict(Counter(r["reason"] for r in rows)),
                capped=sum(r["reason"] == "cap" for r in rows), cpu_s=round(sum(times), 6),
                median_cpu_s=round(median(times), 6), max_cpu_s=round(max(times), 6))


def case_summary(trials, stats):
    cuts = {}
    first_gain = None
    for cut, block in groupby(range(len(trials)), lambda i: trials[i]["cut"]):
        ids = list(block)
        if cut is None:
            i, = ids
            cuts["onset_witness"] = {key: rows[i] for key, rows in stats.items() if i in rows
                                     or isinstance(rows, list)}
            continue
        truth, *wrong = ids
        assert len(wrong) == 25 and trials[truth]["kind"] == "truth"
        assert all(trials[i]["kind"] == "block" for i in wrong)
        entry = {key: dict(summary([rows[i] for i in wrong]), truth=rows[truth]["reason"],
                           truth_cpu_s=rows[truth]["cpu_s"])
                 for key, rows in stats.items() if key != "no_window_audit"}
        audit = stats["no_window_audit"]
        extra = [i for i in wrong if i in audit]
        entry["audited_gain"] = dict(gain=len(extra),
                                     also_rejected_without_windows=sum(audit[i]["reason"] not in ALIVE
                                                                       for i in extra),
                                     without_windows_capped=sum(audit[i]["reason"] == "cap" for i in extra))
        entry["depth"] = len(trials[truth]["bits"])
        if extra and first_gain is None:
            first_gain = dict(cut_percent=cut, depth=entry["depth"], additional_rejections=len(extra),
                              audited_gain=entry["audited_gain"])
        cuts[str(cut)] = entry
    return dict(cuts=cuts, first_sampled_gain=first_gain)


def stage1():
    deadline = clock()
    cpu_start, child_start = process_time(), child_cpu()
    frozen = read(OUT / "FREEZE.json")
    assert frozen["status"] == "FROZEN"
    for spec in (*frozen["scripts"], *frozen["builds"].values(), frozen["bank_prior"]):
        prepared(spec)
    plan = read(prepared(frozen["case_plan"]))
    windows, sheets, inputs = load_sheets()
    assert inputs == frozen["inputs"]
    hazard = frozen["hazard"]
    checkpoint("STAGE1_START", status="RUNNING", gate=pin(OUT / "FREEZE.json"))
    cases = {}
    for tag in TAGS:
        if awake() >= deadline:
            raise TimeoutError("Pilot awake cap")
        sheet, move, _ = sheets[tag]
        planned = plan[tag]
        data = dict(onset=planned["onset"], realigned_onset=planned["realigned_onset"],
                    realignment_shifts=planned["shifts"], arms={})
        for arm, given in (("A", move), ("B", None)):
            path = WORK / f"{tag}-{arm}-baseline"
            if arm == "A":
                native, used = bank_probes(prepared(frozen["builds"]["bt"]), sheet, move, hazard,
                                           planned["trials"], deadline, path)
            else:
                native, used = move_free_probes(prepared(frozen["builds"]["sr"]), sheet,
                                                planned["trials"], deadline, retain=path)
            stats, process = variants(arm, sheet, given, windows, planned, native, deadline)
            reply = case_summary(planned["trials"], stats)
            output = WORK / f"{tag}-{arm}-paired.json"
            write(output, stats)
            data["arms"][arm] = dict(reply, child_cpu_s=dict(baseline=used, **process), detail=pin(output))
        cases[tag] = data
        write(WORK / f"{tag}-checkpoint.json", data)
        print(tag, [f"{arm} {row['cuts']['25']['real']['rejected']}/25" for arm, row in data["arms"].items()],
              flush=True)

    gate, pooled = {}, {}
    for arm in ("A", "B"):
        rows = [case["arms"][arm]["cuts"] for case in cases.values()]
        good = [tag for tag, row in zip(cases, rows, strict=True)
                if row["25"]["real"]["rejected"] >= 23 and not row["25"]["real"]["capped"]]
        real_truth = sum(row[str(c)]["real"]["truth"] == "survives" for row in rows for c in CUTS)
        sham_truth = sum(row[str(c)]["realigned"]["truth"] == "survives" for row in rows for c in CUTS)
        counter = [tag for tag, row in zip(cases, rows, strict=True) if tag in good
                   and row["25"]["realigned"]["truth"] == "survives"
                   and row["25"]["realigned"]["rejected"] >= row["25"]["real"]["rejected"]]
        times = [max(row[str(c)]["real"]["max_cpu_s"], row[str(c)]["real"]["truth_cpu_s"])
                 for row in rows for c in CUTS]
        gate[arm] = dict(qualifying=good, truth_checks=real_truth, truth_attempts=len(rows) * len(CUTS),
                         realigned_truth_checks=sham_truth, comparable_realigned=counter,
                         max_cpu_s=max(times), pass_gate=len(good) >= 6 and len(counter) < 6
                         and real_truth == len(rows) * len(CUTS) and max(times) <= CAP)
        pooled[arm] = {str(c): {key: sum(row[str(c)][key]["rejected"] for row in rows)
                               for key in ("baseline", "real", "realigned", "real_T1_only",
                                           "realigned_T1_only")} for c in CUTS}
    passed = [arm for arm in gate if gate[arm]["pass_gate"]]
    checkpoint("STAGE1", status="PASS" if passed else "FAIL_GATE", passing_arms=passed, gate=gate,
               pooled_rejections_per_200=pooled, cases=cases,
               controller_cpu_s=round(process_time() - cpu_start, 6),
               child_cpu_s=round(child_cpu() - child_start, 6))
    if not passed:
        checkpoint("STAGE2", status="SKIPPED_GATE", passing_arms=[], sheets_drawn=0,
                   schedules=0, deck_searches=0, reader_runs=0, controls_run=0, cpu_s=0,
                   reason="No arm cleared the frozen 6-of-8 quarter-depth gate.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("0", "freeze", "1"))
    args = parser.parse_args()
    {"0": stage0, "freeze": lambda: freeze(), "1": lambda: stage1()}[args.stage]()

"""FIXEDGLYPH: exact fixed-card checks for the Noita Eye puzzle."""

import argparse
import ast
from collections import Counter
import collections
import csv
from datetime import datetime, timezone
from functools import cache
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import random
import re
import time
import unicodedata


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results/fixedglyph_1494_20261120"
GENERATED = RESULTS / "generated"
GEOMETRY_PATH = ROOT / "results/eyegeom_1279_20261110/EYE_GEOMETRY.json"
SOURCES_PATH = ROOT / "results/eyegeom_1279_20261110/SOURCES.json"
CONTRACT_PATH = ROOT / "results/editcells_1267_20261110/REPAIRED_CONTRACT.json"
ORBITS_PATH = ROOT / "results/orbits_1337_20261116/PROTOCOL.json"
EYE_PATH = ROOT / "data/derived/messages.json"
L = [98, 102, 117, 101, 136, 123, 118, 119, 113]
N, A = 83, 27
READERS = list(range(0, 81, 3))
NODES = [(2, [(0, 1, 2), (3, 4, 5, 6, 7, 8)]),
         (5, [(3,), (4, 6, 7, 8), (5,)]),
         (9, [(4,), (6, 7, 8)]), (20, [(6,), (7,), (8,)]),
         (24, [(0,), (1,), (2,)])]
BODY_KEYS = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
TARGETS = (28, 35)
LAWS = ("free", "W4-no-advance")
N_PILOT = 40
SEED_BASE = 1494000000000
LIMIT = 9000


def read(path):
    return json.loads(path.read_text())


def save(name, data):
    path = RESULTS / name
    path.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")


def pin(path):
    body = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)), bytes=len(body),
                sha256=hashlib.sha256(body).hexdigest())


def clock(stage, **details):
    path = RESULTS / "CLOCK.jsonl"
    with path.open() as file:
        origin = json.loads(next(file))
    now = datetime.now(timezone.utc)
    awake = time.monotonic() - origin["monotonic_start"]
    if awake < 0 or awake >= LIMIT:
        raise RuntimeError(f"Awake clock {awake:.3f}s outside task budget")
    row = dict(stage=stage, utc=now.isoformat(), charged_awake_seconds=round(awake, 3), **details)
    with path.open("a") as file:
        file.write(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)


def load_definitions(path, names, namespace):
    """Load the frozen predecessor functions without its top-level writes."""
    tree = ast.parse(path.read_text(), filename=str(path))
    wanted = [node for node in tree.body
              if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names]
    assert {node.name for node in wanted} == set(names)
    exec(compile(ast.Module(body=wanted, type_ignores=[]), str(path), "exec"), namespace)


@cache
def geometry():
    return read(GEOMETRY_PATH)


@cache
def contracts():
    data = read(CONTRACT_PATH)["selections"]
    window_keys = ("id", "i", "s", "j", "t", "n")
    for name, geometry_name in (("S3", "S3"), ("U", "U_separate_count_only")):
        branch, source = data[name], geometry()[geometry_name]
        canonical = lambda windows: sorted(tuple(w[key] for key in window_keys) for w in windows)
        assert canonical(branch["original_windows"]) == canonical(source["windows"])
        assert branch["background"] == source["fixed_background"]
        assert branch["best_edit_cells"] == source["edit_cells"]
    return data


def predecessor():
    defs = dict(globals(), geometry=geometry, R=SOURCES_PATH.parent)
    load_definitions(ROOT / "scripts/eg1279_common.py", ("Union", "partition", "inverse"), defs)
    path = ROOT / "scripts/eg1279_priors.py"
    exec(compile(path.read_text(), str(path), "exec"), defs)
    defs["PAIRS"] = [(i, j, defs["opening"](i, j))
                     for i, j in itertools.combinations(range(9), 2)]
    load_definitions(ROOT / "scripts/eg1279_generator.py", ("corpora", "tree_source", "source"), defs)
    load_definitions(ROOT / "scripts/ob1337_orbits.py",
                     ("simulate", "physical_check", "verify_arrows"), defs)
    return defs


def edges(branch):
    """Yield (parent ID, offset, left, right) once per retained window offset."""
    holes = set(map(tuple, branch["best_edit_cells"]))
    for window in branch["original_windows"]:
        for offset in range(window["n"]):
            left = (window["i"], window["s"] + offset)
            right = (window["j"], window["t"] + offset)
            if left not in holes and right not in holes:
                yield window["id"], offset, left, right


def cells_for(edges):
    return {cell for _, _, left, right in edges for cell in (left, right)}


def value_at(ciphertext, cell):
    return ciphertext[cell[0]][cell[1]]


def public_positions():
    messages = read(EYE_PATH)["messages"]
    ciphertext = [messages[name]["values"][1:] for name in BODY_KEYS]
    assert list(map(len, ciphertext)) == L
    assert set(itertools.chain.from_iterable(ciphertext)) == set(range(N))
    return ciphertext


def target_exposure():
    """Count window exposure only. Do not load the arrow lists into the checker."""
    ciphertext = public_positions()
    counts = {}
    for name, branch in contracts().items():
        comparisons = list(edges(branch))
        cells = cells_for(comparisons)
        distinct = Counter(value_at(ciphertext, cell) for cell in cells)
        endpoints = Counter(value_at(ciphertext, cell) for _, _, left, right in comparisons
                            for cell in (left, right))
        nominal_cells = cells_for(edges(dict(branch, best_edit_cells=[])))
        nominal = Counter(value_at(ciphertext, cell) for cell in nominal_cells)
        counts[name] = dict(retained_offsets=len(comparisons), distinct_window_cells=len(cells),
                            targets=[dict(glyph=glyph, window_cells=distinct[glyph],
                                          endpoint_hits=endpoints[glyph],
                                          nominal_window_cells=nominal[glyph])
                                     for glyph in TARGETS])
    return counts


def check(ciphertext, branch, runs, openings, alphabet=range(N)):
    comparisons = list(edges(branch))
    total = Counter(itertools.chain.from_iterable(ciphertext))
    window_cells = Counter(value_at(ciphertext, cell) for cell in cells_for(comparisons))
    aligned, misaligned, background, opening_bad, split_bad = (Counter() for _ in range(5))
    witnesses = collections.defaultdict(list)
    for window, offset, left, right in comparisons:
        x, y = value_at(ciphertext, left), value_at(ciphertext, right)
        if x == y:
            aligned[x] += 1
        else:
            misaligned.update((x, y))
            for glyph in (x, y):
                witnesses[glyph].append((window, offset, left, right, x, y))
    for left, right in branch["background"]:
        x, y = value_at(ciphertext, left), value_at(ciphertext, right)
        if x != y:
            background.update((x, y))
    for i, j, length in openings:
        for x, y in zip(ciphertext[i][:length], ciphertext[j][:length]):
            if x != y:
                opening_bad.update((x, y))
        x, y = ciphertext[i][length], ciphertext[j][length]
        if x == y:
            split_bad[x] += 1
    doubles = Counter(x for row in ciphertext for x, y in zip(row, row[1:]) if x == y)
    incoming, outgoing = (collections.defaultdict(Counter) for _ in range(2))
    self_arrows = Counter()
    for run in runs:
        for x, y in run["arrows"]:
            if x == y:
                self_arrows[x] += 1
            else:
                outgoing[x][y] += 1
                incoming[y][x] += 1
    rows = []
    for glyph in alphabet:
        fails = any((misaligned[glyph], background[glyph], opening_bad[glyph],
                     split_bad[glyph], doubles[glyph], incoming[glyph], outgoing[glyph]))
        rows.append(dict(glyph=glyph, total=total[glyph], window_cells=window_cells[glyph],
                         window_endpoint_hits=2 * aligned[glyph] + misaligned[glyph],
                         aligned_offsets=aligned[glyph], misaligned_offsets=misaligned[glyph],
                         misalignment_witnesses=witnesses[glyph], background_conflicts=background[glyph],
                         opening_conflicts=opening_bad[glyph], opening_split_conflicts=split_bad[glyph],
                         adjacent_equalities=doubles[glyph], self_arrows=self_arrows[glyph],
                         incoming=dict(incoming[glyph]), outgoing=dict(outgoing[glyph]),
                         passes=not fails))
    return rows


def mask(ciphertext, glyph):
    return [[index for index, value in enumerate(row) if value == glyph] for row in ciphertext]


def free_moves(rng, clamped):
    active = [site for site in range(N) if site not in clamped]
    moves = []
    for reader in READERS:
        while True:
            image = rng.sample(active, len(active))
            move = list(range(N))
            for x, y in zip(active, image):
                move[x] = y
            if reader in clamped or all(move[r] != reader for r in READERS):
                moves.append(move)
                break
    return moves


def width_four_moves(rng, clamped):
    """Cover nonreaders by design. Each unpinned reader is moved in its own row."""
    nonreaders = rng.sample(sorted(set(range(N)) - set(READERS)), N - A)
    labels = rng.sample(range(A), A)
    supports = [[] for _ in READERS]
    for index, site in enumerate(nonreaders):
        supports[labels[index % A]].append(site)
    moves = []
    for reader, support in zip(READERS, supports):
        if reader not in clamped:
            support.append(reader)
        support.extend(rng.sample([s for s in nonreaders if s not in support], 4 - len(support)))
        move = list(range(N))
        image = support[:]
        while any(x == y for x, y in zip(support, image)):
            rng.shuffle(image)
        for x, y in zip(support, image):
            move[x] = y
        moves.append(move)
    return moves


def key_for(law, text, seed, fixed):
    rng = random.Random(seed)
    present = set(itertools.chain.from_iterable(text))
    repeated = {a for row in text for a, b in zip(row, row[1:]) if a == b}
    chosen = rng.sample(sorted(present - repeated), 2) if fixed else []
    clamped = {READERS[a] for a in chosen}
    sampler = free_moves if law == "free" else width_four_moves
    deck = rng.sample(range(N), N)
    moves = sampler(rng, clamped)
    assert all(set(move) == set(range(N)) for move in moves)
    assert {site for site in range(N) if all(move[site] == site for move in moves)} == clamped
    for a, move in enumerate(moves):
        assert all(move[reader] != READERS[a] or (a in chosen and reader == READERS[a])
                   for reader in READERS)
        if law == "W4-no-advance":
            assert sum(site != image for site, image in enumerate(move)) == 4
    return deck, moves, {deck[READERS[a]]: a for a in chosen}


def source_for(pre, corpora, index, seed, branch_name):
    language = ("en", "fi")[index % 2]
    book_index = index // 2 % 2
    book, corpus = corpora[language][book_index]
    if branch_name == "S3":
        text, provenance = pre["source"](corpus, seed, "T")
    else:
        # U shares the 1337 tree and simultaneous projection. Two U edit
        # endpoints directly face each other, so require distinct replacements.
        text, draws = pre["tree_source"](corpus, seed, "T")
        source = geometry()["U_separate_count_only"]
        branch = contracts()["U"]
        ties = source["fixed_background"] + [
            [list(left), list(right)] for _, _, left, right in edges(dict(branch, best_edit_cells=[]))
        ]
        for group in pre["partition"](L, ties):
            b, t = group[0]
            letter = text[b][t]
            for i, j in group:
                text[i][j] = letter
        rng = random.Random(seed + 3 * 10**12)
        used = set()
        changes = []
        for b, t in source["edit_cells"]:
            old = text[b][t]
            letter = rng.choice(sorted(set(range(A)) - {old} - used))
            used.add(letter)
            text[b][t] = letter
            changes.append(dict(body=b, position=t, before=old, after=letter))
        provenance = dict(prose_draw_offsets=draws, changes=changes)
    return text, dict(language=language, book=book, book_index=book_index,
                      seed=seed, **provenance)


def plant(pre, text, law, seed, fixed, branch_name):
    deck, moves, planted = key_for(law, text, seed, fixed)
    ciphertext, states = pre["simulate"](text, deck, moves)
    pre["physical_check"](text, deck, moves, ciphertext)
    assert all(pre["lcp"](ciphertext[i], ciphertext[j]) == length
               for i, j, length in pre["PAIRS"])
    assert all(x != y for row in ciphertext for x, y in zip(row, row[1:]))
    branch = contracts()[branch_name]
    checked = pre["independent"](ciphertext, branch["original_windows"],
                                 branch["background"], branch["best_edit_cells"], detail=True, n=N)
    assert checked["survives"]
    arrow_count = pre["verify_arrows"](checked["runs"], states)
    rows = check(ciphertext, branch, checked["runs"], pre["PAIRS"])
    for glyph, letter in planted.items():
        compatible_letters = [a for a in range(A) if mask(text, a) == mask(ciphertext, glyph)]
        assert compatible_letters == [letter]
    for row in rows:
        glyph = row["glyph"]
        direct = [(value_at(ciphertext, left) == glyph, value_at(ciphertext, right) == glyph)
                  for _, _, left, right in edges(branch)]
        assert row["aligned_offsets"] == sum(x and y for x, y in direct)
        assert row["misaligned_offsets"] == sum(x != y for x, y in direct)
        # With these true source equalities, the ORBITS closure cannot join
        # components that separate in the direct source-arrow union.
        assert bool(row["misaligned_offsets"] or row["background_conflicts"]) == bool(
            row["incoming"] or row["outgoing"])
    return rows, planted, arrow_count, (ciphertext, deck, moves)


def freeze():
    clock("freeze_before")
    paths = [
        ROOT / "scripts/fx1494_fixedglyph.py", ROOT / "scripts/ob1337_orbits.py",
        ROOT / "scripts/eg1279_common.py", ROOT / "scripts/eg1279_priors.py",
        ROOT / "scripts/eg1279_generator.py", GEOMETRY_PATH, SOURCES_PATH, CONTRACT_PATH, ORBITS_PATH,
    ]
    paths.extend(ROOT / item["body"]["path"] for item in read(SOURCES_PATH)["books"])
    historical = {item["path"]: item for item in read(ORBITS_PATH)["inputs"]}
    saved = []
    for path in paths:
        item = pin(path)
        if item["path"] in historical:
            assert item == historical[item["path"]], item["path"]
        saved.append(item)
    assert not (RESULTS / "PROTOCOL.json").exists()
    save("PROTOCOL.json", dict(
        inputs=saved, public_eye_input=str(EYE_PATH.relative_to(ROOT)), before_controls_and_eye_counts=True,
        workers=1, budget_awake_seconds=LIMIT, source="1337/1279 T(q=.75), paired sources",
        counts_per_law_fixed_status=40, n_development=8,
        seeds="1494000000000 + cohort(0/10000/20000) + case for source; source + 1000 + 100*law + 500*fixed for key",
        source_cohorts="0 correctness, 10000 S3 pilot, 20000 conditional U controls",
        layout="Alternating EN/FI, alternating two books per language, readers 3a",
        fixed_plant="Two uniformly chosen observed letters with no adjacent source repeats; no packet rejection",
        free="Uniform bijection on active sites, conditioned on feasible universal no-double rows",
        width4="Complete no-advance move has support exactly four; nonreader support coverage is constructive",
        scope="Use selected repaired S3 and U separately. Exclude offsets incident on branch edits. No window redetection.",
        window_count="Distinct retained (message, clock) cells primary; pair incidences and nominal counts descriptive",
        stage1_eye_access="Count only for 28/35 inside both branches before Stage 1; no candidate scoring",
        stage1_gate=(
            "Primary S3: both true fixed cards pass in at least 19/20 cases per law and language. "
            "Each target exact retained window count must occur in at least 20 distinct no-fixed packets "
            "across laws (target observed), with <=10% false-pass among matching observed glyphs pooled "
            "and within both laws. Count 0 has no retained-window positive evidence and stops."
        ),
        null_rates="Uniform glyph and unordered pair within packet; show all 83 and observed-only. Report exact-count rates by law and pooled.",
        stage2="If GO, calibrate U from the 1337 tree with U projection. Use saved ORBITS chart runs, independently replay, and report branch-conditional exact verdicts. Stage 3 candidates require passing both branches.",
        inference="An exact contradiction is conditional on the relevant retained source premises. A pass alone cannot prove a card is fixed. Selection of 28/35 was based on S3 isolation.",
    ))
    clock("freeze_complete")


def verify_pins():
    for item in read(RESULTS / "PROTOCOL.json")["inputs"]:
        assert pin(ROOT / item["path"]) == item, item["path"]


def stage0():
    clock("stage0_before")
    verify_pins()
    pre = predecessor()
    corpora = pre["corpora"](SOURCES_PATH)
    # An aligned self-arrow, an offset mismatch, an incoming-only nonself
    # arrow, an outgoing-only nonself arrow, and a zero-window glyph.
    miniature = dict(original_windows=[dict(id=0, i=0, j=1, s=1, t=1, n=2),
                                      dict(id=1, i=0, j=1, s=0, t=0, n=1)],
                     best_edit_cells=[[0, 0]], background=[])
    rows = check([[0, 1, 2, 5], [0, 1, 3, 5]], miniature,
                 [dict(arrows=[(1, 1), (2, 3), (4, 6)])], [(0, 1, 2)], range(7))
    assert rows[0]["passes"] and rows[0]["window_cells"] == 0
    assert rows[1]["passes"] and (rows[1]["aligned_offsets"], rows[1]["window_cells"]) == (1, 2)
    assert rows[2]["outgoing"] == {3: 1} and rows[2]["misalignment_witnesses"][0][:2] == (0, 1)
    assert rows[3]["incoming"] == {2: 1} and rows[3]["misaligned_offsets"] == 1
    assert not any(rows[g]["passes"] for g in (2, 3, 4, 6))
    assert rows[6]["incoming"] == {4: 1} and rows[6]["window_cells"] == 0
    records = []
    for law_index, law in enumerate(LAWS):
        for index in range(4):
            seed = SEED_BASE + index
            text, source = source_for(pre, corpora, index, seed, "S3")
            key_seed = seed + 1500 + 100 * law_index
            rows, planted, arrows, _ = plant(pre, text, law, key_seed, True, "S3")
            assert all(rows[glyph]["passes"] for glyph in planted)
            records.append(dict(law=law, source=source, key_seed=key_seed, fixed=planted,
                                positive_masks_exact=len(planted), arrows_checked=arrows,
                                roundtrip_characters=sum(L)))
    save("STAGE0.json", dict(passed=True, hand_checked_glyphs=7, controls=records))
    clock("stage0_complete", known_key_roundtrips=len(records))


def rate(numerator, denominator):
    return dict(numerator=numerator, denominator=denominator,
                fraction=numerator / denominator if denominator else None)


def arm_statistics(packets, match_counts):
    ordinary = lambda packet: [row for row in packet["rows"] if row["glyph"] not in packet["planted"]]
    passed_rows = [len([r for r in ordinary(p) if r["passes"]]) for p in packets]
    eligible_rows = [len(ordinary(p)) for p in packets]
    passed_observed = [sum(r["passes"] and r["total"] > 0 for r in ordinary(p)) for p in packets]
    eligible_observed = [sum(r["total"] > 0 for r in ordinary(p)) for p in packets]
    matches = {}
    for count in sorted(set(match_counts)):
        eligible = [[r for r in ordinary(p) if r["window_cells"] == count and r["total"] > 0]
                    for p in packets]
        totals = list(map(len, eligible))
        passed = [sum(r["passes"] for r in rows) for rows in eligible]
        matches[count] = dict(glyph=rate(sum(passed), sum(totals)),
                              pair=rate(sum(math.comb(n, 2) for n in passed),
                                        sum(math.comb(n, 2) for n in totals)),
                              packets_with_match=sum(n > 0 for n in totals),
                              packets_with_any_false_pass=rate(sum(n > 0 for n in passed),
                                                                 sum(n > 0 for n in totals)))
    detections = [sum(p["rows"][g]["passes"] for g in p["planted"]) for p in packets if p["planted"]]
    return dict(packets=len(packets), detected_glyphs=rate(sum(detections), 2 * len(detections)),
                detected_pairs=rate(detections.count(2), len(detections)),
                false_glyph=rate(sum(passed_rows), sum(eligible_rows)),
                false_pair=rate(sum(math.comb(n, 2) for n in passed_rows),
                                sum(math.comb(n, 2) for n in eligible_rows)),
                false_observed_glyph=rate(sum(passed_observed), sum(eligible_observed)),
                false_observed_pair=rate(sum(math.comb(n, 2) for n in passed_observed),
                                         sum(math.comb(n, 2) for n in eligible_observed)),
                packets_with_two_or_more_false=rate(sum(n >= 2 for n in passed_observed), len(packets)),
                matched=matches)


def pilot(branch_name, cohort, statuses, exposures):
    pre = predecessor()
    corpora = pre["corpora"](SOURCES_PATH)
    match_counts = [row["window_cells"] for row in exposures[branch_name]["targets"]]
    packets = []
    manifest = []
    file_path = GENERATED / f"{branch_name}_plants.jsonl"
    with file_path.open("w") as raw:
        for law_index, law in enumerate(LAWS):
            for fixed in statuses:
                clock("pilot_arm_before", branch=branch_name, law=law, fixed=fixed)
                for index in range(N_PILOT):
                    seed = SEED_BASE + cohort + index
                    text, source = source_for(pre, corpora, index, seed, branch_name)
                    key_seed = seed + 1000 + 100 * law_index + 500 * fixed
                    rows, planted, arrows, payload = plant(pre, text, law, key_seed, fixed, branch_name)
                    packet = dict(law=law, fixed=fixed, index=index, rows=rows, planted=planted,
                                  source=source, key_seed=key_seed, arrows=arrows)
                    packets.append(packet)
                    ciphertext, deck, moves = payload
                    raw.write(json.dumps(dict(packet, ciphertext=ciphertext, deck=deck, moves=moves,
                                              plaintext=text), separators=(",", ":")) + "\n")
                clock("pilot_arm_complete", branch=branch_name, law=law, fixed=fixed)
    manifest.append(pin(file_path))
    arms = {}
    for law in LAWS:
        arms[law] = {}
        for fixed in statuses:
            group = [p for p in packets if p["law"] == law and p["fixed"] == fixed]
            name = "fixed2" if fixed else "no_fixed"
            arms[law][name] = arm_statistics(group, match_counts)
            arms[law][name]["by_language"] = {
                language: arm_statistics([p for p in group if p["source"]["language"] == language],
                                         match_counts)
                for language in ("en", "fi")
            }
    controls = [p for p in packets if not p["fixed"]]
    return dict(arms=arms, pooled_no_fixed=arm_statistics(controls, match_counts),
                pooled_fixed=arm_statistics([p for p in packets if p["fixed"]], match_counts),
                roundtrips=len(packets), roundtrip_characters=len(packets) * sum(L),
                arrows_verified=sum(p["arrows"] for p in packets), generated=manifest)


def stage1():
    clock("stage1_before")
    verify_pins()
    assert read(RESULTS / "STAGE0.json")["passed"]
    exposures = target_exposure()
    save("TARGET_EXPOSURE.json", exposures)
    clock("window_exposure_checkpoint", counts=exposures)
    stats = pilot("S3", 10000, (True, False), exposures)
    detection_ok = all(
        stats["arms"][law]["fixed2"]["by_language"][lang]["detected_pairs"]["numerator"] >= 19
        for law in LAWS for lang in ("en", "fi")
    )
    targets = []
    for row in exposures["S3"]["targets"]:
        count = row["window_cells"]
        pooled = stats["pooled_no_fixed"]["matched"][count]
        by_law = {law: stats["arms"][law]["no_fixed"]["matched"][count] for law in LAWS}
        covered = count > 0 and pooled["packets_with_match"] >= 20
        false_ok = all(item["glyph"]["fraction"] is not None and item["glyph"]["fraction"] <= 0.10
                       for item in [pooled, *by_law.values()])
        targets.append(dict(row, positive_exposure_and_coverage=covered,
                            false_pass_at_most_ten_percent=false_ok, pooled=pooled, by_law=by_law))
    go = detection_ok and all(r["positive_exposure_and_coverage"] and
                              r["false_pass_at_most_ten_percent"] for r in targets)
    save("STAGE1.json", dict(stats, passed=go, detection_passed=detection_ok, targets=targets))
    clock("stage1_complete", gate="GO" if go else "STOP", roundtrips=stats["roundtrips"])


def run_identity(run):
    return tuple(run[key] for key in ("i", "s", "j", "t", "n")), sorted(map(tuple, run["arrows"]))


def stage2():
    clock("stage2_before")
    verify_pins()
    if not read(RESULTS / "STAGE1.json")["passed"]:
        save("STAGE2_SKIP.json", dict(reason="Mandatory Stage 1 power gate failed",
                                     eye_candidate_scoring=False, eye_arrow_replay=False,
                                     stage3=False))
        clock("stage2_and_stage3_skipped", reason="stage1_power_stop")
        return
    exposures = read(RESULTS / "TARGET_EXPOSURE.json")
    u_stats = pilot("U", 20000, (False,), exposures)
    save("U_CONTROL.json", u_stats)
    pre = predecessor()
    ciphertext = public_positions()
    outcome = {}
    for name, branch in contracts().items():
        runs = branch["full_closure_runs"]
        replay = pre["independent"](ciphertext, branch["original_windows"],
                                    branch["background"], branch["best_edit_cells"], detail=True, n=N)
        assert replay["survives"]
        assert sorted(map(run_identity, replay["runs"])) == sorted(map(run_identity, runs))
        rows = check(ciphertext, branch, runs, pre["PAIRS"])
        exposure = exposures[name]["targets"]
        for target in exposure:
            row = rows[target["glyph"]]
            assert row["window_cells"] == target["window_cells"]
            assert row["window_endpoint_hits"] == target["endpoint_hits"]
        save(f"EYE_{name}.json", rows)
        outcome[name] = {glyph: "PASS" if rows[glyph]["passes"] else "FAIL" for glyph in TARGETS}
        clock("stage2_branch_complete", branch=name, verdicts=outcome[name])
    eligible = [glyph for glyph in TARGETS if all(x[glyph] == "PASS" for x in outcome.values())]
    save("STAGE2.json", dict(branch_verdicts=outcome, stage3_eligible=eligible))
    clock("stage2_complete")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["freeze", "stage0", "stage1", "stage2"])
    stage = parser.parse_args().stage
    os.environ.update(TMPDIR=str(GENERATED / "tmp"), TMP=str(GENERATED / "tmp"),
                      TEMP=str(GENERATED / "tmp"), XDG_CACHE_HOME=str(GENERATED / "cache"))
    {"freeze": freeze, "stage0": stage0, "stage1": stage1, "stage2": stage2}[stage]()


if __name__ == "__main__":
    main()

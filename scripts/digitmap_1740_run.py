"""Stage and replay the DIGITMAP1740 puzzle measurement with a single worker."""
from collections import Counter, defaultdict, deque
import ctypes
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import random
import signal
import sys
import time

from digitmap_1740 import (
    BANK, DIGITS, bank_stabilizers, completions, compose, fits, inverse,
    partial_injection, rank, renamed, shape, validate,
)

ROOT = Path(__file__).resolve().parents[1]
GEN = ROOT / "generated/digitmap_1740"
REPLAY = os.environ.get("DIGITMAP1740_REPLAY") == "1"
OUT = GEN / "replay" if REPLAY else ROOT / "results/digitmap_1740_20261124"
CORPUS = "data/derived/messages.json"
SKELETON = "results/coreskel3_1225_20261109/SKELETON1225.json"
STEP1246 = "results/extraties_1246_20261110/PINS1246.json"
WINDOWS = "results/overlap_1251_20261110/WINDOWS.json"
BACKBONE = "results/overlap_1251_20261110/REBUILT_CONTRACT.json"
REPAIRED = "results/editcells_1267_20261110/REPAIRED_CONTRACT.json"
PRIOR = "results/tier1_numeric_isomorphs_20261010/RESULT.json"
SOURCES = (CORPUS, SKELETON, STEP1246, WINDOWS, BACKBONE, REPAIRED, PRIOR)
GROUPS = ("G1", "G2", "G2S", "G3", "G4-125")
SIZES = dict(zip(GROUPS, (750, 10_368_000, 432, 186_000_000, 12_500)))
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
TAIL = bytes(range(83, 256))
PLANTS = 10
PILOT_SHUFFLES = 10
MAIN_SHUFFLES = 2000
DRAW_CAP = 256
SEED_PLANT = 1740200000
SEED_PILOT = 1740100000
SEED_MAIN = 1740300000
SEED_SHAPE = 1740400000
FOOTPRINT = 5 * 2**30


def read(path):
    return json.loads(path.read_bytes())


def pin(path):
    data = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)), bytes=len(data),
                sha256=hashlib.sha256(data).hexdigest())


def write(name, value):
    path = OUT / f"{name}.json"
    tmp = GEN / f"{name}.json.tmp"
    tmp.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")
    tmp.replace(path)


def checkpoint(event, **kwargs):
    start = read(OUT / "START.json")
    elapsed = time.clock_gettime(time.CLOCK_UPTIME_RAW) - start["start_awake_clock"]
    utc = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
    row = dict(event=event, utc=utc, awake_seconds=round(elapsed, 3), **kwargs)
    with (OUT / "CLOCK.jsonl").open("a") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")
    print(json.dumps(row, sort_keys=True), flush=True)
    if elapsed >= start["cap_seconds"]:
        raise TimeoutError("DIGITMAP1740 awake limit reached")


def guard():
    check = ctypes.CDLL(str(GEN / "footprint.dylib")).sh1723_footprint_limit
    check.restype = ctypes.c_uint64
    assert check() == FOOTPRINT
    assert signal.getitimer(signal.ITIMER_PROF)[0] > 0


def arrow_sequence(packet, window):
    i, j, s, t, n = (window[k] for k in "ijstn")
    out = tuple(zip(packet[i][s:s+n], packet[j][t:t+n], strict=True))
    assert len(out) == n
    return out


def window_data():
    messages = sorted(read(ROOT / CORPUS)["messages"].values(), key=lambda m: m["engine_id"])
    packet = []
    for m in messages:
        reconstructed = []
        for tri in m["trigrams"]:
            row = 2 * tri["row_pair"]
            col = 3 * ((tri["index"] % 26) // 2)
            coords = ([(row, col), (row, col + 1), (row + 1, col)]
                      if tri["index"] % 2 == 0
                      else [(row + 1, col + 2), (row + 1, col + 1), (row, col + 2)])
            assert [list(cell) for cell in coords] == tri["coordinates"]
            directions = tuple(m["rows"][r][c] for r, c in coords)
            assert directions == tuple(tri["digits"]) == DIGITS[tri["value"]]
            reconstructed.append(rank(directions))
        assert reconstructed == m["values"]
        packet.append(tuple(reconstructed[1:]))
    assert tuple(map(len, packet)) == LENGTHS
    assert set().union(*map(set, packet)) == set(BANK)

    fixed = read(ROOT / WINDOWS)
    primary = [fixed["windows"][i] for i in fixed["selections"]["S3"]]
    old = read(ROOT / SKELETON)
    step1246 = read(ROOT / STEP1246)
    assert any(item["original"] == SKELETON for item in step1246["pins"])
    assert primary == [dict(id=w["clause"], i=w["i"], j=w["j"], s=w["start"],
                            t=w["other_start"], n=w["length"]) for w in old["windows"]]
    repaired = read(ROOT / REPAIRED)["selections"]["S3"]
    assert primary == repaired["original_windows"]
    backbone = read(ROOT / BACKBONE)["selections"]["S3"]
    ids = backbone["literal_compatible_backbone"]
    assert [w for w in primary if w["id"] in ids] == backbone["unproven_literal_windows"]
    assert fixed["base_equalities"]["S3"] == backbone["background"] == repaired["background"]
    ordered = [arrow_sequence(packet, w) for w in primary]
    maps = [tuple(sorted(set(a))) for a in ordered]
    assert len(maps) == 18 and all(map(partial_injection, maps))
    return packet, primary, ordered, maps, ids, backbone["background"]


def prior_coverage(windows, ordered):
    prior = read(ROOT / PRIOR)
    assert prior["observed"]["exact_fit_distinct_events"] == 0
    assert prior["null"]["null_exact_fit_counts"] == {"0": 199}
    earliest = []
    for w, arrows in zip(windows, ordered):
        for n in prior["definition"]["window_lengths"]:
            for off in range(len(arrows) - n + 1):
                submap = set(arrows[off:off+n])
                earliest_position = 1 + min(w["s"], w["t"]) + off
                if (earliest_position >= prior["definition"]["header_labels_trimmed"] and
                        len(submap) >= 5 and n - len(submap) >= 2 and
                        sum(a != b for a, b in submap) >= 4):
                    earliest.append(dict(window=w["id"], offset=off, length=n,
                                         arrows=len(submap)))
                    break
            else:
                continue
            break
        else:
            raise ValueError(f"Missing A44 coverage for window {w['id']}")
    return earliest


def pooled(maps, ids):
    arrows = tuple(sorted(set().union(*(set(maps[i]) for i in ids))))
    source = defaultdict(list)
    target = defaultdict(list)
    for a, b in arrows:
        source[a].append(b)
        target[b].append(a)
    return dict(arrows=len(arrows), partial_injection=partial_injection(arrows),
                source_conflicts={a: bs for a, bs in source.items() if len(bs) > 1},
                target_conflicts={b: aa for b, aa in target.items() if len(aa) > 1})


def stage0(data, stabilizers, affine_rows):
    _, windows, ordered, maps, ids, background = data
    write("STAGE0", dict(
        input_pins=[pin(ROOT / path) for path in SOURCES],
        archive_convention=("0=center,1=up,2=right,3=down,4=left. "
                            "Read upward (upper[3k],upper[3k+1],lower[3k]) and downward "
                            "(lower[3k+2],lower[3k+1],upper[3k+2]); value=25a+5b+c."),
        body_lengths=LENGTHS, physical_trigrams_checked=sum(LENGTHS) + 9,
        window_coverage_a44=prior_coverage(windows, ordered),
        distinct_screens=("P1 used 48 physical symmetries and sparse agreement counts. "
                          "Step 728 counted independent S5 stabilizers and reader orbits. "
                          "NAMING_NONAFFINE screened initial labels. AFFNAME2 fit an unknown chart."),
        candidates=[dict(w, arrows=a, **shape(a)) for w, a in zip(windows, maps)],
        backbone_ids=ids, backbone_raw_union=pooled(maps, ids),
        full_source_background_equalities=len(background), group_size=SIZES,
        bank_stabilizer_size={g: len(elements) for g, elements in stabilizers.items()},
        bank_stabilizer_bits={g: math.log2(len(elements))
                              for g, elements in stabilizers.items()},
        affine_bank_compatible_rows=affine_rows,
        controls=validate(stabilizers),
        scope="Exact local input reads above, local ledger/notes discovery, no decoder or key fit."
    ))
    write("PROTOCOL", dict(
        code=[pin(ROOT / "scripts" / name) for name in
              ("digitmap_1740.py", "digitmap_1740_run.py", "sh1723_footprint.c")],
        groups=GROUPS, duplicate_a44="Inherited exact zero via an eligible subwindow of each window",
        main_draws=MAIN_SHUFFLES, pilot_shuffles=PILOT_SHUFFLES, plants_per_window=PLANTS,
        pilot_rule="At each of 18 windows, >=8/10 scored plant fits and <=2/10 common-label null fits",
        plant_model=("Common identity reset, 30 distinct random readers, 30 i.i.d. uniform updates "
                     "in the 83-label set stabilizer; emit then right-compose. The source merges "
                     "all 18 copy coordinates and all 126 background equalities. For a targeted "
                     "window with k Eye arrows, seed k distinct letters into its class IDs, "
                     "then reuse those letters for its remaining classes and use uniform A30 "
                     "elsewhere. Resample if the target has fewer than k distinct arrows. Keep "
                     "a uniform k-arrow subset, score once, and record literal/nonliteral counts."),
        plant_draw_cap=DRAW_CAP, pilot_seed=SEED_PILOT, plant_seed=SEED_PLANT,
        inclusive_tail="(1 + number of shuffled counts >= observed) / 2001",
        alpha=0.05, correction=("Bonferroni across powered group arms on primary count. "
                               "Separate same-family correction for secondary backbone."),
        common_label_main_seed=SEED_MAIN, independent_shape_main_seed=SEED_SHAPE,
        shape_null=("Embed each directed path/cycle pattern with an independent uniform distinct "
                    "label draw per window. Marginals equal common-label null, dependency differs."),
        footprint_limit_bytes=FOOTPRINT, worker_count=1,
        pre_exec_guard_commit="6ceee4c52", exhaustive_membership=True
    ))


def source_classes(windows, background):
    parent = {(i, j): (i, j) for i, n in enumerate(LENGTHS) for j in range(n)}

    def root(cell):
        while cell != parent[cell]:
            cell = parent[cell]
        return cell

    edges = [(tuple(a), tuple(b)) for a, b in background]
    for w in windows:
        edges.extend(((w["i"], w["s"] + k), (w["j"], w["t"] + k)) for k in range(w["n"]))
    for a, b in edges:
        parent[root(a)] = root(b)
    ids = {root(cell): index for index, cell in enumerate(sorted({root(c) for c in parent}))}
    for a, b in edges:
        assert root(a) == root(b)
    return tuple(tuple(ids[root((i, j))] for j in range(n)) for i, n in enumerate(LENGTHS))


def encode(source, readers, moves, target):
    lookup = tuple(bytes(p[:83]) + TAIL for p in moves)
    capture = {(target["i"], target["s"]), (target["j"], target["t"])}
    charts = {}
    out = []
    for i, body in enumerate(source):
        deck = bytes(range(256))
        glyphs = []
        for j, a in enumerate(body):
            if (i, j) in capture:
                charts[i, j] = tuple(deck[:83])
            glyphs.append(deck[readers[a]])
            deck = lookup[a].translate(deck)
        out.append(tuple(glyphs))
    return out, compose(charts[target["j"], target["t"]],
                        inverse(charts[target["i"], target["s"]]))


def audit_plant(source, readers, moves, bodies, windows, background):
    """Replay by tracking each card's position and pushing it through the inverse move."""
    undo = [inverse(p[:83]) for p in moves]
    for body, given in zip(source, bodies, strict=True):
        locations = list(BANK)
        for a, glyph in zip(body, given, strict=True):
            assert locations[glyph] == readers[a]
            locations = [undo[a][p] for p in locations]
    for w in windows:
        assert all(a == b for a, b in arrow_sequence(source, w))
    for (i, s), (j, t) in background:
        assert source[i][s] == source[j][t]


def plant(seed, group_bank, target, count, classes, windows, background):
    rng = random.Random(seed)
    num_classes = 1 + max(map(max, classes))
    i, s, n = (target[k] for k in "isn")
    roles = list(dict.fromkeys(classes[i][s:s+n]))
    assert len(roles) >= count and count <= 30
    for attempt in range(1, DRAW_CAP + 1):
        letters = rng.choices(range(30), k=num_classes)
        pool = rng.sample(range(30), count)
        rng.shuffle(roles)
        for role, a in zip(roles, pool + rng.choices(pool, k=len(roles)-count), strict=True):
            letters[role] = a
        source = tuple(tuple(letters[k] for k in row) for row in classes)
        readers = rng.sample(BANK, 30)
        moves = rng.choices(group_bank, k=30)
        bodies, chart = encode(source, readers, moves, target)
        arrows = tuple(sorted(set(arrow_sequence(bodies, target))))
        assert partial_injection(arrows) and all(chart[a] == b for a, b in arrows)
        if len(arrows) >= count:
            selected = tuple(sorted(rng.sample(arrows, count)))
            audit_plant(source, readers, moves, bodies, windows, background)
            return dict(seed=seed, attempts=attempt, distinct_before_thinning=len(arrows),
                        tested_arrows=count, nonliteral=any(a != b for a, b in selected),
                        packet_sha256=hashlib.sha256(bytes(x for row in bodies for x in row)).hexdigest(),
                        fits={}), selected
    return dict(seed=seed, attempts=DRAW_CAP, tested_arrows=0, nonliteral=False, fits={}), ()


def main_labels(seed, count):
    rng = random.Random(seed)
    return [rng.sample(BANK, 83) for _ in range(count)]


def materialized_audit(data, names, relabelled):
    packet, windows, *_ = data
    renamed_packet = [tuple(names[x] for x in body) for body in packet]
    for w, expected in zip(windows, relabelled, strict=True):
        assert set(expected) == set(arrow_sequence(renamed_packet, w))


def stage1(data, stabilizers):
    _, windows, _, maps, _, background = data
    classes = source_classes(windows, background)
    names = main_labels(SEED_PILOT, PILOT_SHUFFLES)
    nulls = [[renamed(arrows, p) for arrows in maps] for p in names]
    materialized_audit(data, names[0], nulls[0])
    results = {}
    for index, group in enumerate(GROUPS):
        rows = []
        for i, (w, eye) in enumerate(zip(windows, maps, strict=True)):
            trial_rows = []
            for rep in range(PLANTS):
                if group == "G2S":
                    base = results["G2"]["plant_rows"][i]["trials"][rep]
                    trial, selected = dict(base["draw"]), tuple(map(tuple, base["arrows"]))
                    trial["fits"] = dict(trial["fits"])
                else:
                    trial, selected = plant(SEED_PLANT + 10000*index + 100*i + rep,
                                            stabilizers[group], w, len(eye), classes,
                                            windows, background)
                trial["fits"][group] = bool(selected) and fits(group, selected)
                trial_rows.append(dict(draw=trial, arrows=selected))
            plant_fits = sum(t["draw"]["fits"][group] for t in trial_rows)
            null_fits = sum(fits(group, draw[i]) for draw in nulls)
            rows.append(dict(window=i, plant_fits=plant_fits, null_fits=null_fits,
                             nonliteral=sum(t["draw"]["nonliteral"] for t in trial_rows),
                             passed=plant_fits >= 8 and null_fits <= 2, trials=trial_rows))
        results[group] = dict(passed=all(r["passed"] for r in rows),
                              plant_fits=sum(r["plant_fits"] for r in rows),
                              plants=PLANTS*len(rows),
                              nonliteral_plants=sum(r["nonliteral"] for r in rows),
                              null_fits=sum(r["null_fits"] for r in rows),
                              null_window_tests=PILOT_SHUFFLES*len(rows),
                              plant_rows=rows)
        print(group, {k: v for k, v in results[group].items() if k != "plant_rows"}, flush=True)
    # Serialize per-draw receipts compactly below 1 MiB.
    path = GEN / "PILOT.json.tmp"
    path.write_text(json.dumps(results, sort_keys=True, separators=(",", ":")) + "\n")
    path.replace(OUT / "PILOT.json")


def minimal_rejection(group, arrows):
    witness = list(arrows)
    for arrow in arrows:
        remaining = tuple(x for x in witness if x != arrow)
        if remaining and not fits(group, remaining):
            witness = list(remaining)
    assert not fits(group, tuple(witness))
    assert all(fits(group, tuple(a for a in witness if a != drop)) for drop in witness)
    return witness


def overlap_witness(windows, choices, degree):
    """A constant window transport joins each pair of aligned physical states."""
    if not choices:
        return dict(status="NO_FITTED_WINDOWS")
    ids = sorted(choices, key=lambda i: (len(choices[i]), i))

    def compatible(assigned):
        graph = defaultdict(list)
        for i, p in assigned.items():
            w = windows[i]
            inverse_p = inverse(p)
            for k in range(w["n"] + 1):
                x, y = (w["i"], w["s"] + k), (w["j"], w["t"] + k)
                graph[x].append((y, p))
                graph[y].append((x, inverse_p))
        charts = {}
        for root in graph:
            if root in charts:
                continue
            charts[root] = tuple(range(degree))
            queue = deque((root,))
            while queue:
                x = queue.popleft()
                for y, p in graph[x]:
                    candidate = compose(p, charts[x])
                    if y in charts:
                        if charts[y] != candidate:
                            return False
                    else:
                        charts[y] = candidate
                        queue.append(y)
        return True

    def solve(k, assigned):
        if k == len(ids):
            return assigned
        i = ids[k]
        for p in choices[i]:
            next_assignment = assigned | {i: p}
            if compatible(next_assignment):
                result = solve(k + 1, next_assignment)
                if result is not None:
                    return result
        return None

    witness = solve(0, {})
    return dict(status="COMPATIBLE" if witness is not None else "CONFLICT",
                charts=witness)


def tail(hist, observed, tests):
    tied_upper = sum(n for k, n in hist.items() if k >= observed)
    p = (1 + tied_upper) / (MAIN_SHUFFLES + 1)
    return dict(histogram=hist, ties=hist.get(observed, 0),
                at_least=tied_upper, p=p, bonferroni_p=min(1.0, p*tests))


def stage2(data):
    _, windows, _, maps, ids, _ = data
    pilot = read(OUT / "PILOT.json")
    powered = [g for g in GROUPS if pilot[g]["passed"]]
    hist = {g: (Counter(), Counter(), Counter(), Counter()) for g in powered}
    per_window = {g: [[0]*18, [0]*18] for g in powered}
    rng_shape = random.Random(SEED_SHAPE)
    labels = main_labels(SEED_MAIN, MAIN_SHUFFLES)
    vertices = [sorted(set().union(*(set(a) for a in arrows))) for arrows in maps]
    for rep, names in enumerate(labels):
        common = [renamed(a, names) for a in maps]
        separate = [renamed(arrows, dict(zip(xs, rng_shape.sample(BANK, len(xs)))))
                    for xs, arrows in zip(vertices, maps, strict=True)]
        if rep < 2:
            materialized_audit(data, names, common)
            for actual, a, b in zip(maps, common, separate, strict=True):
                assert shape(actual) == shape(a) == shape(b)
        for g in powered:
            for arm, cohort in enumerate((common, separate)):
                scores = [fits(g, a) for a in cohort]
                hist[g][2*arm][sum(scores)] += 1
                hist[g][2*arm+1][sum(scores[i] for i in ids)] += 1
                for i, yes in enumerate(scores):
                    per_window[g][arm][i] += yes
    results = {}
    for g in powered:
        matches = {}
        rejects = {}
        for i, arrows in enumerate(maps):
            witnesses = list(completions(g, arrows))
            if witnesses:
                matches[i] = witnesses
            else:
                rejects[i] = minimal_rejection(g, arrows)
        total = len(matches)
        backbone = sum(i in matches for i in ids)
        common, common_backbone, partial, partial_backbone = hist[g]
        results[g] = dict(
            eye_fit_count=total, eye_fit_ids=sorted(matches), all_extensions=matches,
            minimal_rejections=rejects, backbone_fit_count=backbone,
            backbone_fit_ids=sorted(set(ids) & matches.keys()),
            common_null=tail(common, total, len(powered)),
            common_backbone_null=tail(common_backbone, backbone, len(powered)),
            shape_null_histogram=partial, shape_null_backbone_histogram=partial_backbone,
            per_window_null_hits=per_window[g],
            overlap=overlap_witness(windows, matches, 125))
    write("EYE", dict(groups=results, powered=powered, dropped=[g for g in GROUPS if g not in powered],
                      raw_backbone_union=pooled(maps, ids), replicates_per_null=MAIN_SHUFFLES,
                      eye_key_fits=0, plaintext_decodes=0))


def main():
    guard()
    stage = sys.argv[1]
    if REPLAY and stage == "0":
        OUT.mkdir(parents=True, exist_ok=True)
        write("START", dict(start_utc=datetime.now(timezone.utc).isoformat(),
                            start_awake_clock=time.clock_gettime(time.CLOCK_UPTIME_RAW),
                            cap_seconds=9000))
    if stage in ("1", "2"):
        protocol = read(OUT / "PROTOCOL.json")
        assert all(pin(ROOT / p["path"]) == p for p in protocol["code"])
        assert all(pin(ROOT / p["path"]) == p
                   for p in read(OUT / "STAGE0.json")["input_pins"])
    if stage in ("0", "1", "2"):
        checkpoint(f"stage{stage}_start", footprint_limit_bytes=FOOTPRINT)
        data = window_data()
        if stage == "0":
            stabilizers, affine_rows = bank_stabilizers()
            stage0(data, stabilizers, affine_rows)
        elif stage == "1":
            stabilizers, _ = bank_stabilizers()
            stage1(data, stabilizers)
        else:
            stage2(data)
        checkpoint(f"stage{stage}_complete", status="COMPLETE")
    else:
        checkpoint(stage, status="COMPLETE")


if __name__ == "__main__":
    main()

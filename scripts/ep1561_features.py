"""Measure frozen ciphertext and prefix features for the Noita practice panel."""
from collections import Counter, defaultdict
import csv
import ctypes
from dataclasses import replace
from itertools import chain
import json
import math
import random
from pathlib import Path
import sys
import time
from types import ModuleType

from ep1561_run import (CONTRACT, GEOMETRY, END, OUT, PY, TAGS, WORK, awake,
                        check_clock, checkpoint, child, copy, local_case, old, pin,
                        read, source_and_key, text_hash, write)
from cr1413_common import definitions
from cr1413_prepare import source_corpus
from cr1558_rules import direct_supports, partition

SCRIPT = Path("scripts/ep1561_features.py")
BINARY = WORK / "bin"
REPAIR_AWAKE = 36
REPAIR_CHILD = REPAIR_AWAKE + 14
REPAIR_COUNT = 5000
PREFIX_CAP = 15
PREFIX_LIMIT = 32
GAPS = range(4, 41, 3)
CIPHER_FEATURES = ("blind_selected_classes", "same_glyph_returns", "core_pairs", "core_classes",
                   "trim_pairs", "trim_classes", "glyph_flatness")
PANEL = ("1544", "1554", "1558")


def build_tools():
    BINARY.mkdir(exist_ok=True)
    return {
        stem: child(f"build-{stem}", 60, [
            "clang++", "-O3", "-std=c++17", "-dynamiclib", f"scripts/tk1310_{stem}.cpp",
            "-o", BINARY / f"{stem}.dylib",
        ])
        for stem in ("detect", "oracle")
    }


def basic_features(cipher, cards):
    cuts = []
    for body, row in enumerate(cipher):
        cuts.append(max((next((i for i, (a, b) in enumerate(zip(prior, row)) if a != b),
                              min(len(prior), len(row))) for prior in cipher[:body]), default=0))
    by_gap = {
        d: sum(row[t] == row[t + d] for j, row in enumerate(cipher)
               for t in range(max(0, cuts[j] - d), len(row) - d))
        for d in GAPS
    }
    counts = Counter(chain.from_iterable(cipher))
    assert set(counts).issubset(range(cards)) and counts.total() == 1027
    diversity = (1 - sum(n * n for n in counts.values()) / 1027**2) / (1 - 1 / cards)
    return dict(same_glyph_returns=sum(by_gap.values()), glyph_flatness=diversity), dict(
        by_gap=by_gap, opening_cuts=cuts)


def base_edges(geometry):
    return [tuple(map(tuple, pair)) for pair in geometry["S3"]["fixed_background"]]


def filtered(geometry, edits):
    hit = set(map(tuple, edits))
    return [pair for pair in direct_supports(geometry["S3"]["windows"]) if not hit.intersection(pair)]


def nominal_classes(geometry):
    layout = geometry["S3"]
    return len(partition(geometry["lengths"], base_edges(geometry) + filtered(geometry, layout["edit_cells"])))


def load_1310(geometry):
    # Load the frozen detector and repair solver with task-local paths.
    common = ModuleType("tk1310_common")
    common.__dict__.update(ctypes=ctypes, G=BINARY, L=geometry["lengths"], json=json,
                           time=time, write=write)
    definitions(Path("scripts/tk1310_common.py"), {"Hit", "discover"}, common.__dict__)
    sys.modules["tk1310_common"] = common
    from tk1310_model import Instance
    return common.discover, Instance


def components(length, edges):
    parents = list(range(length))

    def find(i):
        while i != parents[i]:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i

    for a, b in edges:
        root_a, root_b = find(a), find(b)
        parents[max(root_a, root_b)] = min(root_a, root_b)
    return [find(i) for i in range(length)]


def meet(left, right):
    if left is None:
        return right
    classes = {}
    return [classes.setdefault(pair, index) for index, pair in enumerate(zip(left, right, strict=True))]


def join_partitions(geometry, windows, repairs):
    """Close and intersect minimum-repair branches on the background components."""
    base = partition(geometry["lengths"], base_edges(geometry))
    base_index = {cell: i for i, group in enumerate(base) for cell in group}
    supports = direct_supports(windows)
    mapped = [
        (a, b, base_index[a], base_index[b], len(occurrences), min(x[2] for x in occurrences) > 4)
        for (a, b), occurrences in supports.items()
    ]
    untrimmed, trimmed, best = None, None, None
    seen_full, seen_trim = set(), set()
    for repair in repairs:
        holes = set(map(tuple, repair))
        active = [row for row in mapped if row[0] not in holes and row[1] not in holes]
        full_edges = tuple((row[2], row[3]) for row in active)
        full_labels = components(len(base), full_edges)
        order = (len(set(full_labels)), -len(active), -sum(row[4] for row in active), repair)
        if best is None or order < best:
            best = order
        if full_edges not in seen_full:
            untrimmed = meet(untrimmed, full_labels)
            seen_full.add(full_edges)
        trim_edges = tuple((row[2], row[3]) for row in active if row[5])
        if trim_edges not in seen_trim:
            trimmed = meet(trimmed, components(len(base), trim_edges))
            seen_trim.add(trim_edges)
    assert best is not None

    def inflate(labels):
        inflated = defaultdict(list)
        for label, group in zip(labels, base, strict=True):
            inflated[label].extend(group)
        return sorted(sorted(group) for group in inflated.values())

    raw_groups, trim_groups = inflate(untrimmed), inflate(trimmed)
    pair_count = lambda groups: sum(len(g) * (len(g) - 1) // 2 for g in groups)
    stats = dict(blind_selected_classes=best[0], core_classes=len(raw_groups), core_pairs=pair_count(raw_groups),
                 trim_classes=len(trim_groups), trim_pairs=pair_count(trim_groups))
    return stats, best[-1], trim_groups


def prefix_features(geometry, crib, key, edits, trim_groups, language):
    covered = set(chain.from_iterable(filtered(geometry, edits or geometry["S3"]["edit_cells"])))
    known = {(b, t): x for b, row in enumerate(crib) for t, x in enumerate(row) if x is not None}
    assert len(known) == 360
    implied = 0
    conflicts = 0
    if trim_groups is not None:
        for group in trim_groups:
            given = {known[cell] for cell in group if cell in known}
            if len(given) == 1:
                implied += sum(cell not in known for cell in group)
            conflicts += len(given) > 1
    letters = Counter(known.values())
    moves = Counter(sum(i != j for i, j in enumerate(row)) for row in key["T"])
    assert set(moves).issubset({0, 3, 4}) and moves.total() == 27
    return dict(prefix_copy_coverage=len(covered & known.keys()) / len(known),
                propagated_letters=implied if trim_groups is not None else None,
                prefix_variety=len(letters), prefix_entropy=-sum(
                    (c / len(known)) * math.log2(c / len(known)) for c in letters.values()),
                language=int(language == "fi"), identity_moves=moves[0], three_cycles=moves[3],
                double_swaps=moves[4]), conflicts


def measures(input_path, output_path):
    packet = read(input_path)
    geometry = read(GEOMETRY)
    cipher, cards = packet["ciphertext"], packet["cards"]
    features, aux = basic_features(cipher, cards)
    discover, Instance = load_1310(geometry)
    if packet.get("public_eye"):
        contract = read(CONTRACT)["selections"]["S3"]
        assert contract["background"] == geometry["S3"]["fixed_background"]
        assert contract["enumeration_status"] == "COMPLETE"
        windows = contract["original_windows"]
        actual = discover(cipher)
        shape = lambda values: [tuple(w[k] for k in ("i", "s", "j", "t", "n")) for w in values]
        assert sorted(shape(actual)) == sorted(shape(windows))
        fit = dict(minimum=2, optimal_sets=contract["optimal_edit_sets"], enumeration="COMPLETE",
                   replayed_archived_repairs=True)
        assert len(fit["optimal_sets"]) == 940
    else:
        windows = [dict(w, id=i) for i, w in enumerate(discover(cipher))]
        # Step 1310 used a fixed 83-glyph chart, including for 29-card plants.
        instance = Instance(cipher, windows, geometry["S3"]["fixed_background"])
        assert len(instance.atoms) <= 4096
        fit = instance.solve(
            cap=REPAIR_AWAKE, enumerate_cap=REPAIR_COUNT, verify_each=False)
    repairs = fit["optimal_sets"]
    trim_groups = None
    details = dict(windows=len(windows), minimum=fit["minimum"], repairs=len(repairs),
                   repair_status=fit["enumeration"], seconds=fit.get("seconds"),
                   replayed_archived_repairs=fit.get("replayed_archived_repairs", False))
    if repairs:
        values, selected, trim_groups = join_partitions(geometry, windows, repairs)
        features.update(values)
        details["selected_edits"] = selected
        if packet.get("public_eye"):
            assert values["blind_selected_classes"] == 651
            assert values["core_pairs"] == 641 and values["core_classes"] == 724
            assert values["trim_pairs"] == 475 and values["trim_classes"] == 801
            assert features["same_glyph_returns"] == 138
            assert sorted(selected) == sorted(geometry["S3"]["edit_cells"])
    details["ciphertext"] = aux
    if "prefix" in packet:
        more, conflicts = prefix_features(geometry, packet["prefix"], packet["key"], packet["edits"],
                                          trim_groups, packet["language"])
        features.update(more)
        details["conflicting_crib_classes"] = conflicts
    write(output_path, dict(features=features, details=details))


def measure(label, packet):
    source = WORK / "inputs" / f"{label}-features.json"
    result = WORK / "outputs" / f"{label}-features.json"
    write(source, packet)
    timing = child(f"{label}-features", REPAIR_CHILD, [PY, "-B", SCRIPT, "measure", source, result])
    if timing["returncode"] == 0 and timing["watchdog"] is None:
        return dict(read(result), timing=timing)
    if timing["watchdog"] == "time":
        features, details = basic_features(packet["ciphertext"], packet["cards"])
        if "prefix" in packet:
            more, _ = prefix_features(read(GEOMETRY), packet["prefix"], packet["key"], packet["edits"],
                                      None, packet["language"])
            features.update(more)
        return dict(features=features, details=details | {"repair_status": "WATCHDOG"}, timing=timing)
    raise RuntimeError(Path(timing["log"]["path"]).read_text())


def prefix_keys(packet, root, output, launched):
    import kn25_1493_eager as eager
    from cg1426_pool import ProjectedModel
    from kn25_1493_checks import assumptions
    from pysat.solvers import Cadical300
    from sc1409_sat import FixedValues, SEED

    case = local_case(packet)
    cribs = [row[:row.index(None)] for row in case.crib]
    case = replace(case, crib=cribs, ciphertext=[row[:len(known)] for row, known in zip(case.ciphertext, cribs)])
    stop = float(launched) + PREFIX_CAP - .8
    counted, status = 0, "time"
    found = set()
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = eager.build(solver, case, read(root), "E+P")
        values = ProjectedModel(FixedValues(solver))
        solver.set_phases(model.formula.phases)
        while awake() < stop and counted < PREFIX_LIMIT:
            solver.conf_budget(240)
            if (sat := solver.solve_limited()) is None:
                continue
            if not sat:
                status = "exact"
                break
            key, _ = eager.decode(model, values)
            sig = (tuple(key["q"]), tuple(map(tuple, key["T"])))
            assert sig not in found
            found.add(sig)
            counted += 1
            solver.add_clause([-lit for lit in assumptions(model, key)])
            write(output, dict(count=counted, status="lower bound"))
    if counted >= PREFIX_LIMIT:
        status = "count cap"
    write(output, dict(count=counted, status=status))


def stage2():
    assert read(OUT / "STAGE1.json")["status"] in {"COMPLETE", "LOAD-SUSPECT", "Shuffle dropped for time"}
    checkpoint("STAGE2_START", status="RUNNING")
    builds = build_tools()
    assert all(not v["returncode"] and not v["watchdog"] for v in builds.values()), builds
    geometry = read(GEOMETRY)
    assert nominal_classes(geometry) == 651
    rows = []
    for plant in read(OUT / "STAGE0_INVENTORY.json")["plants"]:
        cohort, tag = plant["cohort"], plant["tag"]
        if cohort not in PANEL:
            continue
        check_clock(180)
        case = local_case(plant["packet"]["path"])
        value = measure(f"{cohort}-{tag}", dict(ciphertext=case.ciphertext, cards=case.n, prefix=case.crib,
                        key=plant["planted_key"], edits=plant["edited_cells"], language=plant["language"]))
        value.update(cohort=cohort, tag=tag, source=plant["book"]["id"])
        rows.append(value)
    # The optional key count is abandoned once one member makes the feature ineligible.
    key_count = []
    roster = [p for p in read(OUT / "STAGE0_INVENTORY.json")["plants"] if p["cohort"] in PANEL]
    for plant, row in zip(roster, rows, strict=True):
        if awake() + PREFIX_CAP + 4200 >= END:
            break
        label = f'{row["cohort"]}-{row["tag"]}-prefix-keys'
        path = WORK / "outputs" / f"{label}.json"
        timing = child(label, PREFIX_CAP, lambda t: [
            PY, "-B", SCRIPT, "prefix-keys", plant["packet"]["path"], plant["root"]["path"], path, t])
        result = read(path) if path.exists() else dict(count=0, status=timing["watchdog"] or "unavailable")
        key_count.append(dict(cohort=row["cohort"], tag=row["tag"], **result, timing=timing))
        if timing["returncode"] and not timing["watchdog"]:
            raise RuntimeError(Path(timing["log"]["path"]).read_text())
        if result["status"] != "exact":
            break
        row["features"]["legal_prefix_keys"] = result["count"]
    if len(key_count) != len(rows) or any(row["status"] != "exact" for row in key_count):
        for row in rows:
            row["features"].pop("legal_prefix_keys", None)
    checkpoint("STAGE2", status="COMPLETE", rows=rows, fixed_S3_classes=651, builds=builds,
               optional_prefix_key_counts=key_count)


def controls():
    assert read(OUT / "STAGE3.json")["status"] == "COMPLETE"
    checkpoint("STAGE4_START", status="RUNNING")
    geometry = read(GEOMETRY)
    branch_contract = read(CONTRACT)["selections"]["S3"]["optimal_edit_sets"]
    assert len(branch_contract) == 940
    roster = { (p["cohort"], p["tag"]): p for p in read(OUT / "STAGE0_INVENTORY.json")["plants"] }
    books = [roster[cohort, tag]["book"] for cohort in PANEL for tag in TAGS]
    corpora = [source_corpus(book) for book in books]
    # Run an independent encode/decode check with the 83-card floor readers before measuring controls.
    first_ct, first_key, _, _ = source_and_key(
        geometry, corpora[0], dict(text=15610000000, key=15610000001), 83, branch_contract[0])
    assert len(first_key["q"]) == 83
    checkpoint("STAGE4_ROUNDTRIP", status="PASS", cards=83, ciphertext_sha256=text_hash(first_ct),
               exact_messages=9, reads=[83 * x // 27 for x in range(27)])
    summaries = {83: [], 29: []}
    for cards, rows in summaries.items():
        for i in range(40):
            # The 29-card control arm is the first Stage 4 drop if awake time tightens.
            if cards == 29 and awake() + REPAIR_CHILD + 300 >= END:
                break
            check_clock(REPAIR_CHILD + 240)
            source_index = i % 12
            branch = random.Random(15610300000+i).randrange(len(branch_contract))
            seeds = dict(text=15610100000+i, key=15610200000+i)
            ciphertext, _, _, _ = source_and_key(
                geometry, corpora[source_index], seeds, cards, branch_contract[branch])
            value = measure(f"control-{cards}-{i:02d}", dict(ciphertext=ciphertext, cards=cards))
            rows.append(dict(draw=i, source=books[source_index]["id"], seeds=seeds, branch=branch,
                             ciphertext_sha256=text_hash(ciphertext), **value))
            if (i + 1) % 10 == 0:
                print(f"{cards} cards, {i+1}/40 measured", flush=True)
        checkpoint(f"STAGE4_CONTROLS_{cards}", status="COMPLETE" if len(rows) == 40 else "TIME-PARTIAL",
                   cards=cards, rows=rows)
    # The only actual Eye glyph access is here, for the frozen scalar measurements.
    eye_source = copy(Path("data/derived/messages.json"), "public-glyphs")
    messages = read(eye_source)["messages"]
    ciphertext = [messages[k]["values"][1:] for k in
                  ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")]
    assert list(map(len, ciphertext)) == geometry["lengths"]
    eye = measure("public-eye", dict(ciphertext=ciphertext, cards=83, public_eye=True))
    assert eye["details"]["replayed_archived_repairs"]
    from ep1561_stats import percentile_table
    table = percentile_table(eye["features"], summaries, read(OUT / "STAGE3.json"))
    with (OUT / "PERCENTILES.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("feature", "eye_value", "control_cards", "n", "eye_percentile",
                         "central95_low", "central95_high", "outside", "admitted_eye_fact"))
        for feature, row in table.items():
            for cards, control in row["controls"].items():
                writer.writerow((feature, row["eye"], cards, control["n"], control.get("percentile"),
                                 *control.get("central95", (None, None)), control.get("outside"),
                                 cards == 83 and row["eye_fact"]))
    checkpoint("STAGE4", status="COMPLETE", eye=eye, rows=table, no_eye_decodes=True,
               fixed_S3_classes=651, control_counts={cards: len(rows) for cards, rows in summaries.items()})


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    {"stage2": stage2, "stage4": controls, "measure": measures, "prefix-keys": prefix_keys}[action](*args)

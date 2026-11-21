"""Run the opened, readers-withheld TIEREAD360 practice panel."""
from dataclasses import replace
from itertools import pairwise
from math import comb
from pathlib import Path
from random import Random
import shutil
import sys
import traceback

from cl1466_engine import load_case
from cr1413_common import opening
from cr1413_prepare import matched_null
from ct1544_run import closure, known_mask
from ct1544_worker import matches
from ds1484_packets import replay
from fd1530_run import lengths as prefix_lengths
from lf1458_family import make_context
from sc1409_replay_io import Case, text_hash

import pf1474_select as c1
import ro25b_refute
import ro25b_roots
import ro25b_run as baseline
import ro25b_runtime as runtime
from ro25_inputs import clamped, menu, solver_data
from ro25b_runtime import GIB, PYTHON, ROOT, Job, awake, checked, pin, read, write

WORK = ROOT / "generated/tr1552"
OUT = ROOT / "results/tieread360_1552_20261121"
WORKER = ROOT / "scripts/tr1552_worker.py"
CORE = ROOT / "results/tiecore360_1549_20261121"
OPENED = ROOT / "results/copytie29_1544_20261121"
GEOMETRY = ROOT / "results/eyegeom_1279_20261110/EYE_GEOMETRY.json"
FROZEN = ROOT / "results/pinsolve25rw_1521_20261120/STAGE0.json"
PLANTS = ("en0", "en1", "fi0", "fi1")
PANEL = (*PLANTS, "shuffle")
TIES = CORE / "CORE_TIES.json"
HARD = 12600


def setup():
    runtime.WORK, runtime.OUT, runtime.HARD, runtime.RESERVE = WORK, OUT, HARD, 360
    runtime.setup()
    binaries = ROOT / "generated/pr1521/build"
    ro25b_refute.PROP = binaries / "prop1458"
    ro25b_roots.ROOT_EXPORT = binaries / "root_export"
    baseline.C1_TABLES = c1.ASSETS = ROOT / "generated/pr1521/assets"


def begin(stage):
    row = runtime.checkpoint(stage + "_START", status="RUNNING")
    assert row["free_bytes"] >= 6 * GIB
    return awake() + row["remaining_seconds"] - runtime.RESERVE


def dependencies():
    previous = read(FROZEN)["frozen_dependencies"]
    validated = [pin(checked(row)) for row in previous]
    frozen_core = read(CORE / "PINS.json")
    for name in ("scripts/ct1544_worker.py", "scripts/ct1544_run.py"):
        validated.append(pin(checked(frozen_core["archive"][name])))
    assert checked(frozen_core["ties"]) == TIES
    validated.append(pin(TIES))
    validated.append(pin(checked(frozen_core["geometry"])))
    # The committed 1549 map pins the tie coordinates used in the local
    # lane-3 practice packets. No lane-3 answer or sealed packet is required.
    assert all(Path(row["path"]).is_file() for row in validated)
    write(OUT / "PINS.json", dict(step_1521=pin(FROZEN), step_1549=pin(CORE / "PINS.json"),
                                step_1544=pin(OPENED / "INPUTS.json"), draw=pin(OUT / "DRAW.json"),
                                adapter=[pin(path) for path in (Path(__file__).resolve(), WORKER)],
                                dependencies=validated))


def make_plants(draw, index):
    source = read(OPENED / "INPUTS.json")
    core = read(TIES)
    groups = core["nonsingleton_classes"]
    lengths = core["lengths"]
    assert sum(lengths) == 1027 and sum(comb(len(group), 2) for group in groups) == 641
    geometry = read(GEOMETRY)
    assert geometry["lengths"] == lengths and geometry["body_order"] == core["body_order"]
    assert draw["prefix_360"] == source["prefixes"]["360"] == prefix_lengths(360)
    eligible = [row for row in index.values() if row["row_zero_legal"]]
    layout_rng, key_rng = (Random(draw[field]) for field in ("layout_seed", "key_seed_stream"))
    packet_dir = WORK / "packets"
    packet_dir.mkdir(exist_ok=False)
    cases, manifest = {}, {}

    def lcp(left, right):
        return next((i for i, (a, b) in enumerate(zip(left, right)) if a != b), min(len(left), len(right)))

    for label in PLANTS:
        opened_pin = source["plants"][label]["answer"]
        old = read(checked(opened_pin))
        plain = old["plaintext"]
        layout = layout_rng.choice(eligible)
        key_seed = key_rng.getrandbits(64)
        context = make_context(layout["readers"])
        key, attempts = context["keygen"](key_seed, 29)
        cipher = context["encrypt"](plain, key, 29)
        assert key["q"] != old["q"] and key["T"] != old["T"]
        assert text_hash(cipher) != source["plants"][label]["ciphertext_sha256"]
        assert matches(plain, groups) and list(map(len, cipher)) == lengths
        assert opening(cipher, geometry["opening_pairs"], lcp)
        assert all(a != b for body in cipher for a, b in pairwise(body))
        game = Case(29, 27, {}, {0: list(range(29))}, cipher, known_mask(plain, draw["prefix_360"]),
                    *c1.paths(label[:2]))
        answer_path = packet_dir / f"{label}.answer.json"
        witness = dict(key, plaintext=plain)
        assert len(replay(clamped(game, layout).packet(), witness)) == 1027
        write(answer_path, witness)
        answer_path.chmod(0o600)
        cases[label] = game
        manifest[label] = dict(true_layout=layout["id"], key_seed=key_seed, row_rejections=attempts,
                               opened_input=opened_pin, answer=pin(answer_path),
                               ciphertext_sha256=text_hash(cipher))

    # 1413's shuffle preserves the full S3 windows (including edits) and all
    # known positions after full-map closure, as in the 1544 EN0 comparator.
    full = read(checked(source["tie_map"]))["nonsingleton_classes"]
    protected = {tuple(cell) for group in full for cell in group}
    branch = geometry["S3"]
    assert len(branch["windows"]) == 18
    for w in branch["windows"]:
        protected.update((w[b], w[t] + k) for b, t in (("i", "s"), ("j", "t")) for k in range(w["n"]))
    parent = cases["en0"]
    effective = closure(parent.crib, full)
    null, shuffle = matched_null(parent.ciphertext,
                                 [[-1 if x is None else x for x in row] for row in effective],
                                 protected, draw["shuffle_seed"])
    assert opening(null, geometry["opening_pairs"], lcp)
    cases["shuffle"] = replace(parent, ciphertext=null)
    manifest["shuffle"] = dict(seed=draw["shuffle_seed"], parent="en0", bodies=shuffle,
                               protected_positions=len(protected), ciphertext_sha256=text_hash(null))
    for label, case in cases.items():
        path = packet_dir / f"{label}-360.json"
        data = solver_data(case)
        assert not {"sites", "readers"} & data.keys() and not case.names
        write(path, data)
        implied = closure(case.crib, groups)
        manifest[label].update(packet=pin(path), cribs=sum(x is not None for body in case.crib for x in body),
                               tie_implied=sum(x is not None for body in implied for x in body))
    runtime.checkpoint("PACKETS", status="READY_FOR_CHECKS", menu=len(index), eligible=len(eligible),
                       cases=manifest)
    return cases, manifest


def check(name, cap, end, action, *args):
    output = WORK / "checks" / f"{name}.json"
    output.parent.mkdir(exist_ok=True)
    argv = [PYTHON, "-B", WORKER, action, output, *args]
    timing = yield Job(output.with_suffix(""), cap, lambda _: argv, end)
    assert timing["reaped"] and timing["watchdog"] is None and timing["returncode"] == 0, name
    return dict(result=read(output), timing=timing)


def check_plant(label, case, manifest, index, end):
    spec = manifest[label]
    layout = index[spec["true_layout"]]
    folder = WORK / "true" / label
    entry = yield from ro25b_roots.prepare(case, layout, folder, deadline=end)
    assert entry["root_state"] == "ROOT_COMPLETE", (label, entry["root_state"])
    packet, root = (checked(entry[field]) for field in ("packet", "root"))
    supplied = yield from check(label, 240, end, "supplied", packet, root, checked(spec["answer"]), TIES)
    return entry, supplied


def correctness(draw, cases, manifest, index, end):
    def english():
        true, supplied = {}, {}
        toys = yield from check("toys", 180, end, "toys", draw["toy_seed"])
        for label in ("en0", "en1"):
            true[label], supplied[label] = yield from check_plant(label, cases[label], manifest, index, end)
        entry = true["en0"]
        digest = yield from check("digest", 320, end, "digest", checked(entry["packet"]), checked(entry["root"]))
        return true, supplied, toys, digest

    def finnish():
        true, supplied = {}, {}
        for label in ("fi0", "fi1"):
            true[label], supplied[label] = yield from check_plant(label, cases[label], manifest, index, end)
        wrong = yield from check("wrong", 240, end, "wrong", checked(true["fi1"]["packet"]),
                                 checked(manifest["fi1"]["answer"]), TIES)
        return true, supplied, wrong

    left, right = runtime.supervise(english(), finnish())
    true = left[0] | right[0]
    runtime.checkpoint("STAGE0", status="PASS", toy=left[2], empty_digest=left[3],
                       wrong_row=right[2], true_roots=true, planted_checks=left[1] | right[1])
    return true


def census(cases, index, dose, end):
    def lane(labels):
        rows = {}
        for label in labels:
            folder = WORK / f"refute-{dose}" / label
            saved = folder / "summary.json"
            if saved.is_file():
                summary = read(saved)
            else:
                if folder.exists():
                    folder.rename(folder.with_name(f"{label}.interrupted-{int(awake())}"))
                summary = yield from ro25b_refute.refute(
                    cases[label], list(index.values()), folder, deadline=end)
            rows[label] = summary
            runtime.checkpoint(f"CENSUS_{dose}_{label.upper()}", status="COMPLETE",
                               refuter_seconds=summary["awake_seconds"], survivors=summary["survivors"],
                               rows=summary["rows"])
        return rows
    names = list(cases)
    left, right = runtime.supervise(lane(names[::2]), lane(names[1::2]))
    return left | right


def solve_cell(entry, label, layout, arm, cap, dose, end):
    packet, root = (checked(entry[field]) for field in ("packet", "root"))
    folder = WORK / "pools" / str(dose) / arm / label / layout
    folder.mkdir(parents=True, exist_ok=False)
    output = folder / "pool.json"
    tie_argument = TIES if arm != "untied" and arm != "pilot-untied" else "-"

    def command(start):
        return [PYTHON, "-B", WORKER, "solve", output, packet, root, tie_argument, start + cap - .8, start, 400]

    timing = yield Job(folder / "worker", cap, command, end, isolated=True)
    assert timing["reaped"] and (output.exists() or timing["watchdog"]), timing
    return dict(output=pin(output) if output.exists() else None,
                timing=dict(timing, budget_seconds=cap,
                            watchdog="time" if timing["watchdog"] == "AWAKE_TIMEOUT" else timing["watchdog"]))


def pilot(true, end):
    entry = true["fi1"]
    case = load_case(checked(entry["packet"]))
    observations = []
    for arm in ("pilot-tied", "pilot-untied"):
        def job():
            return (yield from solve_cell(entry, "fi1", "", arm, 600, 360, end))

        (seal,) = runtime.supervise(job())
        raw = read(checked(seal["output"])) if seal["output"] else {}
        startup = raw.get("solver_startup_seconds", 0)
        rows = [row for row in raw.get("certificates", [])
                if row["seconds"] + startup <= 600 and row["peak_rss_bytes"] < 4 * GIB]
        for row in rows:
            key = row["witness"]
            assert len(replay(case.packet(), key)) == 1027
            if arm == "pilot-tied":
                assert matches(key["plaintext"], read(TIES)["nonsingleton_classes"])
        observations.append(dict(arm=arm, seal=seal, status=raw.get("status", "BEFORE_SNAPSHOT"),
                                 count=len(rows), first=rows[0]["seconds"] + startup if rows else None))
        if rows:
            break
    passed = bool(observations[-1]["count"])
    return passed, observations


def solve_panel(cases, census_rows, index, arm, dose, end, true_roots=None):
    true_roots = true_roots or {}
    tasks = iter((label, layout) for label in cases for layout in census_rows[label]["survivors"])
    entries, results = {label: {} for label in cases}, {label: {} for label in cases}

    def lane():
        for label, layout in tasks:
            cap = 900 if label == "shuffle" else 1200
            if awake() + cap + 110 > end:
                results[label][layout] = dict(status="NO_FULL_BUDGET")
                continue
            if (label, layout) in true_roots:
                entry = true_roots[label, layout]
            else:
                folder = WORK / "roots" / str(dose) / arm / label / layout
                entry = yield from ro25b_roots.prepare(cases[label], index[layout], folder, deadline=end)
            entries[label][layout] = entry
            if entry["root_state"] == "ROOT_COMPLETE":
                seal = yield from solve_cell(entry, label, layout, arm, cap, dose, end)
                results[label][layout] = dict(eager=seal)
            else:
                results[label][layout] = dict(status="ROOT_" + entry["root_state"])
            runtime.checkpoint(f"CELL_{dose}_{arm}_{label}_{layout}", root=entry, result=results[label][layout])
    runtime.supervise(lane(), lane())
    return entries, results


def grade_panel(cases, manifest, census_rows, entries, results, arm, dose):
    answers = {}
    groups = read(TIES)["nonsingleton_classes"] if arm == "tied" else []
    for label in cases:
        if label != "shuffle":
            answers[label] = read(checked(manifest[label]["answer"]))
    grades = {}
    for label, case in cases.items():
        decision_entries = {layout: entries[label][layout] for layout in census_rows[label]["survivors"]
                            if layout in entries[label] and entries[label][layout]["root_state"] == "ROOT_COMPLETE"}
        union, per_layout = baseline.pooled(decision_entries, results[label])
        pool = union.entries if union else []
        if groups:
            assert all(matches(row["witness"]["plaintext"], groups)
                       for layout_pool, _ in per_layout.values() for row in layout_pool.entries)
        pick, rule = c1.choose_c1(union, c1.ranked(union)) if union else (None, "abstain")
        case_folder = WORK / "pools" / str(dose) / arm / label
        case_folder.mkdir(parents=True, exist_ok=True)
        # Freeze the encounter-order decision before comparing it to the known practice text.
        write(case_folder / "decision.json", dict(
            rule=rule, chosen=dict(layout=pick["layout"], rank=pick["rank"], text_sha256=pick["text_sha256"])
            if pick else None, pool_size=len(pool)))
        truth, layout = answers.get(label), manifest[label].get("true_layout")
        layout_survived = layout in census_rows[label]["survivors"] if truth else None
        reference = bytes(x for body in truth["plaintext"] for x in body) if truth else None

        def correct(candidate):
            return sum(a == b for a, b in zip(reference, candidate["flat"], strict=True))

        best = max(map(correct, pool), default=None) if truth else None
        picked = correct(pick) if pick and truth else None
        selected = None
        if pick:
            chosen_case = load_case(checked(entries[label][pick["layout"]]["packet"]))
            key = pick["witness"]
            assert replay(chosen_case.packet(), key) == pick["flat"]
            assert text_hash(key["plaintext"]) == pick["text_sha256"]
            residuals = [i for i, (a, b) in enumerate(zip(reference, pick["flat"], strict=True)) if a != b] if truth else None
            if truth:
                # Both witnesses encrypt to this same nine-message ciphertext.
                true_case = replace(chosen_case, crib=case.crib,
                                    sites=read(checked(manifest[label]["layout_packet"]))["sites"])
                assert replay(true_case.packet(), truth) == reference
            selected = dict(correct=picked, layout=pick["layout"], rule=rule, text_sha256=pick["text_sha256"],
                            exact_messages=9, residuals=residuals, residuals_certified=len(residuals) if truth else None)
        readable = sum(row["old4"] >= -2.46 for row in pool)
        per = {}
        for kept in census_rows[label]["survivors"]:
            stats = results[label][kept]
            if kept in per_layout:
                layout_pool, arms = per_layout[kept]
                search = arms["eager"]
                search["best_correct"] = max(map(correct, layout_pool.entries), default=None) if truth else None
                per[kept] = search
            else:
                per[kept] = dict(status=stats["status"], evaluable=stats["status"] == "ROOT_UNSAT")
        complete = all(row["evaluable"] for row in per.values())
        passed = bool(layout_survived and picked is not None and picked >= 1007)
        wrong = bool(pick and (picked is None or picked < 1007))
        if not truth:
            outcome = "silent" if complete and not pick and not readable else "wrong" if wrong else "inconclusive"
        elif not layout_survived:
            outcome = "refuter loss"
        elif passed:
            outcome = "read"
        elif best is None:
            outcome = "no certificate (wall)" if complete else "incomplete"
        elif best >= 1007:
            outcome = "selection miss"
        else:
            outcome = "wrong basin"
        first = min((row["first_certificate_seconds"] for row in per.values()
                     if row.get("first_certificate_seconds") is not None), default=None)
        grades[label] = dict(layouts=per, retained=census_rows[label]["survivors"], true_layout=layout,
                             true_retained=layout_survived, distinct=len(pool), first_certificate_seconds=first,
                             best=best, picked=picked, selection=selected, C1_rule=rule, floor_candidates=readable,
                             complete=complete, read=passed, wrong=wrong, outcome=outcome)
    return grades


def main():
    setup()
    draw = read(OUT / "DRAW.json")
    index = {row["id"]: row for row in menu()}
    if (OUT / "STAGE0.json").is_file():
        stage0 = read(OUT / "STAGE0.json")
        assert stage0["status"] == "PASS"
        true = stage0["true_roots"]
        manifest = read(OUT / "PACKETS.json")["cases"]
        cases = {}
        for label in PANEL:
            data = read(checked(manifest[label]["packet"]))
            cases[label] = Case(**(data | {name: dict(data[name]) for name in ("names", "moves")}))
        runtime.checkpoint("CENSUS_RETRY", status="RESUME_AFTER_STAGE0",
                           problem="The checkpoint repeated the refuter's awake_seconds field.",
                           controller=pin(Path(__file__).resolve()), preserved=pin(OUT / "STAGE0.json"))
    else:
        end = begin("STAGE0")
        dependencies()
        cases, manifest = make_plants(draw, index)
        true = correctness(draw, cases, manifest, index, end)
    for label in PLANTS:
        manifest[label]["layout_packet"] = true[label]["packet"]

    end = begin("STAGE1")
    census360 = census(cases, index, 360, end)
    passed, observations = pilot(true, end)
    survives = {label: manifest[label]["true_layout"] in census360[label]["survivors"] for label in PLANTS}
    runtime.checkpoint("STAGE1", status="PASS" if passed else "STOP_UNPOWERED", pilot=observations,
                       true_layout_survives=survives,
                       retained={label: census360[label]["survivors"] for label in cases})
    if not passed:
        return

    end = begin("STAGE2")
    true_roots = {(label, manifest[label]["true_layout"]): entry for label, entry in true.items()}
    entries, results = solve_panel(cases, census360, index, "tied", 360, end, true_roots)
    grades = grade_panel(cases, manifest, census360, entries, results, "tied", 360)
    reads = sum(grades[label]["read"] for label in PLANTS)
    wrong = sum(row["wrong"] for row in grades.values())
    silent = grades["shuffle"]["outcome"] == "silent"
    complete = all(row["complete"] for row in grades.values())
    verdict = ("KEEPS" if reads >= 3 and not wrong and silent and complete else
               "PARTIAL" if reads == 2 else "FAILS" if reads <= 1 else "NO KEEP")
    runtime.checkpoint("STAGE2", status=verdict, reads=reads, wrong=wrong, shuffle_silent=silent,
                       complete=complete, cases=grades)

    end = begin("STAGE3")
    misses = [label for label in PLANTS if not grades[label]["read"]]
    if reads <= 2 and runtime.remaining() >= 3000:
        upgraded = {}
        for label in misses:
            answer = read(checked(manifest[label]["answer"]))
            crib = known_mask(answer["plaintext"], prefix_lengths(400))
            upgraded[label] = replace(cases[label], crib=crib)
            write(WORK / "packets" / f"{label}-400.json", solver_data(upgraded[label]))
        census400 = census(upgraded, index, 400, end)
        entries, results = solve_panel(upgraded, census400, index, "tied", 400, end)
        second = grade_panel(upgraded, manifest, census400, entries, results, "tied", 400)
        runtime.checkpoint("STAGE3", status="COMPLETE" if all(row["complete"] for row in second.values())
                           else "INCOMPLETE", cases=second, reads=sum(row["read"] for row in second.values()))
    else:
        runtime.checkpoint("STAGE3", status="SKIP", reason="Trigger requires at most two reads and 50 minutes left")

    end = begin("CONTROL")
    paired = {label: cases[label] for label in PLANTS if grades[label]["read"]}
    if paired:
        entries, results = solve_panel(paired, census360, index, "untied", 360, end, true_roots)
        second = grade_panel(paired, manifest, census360, entries, results, "untied", 360)
        runtime.checkpoint("CONTROL", status="COMPLETE" if all(row["complete"] for row in second.values())
                           else "INCOMPLETE", cases=second, reads=sum(row["read"] for row in second.values()))
    else:
        runtime.checkpoint("CONTROL", status="SKIP", reason="No tied 360-letter reads to pair")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        traceback.print_exc()
        runtime.checkpoint("BLOCKED", status="ERROR", problem=f"{type(exc).__name__}: {exc}")
        sys.exit(1)

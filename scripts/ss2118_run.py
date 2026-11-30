"""Freeze, audit, and run the staged Separator opening consistency check."""

from argparse import ArgumentParser
from collections import Counter
from datetime import datetime
from itertools import pairwise
from pathlib import Path
import sys
from time import process_time
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import ft1578_runtime as runtime
from ft1578_runtime import ROOT, awake, pin, read, utc, verify, write
from sc2112_search import DEPTH, GRID, N, READERS, SIZES, WORD_CLASS

from ss2118_audit import audit_toy, audit_true
from ss2118_fresh import BOOK_AND_SIZE, ROOT_SEED, SHUFFLE_SWEEPS, draw_cases, matched_shuffle, seed
from ss2118_search import CPU_SECONDS, SLICES, screen
from ss2118_spaces import WORD_WEIGHTS, placement_count

OUT = ROOT / "results/sharedspace_2118_20261130"
WORK = OUT / "generated"
OLD = ROOT / "results/p34gate_2109_20261130"
SHARED = ROOT / "results/sharedmove_2112_20261130"
HARD_LIMIT, CLOSEOUT_RESERVE = 10_800, 180
COST_LABELS = ("P01", "P01-shuffle", "P02", "P02-shuffle")
OWN_SCRIPTS = ("ss2118_run.py", "ss2118_audit.py", "ss2118_fresh.py",
               "ss2118_search.py", "ss2118_spaces.py", "ss2118_model.py")
LIBRARIES = ("ft1578_runtime.py", "cp2106_model.py", "bf2107_search.py", "bf2107_runtime.py",
             "cd1917_intake.py", "cd2089_run.py", "wc2048_sheets.py", "wl2011_cases.py",
             "dr2012_model.py", "pg2109_consistency.py", "pg2109_gate.py")


def checkpoint(name, **data):
    spent = awake() - read(OUT / "START.json")["start_awake"]
    row = dict(utc=utc(), awake_s=round(spent, 3), remaining_awake_s=round(HARD_LIMIT - spent, 3), **data)
    write(OUT / f"{name}.json", row)
    print(name, data.get("status"), row["awake_s"], flush=True)
    return row


def guard(end):
    if awake() >= end:
        raise TimeoutError("Step 2118 measured awake limit")


def begin(stage):
    end = read(OUT / "START.json")["start_awake"] + HARD_LIMIT - CLOSEOUT_RESERVE
    guard(end)
    assert not (OUT / f"{stage}.json").exists()
    if not (OUT / f"{stage}_START.json").exists():
        checkpoint(f"{stage}_START", status="RUNNING", research_deadline_awake=end)
    return end


def pinned_json(spec):
    return read(ROOT / verify(spec)["path"])


def freeze():
    import pysat
    import pysolvers

    begin("STAGE0")
    assert not (OUT / "FREEZE.json").exists()
    base = read(SHARED / "BUILD.json")
    for spec in (*base["sources"], base["archive"]):
        verify(spec)
    verify(base["backend"], Path(pysolvers.__file__))
    old = read(OLD / "PROTOCOL.json")
    panel = read(OLD / "STAGE2.json")["inputs"]
    verify(panel)
    sources = ROOT / "scripts"
    archive = WORK / "ss2118-v1.pyz"
    package = (*OWN_SCRIPTS, "sc2112_model.py", "sc2112_search.py", "sc2112_toys.py")
    with ZipFile(archive, "w") as out:
        def item(name, data):
            info = ZipInfo(name, date_time=(2026, 11, 30, 0, 0, 0))
            out.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)

        item("__main__.py", b"from ss2118_run import main\nmain()\n")
        for name in package:
            item(name, (sources / name).read_bytes())
    books = old["pilot"]["books"]
    plants = [dict(label=f"F{i:02}", book=book, size=size, language=books[str(book)]["language"],
                   shuffle_seed=seed(f"fresh/F{i:02}/shuffle"))
              for i, (book, size) in enumerate(BOOK_AND_SIZE, 1)]
    assert Counter(p["language"] for p in plants) == {"EN": 5, "FI": 5}
    checkpoint("FREEZE", status="FROZEN_BEFORE_SOLVING_OR_DRAWING", build_id="ss2118-v1",
               archive=pin(archive), sources=[pin(sources / s) for s in dict.fromkeys((*package, *LIBRARIES))],
               old_build=pin(SHARED / "BUILD.json"), old_toys=pin(SHARED / "TOYS.json"),
               old_opened_audit=pin(SHARED / "OPENED_AUDIT.json"),
               known=read(SHARED / "STAGE0.json")["known"]["file"],
               old_protocol=pin(OLD / "PROTOCOL.json"), old_panel_index=panel,
               geometry=old["geometry"], n=N, readers=READERS, sizes=SIZES, clocks=DEPTH,
               word_class=WORD_CLASS, prior_weights=WORD_WEIGHTS, slices_cpu_s=SLICES,
               prior_rule="Preorder tree DFS, select space first if its word-length weight exceeds the surviving longer weights. Ties choose a letter.",
               order_trace_cpu_s=GRID, cpu_seconds=CPU_SECONDS, workers=1,
               backend=pin(pysolvers.__file__), python=sys.version.split()[0], pysat=pysat.__version__,
               stage1=dict(labels=COST_LABELS, all_plants_need_witness=True, all_shuffles_need_exhaustion=True),
               stage2=dict(root_seed=ROOT_SEED, plants=plants, books=books, max_source_draws_per_sheet=64,
                           min_plant_witnesses=8, max_shuffle_witnesses=2, shuffle_sweeps=SHUFFLE_SWEEPS),
               stage3=dict(eye=old["eye"], framing="values[1:31] per published body",
                           shuffle_seeds=[seed(f"eye/shuffle/{i}") for i in range(1, 21)],
                           prior_eye_evidence="Published order, framing, opening tree, lengths, zero doubles and file pin.",
                           unexamined="Fixed-space shared Separator consistency under this decision budget."),
               external_input_reads=0)


def load():
    import pysolvers

    plan = read(OUT / "FREEZE.json")
    assert plan["status"] == "FROZEN_BEFORE_SOLVING_OR_DRAWING"
    assert Path(sys.argv[0]).resolve() == ROOT / plan["archive"]["path"]
    for spec in (plan["archive"], *plan["sources"]):
        verify(spec)
    verify(plan["backend"], Path(pysolvers.__file__))
    assert plan["slices_cpu_s"] == list(SLICES) and plan["cpu_seconds"] == CPU_SECONDS
    # The legacy tree helper only needs its Python source. Its frozen native
    # refuter and lexicon are irrelevant to a word-length-only placement order.
    from bf2107_search import Tree
    geometry = pinned_json(plan["geometry"])
    return plan, Tree.published(geometry), geometry


def do_stage0():
    from cd1917_intake import encode
    import bf2107_search as bf

    end = begin("STAGE0")
    plan, tree, _ = load()
    panel = pinned_json(plan["old_panel_index"])
    audited = pinned_json(plan["old_opened_audit"])["rows"]
    opened = [item for label in sorted(audited) for item in (label, f"{label}-shuffle")]
    count = placement_count(tree, WORD_CLASS)
    checkpoint("PLACEMENTS", status="COUNTED_BEFORE_SOLVING", raw_tree_word_count=count,
               counts={label: count for label in opened}, unique_opening_cells=len(tree.parents),
               word_class=WORD_CLASS, includes=(
                   "All shared tree placements, fork sibling exclusion, and word-class limits. "
                   "Glyph contradictions can remove whole branches later."))
    start = process_time()
    toys = []
    for case in pinned_json(plan["old_toys"])["rows"]:
        result = audit_toy(bf, case, lambda: guard(end))
        toys.append(result)
        print("TOY", result["toy"], dict(result["verdicts"]), flush=True)
    keys = {}
    for label in sorted(audited):
        guard(end)
        spec = panel["cases"][label]["file"]
        keys[label] = audit_true(tree, pinned_json(spec), lambda: guard(end)) | {"input": spec}
        print("TRUE", label, keys[label]["status"], keys[label]["cpu_s"], flush=True)
    fixture = pinned_json(plan["known"])
    key = fixture["known_key"]
    replayed = encode(key["readers"], key["q"], key["moves"], fixture["plaintext"])
    assert replayed == fixture["ciphertext"]
    cells = sum(map(len, replayed))
    doubles = sum(a == b for row in replayed for a, b in pairwise(row))
    assert cells == 1027 and len(replayed) == 9 and doubles == 0
    assert sum(i != v for i, v in enumerate(key["moves"][26])) == 16
    checkpoint("STAGE0", status="PASS", toys=toys, toy_count=len(toys),
               toy_verdicts=sum(sum(row["verdicts"].values()) for row in toys), true_paths=keys,
               full_sheet=dict(cells=cells, doubles=doubles, file=plan["known"]),
               placements=pin(OUT / "PLACEMENTS.json"), cpu_s=round(process_time() - start, 6), eye_reads=0)


def run_case(stage, label, tree, bodies, count, end, keep_key):
    row, events = screen(tree, bodies, count, end, awake, keep_key)
    target = WORK / stage
    target.mkdir(exist_ok=True)
    log = target / f"{label}-placements.json"
    write(log, events)
    row["placement_timings"] = pin(log)
    if row["witness"] and keep_key:
        witness = row["witness"].pop("shared_state")
        path = target / f"{label}-witness.json"
        write(path, witness)
        row["witness"]["synthetic_shared_state"] = pin(path)
    print(stage, label, row["status"], row["cpu_s"], row["offered"],
          row["fully_refuted"], row["unresolved"], flush=True)
    return row


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = begin("STAGE1")
    plan, tree, _ = load()
    panel = pinned_json(plan["old_panel_index"])
    counts = read(OUT / "PLACEMENTS.json")["counts"]
    results = {}
    for label in plan["stage1"]["labels"]:
        guard(end)
        item = panel["cases"][label]
        spec = item["file"]
        bodies = pinned_json(spec)["glyphs"]
        results[label] = run_case("cost", label, tree, bodies, counts[label], end, True) | {
            "input": spec, "role": item["role"]}
        write(WORK / "cost-progress.json", results)
        if results[label]["reason"] == "AWAKE":
            break
    passed = len(results) == 4 and all(
        row["status"] == ("EXHAUSTED" if label.endswith("-shuffle") else "WITNESS")
        for label, row in results.items())
    checkpoint("STAGE1", status="PASS" if passed else "COST_MISS", rows=results,
               cpu_cap_s=CPU_SECONDS, cpu_s=round(sum(row["cpu_s"] for row in results.values()), 6),
               eye_reads=0, fresh_draws=0)
    if not passed:
        checkpoint("STAGE2", status="SKIPPED", reason="Stage 1 cost bar did not pass", drawn=0)
        checkpoint("STAGE3", status="SKIPPED", reason="Stage 2 power bar did not pass", eye_reads=0)


def stage2():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    end = begin("STAGE2")
    plan, tree, geometry = load()
    config = plan["stage2"]
    cases = draw_cases(config, tree, geometry, WORK, lambda: guard(end))
    checkpoint("FRESH_INPUTS", status="SEALED_AFTER_DRAW", cases=cases, order=list(cases))
    count = placement_count(tree, WORD_CLASS)
    results = {}
    for label, spec in cases.items():
        guard(end)
        bodies = pinned_json(spec["input"])["glyphs"]
        results[label] = run_case("power", label, tree, bodies, count, end, True) | {"role": spec["role"]}
        write(WORK / "power-progress.json", results)
        if results[label]["reason"] == "AWAKE":
            break
    counts = {kind: dict.fromkeys(("WITNESS", "EXHAUSTED", "CAPPED"), 0)
              for kind in ("plant", "shuffle")}
    for row in results.values():
        counts[row["role"]][row["status"]] += 1
    done = len(results) == 20 and all(row["reason"] != "AWAKE" for row in results.values())
    passed = (done and counts["plant"]["WITNESS"] >= config["min_plant_witnesses"]
              and counts["shuffle"]["WITNESS"] <= config["max_shuffle_witnesses"])
    checkpoint("STAGE2", status="PASS" if passed else "POWER_MISS" if done else "AWAKE_LIMIT",
               rows=results, counts=counts, drawn=len(cases), eye_authorized=passed)
    if not passed:
        checkpoint("STAGE3", status="SKIPPED", reason="Stage 2 power bar did not pass", eye_reads=0)


def stage3():
    previous = read(OUT / "STAGE2.json")
    assert previous["status"] == "PASS" and previous["eye_authorized"]
    assert not (OUT / "EYE_ACCESS.json").exists()
    end = begin("STAGE3")
    plan, tree, _ = load()
    from pg2109_consistency import eye_openings

    config = plan["stage3"]
    count = placement_count(tree, WORD_CLASS)
    guard(end)
    checkpoint("EYE_ACCESS", status="SINGLE_READ", input=config["eye"]["input_pin"],
               framing=config["framing"], prior=config["prior_eye_evidence"],
               new_prediction=config["unexamined"])
    bodies = [row[1:] for row in eye_openings(config)]
    assert all(a != b for row in bodies for a, b in pairwise(row))
    tree.gather(bodies)
    eye = run_case("eyes", "Eye", tree, bodies, count, end, False)
    matches = []
    write(WORK / "eye-progress.json", dict(eye=eye, matches=matches))
    for i, randomizer in enumerate(config["shuffle_seeds"], 1):
        if awake() >= end:
            break
        decoy = matched_shuffle(tree, bodies, randomizer)
        matches.append(run_case("eyes", f"Eye-shuffle-{i:02}", tree, decoy, count, end, False)
                       | dict(index=i, seed=randomizer))
        write(WORK / "eye-progress.json", dict(eye=eye, matches=matches))
        if matches[-1]["reason"] == "AWAKE":
            break
    done = len(matches) == 20 and all(row["reason"] != "AWAKE" for row in [eye, *matches])
    counts = Counter(row["status"] for row in matches)
    checkpoint("STAGE3", status="COMPLETE" if done else "AWAKE_LIMIT", eye_reads=1, eye=eye,
               shuffles=matches, counts={status: counts[status] for status in ("WITNESS", "EXHAUSTED", "CAPPED")},
               named_plaintext_attempts=0, retained_eye_keys=0)


def closeout():
    start = read(OUT / "START.json")
    guard(start["start_awake"] + HARD_LIMIT)
    retained = [pin(p) for p in sorted(WORK.rglob("*")) if p.is_file()]
    removed = []
    if sum(item["bytes"] for item in retained) > 1 << 30:
        for spec in retained[:]:
            path = ROOT / spec["path"]
            if path.is_relative_to(WORK / "tmp"):
                path.unlink()
                retained.remove(spec)
                removed.append(spec)
    checkpoint("CLOSEOUT", status="COMPLETE", workers=1, retained=retained,
               retained_bytes=sum(spec["bytes"] for spec in retained), removed=removed,
               eye_reads=(read(OUT / "STAGE3.json") or {}).get("eye_reads", 0))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "stage0", "stage1", "stage2", "stage3", "closeout"))
    parser.add_argument("--start", help="UTC start time for a new freeze")
    args = parser.parse_args()
    runtime.environment(WORK / "tmp")
    if args.start:
        assert args.stage == "freeze" and not (OUT / "START.json").exists()
        anchor = datetime.fromisoformat(args.start.replace("Z", "+00:00"))
        elapsed = (datetime.fromisoformat(utc()) - anchor).total_seconds()
        write(OUT / "START.json", dict(utc=anchor.isoformat(), start_awake=awake() - elapsed,
                                      hard_awake_s=HARD_LIMIT, workers=1))
    try:
        {"freeze": freeze, "stage0": do_stage0, "stage1": stage1, "stage2": stage2,
         "stage3": stage3, "closeout": closeout}[args.stage]()
    except Exception as error:
        # Record failures after the stage starts without overwriting frozen barriers.
        stage = args.stage.upper()
        if (OUT / f"{stage}_START.json").exists() and not (OUT / f"{stage}.json").exists():
            info = read(OUT / "EYE_ACCESS.json")
            checkpoint(stage, status="AWAKE_LIMIT" if isinstance(error, TimeoutError) else "ERROR",
                       error=repr(error), eye_reads=int(info is not None))
        raise


if __name__ == "__main__":
    main()

"""Run the readers-withheld practice puzzle through the frozen pin solver."""
from collections import Counter
import json
from pathlib import Path
import shutil
import sys

import kn25_1493_grade as archive
import pf1474_select as c1
import ro25_inputs
import ro25b_refute
import ro25b_roots
import ro25b_run as baseline
import ro25b_runtime as runtime
from ag1502_common import selected_record
from ag1502_select import choose, distance, first_choice, merge
from ds1484_packets import replay
from hy1497_case import load_case
from pin1503_select import agreed, enumerate_pool, pin_grade
from ro25_inputs import NULL, from_data, menu, verify_shuffle
from ro25b_runtime import GIB, PYTHON, ROOT, Job, awake, checked, committed, pin, read, write

WORK = ROOT / "generated/pr1521"
OUT = ROOT / "results/pinsolve25rw_1521_20261120"
PRIOR = ROOT / "results/readersoff25b_1506_20261120"
ARCHIVE_ROOT = ROOT.with_name("NoitaEyePuzzle-lane2")
PIN_FREEZE = ROOT / "results/pinsolve38_1503_20261120/FREEZE.json"
PIN_ENGINE = ROOT / "scripts/pin1503_engine.py"
CASES = ("en0", "en1", "fi0", "fi1", NULL)
ARMS = ("lazy", "eager")
CAP, TEXTS, MINIMUM = 900, 2000, 1007
PIN_RULE = "whole-minus-six"


def setup():
    runtime.WORK, runtime.OUT, runtime.HARD = WORK, OUT, 13500
    runtime.setup()
    ro25_inputs.WORK = WORK
    ro25b_refute.PROP = WORK / "build/prop1458"
    ro25b_roots.ROOT_EXPORT = WORK / "build/root_export"
    baseline.C1_TABLES = c1.ASSETS = WORK / "assets"
    archive.WORK, archive.parse = WORK, load_case


def stage(name, budget):
    runtime.checkpoint(name + "_START", status="RUNNING", stage_budget_seconds=budget)
    if runtime.remaining() < budget or shutil.disk_usage(WORK).free < 6 * GIB:
        raise RuntimeError(f"{name}: insufficient awake time or free disk")
    return awake() + budget


def publish(names, message, scripts=()):
    paths = [OUT / f"{name}.json" for name in names]
    paths += [ROOT / "scripts" / name for name in scripts]
    return runtime.publish(paths, message)


def frozen_dependencies():
    pinning = read(PIN_FREEZE)
    assert (pinning["rule"], pinning["tail"], pinning["pin_cap"],
            pinning["pin_text_cap"], pinning["minimum"]) == (PIN_RULE, 6, CAP, TEXTS, MINIMUM)
    assert pinning["extra_selector"] is None
    union = read(PRIOR / "FREEZE.json")
    assert (union["cards"], union["known"], union["solver_seconds"], union["text_limit"],
            union["workers"], union["readers"]) == (
                29, 410, 1200, 400, 2, "family F withheld")
    patch = {row["path"]: row for row in read(PRIOR / "IO_ADAPTER.json")["code"]}
    prior_checks = read(PRIOR / "STAGE0.json")
    records = [*pinning["engine"], *pinning["scripts"], pinning["pinned_engine_patch"],
               union["c1_guards"], union["source_family"], union["source_1493"],
               *union["upstream_helpers"], *prior_checks["dependencies"],
               *prior_checks["refuter_and_tables"]["code"]]
    records += [patch.get(row["path"], row) for row in union["code"]]
    files = {}
    for row in records:
        path = Path(row["path"])
        if path.is_relative_to(ARCHIVE_ROOT):
            path = path.relative_to(ARCHIVE_ROOT)
        local = checked(dict(row, path=str(path)))
        files[local] = pin(local)
    for entry in prior_checks["refuter_and_tables"]["copies"]:
        record = entry["local"]
        upstream = checked(record)
        dest = WORK / upstream.parent.name / upstream.name
        if not dest.exists():
            shutil.copy2(upstream, dest)
        files[dest] = pin(checked(dict(record, path=str(dest))))
    return list(files.values())


def archived_inputs():
    # The published output seal pins the exact root exports and search snapshots.
    seal_path = PRIOR / "FRESH_OUTPUTS.json"
    committed(seal_path, "522b3cbc2")
    seal = read(seal_path)
    root_path = checked(seal["roots"])
    assert root_path.name == "FRESH_ROOTS.json"
    checked(dict(seal["roots"], path=str(PRIOR / root_path.name)))
    entries = read(root_path)
    seals = {}
    for label, row in zip(baseline.ORDER, seal["cases"], strict=True):
        path = checked(row)
        assert path.name == f"FRESH_{label.upper()}_SEAL.json"
        checked(dict(row, path=str(PRIOR / path.name)))
        seals[label] = read(path)
    packets = read(checked(read(PRIOR / "FRESH_INPUT_SEAL.json")["packet"]))
    verify_shuffle(from_data(packets["en0"]), from_data(packets[NULL]))
    # Relocate only the scoring-table paths. Reader positions come from each
    # kept layout's published packet, exactly as they did in step 1512.
    local = WORK / "inputs" / "archive"
    local.mkdir(exist_ok=True)
    for label, layouts in entries.items():
        for layout, entry in layouts.items():
            source = checked(entry["packet"])
            root = checked(entry["root"])
            dest = local / f"{label}_{layout}.json"
            data = read(source)
            lang = c1.language(load_case(source))
            data["lm"], data["source_model"] = c1.paths(lang)
            if dest.is_file():
                assert read(dest) == data
            else:
                write(dest, data)
            entry.update(archive_packet=entry["packet"], packet=pin(dest))
            assert root.is_relative_to(ARCHIVE_ROOT / "generated/ro25b_1506/fresh/roots")
    return packets, entries, seals


def archived_answers():
    import ro25b_fresh as prior

    prior.PROTOCOL = PRIOR / "FRESH_PROTOCOL.json"
    prior.SECRET = ARCHIVE_ROOT / "generated/ro25b_1506/evaluator/seed.json"
    packets, answers = prior.generate()
    seal = read(PRIOR / "FRESH_INPUT_SEAL.json")
    assert json.loads(json.dumps(packets)) == read(checked(seal["packet"]))
    assert {label: prior.normalized_hash(row) for label, row in answers.items()} == seal["answer_sha256"]
    return answers


def load_view(entries, seals):
    """Restore the two original encounter-order streams for every legal layout."""
    view = {}
    for layout, entry in entries.items():
        if entry["root_state"] != "ROOT_COMPLETE":
            continue
        template = c1.Pool(Path(entry["packet"]["path"]), load_case(checked(entry["packet"])), [], {})
        arms, stats = [], {}
        for arm in ARMS:
            pool, report = archive.solution_pool(entry, {arm: seals[layout][arm]})
            arms.append([dict(row, layout=layout, arm=arm) for row in pool.entries])
            stats.update(report)
        view[layout] = (template, tuple(arms), stats)
    return view


def pin_inputs(label, view, entries, folder):
    specs = {}
    for layout, (template, arms, _) in view.items():
        rows = [row for arm in arms for row in arm]
        # Step 1521 calls for unanimity over the available pool, including
        # a single populated arm in each English miss. Give that one whole
        # pool to both arguments of the frozen agreement function.
        pins = agreed(template.case, (rows, rows), PIN_RULE)
        path = folder / f"{label}_{layout}.pins.json"
        write(path, pins)
        specs[layout] = dict(pins=pin(path), packet=entries[layout]["packet"],
                             root=entries[layout]["root"], arm_counts=list(map(len, arms)))
    return specs


def pin_search(specs, folder, deadline=None):
    """Run a bounded child for each kept layout that supplied any pins."""
    jobs, keys, results = [], [], {}
    for label, layouts in specs.items():
        results[label] = {}
        for layout, spec in layouts.items():
            pins = read(checked(spec["pins"]))
            output = folder / f"{label}_{layout}.json"
            results[label][layout] = dict(spec, status="SKIPPED_NO_PINS", timing=None, output=None)
            if not pins:
                continue
            paths = [checked(spec[field]) for field in ("packet", "root", "pins")]

            def command(start, paths=paths, output=output):
                return [PYTHON, "-B", PIN_ENGINE, *paths, output, CAP, TEXTS, start]

            keys.append((label, layout, output))
            jobs.append(Job(output.with_suffix(""), CAP, command, deadline, isolated=True))
    for offset in range(0, len(jobs), 2):
        batch = runtime.pair_jobs(*jobs[offset:offset + 2])
        for (label, layout, output), timing in zip(keys[offset:offset + 2], batch, strict=True):
            raw = read(output) if output.is_file() else {}
            results[label][layout].update(
                status=raw.get("status", "BEFORE_SNAPSHOT"),
                timing=dict(timing, budget_seconds=CAP), output=pin(output) if raw else None)
    return results


def select_view(view, solves, folder, recorded=None):
    if not view:
        return dict(selected=None, rule="abstain", distinct=0, readable=0), {}, []
    fallback = (
        [row for _, arms, _ in view.values() for row in arms[0]],
        [row for _, arms, _ in view.values() for row in arms[1]],
    )
    original = [arm for _, arms, _ in view.values() for arm in arms]
    template = next(iter(view.values()))[0]
    pinned = {layout: [dict(row, layout=layout) for row in enumerate_pool(case_pool, solves[layout])]
              for layout, (case_pool, _, _) in view.items()}
    streams = (*original, *pinned.values())
    fallback = tuple([dict(row, rank=i) for i, row in enumerate(arm, 1)] for arm in fallback)
    pick, rule = choose("shared", fallback, first_choice(template, streams))
    chosen_template = view[pick["layout"]][0] if pick else template
    if recorded is None:
        record = selected_record(chosen_template, pick, rule, folder)
        if pick:
            record["selected"]["layout"] = pick["layout"]
    else:
        record = dict(recorded)
        assert rule == record["rule"] and bool(pick) == bool(record["selected"])
        if pick:
            chosen = record["selected"]
            assert (pick["layout"], pick["text_sha256"]) == (chosen["layout"], chosen["text_sha256"])
            assert read(checked(chosen["witness"])) == pick["witness"]
    union = merge(template, streams).entries
    record.update(distinct=len(union), readable=sum(row["old4"] >= archive.FLOOR for row in union))
    return record, pinned, union


def best(rows, reference):
    return max((len(reference) - distance(row["flat"], reference) for row in rows), default=None)


def grade_view(view, solves, decision, pinned, union, answer):
    true_layout = answer["layout"] if answer else None
    reference = replay(answer["packet"], answer["key"]) if answer else None
    layouts = {}
    for layout, (template, arms, stats) in view.items():
        solve = solves[layout]
        pins = read(checked(solve["pins"]))
        timing = solve["timing"]
        pre = [row for arm in arms for row in arm]
        more = pinned[layout]
        layouts[layout] = dict(
            pins=len(pins), original_counts=list(map(len, arms)), new_texts=len(more),
            new_readable=sum(row["old4"] >= archive.FLOOR for row in more),
            pre_best=best(pre, reference) if answer else None,
            pinned_best=best(more, reference) if answer else None, status=solve["status"],
            evaluable=all(item["evaluable"] for item in stats.values()) and (
                timing is None or bool(solve["output"] and timing["watchdog"] in (None, "AWAKE_TIMEOUT"))))
        if answer:
            layouts[layout].update(pin_grade(template.case, pins, reference))
    pick = decision["selected"]
    if pick:
        case = view[pick["layout"]][0].case
        key = read(checked(pick["witness"]))
        flat = replay(case.packet(), key)
        assert flat == c1.verify_key(case, key)
        assert any(row["flat"] == flat for row in union)
        if answer:
            residuals = [i for i, (a, b) in enumerate(zip(flat, reference, strict=True)) if a != b]
            pick = dict(pick, correct=len(reference) - len(residuals), residuals_certified=len(residuals),
                        residual_positions=residuals)
    qualifies = bool(answer and pick and pick["layout"] == true_layout and pick["correct"] >= MINIMUM)
    combined = best(union, reference) if answer else None
    true_best = max((n for n in (layouts.get(true_layout, {}).get("pre_best"),
                                 layouts.get(true_layout, {}).get("pinned_best")) if n is not None), default=0)
    return dict(layouts=layouts, true_layout=true_layout, pre_best=max(
                    (row["pre_best"] for row in layouts.values() if row["pre_best"] is not None), default=None),
                pinned_best=max((row["pinned_best"] for row in layouts.values()
                                 if row["pinned_best"] is not None), default=None),
                combined_best=combined, pick=pick, rule=decision["rule"], qualifies=qualifies,
                wrong_pick=bool(pick and not qualifies), readable=decision["readable"],
                miss=("selection" if true_best >= MINIMUM else "search") if answer and not qualifies else None,
                evaluable=all(row["evaluable"] for row in layouts.values()))


def roots(packets, folder, *, export, deadline=None):
    layouts = menu()
    index = {row["id"]: row for row in layouts}

    def scan(labels):
        census, entries = {}, {}
        for label in labels:
            case = from_data(packets[label])
            result = yield from ro25b_refute.refute(case, layouts, folder / "census" / label,
                                                    deadline=deadline)
            census[label] = dict(survivors=result["survivors"],
                                 statuses=dict(Counter(row["status"] for row in result["rows"])),
                                 summary=pin(folder / "census" / label / "summary.json"))
            if export:
                entries[label] = {}
                for layout in result["survivors"]:
                    entries[label][layout] = yield from ro25b_roots.prepare(
                        case, index[layout], folder / "roots" / label / layout, deadline)
        return census, entries

    left, right = runtime.supervise(scan(CASES[::2]), scan(CASES[1::2]))
    return left[0] | right[0], left[1] | right[1]


def main():
    setup()
    action, = sys.argv[1:]
    try:
        if action == "correctness":
            from pr1521_checks import correctness
            correctness()
        elif action in {"pilot", "dev"}:
            from pr1521_stages import develop, pilot
            (pilot if action == "pilot" else develop)()
        else:
            from pr1521_fresh import run_action
            run_action(action)
    except Exception as error:
        runtime.checkpoint(action.upper() + "_ERROR", status="ERROR", error=repr(error))
        raise


if __name__ == "__main__":
    main()

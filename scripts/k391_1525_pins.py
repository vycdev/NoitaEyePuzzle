"""Apply the 1514 puzzle repair to eligible abstentions at 391 known letters."""
from dataclasses import dataclass
from pathlib import Path
import shutil

from ag1502_common import selected_record
from ag1502_select import choose, distance, first_choice
from ds1484_packets import replay
from hy1497_grade import eligible
import k391_1525_run as experiment
from pin1503_select import agreed, enumerate_pool, grade

CAP = 900
TEXTS = 2000
TAIL = 6
RADIUS = 20
RULE = "whole-minus-six"
PIN_ENGINE = Path("scripts/pin1503_engine.py")
PIN_PACKET_HELPER = Path("scripts/hy1497_packets.py")
PS1514 = Path("scripts/ps3025_run.py")
PS1521 = Path("scripts/pr1521_run.py")
AG1502 = Path("results/agree38_1502_20261120/FREEZE.json")
PRIOR_REVISION = "14c89a98b"

OUT, WORK = experiment.OUT, experiment.WORK
watch, run, previous = experiment.watch, experiment.run, experiment.previous
pin, read, verify, write = experiment.pin, experiment.read, experiment.verify, experiment.write


def verify_frozen(control):
    specs = [
        previous.git_pin(PRIOR_REVISION, experiment.PIN_FREEZE),
        previous.git_pin("2d876445e", PS1514),
        previous.git_pin("9b86a2f8c", PS1521),
        previous.git_pin("a7de58efc", AG1502),
    ]
    run.published(experiment.PIN_CONTROL)
    specs.append(pin(experiment.PIN_CONTROL))
    frozen = read(experiment.PIN_FREEZE)
    implemented = read(experiment.PIN_CONTROL)
    assert (frozen["rule"], frozen["tail"], frozen["pin_cap"], frozen["pin_text_cap"], frozen["minimum"]) == (
        RULE, TAIL, CAP, TEXTS, experiment.inputs.MINIMUM)
    assert implemented["truth_removed_hamming_radius"] == RADIUS
    assert frozen["extra_selector"] is None and read(AG1502)["candidate"] == "shared"
    # These tables were renamed when exported in 1493. Match the data byte for byte.
    assets = {Path(spec["path"]).name: spec for spec in control["assets"]}
    for field in ("assets", "engine", "scripts"):
        for spec in frozen[field]:
            expected = assets[Path(spec["path"]).name] if spec["path"].endswith(".bin") else spec
            assert expected["sha256"] == spec["sha256"]
            specs.append(verify(expected))
    patch = Path(verify(frozen["pinned_engine_patch"])["path"])
    patched = "\n".join(line[1:] for line in patch.read_text().splitlines()[3:]) + "\n"
    assert patched == PIN_ENGINE.read_text()
    agreement = read(AG1502)
    specs.extend(verify(spec) for spec in agreement["scripts"])
    specs.append(previous.git_pin("0ecb9db27", PIN_PACKET_HELPER))
    return specs


def verify_settings():
    run.published(experiment.FREEZE)
    record = read(experiment.FREEZE)
    assert tuple(record["prefixes"]) == experiment.PREFIXES
    for item in (*record["dependencies"], *record["assets"], record["root_exporter"]):
        verify(item)
    for source in (experiment.BASE / "FREEZE.json", experiment.PIN_FREEZE):
        run.published(source)


@dataclass
class View:
    tag: str
    template: object
    arms: tuple
    entry: dict

    def pins(self):
        # There may be just one populated arm, as in the step 1521 English misses.
        rows = [row for arm in self.arms for row in arm]
        return agreed(self.template.case, (rows, rows), RULE)

    def filtered(self, key):
        reference = replay(self.template.case.packet(), key)
        arms = tuple([row for row in arm if distance(row["flat"], reference) > RADIUS] for arm in self.arms)
        return View(self.tag, self.template, arms, self.entry)


@dataclass
class Repair:
    views: dict
    solves: dict
    picks: dict
    texts: dict

    def grade(self, keys):
        rows = {}
        for label, view in self.views.items():
            key = keys.get(view.tag)
            case = view.template.case
            reference = replay(case.packet(), key) if key else None
            if key:
                assert previous.grade_module().c1.verify_key(case, key) == reference
            solve = self.solves[label]
            pins = read(verify(solve["pins"])["path"])
            row = grade(view.template, view.arms, self.texts[label], self.picks[label], pins, reference)
            pick = row["pick"]
            if pick:
                pick["exact_messages"] = len(case.ciphertext)
            qualifies = bool(key and pick and pick["correct"] >= experiment.inputs.MINIMUM
                             and pick["exact_messages"] == 9
                             and pick["residuals_certified"] == experiment.inputs.TOTAL - pick["correct"])
            timing = solve["timing"]
            if key and not qualifies:
                row["miss"] = "selection" if (row["best"] or 0) >= experiment.inputs.MINIMUM else "search"
            row.update(qualifies=qualifies, wrong_pick=bool(pick and not qualifies), status=solve["status"],
                       evaluable=timing is None or bool(solve["output"] and timing["watchdog"] in (None, "time")),
                       peak_rss_bytes=timing["peak_rss_bytes"] if timing else None,
                       removed=solve.get("removed"), from_unchanged_view=solve.get("from_unchanged_view"))
            rows[label] = row
        return rows


def available_views(entries, seal, decisions):
    grades = previous.grade_module()
    views = {}
    for tag, decision in decisions.items():
        if decision["C1"] is not None or not decision["distinct"]:
            continue
        pool, _ = grades.solution_pool(entries[tag], seal["union_inputs"][tag])
        assert len(pool.entries) == decision["distinct"]
        arms = tuple([dict(row, arm=arm, rank=i) for i, row in enumerate(
            (row for row in pool.entries if arm in row["engines"]), 1)] for arm in run.ENGINES)
        # Retain each arm's own order for the frozen top-20 fallback.
        ordered = []
        for arm, rows in zip(run.ENGINES, arms, strict=True):
            spec = seal["union_inputs"][tag][arm]
            if spec["output"]:
                order = {record["text_sha256"]: i for i, record in enumerate(
                    eligible(read(verify(spec["output"])["path"]), spec["timing"]["budget_seconds"]), 1)}
                assert len(order) == len(rows)
                rows = sorted((dict(row, rank=order[row["text_sha256"]]) for row in rows),
                              key=lambda row: row["rank"])
            ordered.append(rows)
        views[tag] = View(tag, pool.subset([]), tuple(ordered), entries[tag])
    return views


def export_engine(solver):
    frozen = read(experiment.PIN_FREEZE)
    specs = frozen["engine"] + [next(spec for spec in frozen["scripts"] if Path(spec["path"]) == PIN_ENGINE),
                                pin(PIN_PACKET_HELPER)]
    exports = []
    for spec in specs:
        source = Path(verify(spec)["path"])
        target = solver / source
        shutil.copyfile(source, target)
        exports.append(verify(dict(spec, path=str(target))))
    return exports


def solve_views(phase, views, solver, reused=None, removed=None):
    reused, removed = reused or {}, removed or {}
    specs, solves, jobs = {}, {}, []
    exports = export_engine(solver) if views else []
    for label, view in views.items():
        name = f"{phase.lower()}_{label}"
        pins = view.pins()
        pins_path = solver / "inputs" / f"{name}.pins.json"
        write(pins_path, pins)
        spec = dict(tag=view.tag, pins=pin(pins_path), packet=view.entry["packet"], root=view.entry["root"],
                    arm_counts=list(map(len, view.arms)), removed=removed.get(label))
        specs[label] = spec
        if label in reused:
            prior = reused[label]
            assert read(verify(prior["pins"])["path"]) == pins and prior["root"] == spec["root"]
            solves[label] = dict(prior, **spec, from_unchanged_view=True)
        elif pins:
            paths = [solver / "inputs" / Path(spec[field]["path"]).name for field in ("packet", "root", "pins")]
            for field, path in zip(("packet", "root", "pins"), paths, strict=True):
                verify(dict(spec[field], path=str(path)))

            def command(start, paths=paths, name=name):
                return [watch.PYTHON, "-B", solver / PIN_ENGINE, *paths, run.output(name).resolve(), CAP, TEXTS, start]

            jobs.append((label, watch.Job(name, CAP, command, cwd=solver)))
        else:
            solves[label] = dict(spec, status="SKIPPED_NO_PINS", output=None, timing=None)
    watch.checkpoint(phase + "_INPUTS", status="SEALED", cases=specs, solver_export=exports)
    timings = run.batch(job for _, job in jobs)
    for label, job in jobs:
        dest = run.output(job.name)
        raw = read(dest) if dest.is_file() else {}
        solves[label] = dict(specs[label], status=raw.get("status", "BEFORE_SNAPSHOT"),
                             output=pin(dest) if raw else None, timing=timings[job.name])
    watch.checkpoint(phase + "_POOLS", status="SEALED", cases=solves)
    picks, texts = {}, {}
    previous.grade_module().c1.ASSETS = solver / "assets"
    for label, view in views.items():
        more = enumerate_pool(view.template, solves[label])
        pick, rule = choose("shared", view.arms, first_choice(view.template, (*view.arms, more)))
        folder = WORK / "outputs" / f"{phase.lower()}_{label}_decision"
        picks[label] = selected_record(view.template, pick, rule, folder)
        texts[label] = more
    watch.checkpoint(phase + "_DECISIONS", status="SEALED", cases=picks, pools=pin(OUT / f"{phase}_POOLS.json"))
    experiment.publish(tuple(phase + suffix for suffix in ("_START", "_INPUTS", "_POOLS", "_DECISIONS")),
                       f"Seal step 1525 {phase.lower()} Noita repair pools and picks")
    return Repair(views, solves, picks, texts)


def panel(phase, entries, union_seal, decisions, solver):
    phase += "_PINS"
    views = available_views(entries, union_seal, decisions)
    experiment.stage(phase, eligible=list(views))
    return solve_views(phase, views, solver)


def truth_removed(repair, keys, solver):
    views, reused, counts, omitted = {}, {}, {}, []
    capacity = max(0, int((previous.remaining() - watch.RESERVE - 90) // CAP) * 2)
    for label, view in repair.views.items():
        if view.tag not in keys:
            continue
        filtered = view.filtered(keys[view.tag])
        removed = [len(a) - len(b) for a, b in zip(view.arms, filtered.arms, strict=True)]
        if not any(removed):
            reused[label] = repair.solves[label]
        elif filtered.pins():
            if not capacity:
                omitted.append(label)
                continue
            capacity -= 1
        views[label], counts[label] = filtered, removed
    experiment.stage("TRUTH_REMOVED", eligible=list(views), omitted_for_awake_limit=omitted)
    result = solve_views("TRUTH_REMOVED", views, solver, reused, counts)
    return result.grade(keys), omitted

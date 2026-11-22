"""Run the single-worker comparison on opened width-four practice material."""

from pathlib import Path
from runpy import run_path
from shutil import disk_usage
import sys

import rung1624_run as stock

ROOT, ORDER, CUTS = stock.ROOT, stock.ORDER, stock.CUTS
WORK = ROOT / "generated/rung1631"
OUT = ROOT / "results/robustending840_1631_20261122"
PREVIOUS = ROOT / "results/prefix840long_1628_20261122"
PREFIX, ENDING = 900, 90
watchdog = stock.watchdog
awake, pin, read, verify, write = stock.awake, stock.pin, stock.read, stock.verify, stock.write


def resources():
    free = disk_usage(WORK).free
    if free < 6 << 30:
        raise OSError(f"{free} bytes free, below the 6 GiB launch floor")
    return {"disk_free_bytes": free}


class Experiment(stock.Experiment):
    def __init__(self):
        stock.WORK, stock.OUT = WORK, OUT
        watchdog.resources = resources
        super().__init__()

    def timed(self, name, cap, script, *args):
        self.require(cap + stock.PROCESS_MARGIN)
        if script.startswith("lg1603_"):
            return watchdog.timed(name, cap, "rung1631_run.py", "--stock", script, *args)
        return watchdog.timed(name, cap, script, *args)

    def positive(self):
        self.begin("POSITIVE_899", 70)
        label = stock.cell("FI1")
        archive = stock.ARCHIVE
        seal = read(archive / "SEAL_899.json")
        archived = read(archive / "STAGE3.json")["panels"]["899"]["cases"][label]
        previous = read(PREVIOUS / "PREFLIGHT.json")
        manifest = read(archive / "STAGE1.json")
        outcome = read(verify(seal["outcomes"][label], f"generated/fg1605/outcomes/899-{label}.json"))
        assert seal["known"] == outcome["known"] == 899 and outcome["selection"] == seal["outputs"][label]
        assert outcome["phase_a"] == archived["phase_a"] and outcome["phase_b"] == archived["phase_b"]
        full = verify(outcome["packet"], f"generated/fg1605/inputs/899-{label}.json")
        prefix = verify(archived["phase_a"]["output"], f"generated/fg1605/outputs/899-{label}-prefix.json")
        selection = verify(outcome["selection"], f"generated/fg1605/outcomes/899-{label}-selection.json")
        grade = verify(archived["grade_receipt"], f"generated/fg1605/grades/899-{label}.json")
        assert [pin(selection), pin(grade)] == [previous["saved_positive"], previous["archived_grade"]]
        public = verify(manifest["packets"][label], f"generated/fg1605/public/{label}.json")
        answer = verify(manifest["answers"][label], f"generated/fg1605/sealed/{label}.answer.json")
        pins = read(archive / "PINS.json")
        for spec in (*pins["files"], pins["versions"]["native"]):
            verify(spec)
        run, repeated = self.timed("archive-899-FI1-ending", 30, "lg1603_worker.py",
                                   full, prefix, watchdog.ASSETS, "fi")
        assert run["status"] == "C1_PICK" and repeated["rule"] == archived["rule"] == "R2"
        checked = self.evaluate("archive-899-FI1", dict(known=899, cuts=stock.pack.masks()["899"],
                                                       archived_grade=archived["grade"]),
                                public, verify(run["output"]), full, prefix, selection, grade, answer)
        assert checked["grade"] == previous["stock_899_grade"]
        watchdog.checkpoint("POSITIVE_899", status="PASS", rule=repeated["rule"], grade=checked["grade"],
                            source_pins=len(pins["files"]),
                            inputs=[pin(path) for path in (full, prefix, selection, grade, public, answer)])


    def practice(self):
        from rung1631_panels import BODIES, ROWS_LIMIT, SEEDS, SHUFFLE_LIMIT, SOURCE_LIMIT, SOURCES
        from rung1631_select import MARGIN, MIN_BODY, MIN_TOTAL, POOLED_FLOOR
        import pf1474_select as c1

        self.begin("RULE_FREEZE")
        deadline = self.start["start_awake"] + self.start["pools_deadline_awake_seconds"]
        sources = {panel: {language: pin(ROOT / path) for language, path in books.items()}
                   for panel, books in SOURCES.items()}
        scripts = [pin(ROOT / "scripts" / name) for name in
                   ("rung1631_select.py", "rung1631_panels.py", "rung1631_run.py",
                    "pf1474_select.py", "lg1603_worker.py", "lg1603_prefix.py", "lr1434_score.py",
                    "gp1581_grade.py", "gp1581_pack.py")]
        assets = [pin(watchdog.ASSETS / f"{prefix}_{language}.bin")
                  for prefix in ("lm", "S") for language in ("en", "fi")]
        guards = pin(ROOT / c1.GUARDS)
        cutoffs = read(verify(guards))["cutoffs"]["worst_message"]
        freeze = dict(plan=pin(OUT / "PLAN.md"), scripts=scripts, language_assets=assets, guards=guards,
                      sources=sources, seeds=SEEDS, damage_bodies_one_based={
                          panel: [[i + 1 for i in group] for group in groups] for panel, groups in BODIES.items()},
                      bounds=dict(alternate_rows=ROWS_LIMIT, source_draws=SOURCE_LIMIT,
                                  shuffle_draws_per_body=SHUFFLE_LIMIT),
                      cuts=CUTS, pooled_floor=POOLED_FLOOR, body_floors=cutoffs,
                      min_hidden_per_retained_body=MIN_BODY, min_retained_letters=MIN_TOTAL,
                      competing_text_gap=MARGIN, stock_top_k=20,
                      minimum_per_language_each_panel=dict(intact=2, near=2, shuffle=2, multiple=1,
                          additional_pass=1, lost_reads=0, new_false_selections=0, shuffle_picks=0))
        watchdog.checkpoint("RULE_FREEZE", status="LOCKED", **freeze)

        self.begin("POOL_BUILD")
        left = int(deadline - awake())
        if left < 2:
            watchdog.checkpoint("POOL_BUILD", status="DEADLINE", reason="No time remained to build the pools")
            return False
        request = WORK / "eval/build.json"
        write(request, dict(sources=sources, deadline=deadline))
        try:
            run, raw = self.timed("pool-build", left, "rung1631_panels.py", "build", request)
        except RuntimeError:
            failure = (WORK / "logs/pool-build.log").read_text()[-2500:]
            watchdog.checkpoint("POOL_BUILD", status="FAILED", error=failure)
            raise
        if run["status"] != "PASS":
            watchdog.checkpoint("POOL_BUILD", status="POOL_WINDOW_CLOSED", run=run)
            return False
        assert run["elapsed_awake_s"] <= self.start["pools_deadline_awake_seconds"] + .3
        panels = raw["panels"]
        watchdog.checkpoint("POOL_BUILD", status="FROZEN_BEFORE_GRADING", run=run, panels=panels)

        outcomes = []
        for panel_name in ("pilot", "confirm"):
            self.begin(panel_name.upper(), 70)
            for spec in (*scripts, *assets, guards):
                verify(spec)
            index = panels[panel_name]["pool"]
            selector = WORK / f"eval/{panel_name}-select.json"
            evaluator = WORK / f"eval/{panel_name}-grade.json"
            write(selector, [{field: row[field] for field in ("id", "language", "packet", "candidates")}
                             for row in index])
            select_run, selected = self.timed(f"{panel_name}-select", 30, "rung1631_panels.py",
                                              "select", selector, watchdog.ASSETS)
            assert select_run["status"] == "PASS"
            watchdog.checkpoint(f"{panel_name.upper()}_SEAL", status="SEALED", run=select_run,
                                independent_terms_checked=selected["independent_terms_checked"],
                                decisions=selected["decisions"])
            write(evaluator, index)
            grade_run, graded = self.timed(f"{panel_name}-grade", 30, "rung1631_panels.py",
                                           "grade", evaluator, verify(select_run["output"]))
            assert grade_run["status"] == "PASS"
            grade_rows = [{field: val for field, val in row.items() if field != "comparison"}
                          for row in graded["rows"]]
            watchdog.checkpoint(panel_name.upper(), status="PASS" if graded["passed"] else "FAIL",
                                counts=graded["counts"], grades=grade_rows, run=grade_run)
            outcomes.append(graded["passed"])
        return all(outcomes)


def stock_worker():
    output, stop, _, script, *args = sys.argv[1:]
    assert script in {"lg1603_prefix.py", "lg1603_worker.py"}
    watchdog.WORK = WORK
    sys.argv = [script, output, stop, *args]
    run_path(str(ROOT / "scripts" / script), run_name="__main__")


if __name__ == "__main__":
    if sys.argv[3:4] == ["--stock"]:
        stock_worker()
    elif sys.argv[1:] == ["positive"]:
        Experiment().positive()
    elif sys.argv[1:] == ["practice"]:
        Experiment().practice()
    else:
        raise SystemExit("Specify a stage")

"""Freeze, run, seal, and grade the 840-letter one-row practice pairs."""

from resource import RUSAGE_CHILDREN, getrusage
from shutil import disk_usage
import subprocess
import sys
from time import process_time

from fm1577_common import ROOT, awake, read, utc, write
from ore1638_checks import legal_witness
from ore1638_search import CAP, CUTS
import ore1638_run as recipe

WORK = ROOT / "generated/cachedrowrepair1642"
OUT = ROOT / "results/cachedrowrepair_1642_20261122"
PRIOR = ROOT / "results/onerowending840_1638_20261122"
WORKER = ROOT / "scripts/cr1642_worker.py"
SEED_ATTEMPTS = {
    "en": [1642101 + 10*i for i in range(8)],
    "fi": [1642102 + 10*i for i in range(8)],
}
SHUFFLE_SEEDS = {"en": 1642201, "fi": 1642202, "FI1": 1642203}


class Run(recipe.Run):
    def freeze(self):
        self.mark("pilot recipe freeze", "started", reserve=4*CAP+180)
        historical = read(PRIOR / "FREEZE.json")
        assert read(OUT / "BENCH.json")["passed"] and sum(CUTS) == 840
        assert historical["cuts"] == list(CUTS) and historical["inclusive_cap_seconds"] == CAP
        assert historical["thresholds"] == {"known": 840, "accurate": recipe.REQUIRED}
        for pin in [*historical["code"], historical["guards"], *historical["sources"].values()]:
            recipe.checked(pin, pin["path"])
        for pin in historical["language_assets"]:
            recipe.checked(pin, pin["path"], recipe.LANE1)
        write(OUT / "FREEZE.json", dict(
            utc=utc(), authority=recipe.pin(PRIOR / "FREEZE.json"),
            protocol=recipe.pin(OUT / "PLAN.md"),
            code=[recipe.pin(ROOT / "scripts" / name) for name in
                  ("cr1642_worker.py", "cr1642_run.py", "cr1642_bench.py")],
            build=recipe.pin(WORK / "sweep.dylib"),
            benchmark=recipe.pin(OUT / "BENCH.json"), cuts=CUTS,
            sources=historical["sources"], language_assets=historical["language_assets"],
            guards=historical["guards"], source_seed_attempts=SEED_ATTEMPTS,
            control_seeds=SHUFFLE_SEEDS, generation={name: historical[name] for name in
                ("marker_order", "source_limit", "row_limit", "shuffle_limit", "plant_4gram_range",
                 "min_seed_residuals", "weak_bodies_one_based")},
            inclusive_cap_seconds=CAP, thresholds=historical["thresholds"],
            stages=["fresh bilingual pilot", "archived FI1 only after bilingual pass"],
            archive_ignored_pins=historical["archive_FI1_inputs"]))
        recipe.CONTROL_SEEDS = SHUFFLE_SEEDS
        self.mark("pilot recipe freeze", "checkpointed")

    def launch(self, label, role):
        self.mark(f"{label} {role}", "started", reserve=CAP+30)
        request = WORK / f"{label}-{role}-input.json"
        result_path = WORK / f"{label}-{role}-output.json"
        assert not result_path.exists()
        free = disk_usage(WORK).free
        assert free >= recipe.MIN_DISK, "Insufficient free disk for the single owned worker"
        usage = getrusage(RUSAGE_CHILDREN)
        start = awake()
        deadline = start + CAP
        command = [sys.executable, "-B", str(WORKER), str(request), str(result_path),
                   str(recipe.ASSETS), repr(deadline)]
        with (WORK / f"{label}-{role}.log").open("wb") as log:
            try:
                proc = subprocess.run(command, cwd=ROOT, env=recipe.ENV, stdout=log,
                                      stderr=subprocess.STDOUT, timeout=max(.01, deadline-awake()))
                external = False
                if proc.returncode:
                    raise RuntimeError(f"{label}-{role} worker exited {proc.returncode}: {log.name}")
            except subprocess.TimeoutExpired:
                external = True
        end = awake()
        final = getrusage(RUSAGE_CHILDREN)
        cpu = final.ru_utime + final.ru_stime - usage.ru_utime - usage.ru_stime
        decision = read(result_path) if result_path.exists() else dict(sweep=None)
        if external or end > deadline:
            decision.update(status="TIME_CAP", selected=None, selected_text_sha256=None, rule="abstain", pool=[])
        assert decision["status"] in {"COMPLETE", "TIME_CAP"}
        stats = dict(label=label, role=role, cap_seconds=CAP, awake_seconds=end-start, cpu_seconds=cpu,
                     free_disk_bytes=free, watchdog=external, reaped=True)
        self.workers.append(stats)
        receipt = {field: value for field, value in decision.items() if field != "selected"}
        if decision["selected"] is not None:
            assert legal_witness(read(request)["packet"], decision["selected"]) == 9
        native = [result_path.with_suffix(suffix) for suffix in (".hits", ".counts")]
        receipt.update(stats, selected_witness=recipe.compact(decision["selected"]),
                       raw_decision=recipe.pin(result_path) if result_path.exists() else None,
                       native_streams=[recipe.pin(path) for path in native if path.exists()])
        write(OUT / f"SEAL_{label}_{role}.json", receipt)
        self.mark(f"{label} {role}", "checkpointed")
        return decision, receipt

    def pilot(self):
        self.mark("pilot inputs", "started", reserve=4*CAP+180)
        (WORK / "checker").mkdir(exist_ok=True)
        pairs = []
        for language, seeds in SEED_ATTEMPTS.items():
            rejected = []
            for source_seed in seeds:
                recipe.SEEDS = {language: source_seed}
                try:
                    packet, seed, truth, weak, build = recipe.pilot_plant(
                        language, min(self.stop-4*CAP-180, awake()+120))
                    break
                except ValueError as failure:
                    rejected.append(dict(source_seed=source_seed, reason=str(failure)))
            else:
                write(OUT / "PILOT_INPUTS.json", dict(prepared=pairs, language=language, rejected=rejected))
                raise ValueError(f"All frozen {language} source seeds failed the generation recipe")
            record = self.pair("pilot", language, packet, seed, weak, language, language)
            answer = WORK / "checker" / f"{language}-answer.json"
            write(answer, truth)
            pairs.append(record | dict(construction=build, source_seed=source_seed, rejected_seeds=rejected,
                                       checker_only_answer=recipe.pin(answer)))
        write(OUT / "PILOT_INPUTS.json", pairs)
        self.mark("pilot inputs", "checkpointed")

        decisions = {}
        for language in SEED_ATTEMPTS:
            decisions[language] = {role: self.launch(language, role)[0] for role in ("plant", "control")}
        self.mark("pilot grading", "started")
        grades = {}
        for pair in pairs:
            language = pair["label"]
            data = read(WORK / f"{language}-plant-input.json")
            case, weak = data["packet"], data["weak"]
            answer = recipe.checked(pair["checker_only_answer"],
                                    f"generated/cachedrowrepair1642/checker/{language}-answer.json")
            truth = read(answer)
            plant, control = (decisions[language][role] for role in ("plant", "control"))
            selected = recipe.grade(case, truth, plant["selected"])
            seed = recipe.make_certificate(case, data["key"])
            marker = pair["construction"]["marker"]
            assert seed["q"] == truth["q"]
            assert [x for x, (a, b) in enumerate(zip(seed["T"], truth["T"], strict=True)) if a != b] == [marker]
            assert seed["plaintext"][weak][CUTS[weak]-1] == marker
            assert all(seed["plaintext"][b] == truth["plaintext"][b] for b in range(9) if b != weak)
            assert seed["plaintext"][weak][CUTS[weak]:] != truth["plaintext"][weak][CUTS[weak]:]
            assert plant.get("seed_rule", "abstain") == "abstain"
            control_read = control["selected"] is not None
            grades[language] = dict(
                new_qualifies=plant["status"] == "COMPLETE" and selected["passed"], plant=selected,
                seed=recipe.grade(case, truth, seed), restoring_row_exercised=True,
                plant_status=plant["status"], plant_rule=plant["rule"],
                false_plant_selection=plant["selected"] is not None and not selected["passed"],
                control_status=control["status"], control_read=control_read,
                control_completed_silent=control["status"] == "COMPLETE" and not control_read)
        passed = all(row["new_qualifies"] and row["control_completed_silent"] for row in grades.values())
        write(OUT / "PILOT.json", dict(passed=passed, cases=grades))
        self.mark("pilot grading", "checkpointed")
        return passed

    def archive(self):
        self.mark("FI1 historical pins", "started", reserve=2*CAP+120)
        historical = read(PRIOR / "FREEZE.json")
        assert historical["read_only_lane_1"] == str(recipe.LANE1)
        for spec in historical["historical_receipts"]:
            recipe.checked(spec, spec["path"])
        previous = read(recipe.PREVIOUS / "FREEZE.json")["inputs"]["FI1"]
        required = historical["archive_FI1_inputs"]
        assert set(required) == {"plant", "prefix", "opened_answer"}
        assert all(spec == previous[name] for name, spec in required.items())
        notes = [ROOT / f"notes/{stem}_20261122.md" for stem in ("PREFIX840LONG", "ROBUSTENDING840")]
        for note in notes:
            content = note.read_text()
            assert all(term in content for term in ("437.026", "90.252", "1,007", "899"))
        missing = [spec["path"] for spec in required.values() if not (recipe.LANE1 / spec["path"]).is_file()]
        write(OUT / "FI1_PREFLIGHT.json", dict(
            notes=[recipe.pin(note) for note in notes], required=required, missing=missing,
            source="step 1628 FI1 sole legal ending and prefix key, corroborated by step 1631"))
        self.mark("FI1 historical pins", "checkpointed")
        if missing:
            status = "UNRUN_MISSING_ARCHIVE_PIN"
            write(OUT / "FI1.json", dict(status=status, missing=missing, plants_attempted=0, controls_attempted=0))
            return status
        return super().archive()

    def run(self):
        self.freeze()
        if self.pilot():
            archive_status = self.archive()
        else:
            archive_status = "UNRUN_PILOT_GATE"
            write(OUT / "FI1.json", dict(status=archive_status, plants_attempted=0, controls_attempted=0))
        timing = self.mark("research", "checkpointed")
        write(OUT / "TIMING.json", dict(
            start_utc=self.clock["start_utc"], hard_awake_seconds=self.clock["cap_seconds"],
            research_awake_seconds=timing["elapsed_awake_s"], search_children=len(self.workers),
            search_cpu_seconds=sum(x["cpu_seconds"] for x in self.workers),
            search_awake_seconds=sum(x["awake_seconds"] for x in self.workers), workers=self.workers,
            coordinator_and_checks_cpu_seconds=process_time()-self.cpu_start,
            archive_status=archive_status, recovery_gate_credit=0, sealed_frontier=899))


if __name__ == "__main__":
    # Reuse the checked input recipe, historical seed replay and receipt schema
    # with paths and environment scoped to this process.
    recipe.WORK, recipe.OUT = WORK, OUT
    recipe.ENV = dict(recipe.ENV, TMPDIR=str(WORK), XDG_CACHE_HOME=str(WORK / "cache"))
    Run().run()

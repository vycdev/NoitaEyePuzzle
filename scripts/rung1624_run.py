"""Run the stock 29-card floor-reader pipeline at the opened 840-letter rung."""

from collections import Counter
from hashlib import sha256
from importlib.metadata import version
import os
import sys

from cf1583_worker import prefix_packet
from cr1413_common import definitions
from fg1605_runtime import SEED_TEXT, cell, install_signal_handlers
from fm1577_common import LENGTHS, ROOT, awake, read, replay, write
import gp1581_pack as pack
from gp1581_runtime import pin
import lg1603_runtime as watchdog

WORK = ROOT / "generated/rung1624"
OUT = ROOT / "results/prefix840_1624_20261122"
ARCHIVE = ROOT / "results/freshgate960_1605_20261122"
OPENED = ROOT / "results/boundaryread29_1619_20261122"
ORDER = ("FI1", "EN1", "FI0", "EN0")
CUTS = (80, 83, 96, 83, 111, 101, 97, 97, 92)
PILOT = (300, 90)
FULL = 900
GRADE = 30
CLOSEOUT = 600
PROCESS_MARGIN = 5
CONTROL_BUDGET = FULL + GRADE + 2 * PROCESS_MARGIN
ROOT_BUDGET = 2 * FULL + GRADE + 3 * PROCESS_MARGIN + CONTROL_BUDGET


def verify(spec, expected=None):
    path = ROOT / spec["path"]
    assert expected is None or path == ROOT / expected, (path, expected)
    assert pin(path) == spec, path
    return path


def compact_key(key):
    if key is None:
        return None
    return dict(reset=key["q"], displaced_rows=[[(i, old) for i, old in enumerate(row) if i != old]
                                                 for row in key["T"]])


class Experiment:
    def __init__(self):
        self.start = read(OUT / "START.json")
        watchdog.WORK, watchdog.OUT = WORK, OUT
        watchdog.LIMIT, watchdog.RESERVE = self.start["hard_awake_seconds"], CLOSEOUT
        os.environ.update(watchdog.environment())
        install_signal_handlers()
        self.cases, self.controls = {}, {}
        self.inputs = {}

    def require(self, seconds):
        remaining = watchdog.end() - awake()
        if remaining < seconds + CLOSEOUT:
            raise TimeoutError(f"{seconds} seconds of work and {CLOSEOUT} seconds of closeout "
                               f"cannot fit in {remaining:.1f} seconds")

    def begin(self, name, seconds=0):
        self.require(seconds)
        watchdog.checkpoint(f"{name}_START", status="RUNNING", reserve_seconds=seconds,
                            resources=watchdog.resources())

    def timed(self, name, cap, script, *args):
        self.require(cap + PROCESS_MARGIN)
        if script.startswith("lg1603_"):
            return watchdog.timed(name, cap, "rung1624_stock.py", script, *args)
        return watchdog.timed(name, cap, script, *args)

    def freeze(self):
        self.begin("FREEZE")
        opening = read(OPENED / "FREEZE.json")
        for spec in opening["sources"]:
            verify(spec)
        manifest = read(ARCHIVE / "STAGE1.json")
        historical = read(ARCHIVE / "PINS.json")
        versions = historical["versions"]
        assert (version("numpy"), version("python-sat"), sys.version) == (
            versions["numpy"], versions["sat"], versions["python"])
        for spec in (*historical["files"], versions["native"]):
            verify(spec)
        generator = read(verify(manifest["generator"], ARCHIVE / "GENERATOR.json"))
        verify(generator["plan"], ARCHIVE / "PLAN.md")
        gen = {spec["path"]: spec for spec in generator["files"]}
        common = verify(gen["scripts/cr1413_common.py"])
        assert gen["scripts/cr1413_prepare.py"] == opening["shuffle_code"]
        verify(opening["shuffle_code"])
        geometry_path = str(pack.GEOMETRY.relative_to(ROOT))
        assert gen[geometry_path] == opening["shuffle_geometry"]
        protected = {tuple(site) for edge in read(verify(gen[geometry_path]))["S3"]["fixed_background"]
                     for site in edge}
        assert len(protected) == opening["protected_sites"]
        frame = {"FRACTIONS": pack.FRACTIONS | {840: (840, sum(LENGTHS))}}
        definitions(common, {"prefix_lengths"}, frame)
        assert frame["prefix_lengths"](LENGTHS, 770) == opening["cuts"]
        assert tuple(frame["prefix_lengths"](LENGTHS, 840)) == CUTS
        master = sha256(SEED_TEXT.encode()).digest()
        assert master.hex() == generator["master_sha256"]

        answers = {}
        for root in ORDER:
            spec = opening["roots"][root]["opened_answer"]
            assert spec == manifest["answers"][cell(root)]
            answers[root] = verify(spec, f"generated/fg1605/sealed/{cell(root)}.answer.json")
        request = WORK / "eval/export.json"
        write(request, dict(cuts=CUTS, answers={root: pin(path) for root, path in answers.items()}))
        export_run, exported = self.timed("crop-export", 30, "rung1624_evaluate.py",
                                          "crop", request, *answers.values())
        assert export_run["status"] == "PASS"

        for root in ORDER:
            archive = opening["roots"][root]
            standard = read(verify(archive["full"], f"generated/ea1615/inputs/{root}-standard.json"))
            standard_prefix = read(verify(archive["crop"], f"generated/ea1615/inputs/{root}-standard-prefix.json"))
            assert prefix_packet(standard) == standard_prefix
            label = cell(root)
            assert manifest["packets"][label] == archive["public"]
            public = read(verify(archive["public"], f"generated/fg1605/public/{label}.json"))
            assert (public["law"], public["kind"], public["reader_condition"]) == ("W4", "plant", "floor")
            assert public["copy_ties"] == [] and public["known_letter_masks"]["770"] == opening["cuts"]
            assert (standard["n"], standard["a"], tuple(map(len, standard["ciphertext"]))) == (29, 27, LENGTHS)
            assert standard["sites"] == [29 * x // 27 for x in range(27)]
            assert all(standard[field] == public[field] for field in ("n", "a", "sites", "ciphertext"))
            assert set(standard) == {"n", "a", "sites", "names", "moves", "ciphertext", "crib",
                                     "lm", "source_model"}
            assert standard["names"] == standard["moves"] == [] and standard["lm"] == standard["source_model"] == "-"
            packet = standard | {"crib": exported["cribs"][root]}
            cropped = prefix_packet(packet)
            assert tuple(map(len, cropped["crib"])) == CUTS
            for body, line, cut, known in zip(packet["crib"], cropped["crib"], CUTS, standard_prefix["crib"],
                                              strict=True):
                assert line[:len(known)] == known and body[cut:] == [None] * (len(body) - cut)
            assert pack.openings(packet["ciphertext"]) == public["openings"]
            assert all(length < min(CUTS[i], CUTS[j]) for i, j, length in public["openings"])

            effective = [[0 if t < cut else -1 for t in range(length)]
                         for cut, length in zip(CUTS, LENGTHS, strict=True)]
            seed = pack.seed(master, label, "suffix-shuffle")
            assert seed == archive["shuffle"]["seed"]
            shuffled, changes = pack.SOURCE["matched_null"](packet["ciphertext"], effective, protected, seed)
            assert pack.openings(shuffled) == public["openings"] and pack.distinct_adjacent(shuffled)
            for b, (old, new, cut) in enumerate(zip(packet["ciphertext"], shuffled, CUTS, strict=True)):
                assert old[:cut] == new[:cut] and old[cut:] != new[cut:]
                assert Counter(old[cut:]) == Counter(new[cut:])
                assert all(old[t] == new[t] for body, t in protected if body == b)
            null = packet | {"ciphertext": shuffled}
            path, control = WORK / f"inputs/{root}.json", WORK / f"inputs/{root}-shuffle.json"
            crop, control_crop = (WORK / f"inputs/{root}{tag}-prefix.json" for tag in ("", "-shuffle"))
            for where, obj in ((path, packet), (control, null), (crop, cropped),
                               (control_crop, prefix_packet(null))):
                write(where, obj)
            assert crop.read_bytes() == control_crop.read_bytes()
            self.inputs[root] = dict(plant=pin(path), shuffle=pin(control), prefix=pin(crop),
                                     shuffle_prefix=pin(control_crop), opened_answer=archive["opened_answer"],
                                     public=archive["public"], shuffle_seed=seed, shuffle_changes=changes)
        watchdog.checkpoint("FREEZE", status="FROZEN", inputs=self.inputs, cuts=CUTS, known=sum(CUTS),
                            order=ORDER, pilot_caps=PILOT, full_caps=(FULL, FULL),
                            grade_cap=GRADE, closeout_reserve=CLOSEOUT, protected_sites=len(protected),
                            historical_pins_verified=len(historical["files"]), versions=versions,
                            export=export_run, source_pins=opening["sources"],
                            opened_freeze=pin(OPENED / "FREEZE.json"), shuffle_code=opening["shuffle_code"],
                            shuffle_geometry=opening["shuffle_geometry"], apportionment=pin(common),
                            plan=pin(OUT / "PLAN.md"),
                            code=[pin(ROOT / f"scripts/rung1624_{name}.py")
                                  for name in ("run", "evaluate", "stock")])

    def evaluate(self, tag, request, *paths):
        target = WORK / f"eval/{tag}.json"
        write(target, request | {"inputs": [pin(path) for path in paths]})
        run, result = self.timed(f"{tag}-grade", GRADE, "rung1624_evaluate.py", "grade", target, *paths)
        assert run["status"] == "PASS"
        return result

    def preflight(self):
        self.begin("PREFLIGHT", 600 + 120 + 30 + GRADE + 4 * PROCESS_MARGIN)
        label = cell("FI1")
        seal = read(ARCHIVE / "SEAL_899.json")
        archived = read(ARCHIVE / "STAGE3.json")["panels"]["899"]["cases"][label]
        outcome = read(verify(seal["outcomes"][label], f"generated/fg1605/outcomes/899-{label}.json"))
        assert seal["known"] == outcome["known"] == 899 and outcome["selection"] == seal["outputs"][label]
        assert outcome["phase_a"] == archived["phase_a"] and outcome["phase_b"] == archived["phase_b"]
        full = verify(outcome["packet"], f"generated/fg1605/inputs/899-{label}.json")
        prefix = verify(archived["phase_a"]["output"], f"generated/fg1605/outputs/899-{label}-prefix.json")
        selection = verify(outcome["selection"], f"generated/fg1605/outcomes/899-{label}-selection.json")
        grade = verify(archived["grade_receipt"], f"generated/fg1605/grades/899-{label}.json")
        public = verify(self.inputs["FI1"]["public"])
        answer = verify(self.inputs["FI1"]["opened_answer"])
        run, repeated = self.timed("archive-899-FI1-ending", 30, "lg1603_worker.py",
                                   full, prefix, watchdog.ASSETS, "fi")
        assert run["status"] == "C1_PICK" and repeated["rule"] == archived["rule"]
        checked = self.evaluate("archive-899-FI1", dict(known=899, cuts=pack.masks()["899"],
                                                       archived_grade=archived["grade"]),
                                public, verify(run["output"]), full, prefix, selection, grade, answer)
        assert checked["grade"]["passed"] and checked["grade"]["exact_messages"] == 9
        toy_run, toy = self.timed("solver-toys", 600, "lg1603_toys.py")
        assert (toy_run["status"], toy["cases"], toy["impossible"]) == ("PASS", 84, 34)
        grader_run, grader = self.timed("grader-toy", 120, "lg1603_preflight.py", "toy")
        assert (grader_run["status"], grader["text_queries"]) == ("PASS", 64)
        watchdog.checkpoint("PREFLIGHT", status="PASS", saved_positive=pin(selection),
                            archived_grade=pin(grade), stock_899_run=run, stock_899_grade=checked["grade"],
                            solver_run=toy_run, solver_checks={field: toy[field] for field in
                                ("cases", "impossible", "keys", "endings", "seeds")},
                            grader_run=grader_run, grader_checks=grader)

    def prefix(self, root, cap):
        path = verify(self.inputs[root]["prefix"])
        run, raw = self.timed(f"{root}-prefix", cap, "lg1603_prefix.py", path)
        key = raw.get("certificate")
        assert run["status"] in {"SAT", "TIME_CAP", "UNSAT", "MEMORY_CAP"}
        prior = None
        if run["status"] == "SAT":
            assert key and replay(read(path), key, "W4") == 9
            prior = run["output"]
        watchdog.checkpoint(f"PREFIX_{root}", status=run["status"], build_seconds=raw.get("build_seconds"),
                            sat=raw.get("sat"), cnf=raw.get("initial_cnf"), prior=prior,
                            key=compact_key(key), run=run)
        return run, prior

    def end_case(self, root, cap, phase_a, shuffle=False):
        data = self.inputs[root]
        tag = f"{root}-shuffle" if shuffle else root
        prefix_run, prior = phase_a
        path = verify(data["shuffle" if shuffle else "plant"])
        if shuffle:
            assert verify(data["prefix"]).read_bytes() == verify(data["shuffle_prefix"]).read_bytes()
        run, raw = self.timed(f"{tag}-ending", cap, "lg1603_worker.py", path,
                              verify(prior) if prior else "-", watchdog.ASSETS, root[:2].lower())
        status = run["status"]
        assert status in {"C1_PICK", "TIME_CAP", "UNSAT", "MEMORY_CAP"}
        peak_capped = status == "MEMORY_CAP"
        selected = raw.get("certificate")
        highest = raw.get("witness")
        assert bool(highest) == bool(raw.get("endings_found", 0))
        assert not selected or status in {"C1_PICK", "TIME_CAP", "MEMORY_CAP"}
        assert status != "C1_PICK" or selected
        watchdog.checkpoint(f"SEAL_{tag}", status="SEALED", phase_a=prefix_run["output"],
                            phase_b=run["output"], selected=compact_key(selected),
                            highest_ranked=compact_key(highest), pool=raw.get("pool", []))
        request = dict(known=sum(CUTS), cuts=CUTS, ending_status=status)
        grading_inputs = [verify(run["output"])] if run["output"] else []
        if shuffle:
            public = read(verify(data["public"]))
            public.update(kind="shuffle", ciphertext=read(path)["ciphertext"])
            grade_packet = WORK / f"eval/{tag}-packet.json"
            write(grade_packet, public)
        else:
            grade_packet = verify(data["public"])
            grading_inputs.append(verify(data["opened_answer"]))
        evaluated = self.evaluate(tag, request, grade_packet, *grading_inputs)
        grade = evaluated["grade"]
        diagnostic = evaluated.get("unselected_witness_grade")
        if shuffle:
            verdict = "CONTROL_ALARM" if not grade["silent"] else grade["outcome"]
        elif status == "C1_PICK" and grade["passed"]:
            verdict = "QUALIFIES"
        elif selected and not peak_capped:
            verdict = "GRADE_MISS" if status == "C1_PICK" else "ENDING_SEARCH"
        elif highest and not peak_capped:
            verdict = "SELECTOR_ABSTAINED"
        else:
            verdict = "PREFIX_SEARCH" if prior is None else "ENDING_SEARCH"
        result = dict(status=verdict, phase_a=prefix_run, phase_a_shared=shuffle,
                      phase_a_prior=prior, phase_b=run, legal_endings=raw.get("endings_found", 0),
                      first_ending_seconds=raw.get("first_seconds"), rule=raw.get("rule", "abstain"),
                      fixed_replay_legal=raw.get("seed_legal"), selected=bool(selected),
                      exhausted=status == "UNSAT" and raw.get("exhausted") is True,
                      grade=grade, unselected_witness_grade=diagnostic)
        watchdog.checkpoint(f"CASE_{tag}", **result)
        return result

    def panel(self):
        self.begin("PILOT", sum(PILOT) + GRADE + 3 * PROCESS_MARGIN)
        first = ORDER[0]
        prior = self.prefix(first, PILOT[0])
        self.cases[first] = pilot = self.end_case(first, PILOT[1], prior)
        passed = pilot["status"] == "QUALIFIES"
        watchdog.checkpoint("PILOT", status="PASS" if passed else "STOP", disposition=pilot["status"],
                            used_timed_panel_slot=passed)
        if not passed:
            return "PILOT_STOP"

        self.begin("PANEL", CONTROL_BUDGET)
        self.controls[first] = self.end_case(first, FULL, prior, shuffle=True)
        untouched = list(ORDER[1:])
        dropped = []
        while untouched:
            remaining = watchdog.end() - awake() - CLOSEOUT
            while len(untouched) * ROOT_BUDGET > remaining and untouched:
                dropped.append(untouched.pop())
            if not untouched:
                break
            root = untouched.pop(0)
            self.begin(f"ROOT_{root}", ROOT_BUDGET)
            phases = self.prefix(root, FULL)
            self.cases[root] = self.end_case(root, FULL, phases)
            self.controls[root] = self.end_case(root, FULL, phases, shuffle=True)
            watchdog.checkpoint(f"ROOT_{root}", status="COMPLETE")
        qualified = sum(case["status"] == "QUALIFIES" for case in self.cases.values())
        alarms = [root for root, control in self.controls.items() if control["status"] == "CONTROL_ALARM"]
        complete = len(self.cases) == len(self.controls) == len(ORDER)
        verdict = ("CONTROL_ALARM" if alarms else "INCOMPLETE" if not complete
                   else "DEVELOPMENT_PASS" if qualified >= 3 else "DEVELOPMENT_FAIL")
        watchdog.checkpoint("PANEL", status=verdict, qualified=qualified, complete=complete,
                            alarms=alarms, dropped_in_order=dropped)
        return verdict

    def close(self, outcome):
        runs = [read(path) for path in sorted(OUT.glob("RUN_*.json"))]
        watchdog.checkpoint("RESEARCH_CLOSE", status=outcome, known=sum(CUTS),
                            plants={root: row["status"] for root, row in self.cases.items()},
                            controls={root: row["status"] for root, row in self.controls.items()},
                            plants_unrun=[root for root in ORDER if root not in self.cases],
                            controls_unrun=[root for root in ORDER if root not in self.controls],
                            child_count=len(runs), every_child_reaped=all(r["reaped"] for r in runs),
                            child_awake_seconds=round(sum(r["seconds"] for r in runs), 3),
                            child_cpu_seconds=round(sum(r["cpu_seconds"] for r in runs), 3),
                            peak_child_rss_bytes=max((r["peak_rss_bytes"] for r in runs), default=0),
                            min_launch_free_bytes=min((r["resources"]["disk_free_bytes"] for r in runs),
                                                      default=self.start["start_disk_free_bytes"]))


if __name__ == "__main__":
    experiment = Experiment()
    status = "INCOMPLETE"
    try:
        experiment.freeze()
        experiment.preflight()
        status = experiment.panel()
    except Exception as error:
        watchdog.checkpoint("FAILURE", status="STOP", error_type=type(error).__name__, error=str(error))
        raise
    finally:
        experiment.close(status)

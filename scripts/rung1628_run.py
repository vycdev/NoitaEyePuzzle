"""Repeat the opened W4 pilot with only a longer prefix allowance."""

from collections import Counter
from importlib.metadata import version
import json
from pathlib import Path
from runpy import run_path
from shutil import disk_usage
import sys

import rung1624_run as stock

ROOT, ORDER, CUTS = stock.ROOT, stock.ORDER, stock.CUTS
WORK = ROOT / "generated/rung1628"
OUT = ROOT / "results/prefix840long_1628_20261122"
PREVIOUS = ROOT / "results/prefix840_1624_20261122"
PREFIX, ENDING, PAIR, CLOSEOUT = 900, 90, 1980, 600
DISK_FLOOR = 6 << 30
watchdog = stock.watchdog
verify, pin, read, awake = stock.verify, stock.pin, stock.read, stock.awake


def disk_before_child():
    free = disk_usage(WORK).free
    if free < DISK_FLOOR:
        raise OSError(f"{free} bytes free, below the 6 GiB launch floor")
    return {"disk_free_bytes": free}


def canonical(packet):
    return (json.dumps(packet, indent=2) + "\n").encode()


class Experiment(stock.Experiment):
    def __init__(self):
        stock.WORK, stock.OUT = WORK, OUT
        watchdog.resources = disk_before_child
        super().__init__()

    def timed(self, name, cap, script, *args):
        self.require(cap + stock.PROCESS_MARGIN)
        if script.startswith("lg1603_"):
            return watchdog.timed(name, cap, "rung1628_run.py", "--worker", script, *args)
        return watchdog.timed(name, cap, script, *args)

    def check_packets(self, frozen):
        frame = {"FRACTIONS": stock.pack.FRACTIONS | {840: (840, sum(stock.LENGTHS))}}
        common = verify(frozen["apportionment"])
        stock.definitions(common, {"prefix_lengths"}, frame)
        assert tuple(frame["prefix_lengths"](stock.LENGTHS, 840)) == CUTS == tuple(frozen["cuts"])
        protected = {tuple(site) for edge in read(verify(frozen["shuffle_geometry"]))["S3"]["fixed_background"]
                     for site in edge}
        assert len(protected) == frozen["protected_sites"] == 185
        effective = [[0] * cut + [-1] * (length - cut)
                     for cut, length in zip(CUTS, stock.LENGTHS, strict=True)]
        manifest = read(stock.ARCHIVE / "STAGE1.json")
        for root in ORDER:
            saved = frozen["inputs"][root]
            archive = stock.cell(root)
            assert saved["opened_answer"] == manifest["answers"][archive]
            assert saved["public"] == manifest["packets"][archive]
            verify(saved["opened_answer"], f"generated/fg1605/sealed/{archive}.answer.json")
            public = read(verify(saved["public"], f"generated/fg1605/public/{archive}.json"))
            assert (public["law"], public["kind"], public["reader_condition"]) == ("W4", "plant", "floor")
            plant = read(verify(saved["plant"], f"generated/rung1624/inputs/{root}.json"))
            control = read(verify(saved["shuffle"], f"generated/rung1624/inputs/{root}-shuffle.json"))
            crop = verify(saved["prefix"], f"generated/rung1624/inputs/{root}-prefix.json")
            assert (plant["n"], plant["a"], tuple(map(len, plant["ciphertext"]))) == (29, 27, stock.LENGTHS)
            assert plant["sites"] == [29 * x // 27 for x in range(27)]
            assert all(plant[field] == public[field] for field in ("n", "a", "sites", "ciphertext"))
            assert set(plant) == {"n", "a", "sites", "names", "moves", "ciphertext", "crib",
                                  "lm", "source_model"}
            assert plant["names"] == plant["moves"] == [] and plant["lm"] == plant["source_model"] == "-"
            assert control == plant | {"ciphertext": control["ciphertext"]}
            for line, cut, length in zip(plant["crib"], CUTS, stock.LENGTHS, strict=True):
                assert len(line) == length and line[cut:] == [None] * (length - cut)
                assert all(type(x) is int and 0 <= x < 27 for x in line[:cut])
            null_crop = WORK / f"eval/{root}-shuffle-prefix.json"
            null_crop.write_bytes(canonical(stock.prefix_packet(control)))
            assert crop.read_bytes() == canonical(stock.prefix_packet(plant)) == null_crop.read_bytes()
            assert {k: v for k, v in pin(crop).items() if k != "path"} == {
                k: v for k, v in saved["shuffle_prefix"].items() if k != "path"}
            original_null_crop = ROOT / saved["shuffle_prefix"]["path"]
            if original_null_crop.exists():
                assert verify(saved["shuffle_prefix"]).read_bytes() == null_crop.read_bytes()
            self.inputs[root] = saved | {"shuffle_prefix": pin(null_crop)}

            opening = public["openings"]
            left, right = plant["ciphertext"], control["ciphertext"]
            assert len(opening) == 36 and all(t < min(CUTS[i], CUTS[j]) for i, j, t in opening)
            assert stock.pack.openings(left) == stock.pack.openings(right) == opening
            regenerated, changes = stock.pack.SOURCE["matched_null"](left, effective, protected,
                                                                     saved["shuffle_seed"])
            assert regenerated == right and changes == saved["shuffle_changes"]
            assert stock.pack.distinct_adjacent(right)
            for row, shuffled, cut in zip(left, right, CUTS, strict=True):
                assert row[:cut] == shuffled[:cut] and row[cut:] != shuffled[cut:]
                assert Counter(row[cut:]) == Counter(shuffled[cut:])
            assert all(left[b][t] == right[b][t] for b, t in protected)
        return len(protected)

    def freeze(self):
        self.begin("FREEZE")
        frozen = read(PREVIOUS / "FREEZE.json")
        assert frozen["status"] == "FROZEN" and frozen["known"] == 840
        assert frozen["order"] == list(ORDER) and frozen["pilot_caps"] == [300, ENDING]
        listed = [*frozen["source_pins"], frozen["opened_freeze"], frozen["shuffle_code"],
                  frozen["plan"], *frozen["code"]]
        for spec in listed:
            verify(spec)
        historical = read(stock.ARCHIVE / "PINS.json")
        versions = historical["versions"]
        assert frozen["versions"] == versions
        assert (version("numpy"), version("python-sat"), sys.version) == (
            versions["numpy"], versions["sat"], versions["python"])
        for spec in (*historical["files"], versions["native"]):
            verify(spec)
        assert len(historical["files"]) == frozen["historical_pins_verified"]
        protected = self.check_packets(frozen)
        watchdog.checkpoint("FREEZE", status="FROZEN", known=sum(CUTS), cuts=CUTS, order=ORDER,
                            prefix_seconds=PREFIX, ending_seconds=ENDING, grade_seconds=stock.GRADE,
                            pair_reserve_seconds=PAIR, closeout_seconds=CLOSEOUT, inputs=self.inputs,
                            historical_pins_verified=len(historical["files"]), protected_sites=protected,
                            original_freeze=pin(PREVIOUS / "FREEZE.json"),
                            original_case=pin(PREVIOUS / "CASE_FI1.json"),
                            archive_seal=pin(stock.ARCHIVE / "SEAL_899.json"),
                            archive_stage=pin(stock.ARCHIVE / "STAGE3.json"),
                            code=pin(Path(__file__)), plan=pin(OUT / "PLAN.md"))

    def preflight(self):
        self.begin("CROP_CHECK", 30 + stock.PROCESS_MARGIN)
        answers = {root: verify(self.inputs[root]["opened_answer"]) for root in ORDER}
        request = WORK / "eval/crop.json"
        stock.write(request, dict(cuts=CUTS, answers={root: pin(path) for root, path in answers.items()}))
        run, exported = self.timed("crop-export", 30, "rung1624_evaluate.py", "crop",
                                   request, *answers.values())
        assert run["status"] == "PASS"
        for root, path in self.inputs.items():
            assert exported["cribs"][root] == read(verify(path["plant"]))["crib"]
        watchdog.checkpoint("CROP_CHECK", status="PASS", roots=len(answers), comparisons_per_root=36,
                            shuffled_bodies=9 * len(answers), run=run)
        super().preflight()

    def end_case(self, root, cap, phase_a, shuffle=False):
        case = super().end_case(root, cap, phase_a, shuffle=shuffle)
        grade = case["grade"]
        if shuffle:
            assert (case["legal_endings"] > 0) == (case["status"] == "CONTROL_ALARM")
            if case["status"] == "UNSAT":
                assert case["exhausted"]
        else:
            for name, present in (("grade", case["selected"]),
                                  ("unselected_witness_grade", case["unselected_witness_grade"] is not None)):
                if present:
                    result = case[name]
                    assert result["legal_key"] and result["exact_messages"] == 9 and result["crib_match"]
                    assert result["equivalence"]["status"] in {"EXACT_TEXT", "SAT"}
                    assert all(r["status"] == "SAT" for r in result["residuals"])
        return case

    def panel(self):
        self.begin("PILOT", PAIR)
        first = ORDER[0]
        prior = self.prefix(first, PREFIX)
        self.cases[first] = pilot = self.end_case(first, ENDING, prior)
        passed = pilot["status"] == "QUALIFIES"
        archived = read(PREVIOUS / "CASE_FI1.json")
        watchdog.checkpoint("PILOT", status="PASS" if passed else "STOP", disposition=pilot["status"],
                            archive={field: archived[field] for field in
                                     ("phase_a", "phase_b", "legal_endings", "selected", "status")})
        untouched = list(ORDER[1:])
        dropped = []
        if not passed:
            verdict = "PILOT_STOP"
        else:
            self.begin("CONTROL_FI1", ENDING + stock.GRADE + 2 * stock.PROCESS_MARGIN)
            self.controls[first] = self.end_case(first, ENDING, prior, shuffle=True)
            if self.controls[first]["status"] != "CONTROL_ALARM":
                while untouched:
                    remaining = watchdog.end() - awake() - CLOSEOUT
                    while untouched and len(untouched) * PAIR > remaining:
                        dropped.append(untouched.pop())
                    if not untouched:
                        break
                    root = untouched.pop(0)
                    self.begin(f"ROOT_{root}", PAIR)
                    phase_a = self.prefix(root, PREFIX)
                    self.cases[root] = self.end_case(root, ENDING, phase_a)
                    control = self.controls[root] = self.end_case(root, ENDING, phase_a, shuffle=True)
                    watchdog.checkpoint(f"ROOT_{root}", status="COMPLETE", control=control["status"])
                    if control["status"] == "CONTROL_ALARM":
                        break
            complete = len(self.cases) == len(self.controls) == len(ORDER)
            qualified = sum(case["status"] == "QUALIFIES" for case in self.cases.values())
            if any(row["status"] == "CONTROL_ALARM" for row in self.controls.values()):
                verdict = "CONTROL_ALARM"
            elif not complete:
                verdict = "INCOMPLETE"
            else:
                verdict = "DEVELOPMENT_PASS" if qualified >= 3 else "DEVELOPMENT_FAIL"
        watchdog.checkpoint("PANEL", status=verdict, planned=len(ORDER), plants_attempted=len(self.cases),
                            controls_attempted=len(self.controls), dropped_in_order=dropped,
                            prefix_keys=sum(row["phase_a"]["status"] == "SAT" for row in self.cases.values()),
                            positive_legal_endings=sum(row["legal_endings"] for row in self.cases.values()),
                            qualifying_reads=sum(row["status"] == "QUALIFIES" for row in self.cases.values()),
                            silent_exhaustions=sum(row["status"] == "UNSAT" for row in self.controls.values()),
                            silent_caps=sum(row["status"] == "CAP" for row in self.controls.values()),
                            alarms=sum(row["status"] == "CONTROL_ALARM" for row in self.controls.values()))
        return verdict


if __name__ == "__main__":
    if sys.argv[3:4] == ["--worker"]:
        output, stop, _, script, *args = sys.argv[1:]
        assert script in {"lg1603_prefix.py", "lg1603_worker.py", "lg1603_toys.py", "lg1603_preflight.py"}
        watchdog.WORK = WORK
        sys.argv = [script, output, stop, *args]
        run_path(str(ROOT / "scripts" / script), run_name="__main__")
    else:
        experiment = Experiment()
        outcome = "INCOMPLETE"
        try:
            experiment.freeze()
            experiment.preflight()
            outcome = experiment.panel()
        except Exception as error:
            watchdog.checkpoint("FAILURE", status="STOP", error_type=type(error).__name__, error=str(error))
            raise
        finally:
            experiment.close(outcome)

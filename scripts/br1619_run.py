"""Freeze and run the paired 770-letter boundary experiment sequentially."""

from collections import Counter
from hashlib import sha256
from importlib.metadata import version
import sys
from time import process_time

from br1619_prefix import boundary_glyphs, independent_positions
from cf1583_worker import prefix_packet
from fg1605_runtime import ORDER, SEED_TEXT, cell, install_signal_handlers
from fm1577_common import LENGTHS, ROOT, awake, read, utc, write
from gp1581_grade import grade_null, grade_plant
from gp1581_runtime import pin
import gp1581_pack as pack
import lg1603_runtime as watchdog

WORK = ROOT / "generated/br1619"
OUT = ROOT / "results/boundaryread29_1619_20261122"
PREVIOUS = ROOT / "results/exactalloc29_1615_20261122"
ARCHIVE = ROOT / "results/freshgate960_1605_20261122"
CUTS = (74, 76, 88, 76, 102, 92, 88, 89, 85)
ARMS = ("unchanged", "boundary")
DISPATCH = {root: ARMS if i % 2 == 0 else ARMS[::-1] for i, root in enumerate(ORDER)}
PREFIX_CAP, ENDING_CAP, CLOSEOUT = 900, 120, 300
PIPELINE = PREFIX_CAP + ENDING_CAP + 4
TOY_CAP, ARCHIVE_CAP = 180, 150


def verify(spec, expected=None):
    path = ROOT / spec["path"]
    assert expected is None or path == ROOT / expected, (path, expected)
    assert pin(path) == spec, path
    return path


def pack_key(key):
    """Retain a replayable key in the compact receipt without storing text."""
    return dict(reset=key["q"], displaced_rows=[[(site, old) for site, old in enumerate(row)
                                               if site != old] for row in key["T"]])


class Experiment:
    def __init__(self):
        self.start = read(WORK / "START.json")
        self.deadline = self.start["start_awake"] + self.start["limit_seconds"]
        self.cpu_start = process_time()
        self.cases, self.controls = {}, {}
        watchdog.WORK = watchdog.OUT = WORK
        watchdog.LIMIT, watchdog.RESERVE = self.start["limit_seconds"], CLOSEOUT
        assert not (OUT / "START.json").exists()
        write(OUT / "START.json", self.start)
        install_signal_handlers()

    def record(self, stage, **fields):
        now = awake()
        report = dict(utc=utc(), awake_seconds=round(now - self.start["start_awake"], 3),
                      remaining_seconds=round(self.deadline - now, 3), **fields)
        write(OUT / f"{stage}.json", report)
        print(stage, report.get("status", ""), report["awake_seconds"], flush=True)
        return report

    def require_seconds(self, budget=0):
        if awake() + budget >= self.deadline - CLOSEOUT:
            raise TimeoutError(f"Insufficient awake time for {budget} seconds of reserved work and closeout")

    def begin(self, stage, budget=0):
        self.require_seconds(budget)
        self.record(f"{stage}_START", status="RUNNING", reserved_seconds=budget,
                    resources=watchdog.resources())

    def freeze(self):
        self.begin("FREEZE")
        archive = read(ARCHIVE / "STAGE1.json")
        exports = read(PREVIOUS / "EXPORT.json")
        retained = {spec["path"]: spec for spec in read(PREVIOUS / "RETENTION.json")["kept"]}
        historical = read(ARCHIVE / "PINS.json")
        versions = historical["versions"]
        assert (version("numpy"), version("python-sat"), sys.version) == (
            versions["numpy"], versions["sat"], versions["python"])
        for spec in (*historical["files"], versions["native"]):
            verify(spec)
        generator = read(ARCHIVE / "GENERATOR.json")
        verify(generator["plan"], ARCHIVE / "PLAN.md")
        verify(archive["generator"], ARCHIVE / "GENERATOR.json")
        # Only the fixed background coordinate mask is used here, to preserve
        # the synthetic packet convention of the 1581/1605 shuffle procedure.
        gen_files = {spec["path"]: spec for spec in generator["files"]}
        shuffle_code = gen_files["scripts/cr1413_prepare.py"]
        verify(shuffle_code)
        geometry = gen_files[str(pack.GEOMETRY.relative_to(ROOT))]
        protected = {tuple(site) for edge in read(verify(geometry))["S3"]["fixed_background"] for site in edge}
        assert tuple(pack.masks()["770"]) == CUTS
        master = sha256(SEED_TEXT.encode()).digest()
        assert master.hex() == generator["master_sha256"]
        self.inputs = {}
        for root in ORDER:
            label = cell(root)
            spec = exports["builds"][f"{root}-standard"]
            full, crop = spec["packet"], spec["prefix_packet"]
            assert retained[full["path"]] == full and retained[crop["path"]] == crop
            full_path = verify(full, f"generated/ea1615/inputs/{root}-standard.json")
            crop_path = verify(crop, f"generated/ea1615/inputs/{root}-standard-prefix.json")
            packet, cropped = read(full_path), read(crop_path)
            assert prefix_packet(packet) == cropped and tuple(map(len, cropped["crib"])) == CUTS
            assert set(packet) == {"n", "a", "sites", "names", "moves", "ciphertext", "crib", "lm", "source_model"}
            assert not packet["names"] and not packet["moves"] and packet["lm"] == packet["source_model"] == "-"
            public_pin = archive["packets"][label]
            public = read(verify(public_pin, f"generated/fg1605/public/{label}.json"))
            assert (public["law"], public["kind"], public["reader_condition"]) == ("W4", "plant", "floor")
            assert public["copy_ties"] == [] and tuple(public["known_letter_masks"]["770"]) == CUTS
            assert (packet["n"], packet["a"], tuple(map(len, packet["ciphertext"]))) == (29, 27, LENGTHS)
            assert packet["sites"] == [29*x//27 for x in range(27)]
            assert all(packet[name] == public[name] for name in ("n", "a", "sites", "ciphertext"))
            for prefix, crib, cut in zip(cropped["crib"], packet["crib"], CUTS, strict=True):
                assert all(type(x) is int and 0 <= x < 27 for x in prefix)
                assert all(x is None for x in crib[cut:])
            answer = exports["opened_answers"][root]
            assert answer == archive["answers"][label]
            answer_expected = f"generated/fg1605/sealed/{label}.answer.json"
            # These four answers were already released and replayed in step 1615.
            verify(answer, answer_expected)
            assert exports["planted_replays"][root] == {"messages": 9, "letters": 1027}
            glyphs = WORK / f"inputs/{root}-boundary.json"
            write(glyphs, boundary_glyphs(packet, cropped))

            effective = [[0 if t < cut else -1 for t in range(length)]
                         for cut, length in zip(CUTS, LENGTHS, strict=True)]
            seed = pack.seed(master, label, "suffix-shuffle")
            shuffle, changes = pack.SOURCE["matched_null"](packet["ciphertext"], effective, protected, seed)
            assert pack.openings(shuffle) == public["openings"] and pack.distinct_adjacent(shuffle)
            for b, (old, new, cut) in enumerate(zip(packet["ciphertext"], shuffle, CUTS, strict=True)):
                assert old != new and Counter(old) == Counter(new) and old[:cut] == new[:cut]
                assert all(old[t] == new[t] for body, t in protected if body == b)
            shuffle_packet = packet | {"ciphertext": shuffle}
            assert prefix_packet(shuffle_packet) == cropped
            null_path = WORK / f"inputs/{root}-shuffle.json"
            null_glyphs = WORK / f"inputs/{root}-shuffle-boundary.json"
            write(null_path, shuffle_packet)
            write(null_glyphs, boundary_glyphs(shuffle_packet, cropped))
            self.inputs[root] = dict(full=full, crop=crop, glyphs=pin(glyphs), public=public_pin,
                                     opened_answer=answer, shuffle=dict(full=pin(null_path),
                                     glyphs=pin(null_glyphs), seed=seed, changes=changes))
        self.record("FREEZE", status="FROZEN", roots=self.inputs, order=DISPATCH, cuts=CUTS,
                    budgets=dict(prefix=PREFIX_CAP, ending=ENDING_CAP, toy=TOY_CAP,
                                 archived_fixed_key=ARCHIVE_CAP, closeout=CLOSEOUT),
                    plan=pin(OUT / "PLAN.md"), versions=versions,
                    sources=[pin(p) for p in (ARCHIVE / "PINS.json", ARCHIVE / "STAGE1.json",
                             ARCHIVE / "GENERATOR.json", PREVIOUS / "EXPORT.json", PREVIOUS / "RETENTION.json")],
                    historical_pins_verified=len(historical["files"]),
                    shuffle_code=shuffle_code, shuffle_geometry=geometry, protected_sites=len(protected),
                    code=[pin(ROOT / f"scripts/br1619_{name}.py")
                          for name in ("checks", "prefix", "run", "worker")])

    def check(self):
        self.begin("BUILD", TOY_CAP + len(ORDER) * (ARCHIVE_CAP + 2))
        run, toy = watchdog.timed("small-sets", TOY_CAP, "br1619_checks.py")
        assert run["status"] == toy["status"] == "PASS"
        checked = {}
        for root in ORDER:
            self.require_seconds(ARCHIVE_CAP + 2)
            row = self.inputs[root]
            run_fixed, fixed = watchdog.timed(f"{root}-planted-key", ARCHIVE_CAP, "br1619_checks.py",
                                             *(verify(row[k]) for k in ("crop", "glyphs", "full", "opened_answer")))
            assert run_fixed["status"] == fixed["status"] == "PASS"
            checked[root] = dict(run=run_fixed, **fixed)
            self.record(f"BUILD_{root}", **checked[root])
        self.record("BUILD", status="PASS", toys=toy, toy_run=run, planted_keys=checked)

    def arm(self, root, arm, shuffle=False):
        self.require_seconds(PIPELINE)
        entry = self.inputs[root]
        data = entry["shuffle"] if shuffle else entry
        tag = f"{root}-{'shuffle' if shuffle else arm}"
        path = verify(data["full"])
        prefix_run, prefix = watchdog.timed(f"{tag}-prefix", PREFIX_CAP, "br1619_prefix.py", PREFIX_CAP,
                                           verify(entry["crop"]), verify(data["glyphs"]) if arm == "boundary" else "-")
        key = prefix.get("certificate")
        if key is not None:
            assert prefix["independent_replay"] == dict(messages=9, letters=770,
                                                        readable_boundaries=9 if arm == "boundary" else 0)
            assert prefix["first_verified_awake_seconds"] >= 0
            if prefix["first_verified_awake_seconds"] > PREFIX_CAP:
                prefix_run["status"] = "TIME_CAP"
        verified_key = key is not None and prefix_run["status"] in {"SAT", "TIME_CAP"} and (
            prefix["first_verified_awake_seconds"] <= PREFIX_CAP)
        prior = verify(prefix_run["output"]) if verified_key else "-"
        receipt = dict(run=prefix_run, build_seconds=prefix.get("build_seconds"),
                       first_verified_awake_seconds=prefix.get("first_verified_awake_seconds"),
                       cnf=prefix.get("initial_cnf"), sat=prefix.get("sat"), boundary=prefix.get("boundary"),
                       replay=prefix.get("independent_replay"), key=pack_key(key) if key else None)
        self.record(f"PREFIX_{tag}", status=prefix_run["status"], **receipt)

        self.require_seconds(ENDING_CAP + 2)
        end_run, raw = watchdog.timed(f"{tag}-ending", ENDING_CAP, "br1619_worker.py", path,
                                     prior, watchdog.ASSETS, root[:2].lower())
        public = read(verify(entry["public"]))
        if shuffle:
            public.update(kind="shuffle", ciphertext=read(path)["ciphertext"])
        selected, any_witness = raw.get("certificate"), raw.get("witness")
        witnesses = {}
        for role, witness in (("selected", selected), ("highest_ranked", any_witness)):
            if witness is not None:
                replay = independent_positions(read(path), witness)
                assert replay == dict(messages=9, letters=1027, readable_boundaries=0)
                witnesses[role] = dict(key=pack_key(witness), replay=replay)
        endings = raw.get("endings_found", 0)
        assert bool(witnesses) == bool(endings)
        if shuffle:
            grade = grade_null(public, {"certificate": selected or any_witness}, end_run["status"])
        else:
            grade = grade_plant(public, read(verify(entry["opened_answer"])), selected,
                                selected["plaintext"] if selected else None, 770)
        ending = dict(run=end_run, legal_endings=endings, witnesses=witnesses,
                      rule=raw.get("rule", "abstain"), first_witness_seconds=raw.get("first_seconds"),
                      tried_prefix_key=verified_key, fixed_replay_legal=raw.get("seed_legal"))
        if shuffle:
            disposition = grade["outcome"]
        elif grade["passed"]:
            disposition = "QUALIFIES"
        elif selected:
            disposition = "SELECTED_BELOW_GRADE"
        elif end_run["status"] == "UNSAT":
            disposition = "EXHAUSTED_WITH_WITNESS" if endings else "PROVED_NO_ENDING"
        else:
            disposition = "CAPPED_WITH_WITNESS" if endings else "SILENT_CAP"
        result = dict(disposition=disposition, prefix=receipt, ending=ending, grade=grade)
        self.record(f"ARM_{tag}", status=disposition, root=root, arm=arm, shuffle=shuffle, **result)
        return result

    def pair(self, root):
        self.cases[root] = {}
        for arm in DISPATCH[root]:
            self.cases[root][arm] = self.arm(root, arm)
        row = self.cases[root]
        reads = [arm for arm in ARMS if row[arm]["grade"]["passed"]]
        self.record(f"PAIR_{root}", status="COMPLETE", qualifying=reads, order=DISPATCH[root])
        return reads

    def compare(self):
        self.begin("PILOT", 11 * PIPELINE)
        reads = self.pair(ORDER[0])
        pilot = self.cases[ORDER[0]]
        misses = {arm: (f"PREFIX_{case['prefix']['run']['status']}" if not case["ending"]["tried_prefix_key"]
                        else f"ENDING_{case['disposition']}") for arm, case in pilot.items()
                  if arm not in reads or not case["ending"]["tried_prefix_key"]}
        self.record("PILOT", status="STOP" if misses else "PASS", qualifying=reads, misses=misses,
                    boundary_negative="UNSAT_UNDER_FIXED_KEY")
        if misses:
            return "PILOT_STOP"

        self.begin("PAIRED", 9 * PIPELINE)
        gains, losses = [], []
        for index, root in enumerate(ORDER[1:]):
            self.begin(f"PAIR_{root}", (len(ORDER) - index - 1) * 3 * PIPELINE)
            reads = self.pair(root)
            if reads == ["boundary"]:
                gains.append(root)
                self.begin(f"SHUFFLE_{root}", PIPELINE)
                self.controls[root] = self.arm(root, "boundary", shuffle=True)
                self.record(f"SHUFFLE_{root}", status=self.controls[root]["disposition"])
            elif reads == ["unchanged"]:
                losses.append(root)
        alarms = [r for r, row in self.controls.items() if not row["grade"]["silent"]]
        verdict = ("NULL_ALARM" if alarms else "NO_DEVELOPMENT_GAIN" if losses or not gains
                   else "REPEATABLE_GAIN" if len(gains) >= 2 else "PARTIAL_GAIN")
        self.record("PAIRED", status=verdict, gains=gains, losses=losses,
                    shuffles={r: row["grade"] for r, row in self.controls.items()}, alarms=alarms)
        return verdict

    def close(self, outcome):
        runs = [read(path) for path in sorted(WORK.glob("RUN_*.json"))]
        counts = {arm: sum(arm in cases and cases[arm]["grade"]["passed"] for cases in self.cases.values())
                  for arm in ARMS}
        attempted = {arm: sum(arm in cases for cases in self.cases.values()) for arm in ARMS}
        capped = {arm: {phase: [r for r, row in self.cases.items() if arm in row and
                                row[arm][phase]["run"]["status"] in {"TIME_CAP", "MEMORY_CAP"}]
                        for phase in ("prefix", "ending")} for arm in ARMS}
        paired_caps = {phase: sorted(set(capped["unchanged"][phase]) & set(capped["boundary"][phase]))
                       for phase in ("prefix", "ending")}
        proofs = {arm: {phase: [r for r, row in self.cases.items() if arm in row and
                               row[arm][phase]["run"]["status"] == "UNSAT"]
                        for phase in ("prefix", "ending")} for arm in ARMS}
        self.record("RESEARCH_CLOSE", status=outcome, attempted=attempted, qualifying=counts,
                    unrun=[r for r in ORDER if len(self.cases.get(r, {})) < 2],
                    phase_caps=capped, paired_caps=paired_caps, phase_unsat=proofs,
                    shuffle_count=len(self.controls), child_count=len(runs),
                    child_awake_seconds=round(sum(r["seconds"] for r in runs), 3),
                    child_cpu_seconds=round(sum(r["cpu_seconds"] for r in runs), 3),
                    controller_cpu_seconds=round(process_time()-self.cpu_start, 3),
                    peak_child_rss_bytes=max((r["peak_rss_bytes"] for r in runs), default=0),
                    every_child_reaped=all(r["reaped"] for r in runs),
                    minimum_launch_free_bytes=min((r["resources"]["disk_free_bytes"] for r in runs),
                                                  default=self.start["start_disk_free_bytes"]))


if __name__ == "__main__":
    experiment = Experiment()
    status = "INCOMPLETE"
    try:
        experiment.freeze()
        experiment.check()
        status = experiment.compare()
    except Exception as error:
        experiment.record("FAILURE", status="STOP", error_type=type(error).__name__, error=str(error))
        raise
    finally:
        experiment.close(status)

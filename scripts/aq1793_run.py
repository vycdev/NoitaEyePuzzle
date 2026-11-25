"""Measure the anonymous rare-letter reader in one guarded practice worker."""

from contextlib import contextmanager
import shutil
import sys
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, write
import ps1792_run as prior
from ps1792_run import archive, meter, sound

WORK = ROOT / "generated/anonrare_1793"
OUT = ROOT / "results/anonrare_1793_20261125"
ASSETS, PACKETS, WORKERS = (WORK / name for name in ("assets", "packets", "workers"))
WORKER = ROOT / "scripts/aq1793_worker.py"
OLD = prior.OUT
LIMIT = 12600
BUDGET = 600
RULE = {"min_correct": 1007, "letters": 1027, "exact_reencryptions": 9,
        "all_differences_ciphertext_equivalent": True, "development_plants": 3,
        "development_shuffles": 2, "shuffle_key_is_failure": True}
ORDER = ("1792-en", "1792-fi", "1753-fi1", "1753-en1", "1792-en-shuffle", "1753-en1-shuffle")
SHUFFLES = {"1792-en-shuffle": "1792-en", "1753-en1-shuffle": "1753-en1"}
KEYLESS = {"RESTRICTED_UNSAT", "TIME_CAP", "REBUILD_CAP", "RELAXATION_EXHAUSTED"}
PLAN = OUT / "DEVELOPMENT_PLAN.json"
INITIAL = dict(threshold=5, incumbent_cpu_seconds=105, rebuild_cpu_seconds=40,
               reader_cpu_seconds=BUDGET)


def initialize():
    environment(WORK / "tmp")
    interruptible()
    assert read(OUT / "START.json")["hard_awake_seconds"] == LIMIT


@contextmanager
def configured():
    with patch.multiple(prior, OUT=OUT, WORK=WORK, ASSETS=ASSETS, PACKETS=PACKETS,
                        WORKERS=WORKERS, WORKER=WORKER, LIMIT=LIMIT):
        with prior.configured():
            yield


def checkpoint(name, **fields):
    with configured():
        return prior.checkpoint(name, **fields)


def begin(name):
    with configured():
        return prior.begin(name)


def end():
    start = read(OUT / "START.json")
    return start["start_awake"] + LIMIT


def launch(tag, phase, args, cap, hard=None):
    with configured():
        return archive.launch(tag, phase, args, cap, hard)


def load_assets():
    assets = read(OLD / "STAGE0.json")["assets"]
    got = {}
    for name, spec in assets.items():
        source = archive.at(spec)
        if not (ASSETS / name).exists():
            shutil.copy2(source, ASSETS / name)
        got[name] = pin(ASSETS / name)
        assert got[name]["sha256"] == spec["sha256"]
    return got


def read_case(tag, entry, plan):
    cfg = read(plan)
    assert 0 < cfg["reader_cpu_seconds"] <= BUDGET
    cap = cfg["reader_cpu_seconds"] - 1.25
    output = WORKERS / f"{tag}.json"
    timing = launch(tag, "anon-read", [entry["packet"], entry["proposal"], output, plan,
                                      cap - 2., end() - 180], cap)
    decision = read(output) or {}
    status = decision.get("status", "ERROR") if timing["status"] == "FINISHED" else timing["status"]
    if status == "CPU_CAP":
        status = "TIME_CAP"
    assert status not in {"ERROR", "BUILDING", "SEARCHING"}, (tag, status)
    assert timing["cpu_seconds"] <= cfg["reader_cpu_seconds"]
    compact = {k: v for k, v in decision.items() if k not in {"key", "projected_text", "cpu_seconds", "status"}}
    return compact | dict(status=status, cpu_seconds=timing["cpu_seconds"], timing=timing,
                          output=pin(output) if output.exists() else None,
                          inputs={k: pin(entry[k]) for k in ("packet", "proposal")})


def stage0(attempt):
    stage = f"STAGE0_ATTEMPT{attempt}"
    started = begin(stage)
    try:
        assets = load_assets()
        if not PLAN.exists():
            checkpoint(PLAN.stem, status="RECORDED_BEFORE_READER_TRIALS", **INITIAL, grade=RULE,
                       rare_rule="Use supplied-emission counts including each message separately. "
                       "Exclude structural/fixed rows. Select all with count at most threshold, "
                       "and always include the three least frequent with ties by letter index.",
                       cards=83, stage1_order=ORDER, changes=0)
        control_file = WORKERS / f"{stage}-controls.json"
        timing = launch(stage + "-controls", "anon-controls", [control_file, read(PLAN)["threshold"]], 1400)
        check = read(control_file)
        assert timing["status"] == "FINISHED" and check["status"] == "PASS"
        assert len(check["controls"]) == 40 and all(row["rare"] for row in check["controls"])
        checkpoint(stage + "_CONTROLS", **check, timing=timing, output=pin(control_file))

        # With no anonymous letters the compatibility entry point dispatches
        # the pinned v4w repair unchanged. This is the same decision replayed
        # by 1792, including its final key and content-normalized witness.
        with configured():
            legacy = archive.baseline()
        expected = read(OLD / "STAGE0.json")["legacy_840"]
        for field in ("normalized_decision_sha256", "normalized_repair_sha256"):
            assert legacy[field] == expected[field]
        checkpoint(stage + "_EMPTY", status="PASS", rare=[], replay=legacy,
                   archived_1792_receipt=pin(OLD / "STAGE0.json"))

        # The original 840-letter control was selected and run with the
        # sound base search order in 1792, with anonymous rows disabled.
        old = read(OLD / "STAGE0.json")
        spec = old["sound_840"]["output"]
        previous = read(archive.at(spec))
        source = archive.archive(1739, "en0")
        suffix = f"stage0-{attempt}-840"
        with configured():
            entry, setup = sound.sound_entry(suffix, source)
            pick, selection = sound.select(suffix, entry)
            trial = prior.replay_sound(suffix, entry, pick, 1, 600, prefix="compat", profile="base")
        got = read(archive.at(trial["output"]))
        actual = archive.as_bytes(archive.stable(got, prior.TIMING))
        wanted = archive.as_bytes(archive.stable(previous, prior.TIMING))
        assert actual == wanted
        grade = sound.grade(entry, trial, "sound", truth=read(archive.at(source["decision"]["witness"])))
        assert grade["correct"] == 1027 and grade["messages"] == 9
        checkpoint("STAGE0", status="PASS", attempt=attempt, tiny=check["tiny"],
                   full_size_controls=40, rebuild_controls=check["exact_rebuild_controls"],
                   roundtrip=check["fresh_roundtrip"], empty_rare_decision=legacy, control_840=grade,
                   control_840_anonymous_rows=0, sound_840_byte_identical=True,
                   control_840_cpu_seconds=trial["cpu_seconds"], assets=assets,
                   cpu_seconds=meter() - started, checks=pin(OUT / f"{stage}_CONTROLS.json"),
                   setup=setup, selection=selection)
    except Exception as error:
        checkpoint("STAGE0", status="FAIL", attempt=attempt, reason=repr(error),
                   cpu_seconds=meter() - started)
        raise


def archive_cases():
    cases = {}
    menus = read(prior.OLD / "STAGE2_MENUS.json")["cases"]
    for tag in ("1753-fi1", "1753-en1", "1753-en1-shuffle"):
        cases[tag] = {field: archive.at(menus[tag]["inputs"][field])
                      for field in ("packet", "root", "proposal", "soft")}

    inputs = read(OLD / "STAGE3_INPUTS.json")
    for lang in ("en", "fi"):
        source = f"fresh-{lang}"
        proposal = read(OLD / f"PROPOSAL_{source}.json")["selection"]
        cases[f"1792-{lang}"] = (
            {kind: archive.at(inputs["packets"][source][kind]) for kind in ("packet", "root")}
            | {kind: archive.at(proposal[kind]) for kind in ("proposal", "soft")})
    original = inputs["packets"]["fresh-en-shuffle"]["packet"]
    packet = PACKETS / "1792-en-shuffle.packet.json"
    frozen = read(OLD / "STAGE2.json")
    shuffled, _ = archive.new_shuffle(read(cases["1792-en"]["packet"]), frozen["seeds"]["fresh-en-shuffle"])
    write(packet, shuffled)
    assert pin(packet)["sha256"] == original["sha256"]
    cases["1792-en-shuffle"] = cases["1792-en"] | {"packet": packet}
    return cases


def archived_truth(tag):
    if tag.startswith("1753"):
        return archive.get_truth(tag)[0]
    # 1792 removed its locked evaluator copies. Recreate the exact answer
    # from its public source, seeds and cuts after the new decisions exist.
    from ps1792_opened import make_plant
    from hashlib import sha256

    step = read(OLD / "STAGE2.json")
    lang = tag.split("-")[-1]
    name = f"fresh-{lang}"
    packet, key = make_plant(name, step["books"][lang], step["seeds"][name], step["cuts"])
    pins = read(OLD / "STAGE3_INPUTS.json")
    assert sha256(archive.as_bytes(packet)).hexdigest() == pins["packets"][name]["packet"]["sha256"]
    assert sha256(archive.as_bytes(key)).hexdigest() == pins["answers"][name]["sha256"]
    return key


def grade_case(entry, trial, truth=None, control=False):
    from sd1786_rule import certify

    packet, proposal = (read(entry[k]) for k in ("packet", "proposal"))
    decision = read(archive.at(trial["output"])) if trial["output"] else {}
    grade = sound.grade(entry, trial, "sound", truth=truth, control=control)
    if control:
        grade["keyless"] = trial["status"] in KEYLESS
        return grade
    certify(packet, truth, "sound")
    rare = set(trial.get("rare", ()))
    missing = {x: x not in rare and row not in proposal["rankings"][x]
               for x, row in enumerate(truth["T"]) if x not in dict(packet["moves"])}
    absent = [x for x, is_missing in missing.items() if is_missing]
    projected = decision.get("projected_text")
    if projected:
        grade["relaxed_correct"] = sum(a == b for row, expected in zip(projected, truth["plaintext"], strict=True)
                                       for a, b in zip(row, expected, strict=True))
    if grade["qualifies"]:
        cause = None
    elif trial["status"] in {"LEGAL_KEY", "RELAXATION_EXHAUSTED"}:
        cause = "relaxation too loose"
    elif trial["status"] == "REBUILD_CAP":
        cause = "rebuild ambiguity"
    elif trial["status"] == "RESTRICTED_UNSAT":
        assert absent, "A constructive planted witness contradicts relaxed UNSAT"
        cause = "planted common row outside menu"
    elif projected and grade["relaxed_correct"] < RULE["min_correct"]:
        cause = "relaxation too loose"
    else:
        cause = "search cap"
    return grade | dict(planted_relaxation_feasible=not absent, absent_common_rows=absent,
                        miss=cause)


def stage1(plan=PLAN, label="STAGE1"):
    started = begin(label)
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    inputs = archive_cases()
    trials = {}
    plan_pin = pin(plan)
    code_path = OUT / f"{label}_CODE.json"
    pinned_code = [pin(ROOT / "scripts" / f"aq1793_{part}.py") for part in ("reader", "run", "worker")]
    if code_path.exists():
        assert read(code_path)["code"] == pinned_code
    else:
        checkpoint(code_path.stem, status="PINNED_BEFORE_PILOT", code=pinned_code, plan=plan_pin)
    for tag in ORDER:
        name = f"{label}_DECISION_{tag}"
        previous = read(OUT / f"{name}.json")
        if previous is None:
            decision = read_case(f"{label.lower()}-{tag}", inputs[tag], plan)
            previous = checkpoint(name, **decision, plan=plan_pin)
        assert previous["plan"] == plan_pin
        assert previous["inputs"] == {k: pin(inputs[tag][k]) for k in ("packet", "proposal")}
        if previous["output"]:
            archive.at(previous["output"])
        trials[tag] = previous
    decision_pins = {tag: pin(OUT / f"{label}_DECISION_{tag}.json") for tag in ORDER}
    sealed = read(OUT / f"{label}_DECISIONS.json") or checkpoint(
        label + "_DECISIONS", status="SEALED_BEFORE_GRADING", plan=plan_pin, cases=decision_pins)
    assert sealed["plan"] == plan_pin and sealed["cases"] == decision_pins
    for tag, trial in trials.items():
        trial["grade"] = grade_case(inputs[tag], trial, control=tag in SHUFFLES,
                                    truth=None if tag in SHUFFLES else archived_truth(tag))
    plants = sum(t["grade"].get("qualifies", 0) for t in trials.values())
    nulls = sum(t["grade"].get("keyless", 0) for t in trials.values())
    check = "PASS" if plants >= 3 and nulls == 2 else "DID_NOT_PASS"
    return checkpoint(label, status=check, qualified=plants, shuffles_keyless=nulls, plan=plan_pin,
                      decisions=pin(OUT / f"{label}_DECISIONS.json"), sealed_at=sealed["utc"],
                      cases=trials, reader_cpu_seconds=sum(t["cpu_seconds"] for t in trials.values()),
                      cpu_seconds=meter() - started)


if __name__ == "__main__":
    initialize()
    action, *args = sys.argv[1:]
    if action == "stage0":
        stage0(int(args[0]) if args else 1)
    elif action == "stage1":
        stage1()
    else:
        from aq1793_opened import main

        main(action, *args)

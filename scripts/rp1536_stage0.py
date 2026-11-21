"""Re-export the four archived synthetic Noita roots and check their inputs."""
from collections import Counter
from pathlib import Path

import mc1533_stage0 as archive
from cs1464_engine import opening_length
from lb1394_common import LENGTHS, READERS
from rp1536_common import (
    GRADED, HIT, LABELS, MANIFEST, MISSES, NULL, OUT, ROOT, SCRIPTS, WORK,
    awake, batch, checkpoint, compact_timing, job, output, read, setup, watch, write, pin,
)
from sc1409_replay_io import Case, native_input, parse

OLD_CASES = {MISSES[0]: "fresh_en0", HIT: "fresh_en1", NULL: "fresh_null_en"}
PAST = ROOT / "results/movecube29_1533_20261120"


def collect(deadline):
    archive.WORK = WORK
    verified = archive.dependency_checks()
    expected = read(PAST / "STAGE0.json")["inputs"]
    old_counts = read(archive.P1529 / "STAGE0.json")["checks"]
    specs, tasks = {}, []
    opened = read(archive.P1525 / "OPENED_ROOTS.json")["cases"]
    opened.update(read(archive.P1525 / "DEV_NULL_ROOTS.json")["cases"])
    packets = read(archive.P1525 / "OPENED_PACKETS.json")
    graded = read(archive.P1520 / "FRESH_ROOTS.json")["cases"]["fresh_en1"]

    null_seal = read(archive.P1525 / "DEV_fresh_null_en_SEAL.json")["engines"]["eager"]["output"]
    null_saved = archive.LANE2 / null_seal["path"]
    null_spec = archive.verify_at(null_seal, null_saved) if null_saved.is_file() else None
    null_counts = read(null_spec["path"])["initial_cnf"] if null_spec else None
    for label in LABELS:
        old = expected[label]
        packet_path = WORK / "inputs" / f"{label}.txt"
        if label == GRADED:
            packet_path.write_bytes((archive.LANE2 / graded["packet"]["path"]).read_bytes())
            entry = graded
            kept_root = archive.verify_at(old["root"], archive.LANE2 / graded["root"]["path"])
            archive.archived.WORK = WORK
            key = archive.archived.graded_keys()["fresh_en1"]
        else:
            name = OLD_CASES[label]
            packet = packets["cases"][name]
            assets = archive.OLD1525 / "fresh_solver/assets"
            case = Case(29, 27, {}, {0: list(range(29))}, packet["ciphertext"], packet["crib"],
                        str(assets / "lm_en.bin"), str(assets / "S_en.bin"))
            native_input(case, packet_path, 1200)
            entry = opened[name]
            kept_root = None
            answer_name = OLD_CASES[MISSES[0]] if label == NULL else name
            answer = archive.OLD1520 / "answers" / f"{answer_name}.json"
            key = read(archive.verify_at(old["answer"], answer)["path"])
            assert archive.archived.sampler.digest(key) == packets["opened_answer_commitments"][answer_name]
        packet_pin = archive.verify_at(old["packet"], packet_path)
        case = parse(packet_path)
        prefix_sizes = [opening_length(row) for row in case.crib]
        ranked = sorted(Counter(x for row, n in zip(case.crib, prefix_sizes, strict=True)
                                for x in row[:n]).items(), key=lambda item: (-item[1], item[0]))
        assert ranked == list(map(tuple, old["frequent"])) and prefix_sizes == old["prefixes"]
        assert (case.n, case.a, tuple(case.readers), case.names) == (29, 27, READERS, {})
        assert tuple(map(len, case.crib)) == LENGTHS
        root, task = archive.root_job(label, case, entry["root_input"], verified["exporter"], deadline)
        answer = WORK / "answers" / f"{label}.json"
        write(answer, key)
        answer.chmod(0o600)
        archive.verify_at(old["answer"], answer)
        specs[label] = dict(packet=packet_pin, root=dict(path=str(root)), prior_root=kept_root,
                            prefix_input=pin(WORK / "inputs" / f"{label}.root.txt"),
                            prefixes=prefix_sizes, frequent=ranked, answer=pin(answer),
                            null=label == NULL, language="en",
                            expected_cnf=(null_counts if label == NULL else old_counts[f"checks-{label}-eager"]["cnf"]),
                            expected_cnf_source=(dict(dev_seal=null_seal, saved=null_spec) if label == NULL
                                                 else "1529 STAGE0, independently reused in 1533"),
                            archived_root=old["root"])
        tasks.append(task)
    timing = batch(tasks)
    assert len(timing) == len(tasks) and all(x["returncode"] == 0 for x in timing.values())
    for spec in specs.values():
        spec["root"] = pin(Path(spec["root"]["path"]))
        root = read(spec["root"]["path"])
        assert root["status"] == "ROOT_COMPLETE" and root["root_consistent"]
        if spec["prior_root"]:
            prior = read(spec["prior_root"]["path"])
            assert root["root_domains"] == prior["root_domains"]
    null = specs[NULL]
    if null["expected_cnf"] is None:
        empty = WORK / "inputs" / "reference-empty-pins.json"
        write(empty, [])
        dest = output("reference-shuffle")
        task = job("reference-shuffle", 360, lambda began: [
            SCRIPTS / "mc1533_assume.py", null["packet"]["path"], null["root"]["path"],
            dest, began, 400, began, 1409, empty], deadline=deadline)
        timing.update(batch([task], lanes=1))
        assert timing[task.name]["returncode"] == 0
        reference = read(dest)
        assert reference["complete_sat_models"] == 0 and reference["sat"]["conflicts"] == 0
        null["expected_cnf"] = reference["initial_cnf"]
        null["expected_cnf_source"]["rebuilt_no_search"] = pin(dest)
    assert read(specs[NULL]["root"]["path"])["root_domains"] == read(specs[MISSES[0]]["root"]["path"])["root_domains"]
    write(MANIFEST, specs)
    return specs, verified, {name: compact_timing(row) for name, row in timing.items()}


def run():
    setup()
    deadline = watch.started() + 1500
    if not (OUT / "STAGE0_START.json").exists():
        checkpoint("STAGE0_START", status="RUNNING", deadline_awake_clock=deadline)
    specs, verified, exports = collect(deadline)
    tasks = [job("toys", 100, lambda _: [SCRIPTS / "rp1536_probe.py", "toys", output("toys")],
                 deadline=deadline)]
    for label, spec in specs.items():
        tasks.append(job(f"check-{label}", 360, lambda _, label=label, spec=spec: [
            SCRIPTS / "rp1536_probe.py", "check", output(f"check-{label}"), spec["packet"]["path"],
            spec["root"]["path"], spec["answer"]["path"], int(spec["null"])], deadline=deadline))

    def done(task, timing):
        if timing is not None:
            print(task.name, timing["returncode"], flush=True)

    timings = {}
    initial_stops = {}
    for task in tasks:
        previous = output(task.name).with_suffix(".timing.json")
        if previous.is_file():
            timing = read(previous)
            if timing["returncode"] == 0 and output(task.name).is_file():
                timings[task.name] = timing
            elif timing["watchdog"]:
                initial_stops[task.name] = compact_timing(timing)
    timings.update(batch((task for task in tasks if task.name not in timings), done))
    controls = {task.name: read(output(task.name)) for task in tasks}
    assert len(timings) == len(tasks) and all(x["returncode"] == 0 for x in timings.values())
    assert all(row["status"] == "PASS" for row in controls.values())
    for label, spec in specs.items():
        assert controls[f"check-{label}"]["full_cnf"] == spec["expected_cnf"], label
    checkpoint("STAGE0", status="PASS", inputs=specs, archive=verified, root_exports=exports,
               checks=controls, timings={name: compact_timing(row) for name, row in timings.items()},
               precheck_retry=initial_stops)


if __name__ == "__main__":
    run()

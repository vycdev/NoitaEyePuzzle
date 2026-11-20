"""Rebuild exact archived practice roots and qualify the move assumptions."""
from collections import Counter
from dataclasses import replace
from pathlib import Path
import subprocess

import mt1529_roots as archived
from ds1484_packets import replay
from lb1394_common import LENGTHS, READERS
from mc1533_common import (
    DEV, HIT, LABELS, MANIFEST, MISSES, NULL, OUT, ROOT, SCRIPTS, WORK,
    awake, batch, checkpoint, compact_timing, job, output, pin, read, setup,
    verify, watch, write,
)
from sc1409_replay_io import Case, native_input, parse

RETAINED = ROOT / "generated/mt1529/retained"
P1529 = ROOT / "results/misstrace29_1529_20261120"
P1525 = archived.P391
P1520 = archived.P400
P1493 = archived.PFREEZE
LANE2 = archived.LANE2
OLD1520 = archived.OLD400
OLD1525 = archived.OLD391


def verify_at(spec, path):
    return verify(dict(spec, path=str(path)))


def git(*args):
    return subprocess.check_output(["git", *args], timeout=45)


def dependency_checks():
    freeze = read(P1493 / "FREEZE.json")
    for entry in freeze["copies"]:
        at = f'{entry["revision"]}:{entry["path"]}'
        assert git("rev-parse", at).decode().strip() == entry["git_blob"]
        assert (ROOT / entry["path"]).read_bytes() == git("show", at)
    input_specs = {Path(spec["path"]).name: spec for spec in read(P1529 / "BULK_MANIFEST.json")["files"]}
    old = {name: verify_at(spec, RETAINED / name) for name, spec in input_specs.items()}
    assets = []
    for spec in read(P1493 / "CONTROL_INPUTS.json")["assets"]:
        name = Path(spec["path"]).name
        if not name.endswith("_en.bin"):
            continue
        source = OLD1525 / "fresh_solver/assets" / name
        assets.append(verify_at(spec, source))
        target = WORK / "assets" / name
        if not target.is_symlink():
            target.symlink_to(source)
    exporter = verify_at(read(P1520 / "OPENED_ROOTS.json")["root_exporter"], OLD1520 / "root_export")
    names = ("sc1409_replay_sat", "sc1409_sat", "kn25_1493_eager", "kn25_1493_lazy",
             "dc1483_lean", "kn25_1493_grade", "kn25_1498_fresh", "pf1474_select",
             "k391_1525_run")
    dependencies = [pin((SCRIPTS / f"{name}.py").relative_to(ROOT)) for name in names]
    return dict(archive=old, assets=assets, exporter=exporter, dependencies=dependencies)


def root_job(name, case, wanted, exporter, deadline):
    lengths = [row.index(None) for row in case.crib]
    prefix = replace(case, crib=[row[:n] for row, n in zip(case.crib, lengths, strict=True)],
                     ciphertext=[row[:n] for row, n in zip(case.ciphertext, lengths, strict=True)])
    brief = WORK / "inputs" / f"{name}.root.txt"
    native_input(prefix, brief, 90)
    verify_at(wanted, brief)
    dest = WORK / "inputs" / f"{name}.root.json"
    return dest, job(f"root-{name}", 45, lambda _: [exporter["path"], brief, dest, "root"],
                     script=False, deadline=deadline)


def collect(verified, deadline):
    packets = read(P1525 / "OPENED_PACKETS.json")
    opened = read(P1525 / "OPENED_ROOTS.json")["cases"] | read(P1525 / "DEV_NULL_ROOTS.json")["cases"]
    features = read(P1529 / "ROOT_FEATURES.json")
    manifest, tasks = {}, []
    opened_keys = {}
    for label, old_name in ((MISSES[0], "fresh_en0"), (HIT, "fresh_en1"), (NULL, "fresh_null_en")):
        entry, packet = opened[old_name], packets["cases"][old_name]
        assets = OLD1525 / "fresh_solver/assets"
        case = Case(29, 27, {}, {0: list(range(29))}, packet["ciphertext"], packet["crib"],
                    str(assets / "lm_en.bin"), str(assets / "S_en.bin"))
        packed = WORK / "inputs" / f"{label}.txt"
        native_input(case, packed, 1200)
        packet_pin = verify_at(entry["packet"], packed)
        assert packet_pin["sha256"] == features[label]["packet_sha256"]
        root, task = root_job(label, case, entry["root_input"], verified["exporter"], deadline)
        tasks.append(task)
        if label != NULL:
            answer = OLD1520 / "answers" / f"{old_name}.json"
            assert archived.sampler.digest(read(answer)) == packets["opened_answer_commitments"][old_name]
            opened_keys[label] = pin(answer)
        else:
            answer = Path(opened_keys[MISSES[0]]["path"])
        manifest[label] = dict(packet=packet_pin, root_pending=root.as_posix(), answer=pin(answer),
                               language="en", null=label == NULL)

    label = MISSES[1]
    entry = read(P1520 / "FRESH_ROOTS.json")["cases"]["fresh_en1"]
    archived.WORK = WORK
    key = archived.graded_keys()["fresh_en1"]
    answer = WORK / "answers" / f"{label}.json"
    write(answer, key)
    answer.chmod(0o600)
    manifest[label] = dict(packet=verify_at(entry["packet"], LANE2 / entry["packet"]["path"]),
                           root=verify_at(entry["root"], LANE2 / entry["root"]["path"]),
                           answer=pin(answer), language="en", null=False)
    for label in DEV:
        old = verified["archive"][f"{label}.txt"]
        case = parse(old["path"])
        packet = WORK / "inputs" / f"{label}.txt"
        native_input(replace(case, lm=str(WORK / "assets/lm_en.bin"),
                             source_model=str(WORK / "assets/S_en.bin")), packet, 1200)
        manifest[label] = dict(packet=pin(packet), root=verified["archive"][f"{label}.root.json"],
                               answer=verified["archive"][f"{label}.json"], language="en", null=False,
                               archived_packet=old)

    timing = batch(tasks)
    assert len(timing) == len(tasks) and all(x["returncode"] == 0 for x in timing.values())
    for label, spec in manifest.items():
        if "root_pending" in spec:
            spec["root"] = pin(Path(spec.pop("root_pending")))
            # The exporter records elapsed time and RSS in its full JSON.
            spec["archived_root_sha256"] = features[label]["root_sha256"]
            root = read(spec["root"]["path"])
            assert root["status"] == "ROOT_COMPLETE" and root["root_consistent"]
            if label == NULL:
                assert root["root_domains"] == read(manifest[MISSES[0]]["root"]["path"])["root_domains"]
        elif label in LABELS:
            assert spec["root"]["sha256"] == features[label]["root_sha256"]
        case = parse(spec["packet"]["path"])
        assert (case.n, case.a, tuple(case.readers), case.names) == (29, 27, READERS, {})
        assert tuple(map(len, case.crib)) == LENGTHS
        prefixes = [row.index(None) for row in case.crib]
        counts = Counter(x for row, n in zip(case.crib, prefixes, strict=True) for x in row[:n])
        assert sum(counts.values()) == (400 if label == MISSES[1] else 391)
        spec["frequent"] = sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))
        spec["prefixes"] = prefixes
        if not spec["null"]:
            assert len(replay(case.packet(), read(spec["answer"]["path"]))) == 1027
    write(MANIFEST, manifest)
    return manifest, {name: compact_timing(row) for name, row in timing.items()}


def stage0():
    deadline = watch.started() + 1500
    assert awake() < deadline
    checkpoint("STAGE0_START", status="RUNNING", limit_awake_seconds=1500)
    verified = dependency_checks()
    manifest, roots = collect(verified, deadline)
    archived_spec = WORK / "archive.json"
    write(archived_spec, verified["archive"]["oracle-pools.json.gz"])
    requests = [
        ("toys", 120, ()), ("pins", 60, ()), ("plant", 240, ()),
        ("wrong", 240, ()), ("archive", 30, (archived_spec,)),
    ]
    tasks = [job(f"check-{name}", cap, lambda _, name=name, args=args:
                 [SCRIPTS / "mc1533_checks.py", name, output(f"check-{name}"), MANIFEST, *args],
                 deadline=deadline) for name, cap, args in requests]
    timings = batch(tasks)
    assert len(timings) == len(requests) and all(row["returncode"] == 0 for row in timings.values())
    controls = {name: read(output(name)) for name in timings}
    historical_check = read(P1529 / "STAGE0.json")["checks"]["checks-391-open-en0-eager"]
    assert controls["check-plant"]["cnf"] == historical_check["cnf"]
    assert all(row["status"] in {"SAT", "PASS"} for row in controls.values())
    checkpoint("STAGE0", status="PASS", inputs=manifest, root_exports=roots, controls=controls,
               retained=verified, timings={name: compact_timing(row) for name, row in timings.items()})


if __name__ == "__main__":
    setup()
    stage0()

"""Verify known-key replay, the reader transport and a frozen floor proposal."""
from pathlib import Path
from shutil import copyfile
import subprocess

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, verify, write
from lr1776_data import books, draw, source_practice
from lr1776_width import OUT, WORK, Worker, build, configure


def floor_replay(run):
    archive = ROOT / "results/width83_1758_20261125"
    tag = "sealed-w4-en0"
    indexes = read(ROOT / "results/sealw4_1763_20261125" / f"PROPOSAL_{tag}.json")
    original = read(archive / "SEALED_INPUTS.json")["packets"][tag]
    packet, root = run.files("archive-floor")
    for field, output in (("packet", packet), ("root", root)):
        spec = original[field]
        path = ROOT / spec["path"]
        if not path.exists():
            path = ROOT.with_name("NoitaEyePuzzle") / spec["path"]
        verify(spec, path)
        copyfile(path, output)
    expected = indexes["scores"][1]["proposal"]
    persisted = ROOT / expected["path"]
    if not persisted.is_file():
        persisted = ROOT.with_name("NoitaEyePuzzle") / expected["path"]
    verify(expected, persisted)
    replay = run.solver_file("archive-floor", "proposal.json")
    timing = Worker("archive-floor", ("proposal", 4, packet, root, run.SCHEDULE, replay, 1),
                    210, awake_cap=210).wait()
    assert timing["status"] == "FINISHED", timing
    actual, reference = read(replay), read(persisted)
    actual_seconds = actual["stats"]["seconds"]
    actual["stats"]["seconds"] = reference["stats"]["seconds"]
    normalized = replay.with_suffix(".timing-pinned.json")
    write(normalized, actual)
    checked = pin(normalized)
    assert checked["sha256"] == expected["sha256"], (
        checked, expected, [k for k in actual if actual[k] != reference[k]]
    )
    return dict(status="BYTE_IDENTICAL_WITH_ARCHIVED_TIMING_METADATA", archive_inputs=pinned_inputs(original),
                reference=expected, proposal=checked, observed_seconds=actual_seconds,
                archived_seconds=reference["stats"]["seconds"], worker=timing, start=1,
                raw_bitwise_equal=pin(replay)["sha256"] == expected["sha256"])


def pinned_inputs(entry):
    return {field: entry[field] for field in ("packet", "root")}


def controls(run, specs):
    from el1774_model import universal_no_double
    from ch1704_inputs import audit_domains
    from lr1776_data import N, canonical, physical, rotate_key
    from lr1776_width import python_readers
    from wt1694_solver import stock

    practice = source_practice(specs)
    cases = {}
    selected = None
    for law, lang in (("L1249", "en"), ("L1249", "fi"), ("W4", "en"), ("W4", "fi")):
        tag = f"smoke-{lang}-{law.lower()}"
        packet, key, info = draw(practice, specs[lang + "0"], law, "no-adjacent", tag, qualify=False)
        original = packet["sites"]
        packet["sites"] = canonical(original)
        key = rotate_key(key, original[0])
        info["rotated_replay"] = physical(packet, key, law)
        forbidden = [x for x, row in enumerate(key["T"])
                     if not universal_no_double(row, x, packet["sites"])]
        info["universal_double_rows"] = forbidden
        cases[tag] = info
        if info["stats"]["doubles"] == 0 and not forbidden and selected is None:
            selected = tag, packet, key
    assert selected is not None, cases
    tag, packet, key = selected
    packet_path, root_path = run.files(tag)
    key_path = run.solver_file(tag, "key.json")
    write(packet_path, packet)
    write(key_path, key)
    native = Worker(f"{tag}-root", ("root", 4, packet_path, root_path), 60, awake_cap=120).wait()
    assert native["status"] == "FINISHED", native
    with python_readers():
        mask_count = audit_domains(stock.load_case(packet_path), read(root_path), key)
    output = run.solver_file(tag, "known.json")
    timing = Worker(f"{tag}-known", ("known", 4, packet_path, root_path, key_path, output),
                    45, awake_cap=90).wait()
    assert timing["status"] == "FINISHED", timing
    return dict(cases=cases, selected=tag, supplied_key=read(output), audited_masks=mask_count,
                root_worker=native, certification_worker=timing)


def main():
    environment(WORK / "tmp")
    run, _ = configure()
    start = read(OUT / "START.json")
    assert awake() - start["start_awake"] < 2400
    run.begin("STAGE0")
    for rev, path in [
        ("914cb3be0", "results/width83_1758_20261125/FREEZE.json"),
        ("891417baf", "results/width83_1758_20261125/SEALED_INPUTS.json"),
        ("6ceee4c52", "scripts/sh1723_footprint.c"),
    ]:
        assert run.git("show", f"{rev}:{path}") == (ROOT / path).read_bytes()
    assets = build()
    specs = books()
    write(WORK / "books.json", specs)
    cases = controls(run, specs)
    floor = floor_replay(run)
    assert awake() - start["start_awake"] < 2400
    run.checkpoint("STAGE0", status="PASS", controls=cases, archive_floor=floor, assets=assets,
                   free_bytes=free_disk(), source_specs=specs)


if __name__ == "__main__":
    main()

"""Seal a fresh Finnish practice panel and run it only on separate direction."""
import argparse
from pathlib import Path
import secrets
import shutil

import fd1530_plants as plants
import fd1530_run as dev
from lb1394_common import READERS, awake, utc
from sc1409_replay_io import pin, read, verify, write

WORK, OUT = dev.WORK, dev.OUT
FRESH = WORK / "fresh"
VAULT = FRESH / "evaluator" / "seeds.json"
SOURCE = OUT / "FRESH_SOURCE_SELECTION.json"
PLAN = OUT / "FRESH_PLAN.json"
MANIFEST = OUT / "FRESH_PACKET.json"
INPUT = FRESH / "solver_input" / "cases.json"
WRAPPER = Path("scripts/fd1530_handoff.py")
COMMAND = "~/eyeloop/venv/bin/python -B scripts/fd1530_handoff.py run"
VERIFY = "~/eyeloop/venv/bin/python -B scripts/fd1530_handoff.py verify"
LABELS = ("F1", "F2", "F3", "F4")
NULL = "Fshuffle"
RUN_START = OUT / "FRESH_RUN_START.json"


def seal(known):
    dev.stage("FRESH_SEAL", known=known, solver_calls=0)
    if dev.previous.remaining() < 600:
        dev.checkpoint("FRESH_SEAL", status="DEFERRED_FOR_AWAKE_LIMIT", known=known, solver_calls=0,
                       handoff=COMMAND, verification=VERIFY, source_count=4, rule=read(dev.PLAN)["main_rule"])
        return
    assert not PLAN.exists() and not MANIFEST.exists() and not VAULT.exists()
    tags = dict(zip(LABELS, ("fresh_fi4", "fresh_fi5", "fresh_fi6", "fresh_fi7"), strict=True))
    books = plants.reserve(tags, SOURCE, FRESH, 15300342 + known)
    seeds = {tag: dict(source_seed=secrets.randbits(80), key_seed=secrets.randbits(80)) for tag in LABELS}
    seeds[NULL] = secrets.randbits(80)
    prefixes = dev.lengths(known)
    framing = dict(read(dev.sampler.SAMPLER)["framing"], known_prefixes=prefixes, known_characters=known)
    dev.checkpoint("FRESH_PLAN", status="FROZEN", known=known, prefixes=prefixes, cases=books,
                   framing=framing, readers=READERS, seeds_sha256=dev.sampler.digest(seeds), null_parent="F1",
                   solver_calls=0, development_plan=pin(dev.PLAN), source_selection=pin(SOURCE),
                   pipeline=pin(dev.ARCHIVE / "FRESH_PLAN.json"), sampler=pin(dev.sampler.SAMPLER),
                   launcher=pin(WRAPPER), rule=read(dev.PLAN)["main_rule"])
    dev.publish([PLAN, SOURCE, WRAPPER], "Freeze step 1530 fresh Finnish Noita packet settings")
    generation_seed_path = FRESH / "builder_seeds.json"
    (packets, keys, _, attempts), generation_plan = plants.build(
        books, seeds, prefixes, NULL, "F1", generation_seed_path)
    plan = read(PLAN)
    assert all(plan[field] == value for field, value in generation_plan.items())
    VAULT.parent.mkdir(mode=0o700)
    generation_seed_path.replace(VAULT)
    INPUT.parent.mkdir()
    write(INPUT, packets)
    dev.checkpoint("FRESH_PACKET", status="SEALED", known=known, plan=pin(PLAN), input=pin(INPUT),
                   answer_sha256={tag: dev.sampler.digest(key) for tag, key in keys.items()},
                   shuffle_attempts=attempts, solver_calls=0, evaluator_invocations=0,
                   evaluator_path=str(VAULT), handoff=COMMAND, verification=VERIFY)
    checked = check()
    dev.checkpoint("FRESH_SEAL", status="SEALED", known=known, solver_calls=0, evaluator_invocations=0,
                   manifest=pin(MANIFEST), verified_inputs=len(checked["packets"]), handoff=COMMAND,
                   verification=VERIFY)
    dev.publish([MANIFEST, OUT / "FRESH_SEAL.json"], "Seal the step 1530 fresh Finnish Noita packet")


def check(*, published=False):
    if published:
        for path in (PLAN, SOURCE, MANIFEST):
            dev.run.published(path)
    manifest = read(MANIFEST)
    plan = read(verify(manifest["plan"])["path"])
    deps = [plan["development_plan"], plan["source_selection"], plan["pipeline"], plan["sampler"], plan["launcher"]]
    current = read(verify(plan["development_plan"])["path"])
    deps.extend(current[k] for k in ("launcher", "plant_builder"))
    deps.extend(read(verify(plan["pipeline"])["path"])["dependencies"])
    for spec in deps:
        verify(spec)
    packets = read(verify(manifest["input"])["path"])
    assert set(packets) == {*LABELS, NULL} and set(manifest["answer_sha256"]) == set(LABELS)
    for packet in packets.values():
        assert packet["language"] == "fi"
        assert (packet["n"], packet["a"], tuple(packet["readers"])) == (29, 27, READERS)
        assert tuple(map(len, packet["ciphertext"])) == tuple(map(len, packet["crib"])) == dev.LENGTHS
        assert [row.index(None) for row in packet["crib"]] == plan["prefixes"]
    dev.configure(plan["prefixes"], ())
    dev.frozen.check_shuffle(packets[plan["null_parent"]], packets[NULL])
    assert VAULT.is_file() and VAULT.stat().st_mode & 0o077 == 0
    return dict(plan=plan, manifest=manifest, packets=packets)


def run():
    checked = check(published=True)
    plan, manifest, packets = (checked[field] for field in ("plan", "manifest", "packets"))
    run_work = FRESH / "run"
    solver = (run_work / "solver").resolve()
    assert not RUN_START.exists()
    free = shutil.disk_usage(WORK).free
    assert free >= 6 * dev.watch.GIB
    write(RUN_START, dict(utc=utc(), awake_clock=awake(), hard_seconds=12600, free_bytes=free,
                          evaluator_unopened=True, input=manifest["input"]))
    dev.frozen.WORK = dev.pins.WORK = run_work
    dev.frozen.OUT = dev.pins.OUT = OUT
    dev.previous.start = lambda: read(RUN_START)
    dev.frozen.setup()
    dev.frozen.publish = lambda names, _message: [pin(OUT / (name + ".json")) for name in names]
    labels = (*LABELS, NULL)
    dev.configure(plan["prefixes"], labels, solver)
    dev.sampler.PLANTS, dev.sampler.NULL = LABELS, NULL
    shutil.copy2(verify(read(dev.ARCHIVE / "FREEZE.json")["root_exporter"])["path"], run_work / "root_export")
    with dev.previous.deadline(dev.previous.remaining() - 25):
        entries = dev.frozen.prepare_roots("FRESH_PANEL", packets, labels, read(dev.CONTROL), run_work / "root_export")
        union, receipts = dev.frozen.search("FRESH_PANEL", labels, entries)
        decisions = read(OUT / "FRESH_PANEL_DECISIONS.json")["cases"]
        repair = dev.pins.panel("FRESH_PANEL", entries, union, decisions, solver)
        repair_receipts = [OUT / f"FRESH_PANEL_PINS_{part}.json"
                           for part in ("START", "INPUTS", "POOLS", "DECISIONS")]
        output_seal = dev.publish([RUN_START, OUT / "FRESH_PANEL_ROOTS.json", *receipts, *repair_receipts],
                                  "Seal the step 1530 Finnish fresh Noita output before grading")
        dev.stage("FRESH_GRADE", output_seal=output_seal, evaluator_unopened_before_seal=True)
        regenerated, keys, _, attempts = plants.from_vault(plan, plan["prefixes"], NULL, VAULT)
        assert regenerated == packets and attempts == manifest["shuffle_attempts"]
        assert {tag: dev.sampler.digest(key) for tag, key in keys.items()} == manifest["answer_sha256"]
        grade = dev.frozen.grade("FRESH_PANEL", union, entries, keys, shuffle=NULL)
        repaired = repair.grade(keys)
        passes, wrong, silent, combined = dev.frozen.result_after_pins(grade, repaired)
        wrong += bool(NULL in repaired and repaired[NULL]["pick"]) or bool(grade["cases"][NULL]["C1"])
        dev.checkpoint("FRESH_GRADE", status="PASS" if passes >= 3 and not wrong and silent else "FAIL",
                       selected_passes=passes, wrong_picks=wrong, shuffle_silent=silent, union=grade,
                       after_pins=repaired, combined=combined, output_seal=output_seal)
        dev.publish([OUT / "FRESH_GRADE_START.json", OUT / "FRESH_GRADE.json"],
                    "Grade the step 1530 Finnish fresh Noita output")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("verify", "run"))
    action = parser.parse_args().action
    if action == "verify":
        checked = check(published=True)
        print(f"Verified five sealed {checked['plan']['known']}-letter packets with the evaluator unopened.")
    else:
        run()

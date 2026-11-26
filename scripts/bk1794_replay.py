"""Regenerate step 1789's synthetic inputs and verify the ranked lists."""
from shutil import copyfile
import signal
import subprocess
from unittest.mock import patch

from fm1577_common import decrypt
from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write
from sc1409_replay_io import text_hash
import ho1783_run as handoff
import jr1787_stage0 as repair
import js1789_replay as prior
import js1789_run as joint
import sp1788_replay as site

WORK = ROOT / "generated/bankreject_1794"
OUT = ROOT / "results/bankreject_1794_20261125"
ARCHIVE = prior.OUT
STAGE0 = 1500
RESERVE = 240


def begin(stage):
    start = read(OUT / "START.json")
    elapsed = awake() - start["start_awake"]
    deadline = start["start_awake"] + (STAGE0 if stage == 0 else start["hard_awake_seconds"] - RESERVE)
    write(OUT / f"STAGE{stage}_START.json", dict(utc=utc(), awake_seconds=elapsed,
                                               deadline_awake=deadline, free_bytes=free_disk()))
    if awake() >= deadline:
        raise TimeoutError(f"Stage {stage} awake deadline")
    return deadline


def setup(deadline):
    start = read(OUT / "START.json")
    # Some historical helpers read their clock from the configured result directory.
    write(OUT / "START.json", start | {"origin": "44df2117f38fa855bbffd5f8829da8f1560ddeb8"})
    handoff.WORK, handoff.OUT, handoff.ASSETS = WORK, OUT, WORK / "assets"
    handoff.setup()
    handoff.ACTIVE = deadline
    joint.WORK = WORK
    joint.LIB = WORK / "assets/js1789.dylib"


def replay_inputs():
    seeds = read(site.OUT / "SEEDS.json")
    upstream = read(site.OUT / "POWER_FREEZE.json")
    for spec in (upstream["seeds"], *upstream["source_pins"]):
        verify(spec)
    rule, _ = repair.frozen()
    known = read(site.OUT / "REPLAYS.json")
    for spec in known["source_pins"].values():
        name = f"pg{spec['id']}.txt"
        target = WORK / "sources" / name
        for i in range(1, 16):
            sibling = ROOT.with_name(f"NoitaEyePuzzle{f'-lane{i}' if i > 1 else ''}")
            for directory in ("sitepath_1788", "jointrepair_1787", "handoff_1783"):
                candidate = sibling / "generated" / directory / "sources" / name
                if not target.exists() and candidate.is_file():
                    verify(spec["raw"], candidate)
                    copyfile(candidate, target)
    with patch.object(repair, "WORK", WORK), patch.object(site, "WORK", WORK):
        cases, restored = repair.replay(rule)
        for tag, specs in restored["replays"].items():
            for kind, spec in specs.items():
                verify(known["replays"][tag][kind], ROOT / spec["path"])
        for tag, (packet, key) in cases.items():
            site.save_case(tag, packet, key)
        practice, books = handoff.practice(rule["books"])
        for group, receipt in (("dev", "DEVELOPMENT"), ("holdout", "STAGE1")):
            for tag in seeds["groups"][group]:
                handoff.require_time()
                packet, key, info = site.draw(tag, practice, books, seeds)
                specs = site.save_case(tag, packet, key)
                saved = read(site.OUT / f"{receipt}.json")["cases"][tag]["meta"]["draw"]
                repair.check_draw(info, saved)
                for kind, spec in specs.items():
                    verify(saved[kind], ROOT / spec["path"])
                cases[tag] = (packet, key)
        for tag, spec in seeds["shuffles"].items():
            packet = prior.shuffle(cases[spec["parent"]][0], spec["seed"])
            target = WORK / "inputs" / f"{tag}.packet.json"
            write(target, packet)
            verify(read(site.OUT / "SHUFFLES.json")["cases"][tag]["packet"], target)
    packet, key, draw = handoff.plants.draw(practice, books["en"], "L1249", "no-adjacent",
                                            "bankreject-1794-roundtrip-en")
    roundtrip = handoff.plants.physical(packet, key, "L1249")

    seals = read(ARCHIVE / "HOLDOUT_SEALS.json")
    draws, packets = joint.prep_holdouts()
    assert set(draws) == set(seals["draws"])
    for tag, info in draws.items():
        expected = seals["draws"][tag]
        assert info["answer"] | {"path": expected["answer"]["path"]} == expected["answer"]
        assert info | {"answer": expected["answer"]} == expected
    tag = "fresh-en-1"
    opened = joint.unseal(tag, draws[tag])
    cert = read(ARCHIVE / "CERTIFICATES.json")[tag]
    packet = opened["packet"]
    sites, reset, rows = (cert[k] for k in ("sites", "q", "T"))
    plaintext = decrypt(packet["ciphertext"], reset, rows, sites)
    assert text_hash(plaintext) == cert["text_sha256"]
    assert plaintext == opened["key"]["plaintext"]
    replay = handoff.plants.physical(packet | {"sites": sites},
                                    dict(q=reset, T=rows, plaintext=plaintext), "L1249")
    write(OUT / "REPLAYS.json", dict(status="MATCH", earlier_packets=len(cases), sealed_answers=draws,
                                      certificate=replay, roundtrip=roundtrip, roundtrip_draw=draw,
                                      utc=utc()))
    for tag, packet in packets.items():
        write(WORK / "inputs" / f"{tag}.fit-input.json",
              dict(packet=packet, independent=tag.startswith("fresh-shuffle-")))
    return packets


def restored_inputs():
    receipt = read(OUT / "REPLAYS.json")
    if not receipt:
        return replay_inputs()
    seals = read(ARCHIVE / "HOLDOUT_SEALS.json")["lists"]
    packets = {}
    for tag, info in seals.items():
        pending = WORK / "inputs" / f"{tag}.fit-input.json"
        if not pending.exists():
            opened = joint.unseal(tag, receipt["sealed_answers"][tag])
            write(pending, dict(packet=joint.prefix(opened["packet"], handoff.CUTS),
                                independent=tag.startswith("fresh-shuffle-")))
        verify(info["input"], pending)
        packets[tag] = read(pending)["packet"]
    # Preserve the draw/fit order from the frozen seed manifest.
    seeds = read(ARCHIVE / "SEEDS.json")
    return {tag: packets[tag] for tag in (*seeds["holdouts"], *seeds["shuffles"])}


def bank_jobs(packets):
    seals = read(ARCHIVE / "HOLDOUT_SEALS.json")
    # Each historical output has its own exact byte pin, including every rank.
    for tag, packet in packets.items():
        info = seals["lists"][tag]
        yield tag, packet, info, tag.startswith("fresh-shuffle-")
    dev = read(ARCHIVE / "DEVELOPMENT.json")["cases"]
    for tag in joint.archived_cases():
        yield tag, joint.prefix(joint.packet_for(tag), handoff.CUTS), dev[tag]["bank_list"], False
    dev_shuffles = read(ARCHIVE / "DEVELOPMENT_SHUFFLES.json")["cases"]
    for tag in ("shuffle-en", "shuffle-fi"):
        yield tag, joint.prefix(joint.packet_for(tag), handoff.CUTS), dev_shuffles[tag]["bank_list"], True


def regenerate(deadline, packets):
    import js1789_fit
    from time import process_time

    from bk1794_fastfit import FastObjective

    original = ROOT / read(ARCHIVE / "HOLDOUT_SEALS.json")["build"]["library"]["path"]
    frozen_sources = read(ARCHIVE / "POWER_FREEZE.json")["source_pins"]
    for spec in frozen_sources:
        verify(spec)
    command = ["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror",
               "-ffp-contract=off", "-dynamiclib", f"-Wl,-install_name,{original}",
               "scripts/js1789_score.cpp", "scripts/js1789_moves.cpp", "-o", str(joint.LIB)]
    subprocess.run(command, check=True, timeout=60)
    native = verify(read(ARCHIVE / "HOLDOUT_SEALS.json")["build"]["library"], joint.LIB)
    fast = WORK / "assets/bk1794_score.dylib"
    subprocess.run([*command[:8], "scripts/bk1794_score.cpp", "scripts/js1789_moves.cpp",
                    "-o", str(fast)], check=True, timeout=60)
    earlier = read(OUT / "LISTS.json") or {}
    rows = {}
    for tag, packet, info, independent in bank_jobs(packets):
        handoff.require_time()
        expected_in = info["input"]
        expected_out = info["output"]
        target_in = WORK / "inputs" / f"{tag}.fit-input.json"
        target = WORK / "workers" / f"{tag}.banks.json"
        assert expected_out is not None
        write(target_in, dict(packet=packet, independent=independent))
        verify(expected_in, target_in)

        cpu = process_time()
        if not target.exists():
            signal.setitimer(signal.ITIMER_REAL, max(.001, deadline - awake() - 1))
            try:
                with patch.object(js1789_fit, "Objective", FastObjective):
                    result, banks = js1789_fit.fit(packet, fast, joint.RULE, independent=independent)
            finally:
                signal.setitimer(signal.ITIMER_REAL, 0)
            write(target, result | {"banks": banks})
        duration = process_time() - cpu
        rows[tag] = dict(output=verify(expected_out, target),
                         cpu_seconds=earlier.get("cases", {}).get(tag, {}).get("cpu_seconds", duration))
        print(tag, "MATCH", rows[tag]["cpu_seconds"], flush=True)
        write(OUT / "LISTS.json", dict(status="RUNNING", native=native, cases=rows))
        if awake() >= deadline:
            raise TimeoutError("Stage 0 list replay crossed its awake deadline")
    write(OUT / "LISTS.json", dict(status="MATCH", native=native, cases=rows))
    return rows


def run():
    deadline = begin(0)
    setup(deadline)

    def timeout(_signal, _frame):
        raise TimeoutError("Stage 0 awake deadline during list regeneration")

    signal.signal(signal.SIGALRM, timeout)
    try:
        packets = restored_inputs()
        rows = regenerate(deadline, packets)
    except Exception as error:
        handoff.checkpoint("STAGE0", status="STOP", error=repr(error))
        raise
    handoff.checkpoint("STAGE0", status="PASS", matched_lists=len(rows))


if __name__ == "__main__":
    run()

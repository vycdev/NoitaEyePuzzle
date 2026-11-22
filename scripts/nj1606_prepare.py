"""Stage pinned synthetic inputs, rebuild masked domains, and freeze the schedule."""

from pathlib import Path
import shutil

from cl1466_engine import load_case
from cs1464_engine import prefix_packet
from ft1578_runtime import Child, interruptible
from nj1606_common import (CUTS_960, DECK, INPUTS, LENGTHS, LR, NAME, OLD_OUT, OUT,
                           ROOT, SLOT, WORK, awake, check_packet, decode, launch_resources,
                           mask, pin, protected_positions, read, record, replay, setup, shuffle,
                           stage, verify, write)
from nj1606_grade import old_input, pin_old_unit
from ds1484_packets import graph


def relocate(spec, source, target):
    verify(spec, source)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    return verify(spec, target)


def reconstruct_fi():
    from fm1577_common import encrypt

    run = read(SLOT / "RUN_s2-29-FI-route.json")
    old = ROOT / "generated/sl1588/runs/s2-29-FI-route.json"
    verify(run["output"], old)
    key = read(old)["certificate"]
    readers = [29*x//27 for x in range(27)]
    cipher = encrypt(key["plaintext"], key["q"], key["T"], readers)
    packet = dict(n=29, a=27, sites=readers, names=[], moves=[], ciphertext=cipher,
                  crib=key["plaintext"], lm="-", source_model="-")
    from fm1577_common import write as historic_write

    path = WORK / "W4-29-FI.reconstructed.json"
    historic_write(path, packet)
    verify(run["input"], path)
    return path, key


def stage_w4():
    prior, lr = read(SLOT / "STAGE0.json"), read(LR / "STAGE0.json")
    units = {}
    for lang in ("en", "fi"):
        label = f"w4-33-{lang}"
        roles = {}
        for role, suffix in (("plant", ".json"), ("key", ".key.json"), ("shuffle", "-shuffle.json")):
            spec = prior["pins"][f"W4-33-{lang.upper()}"][role]
            existing = lr[f"{lang}33"].get(role)
            if existing:
                assert spec["sha256"] == existing["sha256"]
            roles[role] = relocate(spec, ROOT / spec["path"], INPUTS / f"{label}{suffix}")
        packet, truth, null = (read(ROOT / roles[k]["path"]) for k in ("plant", "key", "shuffle"))
        check_packet(null, 33)
        assert dict(packet, ciphertext=null["ciphertext"]) == null
        protected = protected_positions()
        from collections import Counter

        cuts = read(DECK / "STAGE0.json")["partial_prefixes"]
        assert all(
            before != after and Counter(before) == Counter(after)
            and all(x == y for t, (x, y) in enumerate(zip(before, after, strict=True))
                    if t < cuts[m] or (m, t) in protected)
            and all(x != y for x, y in zip(after, after[1:]))
            for m, (before, after) in enumerate(zip(packet["ciphertext"], null["ciphertext"], strict=True))
        )
        replay(packet, truth, "W4")
        units[label] = dict(packet=roles["plant"], answer=roles["key"])
        units[label + "-null"] = dict(packet=roles["shuffle"])

    en = LR / "CERT_29_EN.json"
    packet_spec = lr["en29"]
    source = ROOT.parent / packet_spec["path"]
    units["w4-29-en"] = dict(
        packet=relocate(packet_spec, source, INPUTS / "w4-29-en.json"), answer=pin(en))
    fi, key = reconstruct_fi()
    units["w4-29-fi"] = dict(packet=relocate(pin(fi), fi, INPUTS / "w4-29-fi.json"))
    replay(read(fi), key, "W4")
    return units


def cuts_for(target):
    from cr1413_common import definitions

    framing = {"FRACTIONS": {target: (target, sum(LENGTHS))}}
    definitions(ROOT / "scripts/cr1413_common.py", {"prefix_lengths"}, framing)
    return tuple(framing["prefix_lengths"](LENGTHS, target))


def build_domains(path, leaf, exporter, deadline):
    if awake() >= deadline:
        raise TimeoutError("Stage 2 deadline before root-domain export")
    case = load_case(path)
    history = read(DECK / "STAGE0.json")["frozen"]["assets"]
    case.lm = verify(history["lm_en.bin"])["path"]
    case.source_model = verify(history["S_en.bin"])["path"]
    prefix = WORK / f"{leaf}.prefix.txt"
    prefix_packet(case, prefix, 90)
    spec = INPUTS / f"{leaf}.root.json"
    export_dir = WORK / "export"
    export_dir.mkdir(exist_ok=True)
    native_output = export_dir / spec.name
    sample = launch_resources()
    # Child uses the same owned-PID watchdog for the pinned native root exporter.
    # The Python adapter execs the exporter in place, preserving the child PID.
    child = Child("nj1606_prepare.py", ("--export", exporter, prefix, native_output),
                  WORK / f"{leaf}.export-{int(awake())}.log", min(90, deadline - awake()))
    timing = child.wait()
    assert timing["returncode"] == 0 and not timing["watchdog"] and timing["reaped"], timing
    domains = read(native_output)
    assert domains["status"] == "ROOT_COMPLETE" and domains["root_consistent"]
    states, _, _ = graph(case.packet())
    assert len(domains["root_domains"]) == (states + case.a) * case.n
    # The archived exporter includes inert search counters. Keep only the
    # domain values and root status consumed by the solver.
    reduced = {k: domains[k] for k in ("status", "root_domains", "root_complete", "root_consistent")}
    write(spec, reduced)
    return pin(spec), dict(timing, **sample)


def stage_l1249(deadline):
    history = read(DECK / "STAGE0.json")
    exporter = ROOT / verify(history["frozen"]["exporter"])["path"]
    protected = protected_positions()
    cuts = {960: CUTS_960, 718: cuts_for(718)}
    assert all(sum(cuts[x]) == x for x in cuts)
    units, root_runs, nulls = {}, {}, {}
    for cards in (29, 43):
        old_label = f"{cards}-en-full"
        specs = pin_old_unit(old_label)
        full, truth = (read(old_input(old_label, role)) for role in ("packet", "answer"))
        replay(full, truth, "L1249")
        truth_pin = relocate(specs["answer"], old_input(old_label, "answer"),
                             INPUTS / f"l1249-{cards}-en.key.json")
        for count in ((960,) if cards == 29 else (960, 718)):
            leaf = f"l1249-{cards}-en-{count}"
            path = INPUTS / f"{leaf}.json"
            packet = mask(dict(full, lm="-", source_model="-"), cuts[count])
            assert decode(packet, truth) == truth["plaintext"]
            replay(packet, truth, "L1249")
            write(path, packet)
            assert load_case(path).packet() == dict(n=cards, a=27, readers=packet["sites"],
                                                    ciphertext=packet["ciphertext"], crib=packet["crib"])
            domain, timing = build_domains(path, leaf, exporter, deadline)
            root_runs[leaf] = timing
            units[leaf] = dict(packet=pin(path), answer=truth_pin, root=domain)
            if cards == 43:
                # Use the original English shuffler seed on each declared mask.
                seed = history["plants"][f"{cards}-en"]["seeds"]["shuffle"]
                null, checks = shuffle(packet, cuts[count], protected, seed)
                assert null["ciphertext"] != packet["ciphertext"]
                check_packet(null, cards)
                null_path = INPUTS / f"{leaf}-null.json"
                write(null_path, null)
                null_case = load_case(null_path)
                case = load_case(path)
                assert graph(null_case.packet()) == graph(case.packet())
                units[leaf + "-null"] = dict(packet=pin(null_path), root=domain)
                nulls[leaf] = dict(seed=seed, cuts=cuts[count], protected=len(protected), changed=checks)
    return units, dict(exporter=pin(exporter), root_runs=root_runs, shuffles=nulls, cuts=cuts)


def unit(label, law, cap, kind, *, needs=None, collect=0, reserve=0):
    return dict(id=label + ("-keyed" if kind == "keyed" else ""), input=label, law=law, cap=cap,
                kind=kind, needs=needs, collect=collect, reserve=reserve)


def freeze(units):
    prior = read(OLD_OUT / "INPUTS.json")
    deps = {row["path"]: row for row in prior["source_code"] + prior["job_freeze"]
            + read(LR / "SOURCE_PINS.json")["source"]}
    for name in ("nj1606_common.py", "nj1606_worker.py", "nj1606_job.py", "sg1601_crib_export.py", "cr1413_prepare.py",
                 "cr1413_common.py"):
        spec = pin(ROOT / "scripts" / name)
        deps[spec["path"]] = spec
    for spec in deps.values():
        verify(spec)
    asset_dir = OUT / "generated/assets"
    deck = read(DECK / "STAGE0.json")
    assets = {}
    for name in ("lm_en.bin", "S_en.bin"):
        spec = deck["frozen"]["assets"][name]
        target = asset_dir / name
        assets[name] = verify(spec, target) if target.exists() else relocate(spec, Path(spec["path"]), target)
    worker_a = []
    keyed = []
    for lang in ("en", "fi"):
        label = f"w4-33-{lang}"
        check = unit(label, "W4", 600, "keyed")
        keyed.append(check)
        worker_a += [check, unit(label, "W4", 36000, "plant", needs=[label + "-keyed", "KEYED_SAT"]),
                     unit(label + "-null", "W4", 1800, "null", needs=[label, "CERTIFIED"])]
    l960, l718 = "l1249-43-en-960", "l1249-43-en-718"
    worker_b = [
        unit(l960, "L1249", 43200, "plant", collect=60),
        unit(l960 + "-null", "L1249", 7200, "null"),
        unit(l718, "L1249", None, "plant", needs=[l960, "READ"], collect=60, reserve=7200),
        unit(l718 + "-null", "L1249", 7200, "null", needs=[l718, "READ"]),
    ]
    control = [unit("w4-29-en", "W4", 600, "plant"),
               unit("l1249-29-en-960", "L1249", 600, "plant"),
               *keyed, unit(l960, "L1249", 600, "keyed"), unit(l718, "L1249", 600, "keyed"),
               unit("w4-29-fi", "W4", 600, "sanity")]
    pilot = [unit(l960, "L1249", 1800, "plant", collect=60),
             unit(l960+"-null", "L1249", None, "null", needs=[l960, "REPLAYABLE"])]
    return dict(name=NAME, step=1606, family="synthetic W4 and L1249 puzzle practice",
                max_hours=48, workers=2, threads_per_child=1, heartbeat_seconds=60,
                child_rss_limit_bytes=5*2**30, min_available_memory_bytes=7*2**30,
                min_disk_bytes=6*2**30, read_min_correct=1007, source_pins=list(deps.values()),
                assets=assets, inputs=units, schedule=[worker_a, worker_b],
                sanity_schedule=[control], pilot_schedule=[pilot], pilot_total_awake_seconds=3600,
                conditional_promotion="A qualifying, silent or capped 960 pilot puts 718 first in Worker B",
                masked_fit="E+P fits only paired known prefixes. Full ciphertext is used only for independent "
                           "forward replay. An impossible completion blocks that exact prefix key.",
                candidate_rule="At most four distinct replayable texts or 60 awake seconds after the first. "
                               "Select a single candidate directly, otherwise use frozen English C1; grade after selection.",
                restart_rule="Skip ledger-finished units and restart interrupted units with their original "
                             "unit cap, clipped to the job deadline. Solver learned clauses are process-local.")


def prepare():
    deadline = stage(2, 3600)
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    units = stage_w4()
    l1249, details = stage_l1249(deadline)
    units.update(l1249)
    job = freeze(units)
    assert awake() < deadline
    write(OUT / "JOB.json", job)
    record("PREPARE", status="FROZEN", job=pin(OUT / "JOB.json"), **details)


if __name__ == "__main__":
    import os
    import sys

    if sys.argv[1:2] == ["--export"]:
        exporter, prefix, output = sys.argv[2:]
        import ctypes
        ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
        os.execv(exporter, [exporter, prefix, output, "root"])
    else:
        setup(WORK / "tmp")
        interruptible()
        prepare()

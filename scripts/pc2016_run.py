"""Run the frozen Noita phase-certificate practice and Eye stages."""

import argparse
from collections import Counter
from datetime import datetime, timezone
from functools import cache
from hashlib import sha1, sha256
from itertools import pairwise
from random import Random
from shutil import disk_usage
from statistics import mean, median
from subprocess import check_output
import sys
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time
from types import SimpleNamespace
from unittest.mock import patch

import numpy
import pysat

from fm1577_common import encrypt
from nc1957_run import parse
import pc2016_phase as phase
from pc2016_toys import toy_checks
import st2015_run as earlier
import wl2011_cases as builder
from wl2011_runtime import ROOT, pin, read, write


REL = "results/phasecert_2016_20261128"
OUT = ROOT / REL
WORK = OUT / "generated"
PREVIOUS = ROOT / "results/spacetrace_2015_20261128/FREEZE.json"
ARMS = ("plant", "W4", "shuffle", "unrestricted")
EARLY = 40
DEPTHS = (12, 24)
NULL_DRAWS = 399
UNRESTRICTED_TRIES = 2000
SPACE = builder.SPACE
MAX_WORD = {"EN": 12, "FI": 16}
OWN = ("scripts/pc2016_run.py", "scripts/pc2016_phase.py", "scripts/pc2016_toys.py",
       f"{REL}/START.json", f"{REL}/PROTOCOL.md")
EXTRA_PINS = ("scripts/os1967_filter.py", "scripts/cr1413_common.py",
              "scripts/cz1760_runtime.py", "scripts/cz1760_rule.py", "scripts/ls1748_data.py",
              "results/opensched_1967_20261128/PROOF.md",
              "results/opensched_1967_20261128/REPRODUCE.md",
              "results/openpattern_1975_20261128/REPRODUCE.md")


@cache
def start():
    return read(OUT / "START.json")


def elapsed():
    return clock_gettime(CLOCK_UPTIME_RAW) - start()["conservative_uptime_origin"]


@cache
def previously_measured_cpu():
    receipts = (OUT / f"STAGE{number}.json" for number in range(4))
    return sum(read(path)["process_cpu_seconds"] for path in receipts if path.is_file())


def tick():
    if elapsed() >= start()["hard_awake_seconds"]:
        raise TimeoutError("Phase certificate awake time limit")
    if previously_measured_cpu() + process_time() >= start()["target_cpu_seconds"]:
        raise TimeoutError("Phase certificate CPU budget")


def check_disk():
    free = disk_usage(OUT).free
    if free < start()["minimum_free_bytes"]:
        raise OSError(f"Free disk below 6 GiB ({free} bytes)")
    return free


def checkpoint(name, **fields):
    tick()
    target = OUT / f"{name}.json"
    assert not target.exists(), target
    row = dict(utc=datetime.now(timezone.utc).isoformat(),
               awake_seconds=round(elapsed(), 3), process_cpu_seconds=round(process_time(), 6),
               **fields)
    write(target, row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)


def begin(stage):
    assert not (OUT / f"{stage}.json").exists()
    checkpoint(stage + "_START", status="START", free_bytes=check_disk())


def git(*args):
    tick()
    check_disk()
    return check_output(["git", "-c", "pack.threads=1", *args], cwd=ROOT, timeout=45).strip()


def seed(*tags):
    return int.from_bytes(sha256("/".join(("PHASECERT2016/v1", *tags)).encode()).digest()[:8], "big")


def versions():
    return dict(python=sys.version.split()[0], numpy=numpy.__version__, pysat=pysat.__version__)


def freeze():
    begin("STAGE0")
    previous = read(PREVIOUS)
    assert all(pin(ROOT / path) == saved for path, saved in previous["files"].items())
    assert all(builder.book_path(book) for book in previous["books"])
    layout = previous["layout"]
    assert len({(i, a + t, j, b + t) for i, a, j, b, w in layout["windows"] for t in range(w)}) == 246
    assert git("rev-parse", f"HEAD:{earlier.EYE}").decode() == earlier.EYE_BLOB
    purposes = ("source", "source/fork-colors", "plant/bank", "plant/moves",
                "plant/conditional-space", "W4/bank", "W4/moves", "unrestricted", "shuffle",
                *(f"null/{arm}" for arm in ARMS))
    suite = earlier.suite()
    filename = str(PREVIOUS.relative_to(ROOT))
    eye = {field: previous["eye"][field] for field in ("path", "blob", "order", "frame")}
    eye.update(null_seed=seed("eye", "null"), access="once, passing parts only; no keys or plaintext",
               statistic="Cross-body equal-glyph pairs at cyclic clock offsets ±1",
               lower_tail="(1 + count <= Eye) / 400")
    frozen = dict(status="FROZEN_BEFORE_DRAWS", versions=versions(), stage0_checkout=git("rev-parse", "HEAD").decode(),
                  layout=layout, books=previous["books"], protocol=f"{REL}/PROTOCOL.md", suite=suite,
                  seeds={mode: {label: {purpose: seed(mode, label, purpose) for purpose in purposes}
                                for label in labels} for mode, labels in suite.items()},
                  files=previous["files"] | {path: pin(ROOT / path) for path in (*OWN, *EXTRA_PINS, filename)},
                  deficit=dict(early_clocks_zero_based=[0, EARLY - 1], null_draws=NULL_DRAWS,
                               min_plants=6, max_controls_each=1, lower_tail_max=0.05),
                  schedule=dict(depths=DEPTHS, primary_depth=24, median_bits_min=3,
                                required_truth=8, word_caps=MAX_WORD),
                  unrestricted_rejection_limit=UNRESTRICTED_TRIES, eye=eye)
    write(OUT / "FREEZE.json", frozen)
    checkpoint("STAGE0", status="FROZEN_BEFORE_DRAWS", freeze=pin(OUT / "FREEZE.json"),
               raw_eye_reads=0, practice_draws=0)


def checked_freeze():
    frozen_path = OUT / "FREEZE.json"
    frozen = read(frozen_path)
    remote = git("ls-remote", "--exit-code", "origin", "refs/heads/main").decode().split()[0]
    tracked = git("rev-parse", "refs/remotes/origin/main").decode()
    assert git("show", f"{tracked}:{REL}/FREEZE.json") == frozen_path.read_bytes().strip()
    assert frozen["versions"] == versions()
    assert all(pin(ROOT / path) == saved for path, saved in frozen["files"].items())
    return frozen, dict(origin_main_at_check=remote, local_origin_main=tracked)


def separated(sites, cards):
    return all((site + 1) % cards not in sites for site in sites)


def unrestricted(source, cards, rng):
    identity = list(range(cards))
    for attempt in range(1, UNRESTRICTED_TRIES + 1):
        tick()
        sites = rng.sample(range(cards), SPACE + 1)
        reset = rng.sample(range(cards), cards)
        move = builder.derangement(rng, rng.sample(range(cards), 16))
        moves = [identity] * SPACE + [move]
        if all(a != b for body in encrypt(source, reset, moves, sites) for a, b in pairwise(body)):
            return dict(deck=reset, sites=sites, moves=moves), attempt
    raise RuntimeError("No unrestricted zero-double draw within the frozen limit")


def draw(frozen, mode):
    layout = frozen["layout"]
    books, parts = builder.load_books(), builder.source_parts(layout)
    keep = phase.protected_cells(layout)
    for label in frozen["suite"][mode]:
        tick()
        pilot = mode == "pilot"
        seeds = frozen["seeds"][mode][label]
        limit = frozen["schedule"]["word_caps"][label[:2]]
        with patch.object(earlier, "check_clock", tick):
            source, provenance, physical = earlier.source_and_key(
                layout, books, parts, label, seeds, limit, pilot)
        unres = unrestricted(source, layout["n"], Random(seeds["unrestricted"]))
        physical = {arm: physical[arm] for arm in ("plant", "W4") if arm in physical}
        physical["unrestricted"] = unres
        arms = {}
        for arm, (key, attempts) in physical.items():
            sites, cards = key["sites"], layout["n"]
            assert len(sites) == len(set(sites)) == SPACE + 1
            if arm == "plant":
                assert separated(sites, cards) and builder.obeys_n(sites, key["moves"][-1])
            bodies = encrypt(source, key["deck"], key["moves"], sites)
            builder.validate_sheet(layout, bodies, source, (key["deck"], key["moves"], sites))
            if arm != "unrestricted":
                earlier.audit(bodies, key, source, earlier.space_times(source), arm)
            else:
                identity = list(range(cards))
                assert all(row == identity for row in key["moves"][:-1])
                assert sorted(key["moves"][-1]) == identity
                assert sum(x != y for x, y in enumerate(key["moves"][-1])) == 16
            arms[arm] = dict(glyphs=bodies, key=key, attempts=attempts)
        if pilot:
            donor = arms["plant"]["glyphs"]
            bodies = phase.shuffle(donor, keep, Random(seeds["shuffle"]), tick)
            assert bodies != donor
            assert all(Counter(a) == Counter(b) for a, b in zip(donor, bodies, strict=True))
            assert all(donor[i][t] == bodies[i][t] for i, fixed in enumerate(keep) for t in fixed)
            assert builder.validate_sheet(layout, bodies) == builder.validate_sheet(layout, donor)
            arms["shuffle"] = dict(glyphs=bodies)
        yield label, dict(source=source, provenance=provenance, arms=arms)


def physical_check(sheet, source, clauses):
    decoded, moves, phases = phase.trace(sheet["glyphs"], sheet["key"], SPACE)
    assert decoded == source
    return phase.verify_physical(clauses, decoded, moves, phases, SPACE) | {
        "separated_bank": separated(sheet["key"]["sites"], len(sheet["key"]["deck"])),
        "attempts": sheet["attempts"]}


def geometry(frozen):
    layout = frozen["layout"]
    lengths = layout["lengths"]
    candidates = phase.pairs(lengths, layout["opening_pairs"], layout["n"])
    deficit = phase.Deficit(lengths, candidates, phase.protected_cells(layout), EARLY, NULL_DRAWS)
    return candidates, deficit


def save_packets(mode, packets):
    path = WORK / f"{mode}.json"
    assert not path.exists()
    write(path, packets)
    return {"path": str(path.relative_to(ROOT)), **pin(path)}


def correctness():
    begin("STAGE1")
    frozen, remote = checked_freeze()
    toys = toy_checks(tick)
    candidates, deficit = geometry(frozen)
    packets, scores = {}, {}
    for label, packet in draw(frozen, "correctness"):
        packets[label] = packet
        scores[label] = {}
        for arm, sheet in packet["arms"].items():
            clauses = phase.certificates(sheet["glyphs"], candidates)
            score = physical_check(sheet, packet["source"], clauses)
            assert deficit.count(sheet["glyphs"])[1] == score["cross"]
            if arm == "plant":
                assert score["false_reset"] == score["false_cancelled"] == score["phase_equal"] == 0
            scores[label][arm] = score
    assert any(row["unrestricted"]["false_cancelled"] > 0 for row in scores.values())
    checkpoint("STAGE1", status="PASS", toy=toys, sheets=scores,
               packets=save_packets("correctness", packets), **remote)


def summarize(rows):
    summary = {}
    for arm in ARMS:
        scores = [row[arm] for row in rows.values()]
        schedules = {}
        for depth in map(str, DEPTHS):
            counts = [score["schedule"][depth] for score in scores]
            bits = [row["bits_removed"] for row in counts if row["bits_removed"] is not None]
            schedules[depth] = dict(median_bits=median(bits) if bits else None,
                                    zero_before=sum(row["before"] == 0 for row in counts),
                                    zero_after=sum(row["after"] == 0 for row in counts),
                                    truth_survives=sum(row["truth_survives"] is True for row in counts)
                                    if arm == "plant" else None)
        signatures = {}
        for scope in ("early", "all"):
            measures = [score["deficit"][scope] for score in scores]
            signatures[scope] = dict(flags=sum(a * 20 <= b for row in measures for a, b in [row["lower_rank"]]),
                                     observed=[row["observed"] for row in measures],
                                     mean_observed=mean(row["observed"] for row in measures),
                                     mean_null=mean(row["null_mean"] for row in measures))
        summary[arm] = dict(signatures=signatures, schedules=schedules,
                            certificates=sum(row["clauses"] for row in scores),
                            within=sum(row["within"] for row in scores),
                            wrapped=sum(row["wrapped"] for row in scores),
                            physical_false_reset=sum(row.get("physical", {}).get("false_reset", 0) for row in scores)
                            if arm != "shuffle" else None,
                            physical_false_cancelled=sum(row.get("physical", {}).get("false_cancelled", 0)
                                                         for row in scores) if arm != "shuffle" else None)
    return summary


def pilot():
    begin("STAGE2")
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    frozen, remote = checked_freeze()
    candidates, deficit = geometry(frozen)
    packets, scores = {}, {}
    for label, packet in draw(frozen, "pilot"):
        tick()
        packets[label] = packet
        scores[label] = {}
        truth = phase.space_bits(packet["source"], SPACE)
        for arm, sheet in packet["arms"].items():
            bodies = sheet["glyphs"]
            clauses = phase.certificates(bodies, candidates)
            signature = deficit.score(bodies, Random(frozen["seeds"]["pilot"][label][f"null/{arm}"]), tick)
            assert signature["all"]["observed"] == sum(c.pair.early[0] != c.pair.late[0] for c in clauses)
            schedules = phase.schedule_counts(bodies, clauses, MAX_WORD[label[:2]], DEPTHS, tick,
                                              truth if arm == "plant" else None)
            scores[label][arm] = dict(deficit=signature, schedule=schedules, clauses=len(clauses),
                                      within=sum(c.pair.early[0] == c.pair.late[0] for c in clauses),
                                      wrapped=sum(c.pair.late[1] - c.pair.early[1] != 1 for c in clauses))
            if "key" in sheet:
                physical = physical_check(sheet, packet["source"], clauses)
                scores[label][arm]["physical"] = physical
                if arm == "plant":
                    assert physical["false_cancelled"] == physical["false_reset"] == physical["phase_equal"] == 0
                    assert all(row["truth_survives"] for row in schedules.values())
        print(label, {arm: scores[label][arm]["deficit"]["early"]["lower_rank"][0] for arm in ARMS},
              flush=True)
    summary = summarize(scores)
    a_rule, b_rule = frozen["deficit"], frozen["schedule"]
    flags = {arm: summary[arm]["signatures"]["early"]["flags"] for arm in ARMS}
    gate_a = flags["plant"] >= a_rule["min_plants"] and all(
        flags[arm] <= a_rule["max_controls_each"] for arm in ARMS[1:])
    opening = summary["plant"]["schedules"][str(b_rule["primary_depth"])]
    gate_b = (all(row["truth_survives"] == b_rule["required_truth"]
                  for row in summary["plant"]["schedules"].values())
              and opening["median_bits"] is not None and opening["median_bits"] >= b_rule["median_bits_min"])
    checkpoint("STAGE2", status="COMPLETE", gate_a=gate_a, gate_b=gate_b, exposure=deficit.exposure,
               sheets=scores, summary=summary, packets=save_packets("pilot", packets), **remote)


def eye():
    begin("STAGE3")
    frozen, remote = checked_freeze()
    pilot_result = read(OUT / "STAGE2.json")
    assert pilot_result["status"] == "COMPLETE"
    gate_a, gate_b = pilot_result["gate_a"], pilot_result["gate_b"]
    gates = dict(gate_a=gate_a, gate_b=gate_b)
    if not (gate_a or gate_b):
        checkpoint("STAGE3", status="GATED", raw_eye_reads=0, **gates, **remote)
        return
    specification = frozen["eye"]
    path, blob = specification["path"], specification["blob"]
    assert git("rev-parse", f"HEAD:{path}").decode() == blob
    checkpoint("EYE_ACCESS", status="EXPLORATORY", pilot=pin(OUT / "STAGE2.json"), **gates, **remote)
    data = (ROOT / path).read_bytes()
    assert sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == blob
    layout = frozen["layout"]
    bodies = parse(data, SimpleNamespace(lengths=layout["lengths"]))
    assert builder.prefix_lengths(bodies) == list(map(tuple, layout["opening_pairs"]))
    assert all(a != b for body in bodies for a, b in pairwise(body))
    candidates, deficit = geometry(frozen)
    result = {}
    if gate_a:
        result["deficit"] = deficit.score(bodies, Random(specification["null_seed"]), tick)
        result["exposure"] = deficit.exposure
        a, b = result["deficit"]["early"]["lower_rank"]
        result["eye_deficit_at_frozen_cut"] = a * 20 <= b
    if gate_b:
        clauses = phase.certificates(bodies, candidates)
        counts = {str(cap): phase.schedule_counts(bodies, clauses, cap, DEPTHS, tick)
                  for cap in MAX_WORD.values()}
        target = OUT / "pc2016_certificates.json"
        write(target, dict(status="EXPLORATORY", body_order=specification["order"],
                           indices="Zero-based body indices and zero-based frame-cut clocks; intervals half-open",
                           space_reader_premise="Common reset/clock, separated readers, unit advance, only space moves",
                           load=("Load clauses as hard disjunctions only under that premise. On a supplied schedule, "
                                 "differing_space [i,j,lo,hi] allows a space in exactly one body at a clock in "
                                 "[lo,hi). later_space [j,lo,hi] allows a space at that clock in body j. "
                                 "When tracking moves, an allowed space must physically displace the glyph. "
                                 "Use these checks in cc1976-v1, jc1966-v2 or the md2014 chain with the same frame."),
                           schedule_counts=counts, clauses=[item.record() for item in clauses]))
        result["certificate_file"] = dict(clauses=len(clauses), counts=counts, **pin(target))
    checkpoint("STAGE3", status="EXPLORATORY", raw_eye_reads=1, **gates, **remote, **result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    stages = {"freeze": freeze, "correctness": correctness, "pilot": pilot, "eye": eye}
    parser.add_argument("stage", choices=stages)
    stages[parser.parse_args().stage]()


if __name__ == "__main__":
    main()

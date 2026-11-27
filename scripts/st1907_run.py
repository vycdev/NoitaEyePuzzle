"""Run the translated three-cycle screen, with one guarded read if powered."""

import argparse
from collections import Counter
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import resource
import subprocess
import time
from unittest.mock import patch

for variable in ("OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OMP_NUM_THREADS",
                 "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

import ab1904_run as arc
import as1905_intake as arc_solver
import cc1886_run
import ce1888_practice
from el1774_model import universal_no_double
from es1884_build import committed_rows
from es1884_load import LENGTHS, ROOT, digest, pin, read
from fm1577_common import encrypt
from fs1883_geometry import forks
from fs1883_sources import rng
import fx1903_run as prior
from nj1775_model import separated
from st1907_checks import (brute_weights, roundtrip, separation, toy_report, verify_counts,
                           verify_score)
from st1907_model import key_bits, pull_row, stencil_key
from st1907_score import Returns, SCALE

OUT = ROOT / "results/stencil_1907_20261127"
WORK = OUT / "generated"
START = read(OUT / "st1907_START.json")
CLOCK = OUT / "st1907_CLOCK.jsonl"
PROTOCOL = OUT / "st1907_PROTOCOL.md"
PAST_EVENTS = [json.loads(line) for line in CLOCK.read_text().splitlines()] if CLOCK.exists() else []
PAST_CPU = sum(item.get("command_cpu_seconds", 0) for item in PAST_EVENTS)
DRAWS = 1999
SEED = "st1907/v1"
ARMS = ("Stencil", "L1249", "W4", "Row relabel")
LANGUAGES = ("English", "Finnish")
STAGE_LIMIT = {"stage0": 2400, "stage1": 2400, "stage2": 3600}
ARC_RESERVATIONS = arc_solver.OUT / "as1905_RESERVATIONS.json"
STAGE = None
BEGAN = None


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def cpu():
    usage = [resource.getrusage(kind) for kind in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)]
    return sum(u.ru_utime + u.ru_stime for u in usage)


def check():
    now = awake()
    if now - START["awake_origin"] >= START["cap_awake_seconds"]:
        raise TimeoutError("Overall awake limit")
    if PAST_CPU + START["setup_cpu_bound_seconds"] + cpu() >= START["cap_cpu_seconds"]:
        raise TimeoutError("Overall CPU limit")
    if STAGE in STAGE_LIMIT and now - BEGAN >= STAGE_LIMIT[STAGE]:
        raise TimeoutError(f"{STAGE} awake limit")


def event(name, completed=False, **details):
    record = dict(event=name, utc=datetime.now(timezone.utc).isoformat(),
                  awake_seconds=round(awake() - START["awake_origin"], 3),
                  cumulative_cpu_seconds=round(PAST_CPU + cpu(), 6), **details)
    if completed:
        record["command_cpu_seconds"] = round(cpu(), 6)
    with CLOCK.open("a") as stream:
        print(json.dumps(record, sort_keys=True), file=stream)
    print(json.dumps(record, sort_keys=True), flush=True)


def artifact(name):
    return OUT / f"st1907_{name}.json"


def write(name, data):
    check()
    path = artifact(name)
    temporary = WORK / f"{path.stem}.tmp"
    temporary.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")
    temporary.replace(path)


def code_pins():
    files = [*arc.run_code(), Path(__file__), ROOT / "scripts/as1905_intake.py",
             ROOT / "scripts/as1905_clock.py"]
    files.extend(ROOT / "scripts" / f"st1907_{name}.py" for name in ("model", "score", "checks"))
    return [pin(path) for path in files]


def stage0():
    data = toy_report(check)
    disposition_path = ROOT / "results/shapelong_1866_20261126/DISPOSITION.json"
    shapes = read(disposition_path)["shapes"]
    assert all(key.startswith(("S4-", "S5-", "S6-"))
               for stem in ("inherited_refuted", "untestable") for key in shapes[stem])
    data.update(
        passed=max(report["auc"] for report in data["decks"].values()) >= .65,
        ledger={name: pin(name) for name in ("notes/IDEAS.md", "data/research-map.json",
                                             "notes/EYE_FACTS.md")},
        exact_repeat=False,
        nearby_tests=["1903 shortlist (proposal only)", "1904 full-lap band",
                      "1804 short reader-anchored rules", "1810 reader-anchored drift",
                      "1865–1867 fixed reader-anchored moves",
                      "970 letter-indexed adjacent-pair stencil"],
        shape_disposition=dict(source=pin(disposition_path),
                               inherited_exclusions=len(shapes["inherited_refuted"]),
                               untestable=len(shapes["untestable"]),
                               translated_three_cycle_list_memberships=0),
        key_bits=key_bits(), eye_reads=0, protocol=pin(PROTOCOL))
    write("STAGE0", data)
    event("stage0_complete", completed=True, passed=data["passed"], eye_reads=0,
          toy_auc={n: r["auc"] for n, r in data["decks"].items()})


def books_after_1905(pairs):
    """Verify that the inherited interval guards agree before adding new draws."""
    with patch.object(arc_solver, "guard", check), patch.object(arc, "check", check):
        books, audits, historical, previous = arc_solver.source_guard(pairs)
    newer = read(ARC_RESERVATIONS)
    assert newer["prior_guard"] == pin(arc.PILOT_GUARD) and newer["sources"] == audits
    assert digest({lang: book.forbidden for lang, book in books.items()}) == digest(
        newer["inherited_union"])
    for draw in newer["attempts"]:
        check()
        language = draw["case"].split("-")[-1]
        _, used, _ = prior.source_with_split(books[language], draw["source_seed"], pairs)
        assert digest(used) == digest(draw["ranges"])
        books[language] = arc_solver.reserve(books[language], used)
    assert digest({lang: book.forbidden for lang, book in books.items()}) == digest(
        newer["final_union"])
    return books, dict(sources=audits, parent_guard=pin(ARC_RESERVATIONS),
                       replayed_draws={"1903": sum(item["replayed_draws"] for item in historical.values()),
                                       "1904": len(previous["attempts"]), "1905": len(newer["attempts"])},
                       previous_union_sha256=digest(newer["final_union"]), attempts=[])


def physical(law, plain, label, shape):
    verified = 0
    for attempt in range(prior.KEY_ATTEMPTS):
        check()
        seed = f"{label}/{law}/key/{attempt}"
        if law == ARMS[0]:
            key, stencil = stencil_key(rng(seed))
            assert set(map(tuple, key[1][1:])) <= {
                tuple(pull_row(83, stencil, translation)) for translation in range(83)}
        else:
            key = ce1888_practice.make_key(law, seed)
        reset, moves, readers = key
        if len(set(map(tuple, moves))) != len(moves):
            continue
        assert separated(readers, 83) and sorted(reset) == list(range(83))
        assert all(universal_no_double(row, letter, readers) for letter, row in enumerate(moves))
        glyphs = encrypt(plain, *key)
        roundtrip(plain, glyphs, key)
        verified += len(glyphs)
        if prior.matches_geometry(glyphs, *shape):
            return glyphs, dict(seed=seed, attempts=attempt+1, roundtrip_messages=verified)
    return None, dict(attempts=prior.KEY_ATTEMPTS, roundtrip_messages=verified)


def relabel(glyphs, generator, shape):
    """Use the same guarded conditional row permutation for all relabels."""
    while True:
        check()
        packet, moved = prior.matched(glyphs, shape, generator)
        if prior.matches_geometry(packet, *shape):
            return packet, moved


def cohort(phase, per_language, statistic, shape, weights=None):
    pairs, raw, *_ = shape
    books, receipts = books_after_1905(pairs)
    allocation = receipts["attempts"]
    if phase == "pilot":
        inherited = read(artifact("CALIBRATION_RESERVATIONS"))
        for draw in inherited["attempts"]:
            language = draw["language"]
            _, used, _ = prior.source_with_split(books[language], draw["seed"], pairs)
            assert digest(used) == digest(draw["ranges"])
            books[language] = arc_solver.reserve(books[language], used)
        assert digest({lang: book.forbidden for lang, book in books.items()}) == inherited[
            "final_union_sha256"]
        receipts["calibration"] = pin(artifact("CALIBRATION_RESERVATIONS"))

    results, validations = [], 0
    with (patch.object(ce1888_practice, "ALPHABET", prior.ALPHABET),
          patch.object(cc1886_run, "ALPHABET", prior.ALPHABET)):
        for language in LANGUAGES:
            for index in range(per_language):
                form = ("FORM", "QUOTE")[index % 2]
                for source_index in range(prior.SOURCE_ATTEMPTS):
                    check()
                    seed = f"{SEED}/{phase}/{language}/{index}/source/{source_index}"
                    forms, used, passage = prior.source_with_split(books[language], seed, pairs)
                    books[language] = arc_solver.reserve(books[language], used)
                    draw = dict(language=language, seed=seed, ranges=used, accepted=False, keys={})
                    allocation.append(draw)
                    text, _, edits, changes = ce1888_practice.project(forms[form][0], passage, seed, raw)
                    assert forks(text) == pairs and tuple(map(len, text)) == LENGTHS
                    plain = [[prior.ALPHABET.index(letter) for letter in row] for row in text]
                    packets = {}
                    for law in ARMS[:3]:
                        packets[law], draw["keys"][law] = physical(law, plain, seed, shape)
                        if packets[law] is None:
                            break
                    else:
                        draw["accepted"] = True
                        break
                else:
                    write(f"{phase.upper()}_PARTIAL", dict(cases=results, reservations=receipts))
                    raise RuntimeError(f"{phase} admission exhausted for {language} set {index}")

                relabel_seed = f"{seed}/relabel"
                packets[ARMS[3]], moves = relabel(packets[ARMS[0]], rng(relabel_seed), shape)
                assert packets[ARMS[3]] != packets[ARMS[0]]
                arms = {}
                for law, packet in packets.items():
                    counts = statistic.counts(packet)
                    if weights is not None:
                        verify_score(statistic, packet, weights)
                        validations += 1
                    arms[law] = dict(score=statistic.score(counts), glyph_sha256=digest(packet))
                results.append(dict(language=language, index=index, form=form, source_seed=seed,
                                    edits=edits, projection_changes=changes, arms=arms,
                                    relabel_seed=relabel_seed, relabel_moves=moves,
                                    key_attempts=draw["keys"]))
    receipts["final_union_sha256"] = digest({lang: book.forbidden for lang, book in books.items()})
    write(f"{phase.upper()}_RESERVATIONS", receipts)
    return results, validations, receipts


def scan_info(statistic):
    return dict(horizon=statistic.horizon, steps=statistic.ticks, shapes=len(statistic.shapes),
                opportunities=statistic.opportunities.tolist(), unit_scale=SCALE,
                template_sha256=digest(statistic.weights.tolist()), selected_residues=statistic.use.tolist(),
                numpy=np.__version__)


def rate_table(cases, threshold):
    return {language: {law: sum(case["arms"][law]["score"] >= threshold
                               for case in cases if case["language"] == language)
                       for law in ARMS} for language in LANGUAGES}


def auc_table(cases):
    return {language: {law: separation([case["arms"][ARMS[0]]["score"] for case in subset],
                                       [case["arms"][law]["score"] for case in subset])
                       for law in ARMS[1:]}
            for language in LANGUAGES
            if (subset := [case for case in cases if case["language"] == language])}


def stage1():
    proof = read(artifact("STAGE0"))
    assert proof["passed"] and proof["protocol"] == pin(PROTOCOL)
    pairs, raw, windows, released, glyph_pin = prior.geometry()
    match = pairs, raw, windows, released
    statistic = Returns(83, LENGTHS, pairs)
    weights = brute_weights(statistic)
    cases, validated, reservations = cohort("calibration", 8, statistic, match, weights)
    threshold = 1 + max(case["arms"][law]["score"] for case in cases for law in ARMS[1:])
    flags = rate_table(cases, threshold)
    write("STAGE1", dict(cases=cases, flags=flags, auc=auc_table(cases), threshold=threshold,
                         independent_score_checks=validated, geometry=pin(prior.BUNDLE),
                         scan=scan_info(statistic), eye_reads=0, unopened_glyph_pin=glyph_pin,
                         protocol=pin(PROTOCOL), code=code_pins(),
                         reservations=pin(artifact("CALIBRATION_RESERVATIONS")),
                         sources=reservations["sources"]))
    event("stage1_complete", completed=True, independent_score_checks=validated,
          threshold=threshold, flags=flags, eye_reads=0)


def stage2():
    calibration = read(artifact("STAGE1"))
    assert calibration["protocol"] == pin(PROTOCOL) and calibration["code"] == code_pins()
    assert calibration["reservations"] == pin(artifact("CALIBRATION_RESERVATIONS"))
    pairs, raw, windows, released, _ = prior.geometry()
    statistic = Returns(83, LENGTHS, pairs)
    assert calibration["scan"] == scan_info(statistic)
    cases, _, reservations = cohort("pilot", 10, statistic, (pairs, raw, windows, released))
    threshold = calibration["threshold"]
    flags = rate_table(cases, threshold)
    hits = [cell[ARMS[0]] for cell in flags.values()]
    controls_pass = all(cell[law] <= 1 for cell in flags.values() for law in ARMS[1:])
    gate = ("powered" if controls_pass and min(hits) >= 8 else
            "EXPLORATORY" if controls_pass and max(hits) >= 5 else "unpowered")
    write("PILOT", dict(cases=cases, flags=flags, auc=auc_table(cases), gate=gate, threshold=threshold,
                        eye_reads=0, sets_per_language=10, scan=scan_info(statistic),
                        protocol=pin(PROTOCOL), sources=reservations["sources"],
                        reservations=pin(artifact("PILOT_RESERVATIONS"))))
    event("stage2_complete", completed=True, gate=gate, flags=flags, eye_reads=0)


def freeze():
    pilot = read(artifact("PILOT"))
    calibration = read(artifact("STAGE1"))
    assert pilot["gate"] in ("powered", "EXPLORATORY")
    assert pilot["threshold"] == calibration["threshold"] and calibration["code"] == code_pins()
    assert pilot["reservations"] == pin(artifact("PILOT_RESERVATIONS"))
    inputs = [pin(path) for path in (PROTOCOL, prior.BUNDLE, prior.RECIPE, ARC_RESERVATIONS,
                                    artifact("START"), artifact("STAGE0"), artifact("STAGE1"),
                                    artifact("CALIBRATION_RESERVATIONS"), artifact("PILOT"),
                                    artifact("PILOT_RESERVATIONS"))] + code_pins()
    write("FREEZE", dict(inputs=inputs, source_pins=[source["source"] for source in pilot["sources"].values()],
                         unopened_glyph_pin=calibration["unopened_glyph_pin"],
                         gate=pilot["gate"], threshold=pilot["threshold"], null_draws=DRAWS,
                         seed=f"{SEED}/eye/null", eye_reads=0))
    event("freeze_complete", completed=True, gate=pilot["gate"], eye_reads=0)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True, timeout=60).strip()


def stage3():
    frozen = read(artifact("FREEZE"))
    pilot = read(artifact("PILOT"))
    assert frozen["gate"] == pilot["gate"] in ("powered", "EXPLORATORY")
    assert frozen["threshold"] == pilot["threshold"] and frozen["null_draws"] == DRAWS
    assert all(pin(item["path"]) == item for item in frozen["inputs"] + frozen["source_pins"])
    path = str(artifact("FREEZE").relative_to(ROOT))
    commit = git("log", "-1", "--format=%H", "--", path)
    assert git("rev-parse", f"{commit}:{path}") == git("hash-object", path)
    git("merge-base", "--is-ancestor", commit, "origin/main")
    pairs, raw_windows, windows, released, glyph_pin = prior.geometry()
    assert glyph_pin == frozen["unopened_glyph_pin"] and glyph_pin["path"] == str(prior.GLYPHS.relative_to(ROOT))
    statistic = Returns(83, LENGTHS, pairs)
    assert scan_info(statistic) == pilot["scan"]
    check()
    assert not artifact("EYE").exists()
    with (WORK / "st1907_EYE_OPENED").open("x") as guard:
        guard.write(commit + "\n")
    raw = prior.GLYPHS.read_bytes()
    assert pin(prior.GLYPHS, raw) == glyph_pin
    _, glyphs = committed_rows(raw)
    shape = pairs, raw_windows, windows, released
    assert prior.matches_geometry(glyphs, *shape)
    verify_counts(statistic, glyphs)
    counts = statistic.counts(glyphs)
    score = statistic.score(counts)
    generator = rng(frozen["seed"])
    null = []
    for _ in range(DRAWS):
        packet, _ = relabel(glyphs, generator, shape)
        null.append(statistic.score(statistic.counts(packet)))
    over = sum(value > score for value in null)
    ties = sum(value == score for value in null)
    p = (1 + over + ties) / (DRAWS + 1)
    percentile = 100 * (DRAWS - over - ties/2) / DRAWS
    flagged = score >= frozen["threshold"]
    odds = {}
    for language, cell in pilot["flags"].items():
        rates = {law: (hits+0.5)/11 for law, hits in cell.items()}
        if not flagged:
            rates = {law: 1-rate for law, rate in rates.items()}
        odds[language] = {law: rates[ARMS[0]] / rates[law] for law in ARMS[1:]}
    write("EYE", dict(eye_reads=1, freeze_commit=commit, gate=frozen["gate"], flagged=flagged,
                      score=score, threshold=frozen["threshold"], counts=counts.tolist(),
                      null_draws=DRAWS, strictly_above=over, ties=ties, percentile=percentile,
                      p_upper=p, null_scores=null, odds_multipliers=odds, readable_text=False))
    event("stage3_complete", completed=True, eye_reads=1, p_upper=p, percentile=percentile,
          flagged=flagged)


def main():
    global STAGE, BEGAN
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "stage1", "stage2", "freeze", "stage3", "closeout"))
    STAGE = parser.parse_args().stage
    BEGAN = START["awake_origin"] if STAGE == "stage0" else awake()
    for record in PAST_EVENTS:
        if record["event"] == f"{STAGE}_start":
            BEGAN = min(BEGAN, START["awake_origin"] + record["awake_seconds"])
    WORK.mkdir(parents=True, exist_ok=True)
    check()
    remaining_cpu = int(START["cap_cpu_seconds"] - START["setup_cpu_bound_seconds"] - PAST_CPU)
    resource.setrlimit(resource.RLIMIT_CPU, (remaining_cpu-1, remaining_cpu))
    event(f"{STAGE}_start")
    try:
        globals()[STAGE]()
    except Exception as error:
        event(f"{STAGE}_failed", completed=True, error=str(error))
        raise


def closeout():
    event("closeout_complete", completed=True,
          eye_reads=int((WORK / "st1907_EYE_OPENED").exists()))


if __name__ == "__main__":
    main()

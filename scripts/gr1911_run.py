"""Stage, freeze and guard the glyph-selected Noita puzzle decision."""

import argparse
from collections import Counter
from datetime import datetime, timezone
import json
import os
import resource
import statistics
import subprocess
import time

for setting in ("OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OMP_NUM_THREADS",
                "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[setting] = "1"

import z3

from es1884_load import ROOT, digest, pin, read
from gr1911_checks import brute_catalog, exhaustive_bits, relative_check
from gr1911_exact import solve
from gr1911_model import certificate, clause_cells
from gr1911_practice import (ARMS, BACKBONE, CONTRACT, CONTRACT_WINDOWS, LANGUAGES, OUT, SEED,
                             SUPPLY, admitted, geometry, guarded_books, physical, project,
                             replay_reservations, row_relabel, source, survival, union_hash)


WORK = OUT / "generated"
PROTOCOL = OUT / "gr1911_PROTOCOL.md"
CLOCK = OUT / "gr1911_CLOCK.jsonl"
PILOT_CASE_SECONDS = 7.
EYE_PREMISE_SECONDS = 30.
PANEL = 10
SOURCE_LIMIT = 10
KEY_LIMIT = 1024
PREMISES = ("all_18", "backbone_12")


def artifact(name):
    return OUT / f"gr1911_{name}.json"


START = read(artifact("START"))
PREVIOUS = [json.loads(row) for row in CLOCK.read_text().splitlines()] if CLOCK.exists() else []
PRIOR_CPU = sum(r.get("command_cpu_seconds", 0) for r in PREVIOUS)


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW) - START["awake_origin"]


def cpu():
    own = resource.getrusage(resource.RUSAGE_SELF)
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return own.ru_utime + own.ru_stime + children.ru_utime + children.ru_stime


def check(reserve=0):
    if awake() + reserve >= START["awake_limit_seconds"]:
        raise TimeoutError("Measured awake limit reached")
    if PRIOR_CPU + cpu() + START["setup_cpu_allowance_seconds"] + reserve >= START["cpu_limit_seconds"]:
        raise TimeoutError("CPU limit reached")


def event(action, complete=False, **extra):
    row = dict(action=action, utc=datetime.now(timezone.utc).isoformat(),
               elapsed_awake_seconds=round(awake(), 3),
               cumulative_cpu_seconds=round(PRIOR_CPU + cpu(), 5), **extra)
    if complete:
        row["command_cpu_seconds"] = round(cpu(), 5)
    with CLOCK.open("a") as stream:
        print(json.dumps(row, sort_keys=True), file=stream)
    print(json.dumps(row, sort_keys=True), flush=True)


def write(name, value):
    path = artifact(name)
    temp = WORK / path.name
    temp.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")
    temp.replace(path)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True, timeout=60).strip()


def rules(shape):
    pairs, raw, *_ = shape
    return dict(zip(PREMISES,
                    (clause_cells(pairs, raw),
                     clause_cells(pairs, [w for w in raw if w["id"] in BACKBONE])),
                    strict=True))


def stage0():
    assert not artifact("STAGE0").exists()
    shape, glyph_pin = geometry()
    pairs, raw, *_ = shape
    books, audit = guarded_books(pairs, check)
    samples = []
    for language in LANGUAGES:
        for index in range(12):
            check()
            seed = f"{SEED}/stage0/{language}/{index}"
            text, passage, draw = source(books, pairs, language, seed,
                                         ("FORM", "QUOTE")[index % 2])
            plain, edits = project(text, passage, seed, pairs, raw)
            records = {}
            for label, law, minority in (("41/42", ARMS[0], 41), ("70/13", ARMS[0], 13),
                                         ("80/3", ARMS[0], 3), ("L1249", "L1249", 0),
                                         ("W4", "W4", 0)):
                key_seed = f"{seed}/{label}/key"
                packet, key = physical(law, plain, key_seed, minority)
                prefixes = survival(packet, raw)
                records[label] = dict(key_seed=key_seed, prefixes=prefixes,
                                      full_windows=sum(k == w["n"] for k, w in zip(prefixes, raw, strict=True)),
                                      admitted=admitted(packet, shape),
                                      glyph_sha256=digest(packet))
                if law == ARMS[0]:
                    eq, ne = rules(shape)["all_18"]
                    certificate(packet, key, eq, ne)
            samples.append(dict(**draw, projection=edits, samples=records))
    summary = {}
    for label in samples[0]["samples"]:
        all_rows = [row["samples"][label] for row in samples]
        lengths = [k for row in all_rows for k in row["prefixes"]]
        summary[label] = dict(windows=len(lengths), median_prefix=statistics.median(lengths),
                              mean_prefix=statistics.mean(lengths), full=sum(row["full_windows"] for row in all_rows),
                              full_geometry_decks=sum(row["admitted"] for row in all_rows))
    candidate_messages = len(samples) * 3 * 9
    assert candidate_messages >= 200
    write("STAGE0", dict(ledger_commit=git("rev-parse", "HEAD"),
                         direct_prior="1908 Glyph-selected move rows, UNTESTED",
                         adjacent_prior=["829/1/N1 prefix/output feedback", "IM18-CA unrun finite table",
                                         "October 12 cyclic ciphertext-autokey", "1897/1899 input-selected rows"],
                         candidate_roundtrip_messages=candidate_messages,
                         comparison_roundtrip_messages=len(samples) * 2 * 9,
                         shape_source=pin(SUPPLY), unopened_glyph_pin=glyph_pin,
                         source_audit=audit, final_union_sha256=union_hash(books),
                         survival=summary, records=samples, eye_reads=0))
    event("stage0_checkpoint", **summary)


def code_pins():
    own = ("model", "exact", "practice", "checks", "run")
    inherited = ("fx1903_run", "ab1904_run", "as1905_intake", "es1884_load", "es1884_build",
                 "fs1883_sources", "fs1883_geometry", "ce1888_score", "ce1888_practice",
                 "fm1577_common", "es1884_practice", "cc1886_run", "el1774_model",
                 "nj1775_model", "ts1875_sources", "nr1897_score", "cr1768_geometry")
    return [pin(ROOT / "scripts" / (name + ".py"))
            for name in (*(f"gr1911_{name}" for name in own), *inherited)]


def stage1():
    assert not artifact("FREEZE").exists()
    intake = read(artifact("STAGE0"))
    shape, glyph_pin = geometry()
    assert intake["unopened_glyph_pin"] == glyph_pin and intake["candidate_roundtrip_messages"] >= 200
    toys = relative_check()
    toys.update(exhaustive_bits())
    toys.update(brute_catalog())
    assert min(toys["bit_census_packets"], toys["toy_wire_packets"]) >= 2000
    source_audit = intake["source_audit"]
    sources = [*source_audit["parent_receipts"], source_audit["arc_guard"]]
    sources.extend(book["source"] for book in source_audit["inherited_sources"].values())
    sources.extend(book["source"] for book in source_audit["new_sources"].values())
    paths = (artifact("START"), artifact("STAGE0"), PROTOCOL, SUPPLY,
             SUPPLY.with_name("RECIPE_R.json"), CONTRACT, CONTRACT_WINDOWS)
    freeze = dict(inputs=[*code_pins(), *(pin(path) for path in paths), *sources],
                  unopened_glyph_pin=glyph_pin, exact_checks=toys, eye_reads=0,
                  z3=z3.get_version_string(), one_effective_row_allowed=True,
                  premises={k: dict(equal=len(v[0]), forks=len(v[1])) for k, v in rules(shape).items()},
                  panel_decks_per_cell=PANEL, key_limit=KEY_LIMIT, source_limit=SOURCE_LIMIT,
                  pilot_seconds_per_premise=PILOT_CASE_SECONDS, eye_seconds_per_premise=EYE_PREMISE_SECONDS)
    write("FREEZE", freeze)
    event("stage1_checkpoint", **toys)


def verify_freeze():
    freeze_path = artifact("FREEZE").relative_to(ROOT)
    frozen = read(ROOT / freeze_path)
    assert frozen["z3"] == z3.get_version_string()
    assert all(pin(p["path"]) == p for p in frozen["inputs"])
    commit = git("log", "-1", "--format=%H", "--", str(freeze_path))
    assert git("rev-parse", f"{commit}:{freeze_path}") == git("hash-object", str(freeze_path))
    git("merge-base", "--is-ancestor", commit, "origin/main")
    return commit, frozen


def candidate_packet(law, plain, seed, shape):
    for key_index in range(KEY_LIMIT):
        check()
        key_seed = f"{seed}/{law}/key/{key_index}"
        rows, key = physical(law, plain, key_seed, verify=False)
        if law == ARMS[0]:
            if key.rows[0] == key.rows[1] or len({key.bits[g] for r in rows for g in r[:-1]}) < 2:
                continue
        elif len({tuple(row) for row in key[1]}) != len(key[1]):
            continue
        if admitted(rows, shape):
            replay, key = physical(law, plain, key_seed)
            assert replay == rows
            return rows, key, dict(seed=key_seed, attempts=key_index + 1, admitted=1)
    return None, None, dict(attempts=KEY_LIMIT, admitted=0)


def draw_case(books, language, index, shape, reservations):
    pairs, raw, *_ = shape
    form = ("FORM", "QUOTE")[index % 2]
    for draw_index in range(SOURCE_LIMIT):
        check()
        seed = f"{SEED}/pilot/{language}/{index}/source/{draw_index}"
        text, passage, draw = source(books, pairs, language, seed, form)
        plain, projected = project(text, passage, seed, pairs, raw)
        draw.update(index=index, projection=projected, keys={}, accepted=False)
        reservations.append(draw)
        packets, plant_key = {}, None
        for law in ARMS[:3]:
            packet, key, record = candidate_packet(law, plain, seed, shape)
            draw["keys"][law] = record
            if packet is None:
                break
            packets[law] = packet
            if law == ARMS[0]:
                plant_key = key
        else:
            null, relabel = row_relabel(packets[ARMS[0]], shape, f"{seed}/relabel")
            draw["relabel"] = relabel
            if null is None or null == packets[ARMS[0]]:
                continue
            packets[ARMS[-1]] = null
            draw["accepted"] = True
            return packets, plant_key, draw
    return None, None, None


def summarize_pilot(cases):
    cells = {premise: {lang: {arm: dict.fromkeys(("ACCEPTED", "REFUTED", "CAPPED"), 0)
                             for arm in ARMS} for lang in LANGUAGES} for premise in PREMISES}
    for case in cases:
        for arm, decisions in case["decisions"].items():
            for premise, item in decisions.items():
                cells[premise][case["language"]][arm][item["status"]] += 1
    powered = all(status["ACCEPTED"] == PANEL if arm == ARMS[0] else status["REFUTED"] >= 8
                  for group in cells.values() for by_arm in group.values()
                  for arm, status in by_arm.items())
    return cells, powered and len(cases) == 2 * PANEL


def stage2():
    assert not artifact("PILOT").exists()
    commit, _ = verify_freeze()
    shape, _ = geometry()
    pairs = shape[0]
    books, _ = guarded_books(pairs, check)
    stage0 = read(artifact("STAGE0"))
    replay_reservations(books, pairs, stage0["records"], check)
    assert union_hash(books) == stage0["final_union_sha256"]
    source_draws, cases = [], []
    premise_rules = rules(shape)
    stop = None
    try:
        for language in LANGUAGES:
            for index in range(PANEL):
                packets, planted_key, draw = draw_case(books, language, index, shape, source_draws)
                if packets is None:
                    raise RuntimeError(f"Admission draw limit at {language} case {index}")
                record = dict(language=language, index=index, source_seed=draw["seed"],
                              glyphs={arm: digest(rows) for arm, rows in packets.items()}, decisions={},
                              supplied_key_certificates={})
                cases.append(record)
                for arm, packet in packets.items():
                    record["decisions"][arm] = {}
                    for premise, (eq, ne) in premise_rules.items():
                        check(PILOT_CASE_SECONDS)
                        if arm == ARMS[0]:
                            witness = certificate(packet, planted_key, eq, ne)
                            record["supplied_key_certificates"][premise] = digest(witness)
                        result = solve(packet, eq, ne, seconds=PILOT_CASE_SECONDS)
                        record["decisions"][arm][premise] = result
                        if arm == ARMS[0] and result["status"] == "REFUTED":
                            raise AssertionError(f"False refutation at {language} case {index} {premise}")
                write("PILOT_PARTIAL", dict(cases=cases, source_draws=source_draws))
                event("pilot_deck_checkpoint", language=language, index=index,
                      statuses={a: [d[p]["status"] for p in PREMISES] for a, d in record["decisions"].items()})
    except (TimeoutError, RuntimeError, AssertionError) as error:
        stop = str(error)
        if not stop:
            stop = type(error).__name__
    cells, powered = summarize_pilot(cases)
    admissions = Counter()
    for draw in source_draws:
        label = draw["language"]
        result = draw["keys"].get(ARMS[0])
        if result:
            admissions[(label, "keys")] += result["attempts"]
            admissions[(label, "admitted")] += result["admitted"]
    write("PILOT", dict(freeze_commit=commit, cells=cells, powered=powered and stop is None,
                         eye_reads=0, stop=stop, cases=cases, source_draws=source_draws,
                         final_union_sha256=union_hash(books),
                         candidate_admission={lang: {k: admissions[lang, k] for k in ("keys", "admitted")}
                                              for lang in LANGUAGES}))
    partial = artifact("PILOT_PARTIAL")
    if partial.exists():
        partial.unlink()
    event("stage2_checkpoint", powered=powered and stop is None, cells=cells, stop=stop)


def stage3():
    pilot = read(artifact("PILOT"))
    cells, powered = summarize_pilot(pilot["cases"])
    if not powered or not pilot["powered"] or cells != pilot["cells"]:
        raise RuntimeError("Frozen bilingual practice power gate stayed closed")
    assert not artifact("EYE").exists()
    check(2 * EYE_PREMISE_SECONDS)
    commit, frozen = verify_freeze()
    assert commit == pilot["freeze_commit"]
    shape, glyph_pin = geometry()
    assert glyph_pin == frozen["unopened_glyph_pin"]
    with (WORK / "gr1911_EYE_OPENED").open("x") as guard:
        guard.write(commit + "\n")
    raw = (ROOT / glyph_pin["path"]).read_bytes()
    assert pin(glyph_pin["path"], raw) == glyph_pin
    from es1884_build import committed_rows

    _, packet = committed_rows(raw)
    assert admitted(packet, shape)
    outcomes = {}
    for premise, (eq, ne) in rules(shape).items():
        check(EYE_PREMISE_SECONDS)
        outcomes[premise] = solve(packet, eq, ne, seconds=EYE_PREMISE_SECONDS, handoff=True)
        write("EYE", dict(freeze_commit=commit, input=glyph_pin, outcomes=outcomes,
                           eye_reads=1, readable_eye_text=False))
    event("stage3_checkpoint", statuses={premise: result["status"] for premise, result in outcomes.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "stage1", "stage2", "stage3"))
    args = parser.parse_args()
    check()
    event(f"{args.stage}_start")
    try:
        globals()[args.stage]()
    finally:
        event(f"{args.stage}_end", complete=True)


if __name__ == "__main__":
    main()

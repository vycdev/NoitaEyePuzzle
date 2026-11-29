"""Run the bounded clock-offset study using only synthetic practice sheets."""

import argparse
from hashlib import sha256
from itertools import groupby, pairwise
from pathlib import Path
from random import Random
import shutil
import subprocess
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/decksync_2067_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
MOVELAZY = ROOT / "results/movelazy_2063_20261129"
READER = ROOT / "results/deckready_2012_20261128"
DECKHOLES = ROOT / "results/deckholes_2050_20261129"
REPAIR = ROOT.parent / "NoitaEyePuzzle-lane2/results/nearrepair_2059_20261129"
SEED = "2026-11-29/noita-practice/step-2067/sy2067-v1/de10c483"
ARCHIVED = ("en-size08", "fi-size10", "en-size12", "fi-size14")
NEW = {"en-new08": 8, "fi-new12": 12, "en-new16": 16}
CLOSEOUT = 180

environment(WORK / "tmp")

import numpy as np

from dh2050_build import FLAGS
from dr2012_model import LENGTHS, N, SPACE, corpus, draw, make_key, replay, support
from pl1988_model import Sheets
from sz1996_practice import GEOMETRY
from sy2067_oracle import BINS, HALF_LIFE, PAIRS, SHUFFLES, TOP_PAIRS, VARIANCE_FLOOR
from sy2067_oracle import VoteTable, check_votes, control, frame_history, summarize


def deadline():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["awake_limit_s"] - CLOSEOUT


def check():
    if awake() >= deadline():
        raise TimeoutError("Measured awake limit reached the closeout reserve")


def checkpoint(name, **data):
    row = dict(utc=utc(), awake_s=round(awake() - read(OUT / "START.json")["start_awake"], 3),
               **data)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_s"], flush=True)


def seed(label):
    return int.from_bytes(sha256(f"{SEED}/{label}".encode()).digest()[:8], "big")


def timed(command):
    check()
    subprocess.run(command, cwd=ROOT, check=True, timeout=min(120, deadline() - awake()))


def builds():
    BUILD.mkdir(parents=True, exist_ok=True)
    reader = read(READER / "FREEZE.json")
    co = BUILD / "co2012-v1"
    timed([*reader["build"], str(ROOT / "scripts/dr2012_v1.cpp"), "-o", str(co)])
    co_pin = verify(reader["executable"], co)
    protocol = read(REPAIR / "PROTOCOL.json")
    nd = BUILD / "nd2059-v1"
    archived = {Path(item["path"]).name: item for item in protocol["inputs"]}
    nd_sources = []
    for name in ("nd2059_reader.cpp", "nd2059_fixed_scorer.hpp"):
        source = REPAIR / "generated/build" / name
        verify(archived[name], source)
        target = BUILD / name
        shutil.copyfile(source, target)
        nd_sources.append(verify(archived[name], target))
    timed([*FLAGS, "-I", str(BUILD), str(BUILD / "nd2059_reader.cpp"), "-o", str(nd)])
    nd_pin = verify(archived[nd.name], nd)
    models = {}
    for lang, spec in reader["models"].items():
        model = DECKHOLES / "generated" / f"{lang}.lm"
        models[lang] = verify(spec, model)
        verify(archived[model.name], model)
    return dict(reader=co_pin, repair=nd_pin, repair_sources=nd_sources, models=models)


def archived_sheets():
    pins = {p["path"]: p for p in read(MOVELAZY / "RETAINED.json")["primary"]}
    cases = {}
    for tag in ARCHIVED:
        answer = MOVELAZY / "generated/baseline" / tag / "answer.json"
        verify(pins[str(answer.relative_to(ROOT))])
        cases[tag] = read(answer)
    return cases


def factory_for(records):
    freeze = read(DECKHOLES / "FREEZE.json")
    factory = Sheets(read(ROOT / GEOMETRY)["geometry"]["frame"], ())
    for book in freeze["books"].values():
        local, spec = book["local"], book["spec"]
        verify(local)
        middle = corpus(ROOT / local["path"], spec["normalized_sha256"])
        factory.known_fragments.update(sha256(bytes(middle[o:o + factory.width])).hexdigest()
                                       for row in records if row["book"] == spec["id"]
                                       for o in row["offsets"])
    return factory, freeze["books"]


def prior_sources(cases):
    rows = [row["source"] for row in cases.values()]
    rows.extend(row["source"] for row in read(READER / "STAGE3.json")["rows"].values()
                if "source" in row)
    for path in (DECKHOLES / "STAGE1.json",
                 ROOT / "results/holecost_2054_20261129/ABORTED_P2.json",
                 ROOT / "results/holecost_2054_20261129/STAGE2.json",
                 ROOT / "results/moveinfer_2060_20261129/GATE_B.json"):
        rows.extend(read(path)["attempted_source_windows"])
    return rows


def fresh_sheet(factory, books, tag, label, width):
    book = books[tag[:2]]
    for attempt in range(128):
        check()
        case = draw(factory, book["spec"], ROOT / book["local"]["path"],
                    f"{SEED}/{label}/{tag}/word-legal/{attempt}", width, check)
        if all(not any(a == b == SPACE for a, b in pairwise(body)) and
               all(space or sum(1 for _ in run) <= 20 for space, run in groupby(body, lambda a: a == SPACE))
               for body in case["plain"]):
            break
    else:
        raise RuntimeError(f"No word-legal draw in 128 attempts for {tag}")
    key = case["key"]
    reset = [key["physical"][i * key["advance"] % N] for i in range(N)]
    case["key"] = make_key(reset, 1, key["sites"], key["row"])
    assert replay(case["key"], case["plain"], case["glyphs"]) == LENGTHS
    return case


def save_dev(cases):
    for tag, case in cases.items():
        path = WORK / "dev" / tag
        path.mkdir(parents=True, exist_ok=True)
        write(path / "answer.json", case)
        write(path / "glyphs.json", case["glyphs"])


def pooled(rows, section=""):
    true_key, total_key = section + "weighted_true", section + "weighted_total"
    return sum(r[true_key] for r in rows) / sum(r[total_key] for r in rows)


def oracle():
    check()
    cpu = time.process_time()
    cases = archived_sheets()
    assert replay(cases[ARCHIVED[0]]["key"], cases[ARCHIVED[0]]["plain"],
                  cases[ARCHIVED[0]]["glyphs"]) == LENGTHS
    native = builds()
    toy_pairs = check_votes()
    checkpoint("INTAKE", status="PASS", free_disk_bytes=free_disk(), builds=native,
               known_replay=dict(sheet=ARCHIVED[0], lengths=LENGTHS, checks="physical and coordinate"),
               literal_vote_pairs=toy_pairs,
               ledger={
                   "starting_head": "24fc62313",
                   "searched": ["notes/IDEAS.md", "data/research-map.json"],
                   "neighbors": {
                       "1303": "Supplied letters and fixed readers under L1249; no blind estimator ran.",
                       "1942": "Joint approximate progressive alphabet and language search.",
                       "2049": "Aggregate unnormalized clock collision score and cyclic swap fitting; no pairwise rank or confidence-directed synchronization.",
                       "2046": "Random-start whole-message score with move supplied.",
                   },
                   "exact_repeat": False,
               })
    check()
    widths = {**NEW, "fi-newfree": Random(seed("dev/free-size")).randint(2, 35)}
    checkpoint("ORACLE_PROTOCOL", status="FROZEN_FOR_DEVELOPMENT", new_sizes=widths,
               seed_namespace=SEED, clock_bins=list(BINS), distinct_pairs=N * (N - 1) // 2,
               half_life=HALF_LIFE, variance_floor=VARIANCE_FLOOR,
               observation_mask="Deduplicate exact shared ciphertext prefixes; use same clock mask on nulls.",
               confidence="Difference of two largest centered opportunity-normalized scores; stable pair-order ties.",
               vote="Cross-correlation of clock half-life weighted glyph counts. Rank excludes zero. Weighted rate includes all voted offsets.",
               controls=f"{SHUFFLES} independent clock permutations within every body and plant",
               grade="At least 30% unique top on the 500 most confident pairs per sheet, pooled across eight sheets; pooled weighted true-offset vote rate strictly above empirical control p95.",
               source_pins=[pin(Path(__file__)), pin(ROOT / "scripts/sy2067_oracle.py")])
    factory, books = factory_for(prior_sources(cases))
    cases.update({tag: fresh_sheet(factory, books, tag, "dev", width) for tag, width in widths.items()})
    save_dev(cases)
    check()
    rows, nulls = {}, []
    for tag, case in cases.items():
        check()
        glyphs = case["glyphs"]
        assert all(a != b for body in glyphs for a, b in pairwise(body))
        assert replay(case["key"], case["plain"], glyphs) == LENGTHS
        table = VoteTable(glyphs)
        origin = np.argsort(case["key"]["physical"])
        offsets = (origin[PAIRS[1]] - origin[PAIRS[0]]) % N
        row = summarize(*table.votes(glyphs), offsets)
        rng = np.random.default_rng(seed(f"oracle/null/{tag}"))
        per_case_null = [summarize(*table.votes(control(glyphs, rng)), offsets) for _ in range(SHUFFLES)]
        nulls.append(per_case_null)
        rows[tag] = dict(**row, frame=frame_history(case), support=support(case["key"]),
                         retained_clock_count=int(table.keep.sum()),
                         control_vote_p95=float(np.quantile([pooled([r]) for r in per_case_null],
                                                           0.95, method="higher")),
                         control_top_median=float(np.median([r["top_unique"] for r in per_case_null])))
        print(tag, row["top_unique"], round(pooled([row]), 6), flush=True)
    null_rates = [pooled(rows_for_draw) for rows_for_draw in zip(*nulls, strict=True)]
    null_top = [sum(row["top_unique"] for row in rows_for_draw)
                for rows_for_draw in zip(*nulls, strict=True)]
    write(WORK / "oracle_nulls.json", dict(vote_rates=null_rates, top_unique=null_top))
    total = len(rows) * TOP_PAIRS
    top = sum(r["top_unique"] for r in rows.values())
    rate = pooled(rows.values())
    control_p95 = float(np.quantile(null_rates, 0.95, method="higher"))
    passed = top * 10 >= 3 * total and rate > control_p95
    checkpoint("ORACLE", status="PASS" if passed else "STOP_POWER", rows=rows,
               cpu_s=round(time.process_time() - cpu, 6),
               top_unique=top, top_total=total, top_with_ties=sum(r["top_including_ties"] for r in rows.values()),
               pooled_vote_rate=rate, pooled_top500_vote_rate=pooled(rows.values(), "top500_"),
               pooled_control_vote_p95=control_p95,
               control_upper_tail=(1 + sum(x >= rate for x in null_rates)) / (SHUFFLES + 1),
               pooled_control_top_p95=int(np.quantile(null_top, .95, method="higher")),
               at_reset_by_bin=np.sum([r["frame"]["bins"] for r in rows.values()], axis=0).tolist(),
               nulls=pin(WORK / "oracle_nulls.json"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["oracle"])
    if parser.parse_args().stage == "oracle":
        oracle()

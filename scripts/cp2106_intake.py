"""Verify archived Separator puzzle builds and replay one opened P31 plant."""
from pathlib import Path
import shutil
from unittest.mock import patch

import pysolvers

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
import sf2097_search as search
from dr2012_model import replay
from jc1962_cases import replay as replay_join
from jl1966_cases import at_zero

OUT = ROOT / "results/controlproof_2106_20261130"
WORK = OUT / "generated"
LANE1 = ROOT.with_name("NoitaEyePuzzle")
P31 = "results/cribgate_2100_20261129"
PRACTICE = "results/sizefreecrib_2097_20261129"


def remaining():
    start = read(OUT / "START.json")
    return start["awake_start"] + start["awake_cap_s"] - awake()


def checkpoint(stage, **row):
    left = remaining()
    result = dict(utc=utc(), remaining_awake_s=round(left, 3),
                  elapsed_awake_s=round(14400 - left, 3), **row)
    write(OUT / f"{stage}.json", result)
    print(stage, row.get("status"), result["elapsed_awake_s"], flush=True)
    return result


def begin(stage):
    if remaining() <= 120:
        raise TimeoutError("No stage launched inside the closeout reserve")
    checkpoint(stage + "_START", status="RUNNING")


def intake():
    environment(WORK / "tmp")
    begin("STAGE0A")
    a = read(ROOT / PRACTICE / "STAGE0_REPLAY.json")
    b = read(ROOT / P31 / "STAGE0_BUILD.json")
    portfolio = read(ROOT / PRACTICE / "PORTFOLIO_PLAN.json")
    freeze = read(ROOT / P31 / "P31_FREEZE.json")
    engine = read(ROOT / "results/symbreak_2005_20261128/FREEZE.json")
    sources = [verify(item) for item in [*engine["source"], *portfolio["sources"],
               *[item for item in freeze["source"] if item["path"].startswith("scripts/")]]]
    lib = verify(a["backend"], pysolvers.__file__)
    verify(b["backend"], pysolvers.__file__)
    binaries = []
    for early, late in zip(a["builds"], b["binaries"], strict=True):
        verify(early, LANE1 / early["path"])
        verify(late, LANE1 / late["path"])
        target = WORK / "build" / Path(late["path"]).name
        shutil.copy2(LANE1 / late["path"], target)
        binaries.append(verify(early, target))
    fixed_range = [pin(ROOT / "scripts" / name) for name in
                   ("sb2005_worker.py", "sb2005_model.py", "sf2097_worker.py", "sf2097_model.py")]
    frozen_hash_by_path = {row["path"]: row["sha256"] for row in sources}
    assert all(frozen_hash_by_path[row["path"]] == row["sha256"] for row in fixed_range)
    checkpoint("BUILDS", status="PASS", binaries=binaries, backend=lib,
               source_pins=len(frozen_hash_by_path), model_sources=fixed_range)

    results = read(ROOT / P31 / "STAGE2.json")["results"]
    old = results["EN2"]
    spec = read(ROOT / P31 / "P31_PACKETS.json")["packets"]["8392165ea380915fc973"]
    archive_answer = LANE1 / P31 / "generated/evaluator/answers.json"
    seal = read(ROOT / P31 / "P31_PACKETS.json")
    assert pin(archive_answer)["sha256"] == seal["evaluator_sha256"]
    truth = read(archive_answer)["answers"]["EN2"]
    packet = read(LANE1 / spec["path"])
    assert packet["ciphertext"] == truth["glyphs"]
    verify(spec, LANE1 / spec["path"])
    target = WORK / "intake_EN2.json"
    shutil.copy2(LANE1 / spec["path"], target)
    width = truth["size"]
    with patch.multiple(search, BUILD=WORK / "build", time_left=remaining):
        result = search.solve(WORK / "replay_EN2", verify(spec, target), width, 900)
    assert result["status"] == "KEY", result
    path = ROOT / result["witness"]["path"]
    [witness] = read(path)
    old_path = LANE1 / old["key"]["witness"]["path"]
    verify(old["key"]["witness"], old_path)
    assert replay_join(at_zero(dict(packet, width=width)), witness) == 9
    key, text = search.witnessed(path, dict(packet, width=width), width)
    names = search.anchoring(text, truth["plaintext"], set())
    named = [[names[t] for t in row] for row in text]
    assert named == truth["plaintext"]
    sites = key["sites"][:]
    for token, letter in names.items():
        sites[letter] = key["sites"][token]
    key["sites"] = sites
    assert sum(replay(key, named, packet["ciphertext"])) == 1027
    actual = truth["key"]
    n = packet["n"]
    offset = actual["sites"][-1]
    advance = actual["advance"]
    physical = actual["physical"]
    normalized = {
        "q": [physical[(p + offset) * advance % n] for p in range(n)],
        "row": [(actual["row"][(p + offset) % n] - offset) % n for p in range(n)],
        "sites": [(p - offset) % n for p in actual["sites"]],
    }
    assert sum(replay(actual, named, packet["ciphertext"])) == 1027
    assert normalized["q"] == key["physical"] and normalized["row"] == key["row"]
    differing_sites = [a for a, (old_site, new_site) in
                       enumerate(zip(normalized["sites"], key["sites"], strict=True))
                       if old_site != new_site]
    assert set(differing_sites).isdisjoint(letter for row in named for letter in row)
    assert witness == read(old_path)[0]
    checkpoint("ARCHIVE_REPLAY", status="PASS", sheet="P31 EN2", move_size=width,
               matches_archived_raw_witness=True, planted_deck_and_move_match=True,
               differing_unused_reader_labels=differing_sites, planted_key_replayed=True,
               exact_characters=1027, bodies=9, result=result)


if __name__ == "__main__":
    intake()

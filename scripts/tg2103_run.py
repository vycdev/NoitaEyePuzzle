"""Rebuild and replay the frozen synthetic Separator readers for step 2103."""
from argparse import ArgumentParser
from itertools import pairwise
from pathlib import Path
from unittest.mock import patch

import cg2100_runtime as historical
import sf2097_search as search
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write

OUT = ROOT / "results/twotiergate_2103_20261130"
WORK = OUT / "generated"
BUILD = WORK / "build"
START = OUT / "START.json"
AWAKE_CAP = 14400
RESERVE = historical.RESERVE
SIZES = historical.SIZES
BUDGET = historical.PORTFOLIO_CAP
EYE = historical.OUT / "EYE_PLAN_COST.json"


def time_left():
    return read(START)["start_awake"] + AWAKE_CAP - awake()


def check():
    if time_left() <= RESERVE:
        raise TimeoutError("Awake deadline reached with the closeout reserve")


def checkpoint(name, **fields):
    left = time_left()
    result = dict(utc=utc(), awake_s=round(AWAKE_CAP - left, 3),
                  remaining_awake_s=round(left, 3), **fields)
    write(OUT / f"{name}.json", result)
    print(name, result.get("status"), result["awake_s"], flush=True)
    return result


def begin(name):
    check()
    return checkpoint(f"{name}_START", status="RUNNING", free_bytes=free_disk())


def pinned_json(spec):
    return read(ROOT / verify(spec)["path"])


def stage0():
    import cd2089_run as generator
    from cd2089_banks import GEOMETRY, tree_ok
    from dr2012_model import LENGTHS, encrypt, replay, support, trace
    from wl2011_cases import source_parts

    begin("STAGE0")
    BUILD.mkdir(exist_ok=True)
    frozen = read(historical.PLAN)
    with patch.multiple(historical, BUILD=BUILD, check=check):
        built = historical.rebuild()
    for spec in frozen["source"]:
        verify(spec)
    for spec in frozen["build"]:
        verify(spec, BUILD / Path(spec["path"]).name)
    verify(frozen["backend"])
    verify(frozen["historical_portfolio"])
    verify(frozen["geometry"], GEOMETRY)
    eye = read(EYE)
    assert eye["first_tier"]["per_pattern_cap"] == historical.SCREEN_CAP
    assert eye["second_tier"]["per_pattern_cap"] == BUDGET
    checkpoint("STAGE0_BUILD", status="PASS", eye_plan=pin(EYE), p31_source_pins=len(frozen["source"]), **built)

    prior = read(historical.OUT / "STAGE2.json")["results"]["EN2"]
    manifest = read(historical.PACKETS)
    source = verify(manifest["packets"][prior["opaque"]])
    retained = {entry["path"]: entry for entry in read(historical.OUT / "RETAINED.json")["files"]}
    answer_path = historical.WORK / "evaluator/answers.json"
    answers = pinned_json(retained[str(answer_path.relative_to(ROOT))])
    with patch.multiple(search, BUILD=BUILD, time_left=time_left):
        row = historical.run_case(WORK / "replay/EN2", source, False)
    search.score(row, answers["answers"]["EN2"])
    compared = ("status", "correct", "read", "differences", "recovered_size")
    assert all(row[field] == prior[field] for field in compared)
    assert row["correct"] == 1027 and row["key"]["reencrypted_bodies"] == len(LENGTHS)
    assert row["key"]["witness"]["sha256"] == prior["key"]["witness"]["sha256"]

    geometry = read(GEOMETRY)
    plan = read(generator.OUT / "PILOT_PLAN.json")
    root, label, size = "tg2103-20261130-intake-v1", "known", 13
    with patch.object(generator, "check", check):
        plain, details = generator.draw_plain(plan["books"]["intake"], root, label, geometry,
                                              source_parts(geometry))
        key, glyphs, draws = generator.draw_cipher(plain, root, label, size)
    assert tree_ok(plain, geometry) and tree_ok(glyphs, geometry)
    assert support(key) == size and trace(key, glyphs) == plain
    assert encrypt(key, plain) == glyphs and replay(key, plain, glyphs) == LENGTHS
    doubles = sum(a == b for body in glyphs for a, b in pairwise(body))
    assert doubles == 0
    known = WORK / "known_roundtrip.json"
    write(known, dict(root=root, label=label, size=size, source=details, key=key,
                      plaintext=plain, ciphertext=glyphs, move_draws=draws))
    checkpoint("STAGE0", status="PASS", build=pin(OUT / "STAGE0_BUILD.json"),
               archived_input=source, archived_replay=row, witness_hash_matches=True,
               known=dict(size=size, bodies=len(LENGTHS), cells=sum(LENGTHS), doubles=doubles, file=pin(known)))


def initialize():
    environment(WORK / "tmp")
    interruptible()


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("stage0",))
    args = parser.parse_args()
    initialize()
    try:
        globals()[args.stage]()
    except (Exception, KeyboardInterrupt) as exc:
        checkpoint(f"{args.stage.upper()}_ERROR", status="ERROR", error=f"{type(exc).__name__}: {exc}")
        raise


if __name__ == "__main__":
    main()

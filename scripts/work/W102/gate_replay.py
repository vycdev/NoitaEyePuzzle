"""Regenerate the W102 synthetic inputs and likelihood tables from sealed pins."""

import argparse
import json
from pathlib import Path
import random
import sys

from run import RESULTS, ROOT, as_json, pin, w060
from sealed_evaluator import draw
from solver import likelihood_table
from source_returns import source_form


def checked_file(reference, content):
    expected = {key: reference[key] for key in ("bytes", "sha256")}
    assert pin(content) == expected
    path = ROOT / reference["path"]
    if path.is_file():
        assert pin(path.read_bytes()) == expected
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(content)


def record(name):
    return json.loads((RESULTS / f"gate_{name}.json").read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tables-only", action="store_true", help="Restore only the frozen likelihood tables")
    args = parser.parse_args()
    frozen = record("freeze")
    editions = {lang: tuple(source_form(data, False, True) for data in w060.halves(lang))
                for lang in ("EN", "FI")}
    for language, (training, _) in editions.items():
        table = likelihood_table(training)
        if sys.byteorder != "little":
            table.byteswap()
        checked_file(frozen["score_tables"][language], table.tobytes())
    if args.tables_only:
        print("Verified both frozen likelihood tables")
        return
    release = record("release")
    receipt = record("receipt")
    known = {Path(item["path"]).stem.removeprefix("input_"): item for item in release["packets"]}
    for case in receipt["cases"]:
        _, cipher, key, intervals, proposals, leading = draw(editions[case["language"]][1], case["seed"])
        assert list(key) == case["key"]
        assert [list(pair) for pair in intervals] == case["intervals"]
        assert proposals == case["source_proposals"] and leading == case["first_source_rank"]
        rng = random.Random(case["null_seed"])
        null = [w060.euler_draw(body, rng) for body in cipher]
        for kind, packet in (("plant", cipher), ("null", null)):
            identifier = case[kind]["id"]
            checked_file(known[identifier], as_json({"id": identifier, "ciphertext": packet}))
    outputs = record("selection_seal")["outputs"]
    present = 0
    for item in outputs.values():
        path = ROOT / item["path"]
        if path.is_file():
            assert pin(path.read_bytes()) == {key: item[key] for key in ("bytes", "sha256")}
            present += 1
    print(f"Verified both tables, eight regenerated inputs and {present} existing sealed outputs")


if __name__ == "__main__":
    main()

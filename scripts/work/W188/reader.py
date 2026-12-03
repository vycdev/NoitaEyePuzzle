"""Present legal pairs to a reader with origin labels held in a separate file."""

import argparse
from collections import Counter
from pathlib import Path
import random

from fresh import FRESH, read_jsonl
from experiment import ALPHABETS, BULK, RESULTS, dump, load, pin, stamp

OUT = BULK / "reader"
BOOKS = dict(runes=(FRESH, "packets.jsonl"), prose=(BULK / "prose", "cases.jsonl"))


def prepare():
    rng = random.Random(18800000 + 10000 * 180)
    OUT.mkdir(exist_ok=False)
    selections = []
    for genre, (directory, filename) in BOOKS.items():
        rows = list(read_jsonl(directory / filename))
        for lang in ALPHABETS:
            nontrivial = [row for row in rows if row["language"] == lang and row["menus"]["sharp"]]
            selections.extend((genre, lang, row) for row in rng.sample(nontrivial, 6))
    rng.shuffle(selections)
    options, answers = [], []
    for i, (genre, lang, row) in enumerate(selections, 1):
        reader_id = f"S{i:02}"
        candidates = row["menus"]["sharp"]
        order = [0, 1]
        rng.shuffle(order)
        changed = [[a, b] for a, b in zip(candidates[order[0]], candidates[order[1]]) if a != b]
        assert changed
        options.append(dict(reader_id=reader_id, language=lang, versions=changed))
        answers.append(dict(reader_id=reader_id, genre=genre, language=lang, case=row["case"], order=order))
    dump(OUT / "display.json", options)
    dump(OUT / "answer_links.json", answers)
    print(len(options), "anonymous reader pairs")


def display(first, last):
    for row in load(OUT / "display.json")[first - 1:last]:
        print(row["reader_id"], row["language"])
        for a, b in row["versions"]:
            print("A", a)
            print("B", b)


def seal():
    path = OUT / "choices.txt"
    choices = []
    for row, line in zip(load(OUT / "display.json"), path.read_text().splitlines()):
        id_, letter, reason = line.split("\t", 2)
        assert row["reader_id"] == id_ and letter in ("A", "B", "?") and reason.strip()
        choices.append(dict(id=id_, pick=letter, reason=reason))
    assert len(choices) == len(path.read_text().splitlines()) == 24
    seal_path = OUT / "seal.json"
    dump(seal_path, dict(utc=stamp(), choices=choices, source=pin(OUT / "display.json")))
    print(pin(seal_path)["sha256"])


def reveal(expected):
    seal = OUT / "seal.json"
    assert pin(seal)["sha256"] == expected
    scores, origins = {}, {}
    for genre, (directory, _) in BOOKS.items():
        label = load(directory / "seal.json")
        if genre == "runes":
            scores[genre] = {r["case"]: r["scores"]["sharp"] for r in label["frames"]}
        else:
            scores[genre] = {r["case"]: r["scored"]["sharp"] for block in label["selection"].values() for r in block["rows"]}
        origins[genre] = {item["case"]: item["orders"]["sharp"].index(0) for item in read_jsonl(directory / "labels.jsonl")
                          if item["orders"]["sharp"]}
    counts = {name: Counter() for name in ("EN", "FI", "runes", "prose", "total")}
    detailed = []
    for link, choice in zip(load(OUT / "answer_links.json"), load(seal)["choices"]):
        assert link["reader_id"] == choice["id"]
        source = origins[link["genre"]][link["case"]]
        truth = "AB"[link["order"].index(source)]
        score = scores[link["genre"]][link["case"]]
        success = dict(reader=choice["pick"] == truth, whole3=score["whole"][0] == source,
                       whole36=score["whole"][1] == source, first3=score["first"][0] == source,
                       first36=score["first"][1] == source, abstain=choice["pick"] == "?")
        for scope in (link["language"], link["genre"], "total"):
            counts[scope].update(success)
        detailed.append(dict(link=link, choice=choice, generating_side=truth, success=success))
    good = counts["total"]["reader"]
    passed = good >= 18 and all(counts[lang]["reader"] >= 8 for lang in ALPHABETS) and good - counts["total"]["whole36"] >= 4
    dump(RESULTS / "reader.json", dict(utc=stamp(), seal=pin(seal), counts=counts, passes=passed, rows=detailed))
    print({k: dict(v) for k, v in counts.items()}, "passes", passed)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("stage", choices=("prepare", "display", "seal", "reveal"))
    cli.add_argument("extra", nargs="*")
    args = cli.parse_args()
    if args.stage == "display":
        display(*map(int, args.extra))
    else:
        globals()[args.stage](*args.extra)

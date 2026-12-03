"""Specificity of sentinel coverage under one altered glyph per receiving tract."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, zip_longest
import json
from pathlib import Path
import random
from time import perf_counter

from primary import BULK, KEYS, NOTE, OUT, context, digest, rows, utc, write, write_row
from experiment import CAP
from phase import LABELS, LENGTHS, non_double, positions
from expanded import ALIASES, forge, masked_uniform
from conditional import evaluate_packet, guards, literal_guard_check, tags
from native_null import replay_native
from sentinels import SENTINELS, candidates, encoded, expand, literal_registry, register


PREFIX = "W151|edits|"
ARMS = ("copy_only", "single_edits", "relabelled")
METHODS = ("even_exact", "dense_tolerant", "known_buckets")


@dataclass(frozen=True)
class Edited:
    original: object
    edited: tuple

    @property
    def sites(self):
        return self.original.sites

    @property
    def glyphs(self):
        return self.original.glyphs

    def labels(self):
        return self.edited

    def cells(self):
        for site, values in zip(self.sites, self.edited):
            yield from (((site.body, t), glyph) for t, glyph in enumerate(values, site.start))


def changed_copies(expanded, seed):
    cross, local = expanded
    stem = f"{PREFIX}{seed}"
    rng = random.Random(stem + "|glyph")
    count = len(cross.glyphs)
    alphabet = sorted(set(range(LABELS)) - set(cross.glyphs))
    replacements = rng.sample(alphabet, len(cross.sites) - 1)
    copied = [cross.glyphs]
    for site, replacement in zip(cross.sites[1:], replacements):
        row = list(cross.glyphs)
        sentinel_offsets = [k for k in range(count) if (site.start + k) % 17 in SENTINELS[2]]
        offset = min(sentinel_offsets, key=lambda x: (abs(2 * x - (count - 1)), x))
        row[offset] = replacement
        copied.append(tuple(row))
        assert list(k for k in range(count) if cross.glyphs[k] != row[k]) == [offset]
        assert non_double(row) and replacement not in cross.glyphs
    layout = Edited(cross, tuple(copied)), local
    for attempt in range(CAP):
        packet = masked_uniform(layout, f"{stem}|background|{attempt}")
        if all(map(non_double, packet)):
            for donor in layout:
                assert all(packet[b][t] == glyph for (b, t), glyph in donor.cells())
            return packet, layout
    raise TimeoutError("Single-edit packet boundary cap")


def guarded_truth(layout):
    tracts = [(s.body, s.start, len(d.glyphs)) for d in layout for s in d.sites]
    return expand(tracts)


def tolerant(packet, windows):
    reserved = SENTINELS[3]
    indexed = defaultdict(list)
    for b, t, n in windows:
        signature = tuple(packet[b][t + k] for k in range(n) if (t + k) % 17 in reserved)
        assert len(signature) >= 3
        for omit in range(len(signature)):
            indexed[n, t % 17, omit, signature[:omit] + signature[omit + 1:]].append((b, t, n))
    registered = set()
    for group in indexed.values():
        for a, b in combinations(group, 2):
            if a[0] != b[0] or abs(a[1] - b[1]) > a[2]:
                registered.update((a, b))
    return expand(registered), len(registered)


def literal_tolerant(packet, windows):
    phases = defaultdict(list)
    for b, t, n in windows:
        phases[n, t % 17].append((b, t, n))
    selected = set()
    for group in phases.values():
        for a, b in combinations(group, 2):
            if a[0] == b[0] and abs(a[1] - b[1]) <= a[2]:
                continue
            same = different = 0
            for k in range(a[2]):
                if (a[1] + k) % 17 not in (3, 7, 11, 15):
                    if packet[a[0]][a[1] + k] == packet[b[0]][b[1] + k]:
                        same += 1
                    else:
                        different += 1
            if same >= 2 and different <= 1:
                selected.update((a, b))
    return expand(selected), len(selected)


def protocol():
    s = NOTE.read_text().split("### Follow-up H", 1)[1].split("### Follow-up H results", 1)[0]
    return sha256(s.encode()).hexdigest()


def generate():
    before, clock = utc(), perf_counter()
    _, pools, _, runs, proposals, _ = context()
    cells = positions(runs)
    count = 0
    with ((BULK / "edits_packets.jsonl").open("x") as packets,
          (BULK / "edits_tags.jsonl").open("x") as annotations,
          (BULK / "edits_truth.jsonl").open("x") as truth):
        for alias in ALIASES:
            for index in range(KEYS):
                pair, layout = forge(index, alias, runs, proposals, pools, "single_edit", ("copy_only", "relabelled"))
                pair["single_edits"], layout["single_edits"] = changed_copies(layout["copy_only"], f"{alias}|{index}")
                order = list(ARMS)
                random.Random(f"{PREFIX}{alias}|{index}|order").shuffle(order)
                for arm in order:
                    case = sha256(f"{PREFIX}{alias}|{index}|{arm}".encode()).hexdigest()[:20]
                    metadata = tags(layout[arm], 5)
                    protected = guards(cells, metadata)
                    literal_guard_check(cells, metadata, protected, layout[arm])
                    write_row(packets, {"case": case, "packet": pair[arm], "audit": index < 8})
                    write_row(annotations, {"case": case, "annotations": metadata})
                    write_row(truth, {"case": case, "arm": arm, "alias": alias, "index": index,
                                      "guarded": encoded(guarded_truth(layout[arm]))})
                    count += 1
    write(OUT / "edits_generation.json", {"start_utc": before, "end_utc": utc(), "duration": perf_counter() - clock,
          "protocol_sha256": protocol(), "cases": count,
          "sha256": {name: digest(BULK / f"edits_{name}.jsonl") for name in ("packets", "tags", "truth")}})
    print(f"Generated and registered {count} edited-control packets", flush=True)


def score():
    start, clock = utc(), perf_counter()
    _, _, _, runs, _, _ = context()
    all_cells = positions(runs)
    windows = candidates(all_cells, None)
    all_reserved = {(b, t) for b, row in enumerate(all_cells) for t in row if t % 17 in SENTINELS[3]}
    g = json.loads((OUT / "edits_generation.json").read_text())
    assert g["protocol_sha256"] == protocol()
    assert all(digest(BULK / f"edits_{name}.jsonl") == g["sha256"][name] for name in ("packets", "tags"))
    native = replay_native()
    complete = 0
    with (BULK / "edits_predictions.jsonl").open("x") as output:
        for record, meta in zip_longest(rows(BULK / "edits_packets.jsonl"), rows(BULK / "edits_tags.jsonl")):
            if complete % len(ARMS) == 0 and perf_counter() - clock + g["duration"] >= 1200:
                break
            key, packet = record["case"], record["packet"]
            assert key == meta["case"]
            guard_map = guards(all_cells, meta["annotations"])
            protected = {(b, t) for b, row in enumerate(guard_map) for t in row}
            exact, even, exact_count = register(packet, all_cells, windows, 2)
            dense, dense_count = tolerant(packet, windows)
            if record["audit"]:
                assert (exact, exact_count) == literal_registry(packet, all_cells, None, windows, 2)
                assert (dense, dense_count) == literal_tolerant(packet, windows)
                for variant, pattern in ((tolerant, 3), (None, 2)):
                    hidden = [[glyph if t % 17 in SENTINELS[pattern] else 0 for t, glyph in enumerate(body)]
                              for body in packet]
                    if variant:
                        assert (dense, dense_count) == variant(hidden, windows)
                    else:
                        assert (exact, even, exact_count) == register(hidden, all_cells, windows, 2)
            methods = {"even_exact": exact | even, "dense_tolerant": dense | all_reserved,
                       "known_buckets": protected}
            result = {}
            for mode, mask in methods.items():
                usable = tuple(tuple(t for t in row if (b, t) not in mask) for b, row in enumerate(all_cells))
                try:
                    row = evaluate_packet(packet, usable, (), f"{PREFIX}{key}|{mode}")
                except TimeoutError as error:
                    row = {"call": None, "unknown": str(error)}
                result[mode] = dict(row, mask=encoded(mask))
            write_row(output, {"case": key, "tests": result})
            complete += 1
            if complete % 40 == 0:
                print(f"Edited-control scoring and replay {complete}/{g['cases']}", flush=True)
    write(OUT / "edits_seal.json", {"start_utc": start, "end_utc": utc(), "elapsed_seconds": perf_counter() - clock,
          "scored": complete, "script_sha256": digest(Path(__file__)), "native_replay": native,
          "predictions_sha256": digest(BULK / "edits_predictions.jsonl")})


def evaluate():
    g = json.loads((OUT / "edits_generation.json").read_text())
    s = json.loads((OUT / "edits_seal.json").read_text())
    assert digest(BULK / "edits_truth.jsonl") == g["sha256"]["truth"]
    assert digest(BULK / "edits_predictions.jsonl") == s["predictions_sha256"]
    answers = {r["case"]: r for r in rows(BULK / "edits_truth.jsonl")}
    joined = []
    for row in rows(BULK / "edits_predictions.jsonl"):
        actual = dict(answers[row["case"]])
        guard = int(actual.pop("guarded"), 16)
        tests = {}
        for mode, trial in row["tests"].items():
            mask = int(trial["mask"], 16)
            assert mode != "known_buckets" or guard & ~mask == 0
            if mode == "even_exact" and actual["arm"] == "copy_only":
                assert guard & ~mask == 0
            if mode == "dense_tolerant" and actual["arm"] != "relabelled":
                assert guard & ~mask == 0
            tests[mode] = {"call": trial["call"], "unknown": "unknown" in trial,
                           "full_coverage": guard & ~mask == 0, "no_pairs": trial.get("degenerate", False),
                           "eligible_cells": trial.get("total_eligible")}
        joined.append(dict(actual, tests=tests))
    assert len(joined) == s["scored"]
    result = {}
    for alias in ALIASES:
        result[alias] = {}
        for mode in METHODS:
            summary = {}
            for arm in ARMS:
                group = [r["tests"][mode] for r in joined if r["alias"] == alias and r["arm"] == arm]
                n = Counter(r["call"] for r in group)
                unknown = sum(r["unknown"] for r in group)
                summary[arm] = {"calls": [n[17], n[34], n[None]], "unknown": unknown,
                                "fully_covered": sum(r["full_coverage"] for r in group),
                                "no_pairs": sum(r["no_pairs"] for r in group),
                                "within_allowance": len(group) == KEYS and not unknown and n[None] >= 37}
            result[alias][mode] = summary
            print(alias, mode, summary, flush=True)
    write(OUT / "edits.json", {"summary": result, "rows": joined})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "score", "evaluate"))
    {"generate": generate, "score": score, "evaluate": evaluate}[parser.parse_args().stage]()


if __name__ == "__main__":
    main()

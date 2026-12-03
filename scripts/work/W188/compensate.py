"""Construct covered two-action paths whose local changes cancel physically."""

import argparse
from collections import Counter, defaultdict
import itertools
import math
from pathlib import Path
import random
import subprocess
import time

from verify import LiteralModel, decode_physical
from experiment import (
    ALPHABETS, BULK, Model, RESULTS, apply_key, bodies, dump, historical, load, native,
    native_packet, pin, read_runes, reorder_menu, seed, stamp,
)
from fresh import FRESH, LongModel, audit_score, lookup, predictions, read_jsonl, write_row

OUT = BULK / "compensate"
MODES = ("whole", "sharp")


def substitution_delta(model, text, t, replacement):
    start = max(t - 2, 0)
    stop = min(t + 1, len(text) - 2)
    changed = text[:t] + replacement + text[t + 1:]
    return math.fsum(math.log(model.probability(changed[i:i + 3])) - math.log(model.probability(text[i:i + 3]))
                     for i in range(start, stop))


def construct(row, model, alpha):
    vector = bytes.fromhex(row["vector"])
    ring = row["ring"]
    counts = Counter(vector)
    inactive = [site for site, ok in enumerate(ring["bank"]) if ok and ring["x"][site] == -1]
    available = set(inactive)
    seen = {}
    for i, packed in enumerate(bodies(vector)):
        previous = set()
        for t, (r, q) in enumerate(zip(packed, packed[1:])):
            if r in available and q in available and r not in previous:
                for s in inactive:
                    if s in (r, q) or s in previous:
                        continue
                    pair = ((r, *sorted((q, s))), (s, *sorted(((q + 1) % 83, (s + 1) % 83))))
                    if pair in seen:
                        continue
                    delta = substitution_delta(model, row["original"][i], t + 1, alpha[ring["lambda_"][s]])
                    seen[pair] = dict(pair=pair, b=i, time=t + 1, s=s, wraps=0 in pair[1][1:],
                                      gap=abs(delta), exposure=counts[r] + counts[s])
            previous.add(r)
    def by_time(entry):
        return entry["b"], entry["time"], entry["pair"]

    rare = sorted(seen.values(), key=lambda entry: (entry["exposure"], entry["gap"], by_time(entry)))[:64]
    used = {entry["pair"] for entry in rare}
    closest = sorted((entry for key, entry in seen.items() if key not in used),
                     key=lambda entry: (entry["gap"], entry["exposure"], by_time(entry)))[:128 - len(rare)]
    return rare + closest, len(seen)


def existing_rows():
    for row in load(BULK / "evaluator.json"):
        yield dict(case=row["case"], language=row["language"], source="primary", vector=row["original_vector"],
                   original=row["original"], ring=row["ring"], ciphertext=row["ciphertext"],
                   prior=[row["stats"]["matched"], 0])
    for row in read_jsonl(FRESH / "labels.jsonl"):
        yield dict(case=row["case"], language=row["language"], source=f"fresh{row['block'] + 1}", vector=row["vector"],
                   original=row["original"], ring=row["ring"], ciphertext=row["ciphertext"], prior=row["sizes"][1:])


def prepare():
    start = time.monotonic()
    OUT.mkdir(exist_ok=False)
    with (OUT / "protocol.md").open("xb") as handle:
        handle.write((BULK.parent.parent / "notes/work/WORK_W188.md").read_bytes())
    dump(OUT / "freeze.json", dict(utc=stamp(), pins=[pin(p) for p in
         (OUT / "protocol.md", Path(__file__), BULK / "ring", BULK / "seal.json", FRESH / "seal.json")]))
    count = 0
    capped = 0
    models = {l: Model(read_runes(l)[0][:20], a) for l, a in ALPHABETS.items()}
    rng = {l: random.Random(seed(l, 140)) for l in ALPHABETS}
    with (OUT / "cases.jsonl").open("x", encoding="utf-8") as cases, \
         (OUT / "evaluator.jsonl").open("x", encoding="utf-8") as labels:
        for row in existing_rows():
            if time.monotonic() - start >= 600:
                capped += 1
                break
            lang = row["language"]
            alpha = ALPHABETS[lang]
            model = models[lang]
            moves, population = construct(row, model, alpha)
            n = len(moves)
            base = native_packet(row["ring"], row["ciphertext"])
            data = "\n".join(" ".join(map(str, itertools.chain.from_iterable(move["pair"]))) for move in moves)
            err = None
            try:
                decoded, tried, cpu = native(BULK / "ring", "pairs", base + f"{n}\n" + data + "\n")
            except subprocess.TimeoutExpired as problem:
                decoded, tried, cpu = [], 0, 0.0
                err = type(problem).__name__
            outcomes = [[0, move["pair"], result] for move, result in zip(moves, decoded)]
            assert len(outcomes) == len(decoded) == tried
            choices, sizes = lookup(outcomes, row["original"], row["vector"], row["ring"], alpha,
                                    lambda pre, sym: model.logits(pre, sym)[0], model.short_score)
            menus, orders = {}, {}
            for mode in MODES:
                picked = [row["original"], choices[mode][1]] if choices[mode] else []
                menus[mode], orders[mode] = reorder_menu(picked, rng[lang])
            write_row(cases, dict(case=row["case"], language=lang, menus=menus))
            write_row(labels, dict(case=row["case"], moves=moves, outcomes=outcomes, sizes=sizes, population=population,
                                   source=row["source"], orders=orders, error=err, cpu=cpu,
                                   choices={mode: win[0] if win else None for mode, win in choices.items()}))
            count += 1
            if count % 48 == 0:
                print("Prepared", count, "compensating-key menus", flush=True)
    dump(OUT / "time.json", dict(utc=stamp(), seconds=time.monotonic() - start, count=count, capped=capped))


def score_stage():
    start = time.monotonic()
    models = {}
    for lang, alpha in ALPHABETS.items():
        runes, _ = read_runes(lang)
        models[lang] = Model(runes[:20], alpha), LongModel(runes[:20], alpha)
    picked = []
    for row in read_jsonl(OUT / "cases.jsonl"):
        short, long = models[row["language"]]
        scores = {mode: predictions(short, long, menu) if menu else None for mode, menu in row["menus"].items()}
        picked.append(dict(case=row["case"], scores=scores))
    path = OUT / "seal.json"
    dump(path, dict(utc=stamp(), seconds=time.monotonic() - start, picked=picked))
    print(pin(path)["sha256"])


def replay(row, label, helpers):
    result = Counter(proposed=len(label["outcomes"]), nominal_population=label["population"])
    ring = row["ring"]
    vector = bytes.fromhex(row["vector"])
    ciphertext = row["ciphertext"]
    for i, (kind, actions, expected) in enumerate(label["outcomes"]):
        assert kind == 0
        m = label["moves"][i]
        assert actions == m["pair"]
        changed = apply_key(ring, actions)
        assert helpers["ring_legal"](changed)
        decoded = decode_physical(changed, ciphertext)
        assert (decoded or "-") == expected
        if decoded is not None:
            tokens = list(bodies(bytes.fromhex(decoded)))
            assert helpers["encrypt_ring"](changed, tokens) == ciphertext
            first = list(bodies(vector))[m["b"]]
            alternative = tokens[m["b"]]
            t = m["time"]
            assert first[:t] == alternative[:t] and first[t] != alternative[t] == m["s"]
            result["complete"] += 1
            result["wrap_complete"] += m["wraps"]
            result["single_character"] += sum(a != b for a, b in zip(vector, bytes.fromhex(decoded))) == 1
    return result


def reveal(expected):
    start = time.monotonic()
    seal = OUT / "seal.json"
    assert pin(seal)["sha256"] == expected
    receipt = load(seal)
    helpers = historical()
    models = {}
    for lang, alpha in ALPHABETS.items():
        runes, _ = read_runes(lang)
        models[lang] = LiteralModel(runes[:20], alpha), LongModel(runes[:20], alpha, independent=True)
    summary, results = defaultdict(Counter), []
    for original, row, labels, score in zip(existing_rows(), read_jsonl(OUT / "cases.jsonl"),
                                            read_jsonl(OUT / "evaluator.jsonl"), receipt["picked"]):
        lang = original["language"]
        assert original["case"] == row["case"] == labels["case"] == score["case"]
        count = summary[f"{lang}.{original['source']}"]
        count.update(replay(original, labels, helpers))
        count.update(cases=1, caps=bool(labels["error"]), new_whole=bool(labels["sizes"][1] and not original["prior"][0]),
                     distinct=labels["sizes"][0], whole_eligible=labels["sizes"][1], sharp_eligible=labels["sizes"][2])
        literal, ninth = models[lang]
        chosen, sizes = lookup(labels["outcomes"], original["original"], original["vector"], original["ring"], ALPHABETS[lang],
                               lambda pre, sym: literal.logits(pre, sym)[0], lambda text: literal.record(text)["scores"][0])
        assert sizes == labels["sizes"]
        result = dict(case=row["case"], counts=sizes, prior=original["prior"], population=labels["population"], checked={})
        for mode, menu in row["menus"].items():
            if not menu:
                assert chosen[mode] is None
                continue
            origin = labels["orders"][mode].index(0)
            pick = chosen[mode]
            assert pick[0] == labels["choices"][mode]
            assert menu[origin] == original["original"] and menu[1 - origin] == pick[1]
            report = score["scores"][mode]
            audit_score(literal, ninth, menu, report)
            moves = labels["moves"][pick[0]]
            unilateral = [decode_physical(apply_key(original["ring"], [change]), original["ciphertext"]) is not None
                          for change in moves["pair"]]
            count[f"{mode}_available"] += 1
            count[f"{mode}_needs_both"] += not all(unilateral)
            for measure in ("first", "whole"):
                for i, choice in enumerate(report[measure]):
                    count[f"{mode}_{measure}_{i}"] += choice == origin
            result["checked"][mode] = dict(covered_alone=unilateral, witness=moves["pair"], distance=pick[4],
                                          interval=report["coords"], first=report["first"], whole=report["whole"])
        results.append(result)
        if len(results) % 48 == 0:
            print("Replayed", len(results), "compensating-key menus", flush=True)
    primary_added = sum(summary[f"{lang}.primary"]["new_whole"] for lang in ALPHABETS)
    needs_both = sum(row["whole_needs_both"] for row in summary.values())
    dump(RESULTS / "compensate.json", dict(utc=stamp(), seconds=time.monotonic() - start, seal=pin(seal),
         phases=dict(prepare=load(OUT / "time.json")["seconds"], score=receipt["seconds"]),
         summary=dict(summary), primary_added=primary_added, matched_unilateral_fail=needs_both,
         substantial=primary_added >= 6 and needs_both >= 1, rows=results))
    print(dict(summary))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("stage", choices=("prepare", "score_stage", "reveal"))
    cli.add_argument("digest", nargs="?")
    args = cli.parse_args()
    if args.stage == "reveal":
        reveal(args.digest)
    else:
        globals()[args.stage]()

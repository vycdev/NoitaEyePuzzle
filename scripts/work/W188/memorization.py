"""Test whether fresh first-letter gains rely on copied ten-character histories."""

import argparse
from collections import Counter, defaultdict
import math
from pathlib import Path
import random
import statistics
import time

from verify import LiteralModel
from experiment import ALPHABETS, BULK, Model, RESULTS, dump, first_difference, load, pin, read_runes, seed, stamp
from fresh import FRESH, prefer, read_jsonl

OUT = BULK / "memorization"
DRAWS = 199


def training_index(runes, contexts):
    seen = defaultdict(list)
    for rune in runes:
        for i in range(5, len(rune)):
            previous = rune[i - 5:i]
            if previous in contexts:
                seen[previous].append((rune[i - 10:i] if i >= 10 else None, rune[i]))
    return seen


def queries():
    rows = {l: [] for l in ALPHABETS}
    for row in read_jsonl(FRESH / "packets.jsonl"):
        candidates = row["menus"]["sharp"]
        if not candidates:
            continue
        body, at, _ = first_difference(*candidates)
        context = candidates[0][body][:at]
        assert len(context) >= 5 and context == candidates[1][body][:at]
        options = [c[body][at] for c in candidates]
        rows[row["language"]].append(dict(case=row["case"], block=row["block"],
                                           context=context[-10:], options=options))
    return rows


def removal(profiles, condition, shuffled):
    preceding = condition["context"]
    five = preceding[-5:]
    obs = profiles[five]
    remove = [i for i, (prefix, _) in enumerate(obs) if prefix == preceding]
    source = shuffled[five] if shuffled is not None else [letter for _, letter in obs]
    return Counter(source), Counter(source[i] for i in remove)


def classify(model, rows, profiles, shuffled=None):
    collected = []
    for q in rows:
        counts, removed = removal(profiles, q, shuffled)
        precursor = q["context"]
        size = len(model.alphabet)
        total = sum(counts.values())
        deletes = sum(removed.values())
        p_short = [model.probability(precursor[-2:] + c) for c in q["options"]]
        original = [(counts[c] + 1) / (size + total) for c in q["options"]]
        held_out = [(counts[c] - removed[c] + 1) / (size + total - deletes) for c in q["options"]]
        opts = [prefer([math.log(x) for x in p_short]),
                prefer([math.log((a + b) / 2) for a, b in zip(p_short, original)]),
                prefer([math.log((a + b) / 2) for a, b in zip(p_short, held_out)])]
        collected.append(dict(case=q["case"], options=opts, training_exposure=total, removed=deletes))
    return collected


def score_stage():
    started = time.monotonic()
    OUT.mkdir(exist_ok=False)
    with (OUT / "protocol.md").open("xb") as handle:
        handle.write((BULK.parent.parent / "notes/work/WORK_W188.md").read_bytes())
    dump(OUT / "freeze.json", dict(utc=stamp(), pins=[pin(p) for p in (OUT / "protocol.md", Path(__file__), FRESH / "seal.json")]))
    reference = {}
    for language, rows in queries().items():
        runes, _ = read_runes(language)
        model = Model(runes[:20], ALPHABETS[language])
        profiles = training_index(runes[:20], {q["context"][-5:] for q in rows})
        real = classify(model, rows, profiles)
        rng = random.Random(seed(language, 150))
        null = []
        for _ in range(DRAWS):
            permutations = {}
            for k, entries in sorted(profiles.items()):
                letters = [c for _, c in entries]
                rng.shuffle(letters)
                permutations[k] = letters
            for q in rows:
                permutations.setdefault(q["context"][-5:], [])
            null.append([c["options"][2] for c in classify(model, rows, profiles, permutations)])
        reference[language] = dict(real=real, null=null)
    path = OUT / "seal.json"
    dump(path, dict(utc=stamp(), seconds=time.monotonic() - started, reference=reference))
    print(pin(path)["sha256"])


def independent_audit(language, rows, runes, model, observed):
    contexts = {q["context"][-5:] for q in rows}
    # Separate literal prefix enumeration and a different description of the removed rows.
    words = {ctx: [(text, i) for text in runes for i in range(len(text)) if i >= 5 and text[i - 5:i] == ctx]
             for ctx in sorted(contexts)}
    rng = random.Random(seed(language, 150))
    permutations = {}
    for step in range(DRAWS):
        order = {}
        for ctx, examples in words.items():
            indices = list(range(len(examples)))
            rng.shuffle(indices)
            order[ctx] = indices
        if step in (0, DRAWS - 1):
            permutations[step] = order
    for n, (q, entry) in enumerate(zip(rows, observed["real"])):
        history = q["context"]
        context = history[-5:]
        examples = words[context]
        keep = [i for i, (text, j) in enumerate(examples) if len(history) < 10 or j < 10 or text[j - 10:j] != history]
        assert q["case"] == entry["case"]
        assert len(examples) == entry["training_exposure"] == model.counts[5][context]
        assert len(examples) - len(keep) == entry["removed"]
        short = [(model.counts[3][history[-2:] + c] + 1) / (model.counts[2][history[-2:]] + len(model.alphabet)) for c in q["options"]]
        base = [(model.counts[6][context + c] + 1) / (len(model.alphabet) + len(examples)) for c in q["options"]]
        assert [prefer([math.log(x) for x in short]), prefer([math.log((a + b) / 2) for a, b in zip(short, base)])] == entry["options"][:2]
        real = list(range(len(examples)))
        for index, wires in [(-1, real), *((i, perm[context]) for i, perm in permutations.items())]:
            actual = Counter(examples[wires[i]][0][examples[wires[i]][1]] for i in keep)
            long = [(1 + actual[c]) / (len(keep) + len(model.alphabet)) for c in q["options"]]
            choice = prefer([math.log((a + b) / 2) for a, b in zip(short, long)])
            ref = entry["options"][2] if index == -1 else observed["null"][index][n]
            assert choice == ref


def reveal(expected):
    start = time.monotonic()
    path = OUT / "seal.json"
    assert pin(path)["sha256"] == expected
    receipt = load(path)
    origins = {row["case"]: row["orders"]["sharp"].index(0) for row in read_jsonl(FRESH / "labels.jsonl") if row["orders"]["sharp"]}
    report = {}
    for lang, rows in queries().items():
        runes, _ = read_runes(lang)
        observed = receipt["reference"][lang]
        model = LiteralModel(runes[:20], ALPHABETS[lang])
        independent_audit(lang, rows, runes[:20], model, observed)
        blocks = [dict(cases=0, affected=0, eliminated_full_profile=0, hits=[0, 0, 0]) for _ in range(2)]
        for q, entry in zip(rows, observed["real"]):
            block = blocks[q["block"]]
            block["cases"] += 1
            block["affected"] += entry["removed"] > 0
            block["eliminated_full_profile"] += entry["removed"] == entry["training_exposure"] > 0
            for i, choice in enumerate(entry["options"]):
                block["hits"][i] += choice == origins[q["case"]]
        null = Counter(sum(choice == origins[q["case"]] for q, choice in zip(rows, draw)) for draw in observed["null"])
        removed = sum(b["hits"][2] for b in blocks)
        full = sum(b["hits"][1] for b in blocks)
        loss = full - removed
        more_severe = sum(n for k, n in null.items() if k > removed)
        gains = [b["hits"][2] - b["hits"][0] for b in blocks]
        report[lang] = dict(blocks=blocks, loss=loss, post_knockout_gains=gains,
                            robust=sum(gains) >= 4 and min(gains) > 0, draws_with_smaller_loss=more_severe,
                            null_histogram=sorted(null.items()), null_median=statistics.median(list(null.elements())),
                            deletion_dependence=min(b["affected"] for b in blocks) >= 8 and loss >= 4 and more_severe >= 190)
    dump(RESULTS / "memorization.json", dict(utc=stamp(), seconds=time.monotonic() - start, seal=pin(path),
         score_seconds=receipt["seconds"], report=report))
    print(report)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("stage", choices=("score_stage", "reveal"))
    cli.add_argument("digest", nargs="?")
    args = cli.parse_args()
    if args.stage == "score_stage":
        score_stage()
    else:
        reveal(args.digest)

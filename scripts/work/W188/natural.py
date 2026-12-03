"""Balanced held-out natural choices matched to legal first-disagreement queries."""

import argparse
from collections import Counter, defaultdict
import math
from pathlib import Path
import random
import time

from verify import LiteralModel
from experiment import ALPHABETS, BULK, Model, RESULTS, dump, first_difference, load, pin, plaintext, read_runes, seed, stamp
from fresh import FRESH, STARTS, LongModel, prefer, read_jsonl

OUT = BULK / "natural"
DRAWS = 199
MINIMUM_PER_COMPLETION = 8


def query_for(candidates):
    body, at, _ = first_difference(*candidates)
    prefix = candidates[0][body][at - 2:at]
    a, b = sorted(candidate[body][at] for candidate in candidates)
    return prefix, a, b


def natural_pool(runes, occupied, first):
    pool = defaultdict(list)
    for number, (text, excluded) in enumerate(zip(runes, occupied), first):
        blocked = 0
        for i, current in enumerate(text):
            if excluded[i]:
                blocked = i + 1
            if i - 8 < blocked:
                continue
            prefix = text[i - 8:i]
            pool[prefix[-2:] + current].append([prefix, number, i])
    return dict(pool)


def prepare():
    start = time.monotonic()
    OUT.mkdir(exist_ok=False)
    primary = load(RESULTS / "primary.json")["rows"]
    with (OUT / "protocol.md").open("xb") as handle:
        handle.write((BULK.parent.parent / "notes/work/WORK_W188.md").read_bytes())
    pins = [pin(p) for p in (OUT / "protocol.md", Path(__file__), FRESH / "seal.json", FRESH / "packets.jsonl")]
    dump(OUT / "freeze.json", dict(utc=stamp(), pins=pins))
    discovered = {(lang, block): Counter() for lang in ALPHABETS for block in (0, 1)}
    for row in read_jsonl(FRESH / "packets.jsonl"):
        if row["menus"]["sharp"]:
            discovered[row["language"], row["block"]][query_for(row["menus"]["sharp"])] += 1
    exclusions = {lang: [[] for _ in range(50)] for lang in ALPHABETS}
    for lang in ALPHABETS:
        for row in primary[lang]:
            for rune, pos, width in row["offsets"]:
                exclusions[lang][rune - 1].append((pos, width))
    for row in read_jsonl(FRESH / "labels.jsonl"):
        for rune, pos, width in row["offsets"]:
            exclusions[row["language"]][rune - 1].append((pos, width))
    selectors, labels = [], []
    for language in ALPHABETS:
        runes, _ = read_runes(language)
        blocks = [bytearray(len(rune)) for rune in runes]
        for occupied, offsets in zip(blocks, exclusions[language]):
            for pos, width in offsets:
                assert not any(occupied[pos:pos + width])
                occupied[pos:pos + width] = bytes([1]) * width
        for block, first in enumerate(STARTS):
            rng = random.Random(seed(language, 120 + block))
            pool = natural_pool(runes[first:first + 12], blocks[first:first + 12], first + 1)
            n = 0
            for key, quantity in sorted(discovered[language, block].items()):
                suffix, a, b = key
                nodes = [pool.get(suffix + c, []) for c in (a, b)]
                population = list(map(len, nodes))
                width = min(*population, 64)
                candidate = f"{language}.{block + 1}.{n + 1:02}"
                n += 1
                sampled = [(i, location) for i, node in enumerate(nodes) for location in rng.sample(node, width)]
                rng.shuffle(sampled)
                selectors.append(dict(query=candidate, language=language, block=block, options=[a, b],
                                      windows=[place[0] for _, place in sampled]))
                labels.append(dict(query=candidate, quantity=quantity, population=population,
                                   observed=[i for i, _ in sampled], coordinates=[loc[1:] for _, loc in sampled]))
    dump(OUT / "selectors.json", selectors)
    dump(OUT / "labels.json", labels)
    dump(OUT / "time.json", dict(utc=stamp(), seconds=time.monotonic() - start))
    print(len(selectors), "distinct matched queries")


def select(model, longer, prefix, options):
    scores = [model.logits(prefix[-5:], option) for option in options]
    short = [math.exp(score[0]) for score in scores]
    p_long = [longer.probability(prefix, c, p3) for c, p3 in zip(options, short)]
    return [prefer(col) for col in zip(*scores)] + [prefer([math.log((a + b) / 2) for a, b in zip(short, p_long)])]


def score_stage():
    start = time.monotonic()
    state = {}
    for lang, alpha in ALPHABETS.items():
        runes, _ = read_runes(lang)
        state[lang] = Model(runes[:20], alpha), LongModel(runes[:20], alpha)
    sealed = []
    for packet in load(OUT / "selectors.json"):
        model, longer = state[packet["language"]]
        picks = [select(model, longer, context, packet["options"]) for context in packet["windows"]]
        sealed.append(dict(query=packet["query"], picks=picks))
    path = OUT / "seal.json"
    dump(path, dict(utc=stamp(), seconds=time.monotonic() - start, sealed=sealed))
    print(pin(path)["sha256"])


def hits(choices, labels):
    return math.fsum(0.5 if choice is None else float(choice == observed) for choice, observed in zip(choices, labels))


def legal_construction_breakdown():
    state = defaultdict(lambda: [Counter() for _ in range(3)])
    models = {l: Model(read_runes(l)[0][:20], a) for l, a in ALPHABETS.items()}
    for row in read_jsonl(FRESH / "labels.jsonl"):
        lang = row["language"]
        model = models[lang]
        alpha = ALPHABETS[lang]
        sub = state[lang, row["block"]]
        names = {site: alpha[i] for site, i in enumerate(row["ring"]["lambda_"]) if i >= 0}
        original = row["original"]
        score = model.short_score(original)
        unique, evaluated = [set() for _ in range(3)], {}
        for kind, _, emitted in row["outcomes"]:
            c = sub[kind]
            c["proposed"] += 1
            if emitted == "-":
                c["miss"] += 1
                continue
            if emitted == row["vector"]:
                c["same_text"] += 1
                continue
            if emitted in unique[kind]:
                c["duplicates_within_family"] += 1
                continue
            unique[kind].add(emitted)
            if emitted not in evaluated:
                text = plaintext(bytes.fromhex(emitted), names)
                body, t, _ = first_difference(original, text)
                global_gap = abs(model.short_score(text) - score)
                loc_gap = abs(model.logits(original[body][t - 2:t], original[body][t])[0] -
                              model.logits(text[body][t - 2:t], text[body][t])[0]) if t >= 5 else math.inf
                evaluated[emitted] = global_gap <= 2 + 1e-10, t >= 5 and loc_gap <= 0.5 + 1e-10
            whole, local = evaluated[emitted]
            c["distinct_within_family"] += 1
            c["matched_whole_within_family"] += whole
            c["matched_sharp_within_family"] += whole and local
        assert [len(evaluated), sum(x for x, _ in evaluated.values()), sum(x and y for x, y in evaluated.values())] == row["sizes"]
    return {f"{l}.{block + 1}": value for (l, block), value in state.items()}


def reveal(expected):
    start = time.monotonic()
    path = OUT / "seal.json"
    assert pin(path)["sha256"] == expected
    receipt = load(path)
    state = {}
    for lang, alpha in ALPHABETS.items():
        runes, _ = read_runes(lang)
        state[lang] = runes, LiteralModel(runes[:20], alpha), LongModel(runes[:20], alpha, independent=True)
    excluded = {lang: [set() for _ in range(50)] for lang in ALPHABETS}
    for lang, rows in load(RESULTS / "primary.json")["rows"].items():
        for row in rows:
            for rune, pos, width in row["offsets"]:
                excluded[lang][rune - 1].update(range(pos, pos + width))
    for row in read_jsonl(FRESH / "labels.jsonl"):
        for rune, pos, width in row["offsets"]:
            excluded[row["language"]][rune - 1].update(range(pos, pos + width))
    report = defaultdict(list)
    revealed = defaultdict(list)
    for packet, labels, sealed in zip(load(OUT / "selectors.json"), load(OUT / "labels.json"), receipt["sealed"]):
        assert packet["query"] == labels["query"] == sealed["query"]
        l, block = packet["language"], packet["block"]
        runes, model, longer = state[l]
        assert len(packet["windows"]) == len(labels["coordinates"]) == len(labels["observed"]) == len(sealed["picks"])
        assert labels["observed"].count(1) * 2 == len(labels["observed"])
        for prefix, (rune, i), observed, choices in zip(packet["windows"], labels["coordinates"], labels["observed"], sealed["picks"]):
            assert STARTS[block] < rune <= STARTS[block] + 12
            assert excluded[l][rune - 1].isdisjoint(range(i - 8, i + 1))
            assert runes[rune - 1][i - 8:i] == prefix
            assert runes[rune - 1][i] == packet["options"][observed]
            assert select(model, longer, prefix, packet["options"]) == choices
        width = len(labels["coordinates"])
        score = [hits(column, labels["observed"]) / width for column in zip(*sealed["picks"])] if width else []
        report[l, block].append(dict(query=packet["query"], opportunities=labels["population"], first_choice=score,
                                     samples=width, legal_menus=labels["quantity"], positions=labels["coordinates"]))
        if width >= 2 * MINIMUM_PER_COMPLETION:
            assert score[0] == 0.5
            revealed[l, block].append(([c[1] for c in sealed["picks"]], labels["observed"], score))
    grades = {}
    for key, opportunities in report.items():
        l, block = key
        sample = revealed[key]
        grouped = [math.fsum(t[2][i] for t in sample) / len(sample) for i in range(3)] if sample else []
        rng = random.Random(seed(l, 122 + block))
        null = []
        for _ in range(DRAWS):
            scores = []
            for choices, labels, _ in sample:
                swapped = labels.copy()
                rng.shuffle(swapped)
                scores.append(hits(choices, swapped) / len(swapped))
            null.append(math.fsum(scores) / len(scores) if scores else 0)
        beats = sum(grouped[1] - n > 1e-10 for n in null) if grouped else 0
        grades[f"{l}.{block + 1}"] = dict(queries=len(opportunities), robust_queries=len(sample), rates=grouped, beats=beats,
                                           pass_cell=len(sample) >= 10 and grouped[1] - grouped[0] >= .05 and beats >= 190,
                                           null_max=max(null))
    dump(RESULTS / "natural.json", dict(utc=stamp(), scores_seconds=receipt["seconds"], runtime=time.monotonic() - start,
         seal=pin(path), block_summary=grades, menus={f"{l}.{b + 1}": rows for (l, b), rows in report.items()},
         legal_construction=legal_construction_breakdown()))
    print(grades)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("stage", choices=("prepare", "score_stage", "reveal"))
    cli.add_argument("digest", nargs="?")
    args = cli.parse_args()
    if args.stage == "reveal":
        reveal(args.digest)
    else:
        globals()[args.stage]()

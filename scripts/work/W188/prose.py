"""Transfer W188's fixed Kalevala models to supplied-key prose packets."""

import argparse
from collections import Counter
import hashlib
import itertools
import math
from pathlib import Path
import random
import subprocess
import time
import unicodedata

from verify import LiteralModel, replay_source
from experiment import (
    ALPHABETS, BULK, DENOMINATOR, Model, RESULTS, WindowDraws, dump, encode_source, first_difference,
    historical, load, native, native_packet, normalize, pin, proposal_domains, propose, read_runes,
    reorder_menu, sample_packet, seed, stamp,
)
from fresh import LongModel, audit_score, lookup, predictions, prefer, read_jsonl, verify_packet, write_row
from models import record_scores
from profiles import DRAWS, groups, permutations
from transfer import EN_CHAPTERS, PROSE

OUT = BULK / "prose"
MODES = ("whole", "sharp")
CASES = 48


def read_book(lang, independent=False):
    number, path, digest = PROSE[lang]
    if lang == "EN":
        path = BULK / "prose_pg43.txt"
    material = path.read_bytes()
    assert hashlib.sha256(material).hexdigest() == digest
    lines = material.decode("utf-8-sig").splitlines()
    stop, = (i for i, line in enumerate(lines) if line.startswith("*** END OF"))
    headings = EN_CHAPTERS if lang == "EN" else tuple(f"{i}." for i in range(1, 51))
    if independent:
        indices = [i for i, line in enumerate(lines[:stop]) if line in set(headings)]
        assert [lines[i] for i in indices] == list(headings)
    else:
        indices = [lines[:stop].index(heading) for heading in headings]
        assert indices == sorted(set(indices))
    chapters = []
    for here, later in zip(indices, indices[1:] + [stop]):
        a = here + 1
        if lang == "FI":
            while not lines[a].strip():
                a += 1
            while lines[a].strip():
                a += 1
        text = unicodedata.normalize("NFC", "\n".join(lines[a:later])).upper()
        chapters.append(normalize(text, ALPHABETS[lang]))
    return number, path, chapters


def streams(number):
    return [random.Random(18800000 + 10000 * (160 + i) + number) for i in range(4)]


def native_variants(ring, encrypted, rng):
    wire = native_packet(ring, encrypted)
    domain_rows, tested, cpu_a = native(BULK / "ring", "domains", wire)
    chosen, sizes = propose(proposal_domains(domain_rows), rng)
    lines = [" ".join(map(str, itertools.chain.from_iterable(pair))) for _, pair in chosen]
    prediction, count, cpu_b = native(BULK / "ring", "pairs", wire + str(len(lines)) + "\n" + "\n".join(lines) + "\n")
    assert len(prediction) == len(chosen) == count
    outcomes = [[kind, moves, result] for (kind, moves), result in zip(chosen, prediction)]
    return outcomes, tested, cpu_a + cpu_b, sizes


def prepare():
    start = time.monotonic()
    OUT.mkdir(exist_ok=False)
    with (OUT / "protocol.md").open("xb") as handle:
        handle.write((BULK.parent.parent / "notes/work/WORK_W188.md").read_bytes())
    frozen = [OUT / "protocol.md", Path(__file__), BULK / "ring", BULK / "calibration.json"]
    books, missing = {}, []
    for lang in ALPHABETS:
        try:
            books[lang] = read_book(lang)
            frozen.append(books[lang][1])
        except FileNotFoundError:
            missing.append(lang)
    dump(OUT / "freeze.json", dict(utc=stamp(), pins=[pin(p) for p in frozen], missing=missing))
    for l, (_, _, chapters) in books.items():
        print(l, "available novel characters", sum(map(len, chapters)), "in", len(chapters), "chapters", flush=True)
    helpers = historical()
    with (OUT / "cases.jsonl").open("x", encoding="utf-8") as cases, \
         (OUT / "labels.jsonl").open("x", encoding="utf-8") as answers:
        for lang, (number, _, chapters) in books.items():
            alpha = ALPHABETS[lang]
            source, key, proposals, sides = streams(number)
            draws = WindowDraws(chapters)
            model = Model(read_runes(lang)[0][:20], alpha)
            for i in range(CASES):
                case = f"{lang}.{i + 1:02}"
                texts, offsets = sample_packet(draws, source, 1)
                ordinary = helpers["single83"](key, len(alpha))
                ring = helpers["ring_key"](ordinary)
                inverse = {name: site for site, name in enumerate(ring["lambda_"]) if name >= 0}
                vector = encode_source(texts, alpha, inverse).hex()
                ciphertext = helpers["physical"](ordinary, [[alpha.index(c) for c in text] for text in texts])
                error = None
                try:
                    outcomes, tested, cpu, sizes = native_variants(ring, ciphertext, proposals)
                except (TimeoutError, subprocess.TimeoutExpired) as exc:
                    outcomes, tested, cpu, sizes, error = [], 0, 0, [], type(exc).__name__
                choice, counts = lookup(outcomes, texts, vector, ring, alpha, lambda pre, sym: model.logits(pre, sym)[0], model.short_score)
                menus, orders = {}, {}
                for name in MODES:
                    offered = [texts, choice[name][1]] if choice[name] else []
                    menus[name], orders[name] = reorder_menu(offered, sides)
                threshold = [texts]
                for name in MODES:
                    if choice[name] and choice[name][1] not in threshold:
                        threshold.append(choice[name][1])
                coverage, cover_order = reorder_menu(threshold, sides)
                write_row(cases, dict(case=case, language=lang, menus=menus, threshold=coverage))
                write_row(answers, dict(case=case, language=lang, offsets=offsets, original=texts, ring=ring, vector=vector,
                                        ciphertext=ciphertext, outcomes=outcomes, tested=tested, cpu=cpu, error=error,
                                        sizes=sizes, counts=counts, orders=orders, threshold_order=cover_order,
                                        choice={mode: row[0] if row else None for mode, row in choice.items()}))
            print(lang, "prepared", CASES, "novel packets", flush=True)
    dump(OUT / "time.json", dict(utc=stamp(), seconds=time.monotonic() - start, missing=missing))


def relabeled(model, packets, lang, prefix_table, independent=False):
    selectors = {}
    for row in packets:
        menu = row["menus"]["sharp"]
        if not menu:
            continue
        b, t, _ = first_difference(*menu)
        context = menu[0][b][t - 5:t]
        chars = [packet[b][t] for packet in menu]
        if independent:
            short = [(model.counts[3][context[-2:] + c] + 1) / (model.counts[2][context[-2:]] + len(model.alphabet)) for c in chars]
        else:
            short = [model.probability(context[-2:] + c) for c in chars]
        selectors[row["case"]] = context, chars, short
    result = []
    for index, mapping in permutations(groups(prefix_table), random.Random(seed(lang, 170))):
        if index < 0 or independent and index not in (0, DRAWS - 1):
            continue
        choices = {}
        for name, (ctx, chars, short) in selectors.items():
            profile = mapping.get(ctx, "")
            if independent:
                long = [(model.counts[6][profile + c] + 1) / (model.counts[5][profile] + len(model.alphabet)) for c in chars]
            else:
                long = [model.probability(profile + c) for c in chars] if profile else [1 / model.size] * 2
            choices[name] = prefer([math.log((a + b) / 2) for a, b in zip(short, long)])
        result.append((index, choices))
    return result


def score_stage():
    start = time.monotonic()
    packets = list(read_jsonl(OUT / "cases.jsonl"))
    selection = {}
    for lang, alpha in ALPHABETS.items():
        runes, _ = read_runes(lang)
        short, long = Model(runes[:20], alpha), LongModel(runes[:20], alpha)
        cohort = [row for row in packets if row["language"] == lang]
        rows = []
        for row in cohort:
            scored = {mode: predictions(short, long, menu) if menu else None for mode, menu in row["menus"].items()}
            threshold_scores = [record_scores(short, candidate)["scores"] for candidate in row["threshold"]]
            rows.append(dict(case=row["case"], scored=scored, threshold_scores=threshold_scores))
        selection[lang] = dict(rows=rows, shuffles=relabeled(short, cohort, lang, short.prefix[6]))
    path = OUT / "seal.json"
    dump(path, dict(utc=stamp(), seconds=time.monotonic() - start, selection=selection))
    print(pin(path)["sha256"])


def reveal(expected):
    start = time.monotonic()
    path = OUT / "seal.json"
    assert pin(path)["sha256"] == expected
    receipt = load(path)
    cutoffs = {c["language"]: c["threshold"] for c in load(BULK / "calibration.json")["editions"]}
    helpers = historical()
    results = {}
    packets = list(read_jsonl(OUT / "cases.jsonl"))
    timings = load(OUT / "time.json")
    for lang, alpha in ALPHABETS.items():
        if lang in timings["missing"]:
            continue
        number, raw, chapters = read_book(lang, independent=True)
        runes, _ = read_runes(lang)
        model, ninth = LiteralModel(runes[:20], alpha), LongModel(runes[:20], alpha, independent=True)
        used = [set() for _ in chapters]
        source, key, _, sides = streams(number)
        totals = Counter()
        rows, origins = [], {}
        cohort = [row for row in packets if row["language"] == lang]
        book_results = receipt["selection"][lang]
        retained = relabeled(model, cohort, lang, model.counts[5], independent=True)
        for i, row in retained:
            assert book_results["shuffles"][i] == [i, row]
        families = {name: Counter() for name in ("visible_visible", "visible_silent", "silent_silent")}
        answer_rows = (row for row in read_jsonl(OUT / "labels.jsonl") if row["language"] == lang)
        for label, anon, sealed in zip(answer_rows, cohort, book_results["rows"]):
            case = label["case"]
            assert case == anon["case"] == sealed["case"]
            texts = replay_source(chapters, used, label["offsets"], source, 1)
            assert texts == label["original"]
            physical = helpers["single83"](key, len(alpha))
            assert helpers["ring_key"](physical) == label["ring"]
            assert helpers["physical"](physical, [[alpha.index(c) for c in text] for text in texts]) == label["ciphertext"]
            for name, counts in verify_packet(label, helpers).items():
                families[name].update(counts)
            chosen, counts = lookup(label["outcomes"], texts, label["vector"], label["ring"], alpha,
                                    lambda pre, sym: model.logits(pre, sym)[0], lambda t: model.record(t)["scores"][0])
            assert counts == label["counts"]
            totals.update(cases=1, key_evaluations=label["tested"], cpu=label["cpu"], caps=bool(label["error"]),
                          distinct=counts[0], whole_eligible=counts[1], sharp_eligible=counts[2])
            details = dict(case=case, offsets=label["offsets"], sizes=counts, choices={})
            for name in MODES:
                menu = anon["menus"][name]
                _, order = reorder_menu(list(range(len(menu))), sides)
                assert order == label["orders"][name]
                if not menu:
                    assert chosen[name] is None
                    continue
                original = order.index(0)
                s = sealed["scored"][name]
                assert menu[original] == texts and menu[1 - original] == chosen[name][1]
                assert chosen[name][0] == label["choice"][name]
                audit_score(model, ninth, menu, s)
                if name == "sharp":
                    origins[case] = original
                totals[f"{name}_available"] += 1
                for measure in ("first", "whole"):
                    for i, pick in enumerate(s[measure]):
                        totals[f"{name}_{measure}_{i}"] += pick == original
                details["choices"][name] = dict(first=s["first"], whole=s["whole"], original=original,
                                                distance=chosen[name][4], gaps=chosen[name][2:4])
            _, order = reorder_menu(list(range(len(anon["threshold"]))), sides)
            assert order == label["threshold_order"]
            i = order.index(0)
            assert anon["threshold"][i] == texts
            accept_scores = [model.record(t)["scores"] for t in anon["threshold"]]
            assert accept_scores == sealed["threshold_scores"]
            for arm, cutoff in enumerate(cutoffs[lang]):
                totals[f"retained_{arm}"] += accept_scores[i][arm] / DENOMINATOR >= cutoff
                totals[f"wrong_alarms_{arm}"] += any(values[arm] / DENOMINATOR >= cutoff
                                                     for j, values in enumerate(accept_scores) if i != j)
            rows.append(details)
            if len(rows) % 24 == 0:
                print(lang, "replayed", len(rows), "novel packets", flush=True)
        distribution = Counter(sum(pick == origins[case] for case, pick in draws.items()) for _, draws in book_results["shuffles"])
        wins = sum(freq for successes, freq in distribution.items() if successes < totals["sharp_first_1"])
        passes = (totals["cases"] == CASES and totals["caps"] == 0 and totals["sharp_available"] >= 12 and
                  totals["sharp_first_1"] - totals["sharp_first_0"] >= 4 and wins >= 190)
        results[lang] = dict(source=pin(raw), chapters=len(chapters), counts=dict(totals), families=families, beats=wins,
                             shuffles=sorted(distribution.items()), passes=passes, rows=rows)
        print(lang, dict(totals), "beats", wins, "passes", passes, flush=True)
    dump(RESULTS / "prose.json", dict(utc=stamp(), seconds=time.monotonic() - start, seal=pin(path),
         phases=dict(prepare=timings["seconds"], score=receipt["seconds"]), data=results))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("stage", choices=("prepare", "score_stage", "reveal"))
    cli.add_argument("digest", nargs="?")
    args = cli.parse_args()
    if args.stage == "reveal":
        reveal(args.digest)
    else:
        globals()[args.stage]()

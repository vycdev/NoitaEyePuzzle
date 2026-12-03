"""Rank latent starts with a fixed, label-free verse-opening prior."""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import accumulate
from math import comb, prod

from common import GEN, RESULTS, ROOT, STARTS, TRAIN, WIDTH, answer_path, digest, input_path, native, output_path
from common import read, utc, w150, write
from replicate import path as replicate_path
from rune_null import holm
from verify import replay_source, source_index

FEATURES = 4
RANGES = ("synthetic", "natural")
KEYS = ("supplied", "fitted")


def path(edition, role):
    return GEN / f"line_prior_{edition}_{role}.json"


def estimate(verses, tokenize):
    true = [Counter() for _ in range(FEATURES)]
    near = [Counter() for _ in range(FEATURES)]
    size = 0
    for rune in range(1, 26):
        lines = verses[rune]
        segmented = [[unit for word in words for unit in tokenize(word)] for _, words in lines]
        anchors = list(accumulate((len(words) for words in segmented), initial=0))
        units = [unit for words in segmented for unit in words]
        for (_, words), at in zip(lines, anchors):
            if sum(map(len, words)) < 12 or at < 2 or at + WIDTH + 2 > len(units):
                continue
            envelope = units[at - 2:at + WIDTH + 2]
            if any(a == b for a, b in zip(envelope, envelope[1:])):
                continue
            for i in range(FEATURES):
                true[i][envelope[2 + i]] += 1
                near[i].update(envelope[start + i] for start in (0, 1, 3, 4))
            size += 1
    return dict(true=true, near=near, candidates=size)


def original_bindings(edition, units):
    bound = {}
    source = output_path(edition, "uncertain")
    assert digest(source) == read(RESULTS / "seal.json")["sha256"][source.name]
    for row in read(source)["rows"]:
        cells = [record["domains"] for record in row["models"]["variable"]["cells"]
                 if record["status"] != "UNSAT"]
        unanimous = {}
        if cells:
            for glyph in range(83):
                mask = 0
                for cell in cells:
                    mask |= cell.get(str(glyph), (1 << 83) - 1)
                if mask > 0 and not mask & (mask - 1):
                    unanimous[glyph] = units[mask.bit_length() - 1]
        bound[row["id"]] = unanimous
    return bound


def data_paths(edition):
    return {
        "synthetic": (input_path(edition), answer_path(edition)),
        "natural": (replicate_path(edition, "inputs_2"), replicate_path(edition, "answers")),
    }


def prepare(edition):
    inventory, _, _ = source_index(edition)
    original = original_bindings(edition, inventory)
    p = replicate_path(edition, "sealed_2")
    assert digest(p) == read(RESULTS / "replicate_seal.json")["sha256"][p.name]
    natural = {row["id"]: {int(g): inventory[v] for g, v in row["forward"]["forced"].items()}
               if row["complete"] else {} for row in read(p)["rows"]}
    text = (ROOT / w150.CORPUS[edition]).read_text(encoding="utf-8-sig")
    verses = w150.verse(edition, text)
    model = estimate(verses, lambda word: w150.segment(word, frozenset(inventory)))
    rows = []
    oracles = {}
    for group, (inputs, answer) in data_paths(edition).items():
        truth = {r["id"]: r for r in read(answer)["rows"]} if group == "natural" else {
            r["id"]: r for r in read(answer)}
        data = read(inputs)
        fitted = original if group == "synthetic" else natural
        for packet in data["packets" if group == "synthetic" else "rows"]:
            tag = packet["id"]
            if truth[tag]["arm"] != "variable":
                continue
            target = packet["windows"][TRAIN:] if group == "synthetic" else packet["targets"]
            assert all(set(window) == {"view"} for window in target)
            rows.append(dict(group=group, id=tag, target=target, forced=fitted[tag]))
            oracles[tag] = {g: unit for unit, g in truth[tag]["key"].items()}
    write(path(edition, "inputs"), dict(time=utc(), model=model, rows=rows))
    write(path(edition, "charts"), oracles)


def choose(view, chart, model):
    needed = {str(glyph) for glyph in view[:FEATURES + len(STARTS) - 1]}
    if not needed <= chart.keys():
        return dict(start=None, reason="unbound", scores=[])
    scores = []
    for start in STARTS:
        units = [chart[str(glyph)] for glyph in view[start:start + FEATURES]]
        numerator = prod(2 * counts.get(unit, 0) + 1 for counts, unit in zip(model["true"], units))
        denominator = prod(2 * counts.get(unit, 0) + 1 for counts, unit in zip(model["near"], units))
        scores.append(Fraction(numerator, denominator))
    contenders = [i for i in STARTS if scores[i] == max(scores)]
    return dict(start=contenders[0] if len(contenders) == 1 else None,
                reason="tie" if len(contenders) > 1 else "selected", scores=list(map(str, scores)))


def run(edition):
    began = native.cpu()
    source = path(edition, "inputs")
    data = read(source)
    known = read(path(edition, "charts"))
    outputs = []
    for packet in data["rows"]:
        tag = packet["id"]
        charts = dict(supplied=known[tag], fitted=packet["forced"])
        variants = {role: [choose(window["view"], chart, data["model"]) for window in packet["target"]]
                    for role, chart in charts.items()}
        outputs.append(dict(id=tag, group=packet["group"], selections=variants))
    write(path(edition, "sealed"), dict(input_sha=digest(source), charts_sha=digest(path(edition, "charts")),
                                        time=utc(), rows=outputs, cpu=native.cpu() - began))


def seal():
    paths = [path(edition, "sealed") for edition in w150.ALPHABET]
    write(RESULTS / "line_prior_seal.json", dict(time=utc(), sha256={p.name: digest(p) for p in paths}))


def re_rank(window, chart, positions, receipt):
    ids = window[:6]
    if any(str(glyph) not in chart for glyph in ids):
        assert receipt["start"] is None and receipt["reason"] == "unbound"
        return
    pairs = []
    for offset in range(3):
        num = den = 1
        for i in range(4):
            value = chart[str(ids[offset + i])]
            num *= 1 + positions["true"][i].get(value, 0) * 2
            den *= 1 + positions["near"][i].get(value, 0) * 2
        pairs.append((num, den))
    strict = [i for i, (n, d) in enumerate(pairs)
              if all(n * z > p * d for j, (p, z) in enumerate(pairs) if j != i)]
    assert receipt["start"] == (strict[0] if strict else None)
    assert [Fraction(n, d) for n, d in pairs] == list(map(Fraction, receipt["scores"]))


def null_tail(calls, correct):
    direct = Fraction(sum(comb(calls, k) * 2 ** (calls - k) for k in range(correct, calls + 1)), 3 ** calls)
    match = [1]
    for _ in range(calls):
        previous = match
        match = [2 * value for value in previous] + [0]
        for k, value in enumerate(previous, 1):
            match[k] += value
    assert direct == Fraction(sum(match[correct:]), sum(match))
    return direct


def grade():
    began = native.cpu()
    settings = read(RESULTS / "line_prior_seal.json")["sha256"]
    output = {}
    for edition in w150.ALPHABET:
        p = path(edition, "sealed")
        assert digest(p) == settings[p.name]
        selection = read(p)
        assert selection["input_sha"] == digest(path(edition, "inputs"))
        assert selection["charts_sha"] == digest(path(edition, "charts"))
        public = read(path(edition, "inputs"))
        oracle = read(path(edition, "charts"))
        inventory, _, indexed = source_index(edition)
        raw = (ROOT / w150.CORPUS[edition]).read_text(encoding="utf-8-sig")
        parsed = w150.independent_verse(edition, raw)
        sorted_units = sorted(inventory, key=lambda val: (-len(val), val))

        def segment(text):
            parts = []
            while text:
                token = next(unit for unit in sorted_units if text.startswith(unit))
                parts.append(token)
                text = text[len(token):]
            return parts

        independent = estimate(parsed, segment)
        assert independent == public["model"]
        truth = {}
        counts = {group: {role: Counter() for role in KEYS} for group in RANGES}
        for group, (_, source) in data_paths(edition).items():
            contents = read(source)
            truth[group] = {row["id"]: row for row in (contents if group == "synthetic" else contents["rows"])}
        for packet, recorded in zip(public["rows"], selection["rows"]):
            tag, group = packet["id"], packet["group"]
            assert (tag, group) == (recorded["id"], recorded["group"])
            actual = truth[group][tag]
            reverse = dict(actual["key"])
            chart = oracle[tag]
            assert all(chart[str(glyph)] == unit for unit, glyph in reverse.items())
            assert all(chart[glyph] == token for glyph, token in packet["forced"].items())
            for i, row in enumerate(packet["target"]):
                secret = actual["windows"][TRAIN + i]
                tokens = replay_source(secret, indexed)
                start = 2 - secret["crop"]
                assert row["view"] == secret["view"]
                assert [reverse[unit] for unit in tokens] == row["view"][start:start + WIDTH]
                for label in STARTS:
                    candidate = row["view"][label:label + WIDTH]
                    assert [reverse[chart[str(g)]] for g in candidate] == candidate
                for role in KEYS:
                    used_chart = chart if role == "supplied" else packet["forced"]
                    result = recorded["selections"][role][i]
                    re_rank(row["view"], used_chart, independent, result)
                    counter = counts[group][role]
                    counter["targets"] += 1
                    counter[result["reason"]] += 1
                    counter["correct"] += result["start"] == start
        for group, roles in counts.items():
            for role, count in roles.items():
                assert count["targets"] == 96
                tail = null_tail(count["selected"], count["correct"])
                output[f"{edition}:{group}:{role}"] = dict(**count, p=float(tail), p_exact=str(tail),
                                                          early_openings=independent["candidates"])
    assert len(output) == 8
    adjusted = holm({name: Fraction(row["p_exact"]) for name, row in output.items()})
    for name in output:
        output[name].update(adjusted[name])
    write(RESULTS / "line_prior.json", dict(time=utc(), menu=output, cpu=native.cpu() - began))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "run", "seal", "grade"))
    parser.add_argument("edition", nargs="?", choices=w150.ALPHABET)
    args = parser.parse_args()
    if args.stage in ("seal", "grade"):
        {"seal": seal, "grade": grade}[args.stage]()
    else:
        {"prepare": prepare, "run": run}[args.stage](args.edition)

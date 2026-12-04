"""Independent W268 text extraction, score arithmetic and calibration audits."""

import math
import random
import re
import time
import unicodedata
from bisect import bisect_right
from collections import Counter
from itertools import accumulate, product
from pathlib import Path
from statistics import mean, pstdev

from experiment import RESULTS, read_json, utc, write_json
from metrics import cllr, fit, minimum_cllr


ROOT = Path(__file__).resolve().parents[3]
LETTERS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ")
FILES = {
    "epic_en": "data/reference_texts/kalevala_english_pg5186.txt",
    "epic_fi": "data/reference_texts/kalevala_finnish_pg7000.txt",
    "tales_fi": "data/raw/gutenberg_45046_finnish.txt",
}
ARMS = ("word", "char")
WIDTH = 1027


def tokenize_independent(text):
    upper = unicodedata.normalize("NFC", text).upper()
    return " ".join("".join(ch if ch in LETTERS else " " for ch in upper).split())


def raw_sections(source):
    text = (ROOT / FILES[source]).read_text(encoding="utf-8-sig")
    if source == "epic_en":
        sections = re.split(r"(?m)^RUNE [IVXLCDM]+\.\n[^\n]+\n", text.split("\nEPILOGUE\n")[0])[1:]
    elif source == "epic_fi":
        sections = re.split(r"(?m)^ {2,}[^\s]+ runo[ \t]*$", text.split("*** END OF THE PROJECT GUTENBERG")[0])[1:]
    else:
        sections = re.split(r"(?m)^\d+\.[ \t]*\n", text.split("\nEnd of Project Gutenberg's ")[0])[1:]
        sections = [re.split(r"\n[ \t]*\n", section.lstrip("\n"), maxsplit=1)[1] for section in sections]
    assert len(sections) == 50, (source, len(sections))
    return sections


def normalized_sections(source):
    return list(map(tokenize_independent, raw_sections(source)))


def book_parts(source, receipt):
    sections = normalized_sections(source)
    ends = list(accumulate(map(len, sections)))
    cuts = (0, ends[-1] // 3, 2 * ends[-1] // 3, ends[-1])
    book = "".join(sections)
    out = {}
    for split, lower, upper in zip(("train", "cal", "eval"), cuts, cuts[1:]):
        first = bisect_right(ends, lower)
        last = bisect_right(ends, upper - 1)
        internal = [lower] + ends[first:last] + [upper]
        rows = []
        for section, (a, b) in enumerate(zip(internal, internal[1:]), first):
            section_start = 0 if section == 0 else ends[section - 1]
            rows.append((section + 1, a - section_start, book[a:b]))
        assert [[n, p, len(text)] for n, p, text in rows] == receipt["segments"][split]
        out[split] = rows
    return out


class RecountedModel:
    def __init__(self, fragments):
        self.triples = Counter(seg[i:i + 3] for seg in fragments for i in range(len(seg) - 2))
        self.context = Counter(seg[i:i + 2] for seg in fragments for i in range(len(seg) - 2))

    def logp(self, triple):
        return math.log(self.triples[triple] + 1) - math.log(self.context[triple[:2]] + 30)

    def score(self, text):
        return math.fsum(self.logp(text[i:i + 3]) for i in range(len(text) - 2)) / (len(text) - 2)


def independent_shuffle(items, stream):
    for right in range(len(items) - 1, 0, -1):
        left = stream.randrange(right + 1)
        items[left], items[right] = items[right], items[left]
    return items


def independent_decoy(text, arm, source, split, index, stage="primary"):
    stream = random.Random(f"20261204268:{stage}:{source}:{split}:{index}:{arm}")
    if arm == "word":
        words = text.split()
        inner = independent_shuffle(words[1:-1], stream)
        result = " ".join([words[0], *inner, words[-1]])
        if text.startswith(" "):
            result = " " + result
        if text.endswith(" "):
            result += " "
        assert Counter(result.split()) == Counter(words)
        assert result.split()[0] == words[0] and result.split()[-1] == words[-1]
    else:
        result = list(text)
        sites = [i for i, ch in enumerate(text) if ch != " "]
        scrambled = independent_shuffle([text[i] for i in sites], stream)
        for i, ch in zip(sites, scrambled):
            result[i] = ch
        result = "".join(result)
        assert all((a == " ") == (b == " ") for a, b in zip(text, result))
    assert len(result) == WIDTH and Counter(text) == Counter(result)
    return result


def replay_window_coordinates(parts, source, split, count, exclude=(), stage="primary"):
    cumulative = list(accumulate(max(0, len(text) - WIDTH + 1) for _, _, text in parts))
    occupied = {number: set() for number, _, _ in parts}
    for row in exclude:
        section, start, width = row["position"]
        occupied[section].update(range(start, start + width))
    stream = random.Random(f"20261204268:{stage}:{source}:{split}:window")
    for _ in range(count):
        for _ in range(4096):
            global_offset = stream.randrange(cumulative[-1])
            part = bisect_right(cumulative, global_offset)
            start = global_offset - (cumulative[part - 1] if part else 0)
            number, offset, text = parts[part]
            indices = range(offset + start, offset + start + WIDTH)
            if occupied[number].isdisjoint(indices):
                occupied[number].update(indices)
                yield [number, offset + start, WIDTH], text[start:start + WIDTH]
                break
        else:
            raise RuntimeError("Replay ran out of disjoint window proposals")


def entropy(p):
    if p == 0 or p == 1:
        return 0.0
    return (-p * math.log(p) - (1 - p) * math.log1p(-p)) / math.log(2)


def minmax_minimum(target, decoy):
    target_counts, decoy_counts = Counter(target), Counter(decoy)
    scores = sorted(set(target_counts) | set(decoy_counts))
    pos = list(accumulate([0] + [target_counts[s] * len(decoy) for s in scores]))
    neg = list(accumulate([0] + [decoy_counts[s] * len(target) for s in scores]))

    def fraction(left, right):
        positive = pos[right] - pos[left]
        return positive / (positive + neg[right] - neg[left])

    level = [max(min(fraction(a, b) for b in range(i + 1, len(pos))) for a in range(i + 1))
             for i in range(len(scores))]
    return math.fsum(entropy(p) * (pos[i + 1] - pos[i] + neg[i + 1] - neg[i])
                     for i, p in enumerate(level)) / (pos[-1] + neg[-1])


def exhaustive_partitions(target, decoy):
    bins = sorted(set(target) | set(decoy))
    good, bad = Counter(target), Counter(decoy)
    best = math.inf
    for cut in product((False, True), repeat=len(bins) - 1):
        total, previous = 0.0, 0.0
        good_weight = bad_weight = 0
        for value, stop in zip(bins, (*cut, True)):
            good_weight += good[value] * len(decoy)
            bad_weight += bad[value] * len(target)
            if stop:
                block = good_weight + bad_weight
                p = good_weight / block
                if p < previous:
                    break
                total += block * entropy(p)
                previous = p
                good_weight = bad_weight = 0
        else:
            best = min(best, total)
    return best / (2 * len(target) * len(decoy))


def toy_audit():
    model = RecountedModel(["ABABA", "ABA"])
    assert math.isclose(model.logp("ABA"), math.log(4 / 33), abs_tol=1e-14)
    assert math.isclose(model.logp("ABC"), math.log(1 / 33), abs_tol=1e-14)
    assert math.isclose(model.logp("BAB"), math.log(2 / 31), abs_tol=1e-14)
    assert math.isclose(model.logp("ACB"), math.log(1 / 30), abs_tol=1e-14)
    assert abs(model.score("ABAC") - (math.log(4 / 33) + math.log(1 / 31)) / 2) < 1e-14
    assert cllr([0.0, 0.0], [0.0]) == 1
    assert cllr([1000.0], [-1000.0]) == 0
    assert cllr([-1000.0], [1000.0]) > 1400
    assert fit([0.0, 0.0], [1.0, 2.0])["slope"] == 0
    for target, decoy, expected in (([0.0, 0.0], [0.0], 1), ([1.0], [0.0], 0), ([0.0], [1.0], 1)):
        assert minimum_cllr(target, decoy) == minmax_minimum(target, decoy) == expected
    n = 0
    error = 0.0
    for size in range(2, 9):
        for flags in product((False, True), repeat=size):
            if all(flags) or not any(flags):
                continue
            for scores in (list(range(size)), [i // 2 for i in range(size)]):
                target = [x for x, flag in zip(scores, flags) if flag]
                decoy = [x for x, flag in zip(scores, flags) if not flag]
                expected = exhaustive_partitions(target, decoy)
                error = max(error, abs(expected - minimum_cllr(target, decoy)),
                            abs(expected - minmax_minimum(target, decoy)))
                n += 1
    assert error <= 1e-13
    rng = random.Random("20261204268:synthetic:replay")
    for i in range(192):
        a = [rng.gauss((i % 7 - 3) / 2, 1) for _ in range(1 + i % 53)]
        b = [rng.gauss(0, 0.5 + (i % 5) / 2) for _ in range(2 + i % 37)]
        if i % 2:
            a, b = [round(x, 1) for x in a], [round(x, 1) for x in b]
        expected = minmax_minimum(a, b)
        error = max(error, abs(expected - minimum_cllr(a, b)))
        assert expected <= cost(a, b) + 1e-13
    assert error <= 1e-13
    return dict(exhaustive_vectors=n, synthetic_vectors=192, max_error=error, analytic_trigrams=5)


def sigmoid(x):
    return 0.5 * (1 + math.tanh(x / 2))


def loss_component(signed_logit):
    if signed_logit < -36:
        return -signed_logit / math.log(2)
    return math.log1p(math.exp(-signed_logit)) / math.log(2)


def cost(target, decoy):
    return math.fsum((math.fsum(map(loss_component, target)) / len(target),
                      math.fsum(loss_component(-x) for x in decoy) / len(decoy))) / 2


def gradient_error(target, decoy, fitted):
    center = mean(target + decoy)
    scale = pstdev(target + decoy) or 1.0
    assert abs(center - fitted["center"]) <= 2e-14
    assert abs(scale - fitted["scale"]) <= 2e-14
    x = [(value - center) / scale for value in target + decoy]
    labels = [1] * len(target) + [0] * len(decoy)
    b = fitted["slope"]
    errors = [sigmoid(fitted["intercept"] + b * value) - y for value, y in zip(x, labels)]
    slope = mean(err * value for err, value in zip(errors, x)) + 0.001 * b
    return max(abs(mean(errors)), abs(slope) if b else max(0.0, -slope))


def primary_for_source(source, book, model, receipt):
    items = {}
    error = 0.0
    for split in ("cal", "eval"):
        rows = receipt[split]
        items[split] = []
        for i, ((position, text), row) in enumerate(zip(replay_window_coordinates(book[split], source, split, len(rows)), rows)):
            assert position == row["position"]
            clean = model.score(text)
            error = max(error, abs(clean - row["clean"]))
            decoys = {}
            for arm in ARMS:
                shuffled = independent_decoy(text, arm, source, split, i)
                assert sum(a != b for a, b in zip(text, shuffled)) == row["edits"][arm]
                decoys[arm] = model.score(shuffled)
                error = max(error, abs(decoys[arm] - row["decoys"][arm]))
            items[split].append(dict(clean=clean, decoys=decoys))
    return items, error


def vectors(rows, arm):
    return [row["clean"] for row in rows], [row["decoys"][arm] for row in rows]


def outcome_audit(items, summary):
    differences, gains = {}, {}
    max_cost = max_gap = max_gradient = 0.0
    for source, rows in items.items():
        differences[source], gains[source] = {}, {}
        for arm in ARMS:
            cell = summary[source][arm]
            calibration = cell["fit"]
            max_gradient = max(max_gradient, gradient_error(*vectors(rows["cal"], arm), calibration))
            clean, decoy = vectors(rows["eval"], arm)
            wins = sum(a > b for a, b in zip(clean, decoy))
            ties = sum(a == b for a, b in zip(clean, decoy))
            assert (wins, ties, len(clean) - wins - ties) == (cell["wins"], cell["ties"], cell["losses"])
            cross = (sum(a > b for a in clean for b in decoy) + sum(a == b for a in clean for b in decoy) / 2)
            assert abs(cross / (len(clean) * len(decoy)) - cell["auc"]) <= 1e-13
            gaps = [a - b for a, b in zip(clean, decoy)]
            max_gap = max(max_gap, abs(mean(gaps) - cell["gap"]))
            minimum = minmax_minimum(clean, decoy)
            scale = calibration["slope"] / calibration["scale"]
            raw_target, raw_decoy = [[x - calibration["center"] for x in v] for v in (clean, decoy)]
            fit_target, fit_decoy = [[calibration["intercept"] + scale * x for x in v]
                                     for v in (raw_target, raw_decoy)]
            raw, corrected = cost(raw_target, raw_decoy), cost(fit_target, fit_decoy)
            for expected, recorded in ((minimum, cell["minimum"]), (raw, cell["identity"]["cllr"]),
                                       (corrected, cell["logistic"]["cllr"])):
                max_cost = max(max_cost, abs(expected - recorded))
            for method, t, d in (("identity", raw_target, raw_decoy), ("logistic", fit_target, fit_decoy)):
                assert cell[method]["target_positive"] == sum(x >= 0 for x in t)
                assert cell[method]["decoy_positive"] == sum(x >= 0 for x in d)
            differences[source][arm] = gaps
            gains[source][arm] = [
                (loss_component(t) + loss_component(-d) - loss_component(ft) - loss_component(-fd)) / 2
                for t, d, ft, fd in zip(raw_target, raw_decoy, fit_target, fit_decoy)
            ]
    return differences, gains, dict(max_cost_error=max_cost, max_gap_error=max_gap, max_gradient_error=max_gradient)


def replay_decisive_intervals(items, summary, gaps, gains):
    order = ("epic_en", "epic_fi", "tales_fi")
    start = random.Random("20261204268:primary:bootstrap")
    clean = {source: [row["clean"] for row in items[source]["eval"]] for source in order}
    cells = {(source, arm, "gain"): [] for source in order for arm in ARMS}
    cells.update({(source, arm, "spread"): [] for source in order[1:] for arm in ARMS})
    for _ in range(10_000):
        indices = {source: [start.randrange(24) for _ in range(24)] for source in order}
        t1, t2 = (sum(clean[s][k] for k in indices[s]) / 24 for s in order[1:])
        for (source, arm, name), values in cells.items():
            paired = gains if name == "gain" else gaps
            v = sum(paired[source][arm][i] for i in indices[source]) / 24
            values.append(v if name == "gain" else abs(t1 - t2) - abs(v))
    error = 0.0
    for (source, arm, name), values in cells.items():
        values.sort()
        expected = summary[source][arm]["intervals"][name]
        for key, index in (("lower95", 249), ("upper95", 9749), ("lower995", 49)):
            error = max(error, abs(expected[key] - values[index]))
    assert error <= 1e-12
    return error


def main():
    start = utc()
    timer = time.perf_counter()
    receipt = read_json(RESULTS / "primary.json")
    books = {source: book_parts(source, receipt["sources"][source]) for source in FILES}
    counts = {source: RecountedModel([t for _, _, t in books[source]["train"]]) for source in ("epic_en", "epic_fi")}
    max_mass_error = 0.0
    for name, model in counts.items():
        assert sum(model.triples.values()) == receipt["train_terms"]["EN" if name == "epic_en" else "FI"]
        alphabet = LETTERS | {" "}
        for a, b in product(alphabet, repeat=2):
            mass = math.fsum(math.exp(model.logp(a + b + c)) for c in alphabet)
            max_mass_error = max(max_mass_error, abs(mass - 1.0))
    assert max_mass_error <= 2e-14
    items, score_error = {}, 0.0
    for source, parts in books.items():
        items[source], error = primary_for_source(source, parts, counts["epic_en" if source == "epic_en" else "epic_fi"],
                                                  receipt["scores"][source])
        score_error = max(score_error, error)
    assert score_error <= 2e-14
    gaps, gains, metric_errors = outcome_audit(items, receipt["summary"])
    assert max(metric_errors.values()) <= 2e-12
    interval_error = replay_decisive_intervals(items, receipt["summary"], gaps, gains)
    toy = toy_audit()
    receipt = dict(start=start, end=utc(), wall_seconds=time.perf_counter() - timer,
                   main_scores=432, main_windows=144, main_conditional_rows=1800,
                   max_logprob_mass_error=max_mass_error, max_trigram_score_error=score_error,
                   max_bootstrap_quantile_error=interval_error, **metric_errors, **toy)
    write_json(RESULTS / "replay.json", receipt)
    print(receipt)


if __name__ == "__main__":
    main()

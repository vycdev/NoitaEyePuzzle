"""Recount conditional events and independently verify sealed local scores."""

from collections import Counter
from fractions import Fraction
from functools import lru_cache
import json
import math
import re
import time

from corpus import MODES, SECTIONS, book_bytes, digest, read_json
from decompose_replay import independent_inputs, independent_margin, verify_calibration
from decompose_run import DATA as PREVIOUS, EVAL_COUNT
from local_corpus import load_tales_bytes
from local_run import DATA, MENU, N_SHUFFLES, SOURCE_BOOKS, check_frozen, stream
from replay import (
    SIZES, alternate_starts, alt_crop, densify, dump_counts, replay_book,
    replay_normalize, replay_shape, reserve,
)
from run import BULK, cell_name, pin, save, unpack, utc


def alternate_prose(source):
    raw = load_tales_bytes(source).decode("utf-8-sig")
    lines = raw.splitlines()
    output = {}
    if source == "TALES_EN":
        body = lines[lines.index("THE GOLDEN BIRD"):]
        start_body = None
        for line in body:
            if line.startswith("*** END OF THE PROJECT GUTENBERG"):
                break
            if line in {"FIRST STORY", "SECOND STORY"}:
                continue
            if line and line[0].isalpha() and line.isupper():
                start_body = []
                output[len(output) + 1] = start_body
            elif start_body is not None and not line.startswith(("1. HOW ", "2. HOW ", "3. HOW ")):
                start_body.append(line)
    else:
        body = raw.split("End of Project Gutenberg's ", 1)[0].replace("\r\n", "\n")
        fields = re.split(r"(?m)^(\d+)\.$", body)
        assert [int(number) for number in fields[1::2]] == list(range(1, 51))
        for index, content in enumerate(fields[2::2], 1):
            after_title = re.split(r"\n[ \t]*\n", content.strip(), maxsplit=1)[1]
            output[index] = after_title.splitlines()
    assert len(output) == (62 if source == "TALES_EN" else 50)
    return {i: replay_normalize(part) for i, part in output.items()}


def alternate_material():
    books = {s: replay_book(s, book_bytes(s)) for s in ("EN", "FI", "KIVI")}
    books.update({s: alternate_prose(s) for s in ("TALES_EN", "TALES_FI")})
    occupancy = {s: {k: bytearray(len(v)) for k, v in book.items()} for s, book in books.items()}
    for r in unpack(BULK / "evaluator.json.gz").values():
        section, a, b = r["position"]
        occupancy[r["source"]][section][a:b] = bytes([1]) * (b-a)
    _, _, reserved = independent_inputs()
    for source, entries in reserved.items():
        for section, a, b in entries:
            assert not any(occupancy[source][section][a:b])
            occupancy[source][section][a:b] = bytes([1]) * (b-a)
    selected, training = {}, {}
    for source, book in books.items():
        selected[source] = []
        if source in ("EN", "FI"):
            training[source] = reserve((row for chapter in range(1, 17)
                                        for row in alternate_starts(chapter, book[chapter])), occupancy[source])
        if source == "KIVI":
            cut = 2 * sum(map(len, book.values())) // 3
            cursor, choices = 0, []
            for section, text in book.items():
                choices.extend(row for row in alternate_starts(section, text) if cursor + row[1] >= cut)
                cursor += len(text)
            stream("draw", source).shuffle(choices)
            selected[source] = reserve(choices, occupancy[source], EVAL_COUNT)
        else:
            sections = SECTIONS if source in ("EN", "FI") else range(1, len(book) + 1)
            for chapter in sections:
                choices = list(alternate_starts(chapter, book[chapter]))
                stream("draw", source, chapter).shuffle(choices)
                quota = (4 if chapter <= 6 else 3) if source == "TALES_EN" else ((8 if chapter <= 42 else 7)
                         if source in ("EN", "FI") else (4 if chapter <= 42 else 3))
                selected[source].extend(reserve(choices, occupancy[source], quota))
        assert len(selected[source]) == EVAL_COUNT
    return books, training, selected


def separate_key(window):
    first = [window.index(ch) for ch in window]
    rank = {offset: code for code, offset in enumerate(sorted(set(first)))}
    return bytes(rank[x] for x in first)


def recount_events(texts):
    counts = Counter()
    for width in range(2, 9):
        for text in texts:
            counts.update(separate_key(text[i:i+width]) for i in range(len(text)-width+1))
    return counts


def rational_probabilities(counts):
    denominators = Counter()
    for k, n in counts.items():
        denominators[k[:-1]] += n

    @lru_cache(maxsize=None)
    def event(key):
        history, current = key[:-1], key[-1]
        if len(history) == 1:
            prior = Fraction(1, 2)
        else:
            shortened = separate_key(key[1:])
            # Removing the sole occurrence of the first symbol merges its
            # old-class outcome and the new-class outcome in the shorter view.
            deleted = history[0] not in history[1:]
            collapsed = current == history[0] or current not in history
            prior = event(shortened) / (2 if deleted and collapsed else 1)
        return (counts[key] + 16 * prior) / (denominators[history] + 16)
    return event


def recount_pooled(rows):
    counts = tuple(Counter() for _ in SIZES)
    distinct = Counter()
    for body in rows:
        distinct[len(set(body))] += 1
        for family, reduced in zip(counts, replay_shape(body)):
            family.update(reduced)
    return counts, (distinct,)


def replay():
    began = time.monotonic()
    check_frozen()
    pre = read_json(DATA / "prepare.json")
    seal = read_json(DATA / "seal.json")
    for name, metadata in seal["inputs"].items():
        assert pin(DATA / f"{name}.json.gz") == metadata
    for name, metadata in seal["outputs"].items():
        assert pin(DATA / name) == metadata
    assert pre["primary_truth"] == pin(BULK / "evaluator.json.gz")
    assert pre["previous_enrollment"] == pin(PREVIOUS / "prepare.json")
    texts, pool, dev, test, scores, printed_counts = [
        unpack(DATA / f"{name}.json.gz")
        for name in ("texts", "pool_train", "dev", "test", "predictions", "counts")
    ]
    dev_positions = read_json(PREVIOUS / "prepare.json")["dev_roots"]
    cal = read_json(DATA / "calibration.json")
    books, training, selected = alternate_material()
    truth = {}
    error, verified_windows, verified_shuffles = 0.0, 0, 0
    score_cells, total_event_keys = 0, 0
    independent_alphabets = {
        source: {mode: "".join(sorted({ch for text in book.values() for ch in text
                                      if ch.isalpha() or mode == "spaced"}))
                 for mode in MODES}
        for source, book in books.items()
    }
    assert independent_alphabets == pre["alphabets"]
    local = {}
    for mode in MODES:
        local[mode] = []
        for i, source in enumerate(("EN", "FI")):
            all_text = [books[source][number] for number in range(1, 17)]
            assert all_text == texts[source]
            visible = all_text if mode == "spaced" else [s.replace(" ", "") for s in all_text]
            counts = recount_events(visible)
            assert [[key.hex(), n] for key, n in sorted(counts.items())] == printed_counts["local"][mode][i]
            total_event_keys += len(counts)
            event = rational_probabilities(counts)
            for history in {key[:-1] for key in counts}:
                assert sum(event(history + bytes([i])) for i in range(max(history) + 2)) == Fraction(1)
            local[mode].append(event)

    order = [(s, i) for s in SOURCE_BOOKS for i in range(EVAL_COUNT)]
    stream("tickets").shuffle(order)
    for mode, width in MENU:
        cell = cell_name(mode, width)
        logits_for_events = {}

        def local_score(body):
            english, finnish = local[mode]
            total = 0.0
            for i in range(1, len(body)):
                key = separate_key(body[max(0, i-7):i+1])
                if key not in logits_for_events:
                    logits_for_events[key] = math.log(finnish(key) / english(key))
                total += logits_for_events[key]
            return total

        baseline, counts_d = [], []
        for i, s in enumerate(("EN", "FI")):
            windows = [alt_crop(books[s][r], lo, hi, mode, width) for r, lo, hi in training[s]]
            assert windows == pool[s][cell]
            p, d = recount_pooled(windows)
            assert dump_counts(p) == printed_counts["baseline"][cell]["pooled"][i]
            assert dump_counts(d) == printed_counts["baseline"][cell]["distinct"][i]
            baseline.append(p)
            counts_d.append(d[0])
        dev_features, true_classes = [], []

        def pooled_margin(body):
            return independent_margin(densify(replay_shape(body)), baseline)

        for s in ("EN", "FI"):
            windows = [alt_crop(books[s][r], lo, hi, mode, width) for r, lo, hi in dev_positions[s]]
            assert windows == dev[s][cell]
            dev_features.extend((local_score(body), pooled_margin(body)) for body in windows)
            true_classes.extend([s == "FI"] * len(windows))
        fit = cal["fits"][cell]
        verify_calibration(dev_features, true_classes, fit)

        def join(local, pooled):
            return fit["beta"][0] + sum(w * (x - avg) / sd
                                       for w, x, avg, sd in zip(fit["beta"][1:], (local, pooled),
                                                               fit["center"], fit["spread"]))

        dev_margins = [join(a, b) for a, b in dev_features]
        lo = sorted(value for value, fi in zip(dev_margins, true_classes) if fi)[2]
        hi = sorted(value for value, fi in zip(dev_margins, true_classes) if not fi)[-3]
        if lo > hi:
            lo = hi = (lo + hi) / 2
        assert all(abs(a - b) < 1e-10 for a, b in zip((lo, hi), cal["thresholds"][cell]))

        def check(body, values, prune, natural_calls=None):
            nonlocal error, score_cells
            pooled = pooled_margin(body)
            local = local_score(body)
            k = len(set(body))
            terms = [Fraction(bank[k] + 1, sum(bank.values()) + width) for bank in counts_d]
            distinct = math.log(terms[1] / terms[0])
            combined = join(local, pooled)
            for i, (actual, expected) in enumerate(zip(values, (pooled, distinct, local, combined))):
                error = max(error, abs(actual-expected))
                assert abs(actual-expected) < 1e-9
                candidate = int(expected > 1e-12) - int(expected < -1e-12)
                assert candidate == int(actual > 1e-12) - int(actual < -1e-12)
                if natural_calls is not None:
                    assert candidate == natural_calls[i]
                score_cells += 1
            thresholds = cal["thresholds"][cell]
            assert prune == int(combined - thresholds[1] > 1e-12) - int(thresholds[0] - combined > 1e-12)

        for ticket, (source, index) in enumerate(order):
            name = str(ticket)
            section, lo_, hi_ = selected[source][index]
            body = alt_crop(books[source][section], lo_, hi_, mode, width)
            symbols = independent_alphabets[source][mode]
            labels = stream("names", source, index, mode, width).sample(range(1, 65), len(symbols))
            reverse = dict(zip(labels, symbols))
            marker, *positions = test[name][cell]
            assert marker == 0 and "".join(reverse[p] for p in positions) == body
            answer = truth.setdefault(name, dict(source=source, index=index,
                                                 position=[section, lo_, hi_], names={}))
            answer["names"][cell] = labels
            expected = scores[name][cell]
            check(body, expected["scores"], expected["prune"], expected["calls"])
            verified_windows += 1
            randomizer = stream("histogram", name, cell)
            assert len(expected["controls"]) == len(expected["prune_controls"]) == N_SHUFFLES
            for values, prune in zip(expected["controls"], expected["prune_controls"]):
                indices = list(range(width))
                randomizer.shuffle(indices)
                shuffled = "".join(body[i] for i in indices)
                assert Counter(body) == Counter(shuffled)
                check(shuffled, values, prune)
                verified_shuffles += 1
    bytes_ = json.dumps(truth, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")
    save(DATA / "replay.json", dict(
        utc=utc(), seconds=time.monotonic()-began, windows=verified_windows, histograms=verified_shuffles,
        compared_score_cells=score_cells, absolute_max_error=error, event_keys=total_event_keys,
        evaluator_payload_sha256=digest(bytes_), seal=pin(DATA / "seal.json"),
    ))


if __name__ == "__main__":
    replay()

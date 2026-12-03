"""W028: paired supplied-cut and hidden-cut calibration on public book windows."""

import hashlib
import itertools
import json
import math
import platform
import random
import re
import time
import unicodedata
from collections import Counter
from pathlib import Path
from statistics import median


ROOT = Path(__file__).resolve().parents[3]
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
WORDS = re.compile(r"[A-ZÅÄÖ]+")
ARMS = ("supplied", "hidden")
CLASSES = ("natural", "salad")
BOOKS = {
    "EN": ("data/reference_texts/kalevala_english_pg5186.txt", 280285186),
    "FI": ("data/reference_texts/kalevala_finnish_pg7000.txt", 280287000),
}
MIN_LETTERS = 98
MAX_LETTERS = 136
MAX_TOKEN = 20
WINDOWS = 100
CALIBRATION = 50
RETAIN = 40


def tokenize(text):
    return WORDS.findall(unicodedata.normalize("NFC", text).upper())


def read_book(path):
    data = path.read_bytes()
    lines = data.decode("utf-8-sig").splitlines()
    marker = r"^\*\*\* {} OF (?:THE|THIS) PROJECT GUTENBERG EBOOK\b"
    start, = (i for i, line in enumerate(lines) if re.match(marker.format("START"), line))
    end, = (i for i, line in enumerate(lines) if re.match(marker.format("END"), line))
    assert start < end
    return tokenize("\n".join(lines[start + 1:end])), hashlib.sha256(data).hexdigest()


def split_training(words):
    letters = sum(map(len, words))
    train_letters = 0
    for index, word in enumerate(words):
        if train_letters + len(word) > letters // 2:
            return index, train_letters, letters
        train_letters += len(word)
    raise ValueError("Book has no usable split")


def select_windows(words, start):
    windows = []
    skipped = Counter(long_words=0, long_letters=0, short_tail_words=0, short_tail_letters=0)
    cursor = start
    while cursor < len(words) and len(windows) < WINDOWS:
        if len(words[cursor]) > MAX_TOKEN:
            skipped["long_words"] += 1
            skipped["long_letters"] += len(words[cursor])
            cursor += 1
            continue

        target = MIN_LETTERS + (17 * len(windows)) % (MAX_LETTERS - MIN_LETTERS + 1)
        letters = 0
        candidates = []
        end = cursor
        while end < len(words):
            width = len(words[end])
            if width > MAX_TOKEN or letters + width > MAX_LETTERS:
                break
            letters += width
            end += 1
            if letters >= MIN_LETTERS:
                candidates.append((abs(letters - target), letters, end))

        if candidates:
            _, _, best_end = min(candidates)
            windows.append((cursor, best_end))
            cursor = best_end
        else:
            assert end > cursor and letters < MIN_LETTERS
            skipped["short_tail_words"] += end - cursor
            skipped["short_tail_letters"] += letters
            cursor = end

    if len(windows) != WINDOWS:
        raise ValueError(f"Only {len(windows)} eligible disjoint windows")
    return windows, dict(skipped)


class WordModel:
    def __init__(self, words):
        counts = Counter(words)
        chars = Counter(itertools.chain.from_iterable(words))
        word_total = len(words) + len(counts) + 1
        char_total = sum(chars.values()) + len(ALPHABET)
        self.known = {word: math.log((count + 1) / word_total) for word, count in counts.items()}
        self.letter_log = {letter: math.log((chars[letter] + 1) / char_total) for letter in ALPHABET}
        self.unknown_length_log = [
            math.log(1 / word_total) + math.log(0.2) + (width - 1) * math.log(0.8)
            for width in range(1, MAX_TOKEN + 1)
        ]

    def token_log(self, token):
        known = self.known.get(token)
        if known is not None:
            return known
        return self.unknown_length_log[len(token) - 1] + sum(self.letter_log[c] for c in token)

    def score(self, tokens):
        score = 0.0
        for token in tokens:
            score += self.token_log(token)
        return score

    def best_parse(self, text):
        scores = [0.0] + [-math.inf] * len(text)
        previous = [0] * (len(text) + 1)
        for end in range(1, len(text) + 1):
            for width in range(1, min(MAX_TOKEN, end) + 1):
                start = end - width
                score = scores[start] + self.token_log(text[start:end])
                if score > scores[end]:
                    scores[end] = score
                    previous[end] = start

        tokens = []
        end = len(text)
        while end:
            start = previous[end]
            tokens.append(text[start:end])
            end = start
        return scores[-1], tokens[::-1]


def cuts(tokens):
    return set(itertools.accumulate(map(len, tokens[:-1])))


def reading(model, score, tokens, letters):
    known = [token for token in tokens if token in model.known]
    return {
        "log_score_per_letter": score / letters,
        "tokens": len(tokens),
        "known_tokens": len(known),
        "known_letters": sum(map(len, known)),
    }


def score_window(model, tokens):
    text = "".join(tokens)
    fixed_score = model.score(tokens)
    hidden_score, hidden = model.best_parse(text)
    assert "".join(hidden) == text and hidden_score == model.score(hidden)
    assert hidden_score >= fixed_score
    return {
        "supplied": reading(model, fixed_score, tokens, len(text)),
        "hidden": reading(model, hidden_score, hidden, len(text)),
        "shared_cuts": len(cuts(tokens) & cuts(hidden)),
    }, hidden


def cutoff(scores):
    return sorted(scores, reverse=True)[RETAIN - 1]


def score_of(row, kind, arm):
    return row[kind][arm]["log_score_per_letter"]


def summarize_rows(rows, thresholds):
    summary = {"windows": len(rows), "letters": sum(row["letters"] for row in rows)}
    summary["length_range"] = [min(row["letters"] for row in rows), max(row["letters"] for row in rows)]
    pair_names = {
        (True, True): "both", (True, False): "supplied_only",
        (False, True): "hidden_only", (False, False): "neither",
    }
    for kind in CLASSES:
        block = summary[kind] = {}
        pairs = Counter({name: 0 for name in pair_names.values()})
        for row in rows:
            flags = tuple(row[kind][arm]["accepted"] for arm in ARMS)
            pairs[pair_names[flags]] += 1
        block["paired_acceptance"] = dict(pairs)
        block["median_hidden_gain"] = median(
            score_of(row, kind, "hidden") - score_of(row, kind, "supplied") for row in rows
        )
        for arm in ARMS:
            readings = [row[kind][arm] for row in rows]
            above = sum(item["log_score_per_letter"] > thresholds[arm] for item in readings)
            tied = sum(item["log_score_per_letter"] == thresholds[arm] for item in readings)
            block[arm] = {
                "accepted": above + tied,
                "above": above,
                "tied": tied,
                "below": len(rows) - above - tied,
                "tokens": sum(item["tokens"] for item in readings),
                "known_tokens": sum(item["known_tokens"] for item in readings),
                "known_letters": sum(item["known_letters"] for item in readings),
            }
        block["shared_cuts"] = sum(row[kind]["shared_cuts"] for row in rows)
        block["exact_cut_windows"] = sum(
            row[kind]["shared_cuts"] == row[kind]["supplied"]["tokens"] - 1
            == row[kind]["hidden"]["tokens"] - 1 for row in rows
        )
    return summary


def evaluate_book(source, seed):
    start_time = time.perf_counter()
    words, source_hash = read_book(ROOT / source)
    split, train_letters, total_letters = split_training(words)
    model = WordModel(words[:split])
    windows, skipped = select_windows(words, split)
    assert all(prev_end <= start for (_, prev_end), (start, _) in zip(windows, windows[1:]))
    rng = random.Random(seed)
    rows = []
    parses = []
    thresholds = {}
    for index, (start, end) in enumerate(windows, 1):
        if index == CALIBRATION + 1:
            thresholds = {arm: cutoff([score_of(row, "natural", arm) for row in rows]) for arm in ARMS}
        original = words[start:end]
        letters = list("".join(original))
        assert MIN_LETTERS <= len(letters) <= MAX_LETTERS and max(map(len, original)) <= MAX_TOKEN
        rng.shuffle(letters)
        bounds = [0, *itertools.accumulate(map(len, original))]
        shuffled = ["".join(letters[a:b]) for a, b in zip(bounds, bounds[1:])]
        assert Counter(letters) == Counter(itertools.chain.from_iterable(original))
        assert list(map(len, shuffled)) == list(map(len, original))
        natural, natural_hidden = score_window(model, original)
        salad, salad_hidden = score_window(model, shuffled)
        rows.append({
            "window": index, "token_start": start, "token_end_exclusive": end, "letters": len(letters),
            "natural": natural, "salad": salad,
        })
        parses.append({
            "natural": {"supplied": original, "hidden": natural_hidden},
            "salad": {"supplied": shuffled, "hidden": salad_hidden},
        })

    calibration = rows[:CALIBRATION]
    validation = rows[CALIBRATION:]
    for row in rows:
        for kind in CLASSES:
            for arm in ARMS:
                row[kind][arm]["accepted"] = score_of(row, kind, arm) >= thresholds[arm]

    valid_summary = summarize_rows(validation, thresholds)
    retained = valid_summary["natural"]["paired_acceptance"]
    false_accepts = valid_summary["salad"]["paired_acceptance"]
    retention_gap = retained["hidden_only"] - retained["supplied_only"]
    salad_gap = false_accepts["hidden_only"] - false_accepts["supplied_only"]
    selected = {
        "natural": min((row for row in validation if row["natural"]["hidden"]["accepted"]),
                       key=lambda row: (score_of(row, "natural", "hidden"), row["window"]),
                       default=None),
        "salad": min(validation, key=lambda row: (-score_of(row, "salad", "hidden"), row["window"])),
    }
    examples = {
        kind: {
            "window": row["window"],
            "arms": {arm: row[kind][arm] | {"text": " ".join(parses[row["window"] - 1][kind][arm])}
                     for arm in ARMS},
        } if row is not None else None
        for kind, row in selected.items()
    }
    summary = {
        "source": source, "source_sha256": source_hash, "seed": seed,
        "body_words": len(words), "body_letters": total_letters,
        "training_words": split, "training_letters": train_letters, "vocabulary": len(model.known),
        "skipped_before_last_selection": skipped,
        "thresholds": thresholds,
        "calibration": summarize_rows(calibration, thresholds), "validation": valid_summary,
        "validation_hidden_minus_supplied_natural_count": retention_gap,
        "validation_hidden_minus_supplied_salad_count": salad_gap,
        "comparable_retention": abs(retention_gap) <= 5,
        "inflation_bound_met": salad_gap >= 8,
        "salad_equals_natural": sum(item["natural"]["supplied"] == item["salad"]["supplied"] for item in parses),
        "selected_windows": {kind: row["window"] if row is not None else None for kind, row in selected.items()},
        "elapsed_seconds": time.perf_counter() - start_time,
    }
    return summary, rows, examples


def audit_controls():
    assert tokenize("a\u0308 Åö\nB-17c") == ["Ä", "ÅÖ", "B", "C"]
    model = WordModel(["A", "AB", "A"])
    assert math.isclose(math.exp(model.token_log("A")), 3 / 6)
    assert math.isclose(math.exp(model.token_log("B")), 1 / 6 * 0.2 * (2 / 33))
    assert cutoff([1.0] * 39 + [0.0] * 11) == 0.0
    examined = 0
    for width in range(1, 7):
        for chars in itertools.product("AB", repeat=width):
            text = "".join(chars)
            scores = []
            for mask in range(1 << (width - 1)):
                bounds = [0, *(i for i in range(1, width) if mask & (1 << (i - 1))), width]
                scores.append(sum(model.token_log(text[a:b]) for a, b in zip(bounds, bounds[1:])))
            best, parsed = model.best_parse(text)
            assert math.isclose(best, max(scores), abs_tol=1e-12)
            assert "".join(parsed) == text
            examined += 1
    _, bounded = WordModel(["A" * 21]).best_parse("A" * 21)
    assert all(1 <= len(token) <= 20 for token in bounded) and "".join(bounded) == "A" * 21
    return examined


def main():
    start_time = time.perf_counter()
    audited = audit_controls()
    result = {"python": platform.python_version(), "short_exhaustive_checks": audited,
              "summaries": {}, "windows": {}}
    examples = {}
    for language, (path, seed) in BOOKS.items():
        summary, rows, example = evaluate_book(path, seed)
        result["summaries"][language] = summary
        result["windows"][language] = rows
        examples[language] = example

    summaries = list(result["summaries"].values())
    if all(summary["comparable_retention"] for summary in summaries):
        meets_inflation = [summary["inflation_bound_met"] for summary in summaries]
        verdict = "SIGNAL" if all(meets_inflation) else "UNCLEAR" if any(meets_inflation) else "NOTHING"
    else:
        verdict = "UNCLEAR"
    result["verdict"] = verdict
    result["elapsed_seconds"] = time.perf_counter() - start_time
    compact = ROOT / "results/work/W028/paired_scores.json"
    compact.parent.mkdir(parents=True, exist_ok=True)
    compact.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"verdict": verdict, "elapsed_seconds": result["elapsed_seconds"],
                      "selected_examples": examples}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

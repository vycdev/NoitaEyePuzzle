"""Generate, score, and audit GUARD38 calibration using reserved prose only."""
from collections import Counter
import hashlib
import json
import math
import random
import subprocess
import sys

from gd1404_clock import GEN, OUT, ROOT, clock, load, pin, verify, write
from gd1404_guard import ALPHABET, CANDIDATES, PARAMETERS, REPAIR_PRIOR, features, np
from gd1404_sources import normalize

LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PREFIX = {385: (37, 38, 44, 38, 51, 46, 44, 45, 42),
          449: (43, 45, 51, 44, 59, 54, 52, 52, 49)}
FRAMINGS = {i: [[j < prefix for j in range(length)]
                for length, prefix in zip(LENGTHS, counts, strict=True)]
            for i, counts in PREFIX.items()}
SEED = 1_404_003_812
BASES_PER_BOOK_PER_FOLD = 96
NEGATIVE_SIZES = (21, 24, 31, 40, 50, 65, 90)
RETENTION = 0.90
PICK_ORDER = [
    "fewest false accepts among all 134 pools (zero required)",
    "most of the five 3/8 portfolio panel plants passing 98% and equivalence",
    "1398 en1 passing 98% and equivalence",
    "most total returns",
    "fewest fitted parameters",
    "declaration order",
]


def committed(path):
    rel = path.relative_to(ROOT)
    actual = subprocess.check_output(["git", "show", f"HEAD:{rel}"], cwd=ROOT, timeout=30)
    if hashlib.sha256(actual).hexdigest() != pin(path)["sha256"]:
        raise ValueError(f"Freeze requires a Git commit: {rel}")
    return subprocess.check_output(["git", "log", "-1", "--format=%H", "--", rel],
                                   cwd=ROOT, text=True, timeout=30).strip()


def proposal():
    sources = OUT / "CALIBRATION_SOURCES.json"
    masks = GEN / "difference_masks.json"
    files = ["gd1404_clock.py", "gd1404_guard.py", "gd1404_calibrate.py", "gd1404_sources.py"]
    write(OUT / "GUARD_DESIGNS.json", dict(
        candidates=list(CANDIDATES), parameters=PARAMETERS, quality_higher_is_better=True,
        features=dict(four_gram="Mean frozen order-four log probability over hidden columns",
                      worst_message="Minimum of nine per-message hidden order-four means",
                      repair_burden="Negative sum of posterior single-letter corruption probabilities. "
                                    "Use order-five likelihood of a uniform substitution versus the "
                                    "observed letter and prior probability 0.02."),
        source_roster=pin(sources), masks=pin(masks), seed=SEED, lengths=LENGTHS, prefixes=PREFIX,
        positive_recipe="Exact, uniform 1 to 20 random hidden substitutions, and transfer of "
                        "a randomly trimmed directed-class mask of 1 to 20 hidden changes.",
        negative_recipe="Uniform random-position hidden substitutions at seven sizes and "
                        "directed-class mask transfer sampled uniformly by available size.",
        replacements="Draw one replacement code per directed mask class, weighted by the "
                     "fresh text histogram plus one, excluding original codes at every position "
                     "in that group. Random-position corruption draws uniformly among the other 26 codes.",
        corpus_splits="Each book supplies 96 nine-message draws per fold. Fit uses the normalized "
                      "5–45% range, check uses 55–95%. Passages may recur within a fold.",
        framing="Cycle evenly between 385 and 449 known prefix characters.",
        calibration_cutoff="Per language, if feasible, choose least restrictive cutoff "
                           "with zero fit negatives. Otherwise minimize accepted fit negatives "
                           "with at least 90% fit positives retained, then maximize fit positive "
                           "retention among tied cutoffs. Drop a guard retaining less than "
                           "90% of check positives across languages.",
        negative_random_sizes=NEGATIVE_SIZES, bases_per_book_per_fold=BASES_PER_BOOK_PER_FOLD,
        repair_prior=REPAIR_PRIOR, minimum_positive_retention=RETENTION, pick_order=PICK_ORDER,
        implementation=[pin(ROOT / "scripts" / f) for f in files],
        model_pins=[pin(ROOT / f"generated/rb1388/{stem}_{language}.bin")
                    for language in ("en", "fi") for stem in ("lm", "S")],
        **clock("Guard design checkpoint before calibration scoring", 1)))


def draw_text(normalized, rng, fold):
    low, high = {"fit": (5, 45), "check": (55, 95)}[fold]
    first, last = (len(normalized) * b // 100 for b in (low, high))
    draws = []
    for length in LENGTHS:
        while True:
            offset = rng.randrange(first, last - length + 1)
            if all(offset + length <= lo or offset >= hi for lo, hi in draws):
                draws.append((offset, offset + length))
                break
    chars = "".join(normalized[lo:hi] for lo, hi in draws)
    alphabet = "abcdefghijklmnopqrstuvwxyz "
    return np.fromiter((alphabet.index(char) for char in chars), dtype=np.uint8)


def random_change(base, rng, hidden, count):
    changed = base.copy()
    for pos in rng.sample(hidden, count):
        old = int(base[pos])
        new = rng.randrange(ALPHABET - 1)
        changed[pos] = new + (new >= old)
    return changed


def class_change(base, rng, groups):
    changed = base.copy()
    weights = np.bincount(base, minlength=ALPHABET) + 1
    for group in groups:
        excluded = set(base[group])
        choices = [code for code in range(ALPHABET) if code not in excluded]
        changed[group] = rng.choices(choices, weights=weights[choices], k=1)[0]
    return changed


def trim_mask(rng, mask, distance):
    chosen = set(rng.sample([pos for group in mask for pos in group], distance))
    return [subset for group in mask if (subset := [pos for pos in group if pos in chosen])]


def generate_and_score():
    path = OUT / "GUARD_DESIGNS.json"
    commit = committed(path)
    freeze = load(path)
    assert freeze["candidates"] == list(CANDIDATES)
    for spec in freeze["implementation"] + freeze["model_pins"]:
        verify(spec)
    masks = load(verify(freeze["masks"]))
    sources = load(verify(freeze["source_roster"]))
    hidden = {n: [i for i, known in enumerate(k for row in knowns for k in row) if not known]
              for n, knowns in FRAMINGS.items()}
    masks_by_size = {}
    for framing, positions in hidden.items():
        mask_sets = {}
        allowed = set(positions)
        for mask in masks:
            flat = [pos for group in mask for pos in group]
            if allowed.issuperset(flat):
                mask_sets.setdefault(len(flat), []).append(mask)
        masks_by_size[framing] = mask_sets
    rows = []
    for book_index, book in enumerate(sources["books"]):
        normalized = normalize(verify(book["body"]).read_text())
        assert hashlib.sha256(normalized.encode()).hexdigest() == book["normalized_sha256"]
        for fold_index, fold in enumerate(("fit", "check")):
            clock(f"Calibration {book['id']} {fold}", 1)
            rng = random.Random(SEED + 10 * book_index + fold_index)
            for i in range(BASES_PER_BOOK_PER_FOLD):
                frame = (385, 449)[i % 2]
                base = draw_text(normalized, rng, fold)
                bank = masks_by_size[frame]
                size = sorted(bank)[(i // 2) % len(bank)]
                mask = rng.choice(bank[size])
                small_random = 1 + (i // 2) % 20
                small_class = 1 + ((i // 2) * 7) % 20
                large_random = NEGATIVE_SIZES[(i // 2) % len(NEGATIVE_SIZES)]
                examples = (
                    ("exact", 0, base),
                    ("small_random", small_random, random_change(base, rng, hidden[frame], small_random)),
                    ("small_class", small_class, class_change(base, rng, trim_mask(rng, mask, small_class))),
                    ("negative_random", large_random, random_change(base, rng, hidden[frame], large_random)),
                    ("negative_class", size, class_change(base, rng, mask)),
                )
                for kind, distance, text in examples:
                    assert np.count_nonzero(base != text) == distance
                    quality = features(text, FRAMINGS[frame], book["language"])
                    rows.append(dict(book=book["id"], fold=fold, language=book["language"], frame=frame,
                                     draw=i, kind=kind, distance=distance, quality=quality,
                                     text_sha256=hashlib.sha256(text.tobytes()).hexdigest()))
    assert len({r["text_sha256"] for r in rows}) == len(rows)
    write(GEN / "calibration_scores.json", rows)
    write(OUT / "CALIBRATION_DATA.json", dict(
        scores=pin(GEN / "calibration_scores.json"), design_commit=commit, rows=len(rows),
        available_class_masks={frame: {size: len(rows) for size, rows in bank.items()}
                               for frame, bank in masks_by_size.items()},
        distance_counts={kind: dict(Counter(row["distance"] for row in rows if row["kind"] == kind))
                         for kind in sorted({row["kind"] for row in rows})},
        **clock("Calibration scoring checkpoint", 1)))


def fit_cutoff(rows, name):
    positive = sorted(row["quality"][name] for row in rows if row["distance"] <= 20)
    negative = sorted(row["quality"][name] for row in rows if row["distance"] > 20)
    zero = math.nextafter(negative[-1], math.inf)
    max_cutoff = positive[len(positive) - math.ceil(RETENTION * len(positive))]
    if zero <= max_cutoff:
        return zero
    last_rejected = max((score for score in negative if score < max_cutoff), default=None)
    return math.nextafter(last_rejected, math.inf) if last_rejected is not None else min(
        positive[0], negative[0])


def fit():
    data = load(OUT / "CALIBRATION_DATA.json")
    rows = load(verify(data["scores"]))
    fits = [row for row in rows if row["fold"] == "fit"]
    thresholds = {name: {lang: fit_cutoff([r for r in fits if r["language"] == lang], name)
                         for lang in ("en", "fi")} for name in CANDIDATES}
    write(OUT / "GUARD_THRESHOLDS.json", dict(
        cutoffs=thresholds, parameter_counts=PARAMETERS, pick_order=PICK_ORDER,
        design=pin(OUT / "GUARD_DESIGNS.json"), inputs=pin(OUT / "CALIBRATION_DATA.json"),
        **clock("Threshold freeze before check and saved scoring", 1)))


def acceptance(rows, name, cutoffs):
    counts = {}
    for row in rows:
        kind = row["kind"]
        count = counts.setdefault(kind, {"accepted": 0, "total": 0})
        count["total"] += 1
        count["accepted"] += row["quality"][name] >= cutoffs[row["language"]]
    counts["positive"] = {k: sum(v[k] for name, v in counts.items() if not name.startswith("negative"))
                          for k in ("total", "accepted")}
    counts["negative"] = {k: sum(counts[name][k] for name in ("negative_class", "negative_random"))
                          for k in ("total", "accepted")}
    return counts


def controls():
    path = OUT / "GUARD_THRESHOLDS.json"
    commit = committed(path)
    rows = load(verify(load(OUT / "CALIBRATION_DATA.json")["scores"]))
    thresholds = load(path)["cutoffs"]
    counts = {}
    for name, cutoffs in thresholds.items():
        report = {}
        for fold in ("fit", "check"):
            report[fold] = {}
            for language in ("all", "en", "fi"):
                part = [row for row in rows if row["fold"] == fold
                        and language in ("all", row["language"])]
                report[fold][language] = acceptance(part, name, cutoffs)
        positive = report["check"]["all"]["positive"]
        report["advance"] = positive["accepted"] >= math.ceil(RETENTION * positive["total"])
        counts[name] = report
    write(OUT / "STAGE1.json", dict(
        status="PASS", threshold_commit=commit, results=counts,
        advance=[name for name in CANDIDATES if counts[name]["advance"]],
        **clock("Stage 1 checkpoint", 1)))


if __name__ == "__main__":
    {"propose": proposal, "score": generate_and_score, "fit": fit, "controls": controls}[sys.argv[1]]()

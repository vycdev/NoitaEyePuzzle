"""Frozen W268 source and calibration experiment on local public books."""

import math
import random
import re
import subprocess
import sys
import time
from collections import defaultdict
from statistics import mean
from pathlib import Path

from metrics import LOG2, comparison, fit, logits, minimum_cllr, quantiles, softplus


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W089"))
from decoys import (LanguageModel, WindowDraws, book_runes, file_hash, read_json,
                    tokenize, write_json)


HERE = Path(__file__).resolve().parent
RESULTS = ROOT / "results/work/W268"
TALES = "data/raw/gutenberg_45046_finnish.txt"
BOOKS = {"epic_en": "EN", "epic_fi": "FI", "tales_fi": "FI"}
FINS = ("epic_fi", "tales_fi")
ARMS = ("word", "char")
SPLITS = ("train", "cal", "eval")
WORD = re.compile(r"[A-ZÅÄÖ]+")
WIDTH = 1027
N_WINDOWS = 24
N_BOOT = 10_000


def rng(*parts):
    return random.Random(":".join(map(str, (20261204268,) + parts)))


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def read_tales():
    path = ROOT / TALES
    entry, = (row for row in read_json(ROOT / "data/raw/manifest.json")["sources"]
              if row["file"] == path.name)
    digest = file_hash(path)
    assert digest == entry["sha256"] and path.stat().st_size == entry["bytes"]
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    footer = next(i for i, line in enumerate(lines) if line.startswith("End of Project Gutenberg's "))
    headings = [i for i, line in enumerate(lines[:footer]) if re.fullmatch(r"[0-9]+\.", line)]
    assert [int(lines[i][:-1]) for i in headings] == list(range(1, 51))
    stories = []
    for start, end in zip(headings, headings[1:] + [footer]):
        title = next(i for i in range(start + 1, end) if lines[i].strip())
        after_title = next(i for i in range(title + 1, end) if not lines[i].strip())
        stories.append(" ".join(tokenize("\n".join(lines[after_title:end]))))
    assert all(stories)
    return stories, digest


def split_chapters(chapters):
    size = sum(map(len, chapters))
    cuts = (0, size // 3, 2 * size // 3, size)
    intervals = dict(zip(SPLITS, zip(cuts, cuts[1:])))
    output = {split: [] for split in SPLITS}
    cursor = 0
    for number, chapter in enumerate(chapters, start=1):
        for split, (lower, upper) in intervals.items():
            a, b = max(0, lower - cursor), min(len(chapter), upper - cursor)
            if a < b:
                output[split].append((number, a, chapter[a:b]))
        cursor += len(chapter)
    for split, (lower, upper) in intervals.items():
        assert sum(len(piece) for _, _, piece in output[split]) == upper - lower
    return output


def load_books():
    sources = {}
    for source, language in BOOKS.items():
        chapters, digest = read_tales() if source == "tales_fi" else book_runes(language)
        sources[source] = dict(digest=digest, splits=split_chapters(chapters))
    return sources


def train_models(sources):
    return {
        language: LanguageModel([piece for _, _, piece in sources[source]["splits"]["train"]], 3)
        for source, language in (("epic_en", "EN"), ("epic_fi", "FI"))
    }


def draw_windows(sources, stage, used=None, count=N_WINDOWS):
    out = {}
    for source, book in sources.items():
        out[source] = {}
        for split in ("cal", "eval"):
            parts = book["splits"][split]
            booked = []
            if used is not None:
                components = {number: (i, start) for i, (number, start, _) in enumerate(parts)}
                for row in used[source][split]:
                    section, offset, width = row["position"]
                    index, start = components[section]
                    booked.append((index, offset - start, width))
            draws = WindowDraws([piece for _, _, piece in parts], occupied=booked)
            stream = rng(stage, source, split, "window")
            rows = []
            for i in range(count):
                text, (section, offset, width) = draws.draw(WIDTH, stream)
                number, origin, _ = parts[section]
                rows.append((i, (number, origin + offset, width), text))
            out[source][split] = rows
    return out


def permute(text, arm, stream):
    if arm == "word":
        words = WORD.findall(text)
        internal = words[1:-1]
        stream.shuffle(internal)
        words[1:-1] = internal
        pieces = iter(words)
        return WORD.sub(lambda _: next(pieces), text)
    if arm == "char":
        chars = list(text.replace(" ", ""))
        stream.shuffle(chars)
        pieces = iter(chars)
        return "".join(" " if ch == " " else next(pieces) for ch in text)
    raise ValueError(arm)


def score_text(model, text):
    return model.score(text) / (len(text) - 2)


def edit_count(left, right):
    assert len(left) == len(right)
    return sum(a != b for a, b in zip(left, right))


def score_primary(windows, models):
    out = {}
    for source, splits in windows.items():
        model = models[BOOKS[source]]
        out[source] = {}
        for split, rows in splits.items():
            output = []
            for index, position, text in rows:
                contrasts = {arm: permute(text, arm, rng("primary", source, split, index, arm))
                             for arm in ARMS}
                output.append(dict(position=position, clean=score_text(model, text),
                                   decoys={arm: score_text(model, val) for arm, val in contrasts.items()},
                                   edits={arm: edit_count(text, val) for arm, val in contrasts.items()}))
            out[source][split] = output
    return out


def vectors(rows, arm):
    return [row["clean"] for row in rows], [row["decoys"][arm] for row in rows]


def primary_summary(scores):
    out = {}
    for source, rows in scores.items():
        out[source] = {}
        for arm in ARMS:
            dev = vectors(rows["cal"], arm)
            target, decoy = vectors(rows["eval"], arm)
            model = fit(*dev)
            stats = comparison(target, decoy, model)
            stats["sign_adjusted"] = min(1.0, 6 * stats["sign_one_sided"])
            out[source][arm] = dict(fit=model, clean_mean=mean(target), decoy_mean=mean(decoy), **stats)
    clean_difference = out["epic_fi"]["word"]["clean_mean"] - out["tales_fi"]["word"]["clean_mean"]
    for source in FINS:
        for arm in ARMS:
            cell = out[source][arm]
            cell["spread"] = abs(clean_difference) - abs(cell["gap"])
    return out, clean_difference


def bootstrap_primary(scores, summary):
    stream = rng("primary", "bootstrap")
    contents = {}
    boot = {source: {arm: defaultdict(list) for arm in ARMS} for source in BOOKS}
    for source, arms in summary.items():
        contents[source] = {}
        for arm, stats in arms.items():
            target, decoy = vectors(scores[source]["eval"], arm)
            identity, logistic = (
                [
                    (softplus(-t) + softplus(d)) / (2 * LOG2)
                    for t, d in zip(logits(target, stats["fit"], method), logits(decoy, stats["fit"], method))
                ]
                for method in ("identity", "logistic")
            )
            contents[source][arm] = (target, decoy, identity, logistic)

    shifts = []
    for _ in range(N_BOOT):
        clean_means, cell_gaps = {}, {}
        for source in BOOKS:
            indices = [stream.randrange(N_WINDOWS) for _ in range(N_WINDOWS)]
            for arm, cell in contents[source].items():
                target, decoy, identity, logistic = ([values[i] for i in indices] for values in cell)
                clean_mean = math.fsum(target) / N_WINDOWS
                gap = math.fsum(t - d for t, d in zip(target, decoy)) / N_WINDOWS
                ident = math.fsum(identity) / N_WINDOWS
                calibrated = math.fsum(logistic) / N_WINDOWS
                bound = minimum_cllr(target, decoy)
                boot[source][arm]["gap"].append(gap)
                boot[source][arm]["gain"].append(ident - calibrated)
                boot[source][arm]["identity"].append(ident)
                boot[source][arm]["logistic"].append(calibrated)
                boot[source][arm]["minimum"].append(bound)
                clean_means[source] = clean_mean
                cell_gaps[source, arm] = gap
        shift = clean_means["epic_fi"] - clean_means["tales_fi"]
        shifts.append(shift)
        for source in FINS:
            for arm in ARMS:
                boot[source][arm]["spread"].append(abs(shift) - abs(cell_gaps[source, arm]))

    for source, arms in summary.items():
        for arm, cell in arms.items():
            cell["intervals"] = {}
            for name, draws in boot[source][arm].items():
                cell["intervals"][name] = dict(zip(("lower95", "upper95", "lower995"),
                                                   quantiles(draws, (0.025, 0.975, 0.005))))
            cell["calibration_hit"] = cell["ordered"] and min(cell["gain"], cell["intervals"]["gain"]["lower995"]) >= 0.10
            if source in FINS:
                cell["spread_hit"] = min(cell["spread"], cell["intervals"]["spread"]["lower995"]) >= 0
    return quantiles(shifts, (0.025, 0.975))


def main():
    started = utc()
    clock = time.perf_counter()
    sources = load_books()
    models = train_models(sources)
    scores = score_primary(draw_windows(sources, "primary"), models)
    summary, difference = primary_summary(scores)
    shift_interval = bootstrap_primary(scores, summary)
    qualifications = {
        "english_calibration": all(summary["epic_en"][arm]["calibration_hit"] for arm in ARMS),
        "finnish_calibration": {arm: all(summary[source][arm]["calibration_hit"] for source in FINS) for arm in ARMS},
        "finnish_spread": {arm: all(summary[source][arm]["spread_hit"] for source in FINS) for arm in ARMS},
    }
    write_json(RESULTS / "primary.json", dict(
        start=started, end=utc(), wall_seconds=time.perf_counter() - clock,
        sources={source: dict(sha256=book["digest"], segments={split: [
            (number, offset, len(text)) for number, offset, text in segments
        ] for split, segments in book["splits"].items()}) for source, book in sources.items()},
        train_terms={language: sum(model.joint.values()) for language, model in models.items()},
        code_sha256={path.name: file_hash(path) for path in (
            HERE / "experiment.py", HERE / "metrics.py", ROOT / "scripts/work/W089/decoys.py",
            ROOT / "scripts/work/W028/hidden_cuts.py",
        )},
        scores=scores, summary=summary, clean_difference=difference, clean_difference_interval=shift_interval,
        qualifications=qualifications,
    ))
    print(qualifications)


if __name__ == "__main__":
    main()

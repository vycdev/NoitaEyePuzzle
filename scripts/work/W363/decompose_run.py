"""Prepare and score fresh common-namespace controls for Follow-up 2."""

from collections import Counter
from pathlib import Path
import random
import sys
import time

from corpus import (
    CELLS, MODES, SOURCES, SECTIONS, crop, greedy, inventory, load_books, read_json, starts,
)
from decompose import METHODS, calibrate, coefficients, combined, histogram, parameters, raw_scores
from model import distinct_counts, margin, predict
from run import BULK, NOTE, classifiers, cell_name, pack, pin, save, unpack, utc


DATA = BULK / "decomposition"
HERE = Path(__file__).resolve().parent
REPLICATES = 8
EVAL_COUNT = 192
DEV_SECTIONS = range(17, 26)
DEV_PER_SECTION = 12


def stream(*items):
    return random.Random(":".join(map(str, ("20261205:W363:decomposition",) + items)))


def freeze():
    DATA.mkdir()
    with (DATA / "protocol.md").open("xb") as file:
        file.write(NOTE.read_bytes())
    scripts = ("corpus.py", "model.py", "run.py", "evaluate.py", "decompose.py", "decompose_run.py",
               "decompose_replay.py", "decompose_eval.py")
    save(DATA / "freeze.json", dict(utc=utc(), protocol=pin(DATA / "protocol.md"),
                                    code={name: pin(HERE / name) for name in scripts}))


def check_frozen():
    frozen = read_json(DATA / "freeze.json")
    assert frozen["protocol"] == pin(DATA / "protocol.md")
    for name, metadata in frozen["code"].items():
        assert metadata == pin(HERE / name)
    return frozen


def reserve_fresh(candidates, exclusions, count):
    eligible = (row for row in candidates
                if all(row[2] <= lo or hi <= row[1] for lo, hi in exclusions.get(row[0], ())))
    return greedy(eligible, count)


def draw(book, source, prior):
    dev, test = [], []
    if source != "KIVI":
        for section in DEV_SECTIONS:
            candidates = [(section, lo, hi) for lo, hi in starts(book[section])]
            stream("dev", source, section).shuffle(candidates)
            dev.extend(reserve_fresh(candidates, prior, DEV_PER_SECTION))
        for section in SECTIONS:
            candidates = [(section, lo, hi) for lo, hi in starts(book[section])]
            stream("test", source, section).shuffle(candidates)
            test.extend(reserve_fresh(candidates, prior, 8 if section <= 42 else 7))
    else:
        cut = 2 * sum(map(len, book.values())) // 3
        cursor, candidates = 0, []
        for section, text in book.items():
            candidates.extend((section, lo, hi) for lo, hi in starts(text) if cursor + lo >= cut)
            cursor += len(text)
        stream("test", source).shuffle(candidates)
        test = reserve_fresh(candidates, prior, EVAL_COUNT)
    assert len(test) == EVAL_COUNT
    return dev, test


def make_order():
    indices = [(source, i) for source in SOURCES for i in range(EVAL_COUNT)]
    stream("tickets").shuffle(indices)
    return indices


def map_names(body, alphabet, source, index, mode, width):
    name_map = stream("names", source, index, mode, width).sample(range(1, 65), len(alphabet))
    mapping = dict(zip(alphabet, name_map))
    return [0] + [mapping[ch] for ch in body], name_map


def prepare():
    began = time.monotonic()
    check_frozen()
    books, pins = load_books()
    earlier = unpack(BULK / "evaluator.json.gz")
    previous = {source: {} for source in SOURCES}
    for row in earlier.values():
        section, lo, hi = row["position"]
        previous[row["source"]].setdefault(section, []).append((lo, hi))
    splits = {source: draw(books[source], source, previous[source]) for source in SOURCES}
    alpha = {source: {mode: inventory(books[source], mode) for mode in MODES}
             for source in SOURCES}
    dev, test, evaluator = {}, {}, {}
    for mode, width in CELLS:
        key = cell_name(mode, width)
        dev[key] = {source: [crop(books[source][section], lo, hi, mode, width)
                             for section, lo, hi in splits[source][0]]
                    for source in ("EN", "FI")}
    for ticket, (source, index) in enumerate(make_order()):
        tag = str(ticket)
        section, lo, hi = splits[source][1][index]
        test[tag] = {}
        namings = {}
        for mode, width in CELLS:
            key = cell_name(mode, width)
            text = crop(books[source][section], lo, hi, mode, width)
            test[tag][key], namings[key] = map_names(text, alpha[source][mode], source, index, mode, width)
        evaluator[tag] = dict(source=source, index=index, position=[section, lo, hi], names=namings)
    frequency = {mode: parameters(books, mode) for mode in MODES}
    for name, record in (("dev", dev), ("test", test), ("evaluator", evaluator), ("frequencies", frequency)):
        pack(DATA / f"{name}.json.gz", record)
    save(DATA / "prepare.json", dict(
        utc=utc(), seconds=time.monotonic() - began, sources=pins, alpha=alpha,
        primary_evaluator=pin(BULK / "evaluator.json.gz"),
        dev_roots={source: row[0] for source, row in splits.items()},
        test_chapters={source: dict(Counter(row[0] for row in roots[1])) for source, roots in splits.items()},
        digests={name: pin(DATA / f"{name}.json.gz") for name in ("dev", "test", "evaluator", "frequencies")},
    ))


def score():
    began = time.monotonic()
    check_frozen()
    stages = read_json(DATA / "prepare.json")
    items = ("dev", "test", "frequencies")
    for name in items:
        assert stages["digests"][name] == pin(DATA / f"{name}.json.gz")
    dev, test, freq = [unpack(DATA / f"{name}.json.gz") for name in items]
    primary = unpack(BULK / "train.json.gz")
    models, counts, _ = classifiers(primary)
    freq = {mode: tuple(map(tuple, bank)) for mode, bank in freq.items()}
    coefs, calibration = {}, {}
    for mode, width in CELLS:
        key = cell_name(mode, width)
        beta = coefficients(counts[key]["repeat"])
        coefs[key] = beta
        data = [[], []]
        for source in ("EN", "FI"):
            for body in dev[key][source]:
                _, hist, conditional = raw_scores(body, beta, freq[mode])
                data[0].append((hist, conditional))
                data[1].append(int(source == "FI"))
        calibration[key] = calibrate(*data)
    predictions = {}
    for ticket, cells in test.items():
        predictions[ticket] = {}
        for mode, width in CELLS:
            key = cell_name(mode, width)
            frame, *body = cells[key]
            assert frame == 0 and all(0 < ch <= 64 for ch in body)
            beta = coefs[key]
            repeat, hist, ordered = raw_scores(body, beta, freq[mode])
            distinct = margin(models[key]["distinct"], distinct_counts(body))
            joined = combined(hist, ordered, calibration[key])
            scores = [repeat, distinct, hist, ordered, joined]
            shuffle_rng = stream("histogram", ticket, key)
            controls = []
            for _ in range(REPLICATES):
                shuffled = body.copy()
                shuffle_rng.shuffle(shuffled)
                assert histogram(shuffled) == histogram(body)
                raw, hist_control, order_control = raw_scores(shuffled, beta, freq[mode])
                assert hist_control == hist
                assert margin(models[key]["distinct"], distinct_counts(shuffled)) == distinct
                controls.append([raw, distinct, hist_control, order_control,
                                 combined(hist_control, order_control, calibration[key])])
            predictions[ticket][key] = {
                "scores": dict(zip(METHODS, scores)),
                "calls": dict(zip(METHODS, map(predict, scores))),
                "controls": controls,
            }
    pack(DATA / "predictions.json.gz", predictions)
    save(DATA / "calibration.json", calibration)
    save(DATA / "seal.json", dict(utc=utc(), seconds=time.monotonic() - began,
                                 inputs={name: stages["digests"][name] for name in items},
                                 predictions=pin(DATA / "predictions.json.gz"),
                                 calibration=pin(DATA / "calibration.json")))


if __name__ == "__main__":
    {"freeze": freeze, "prepare": prepare, "score": score}[sys.argv[1]]()

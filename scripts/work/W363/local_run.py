"""Fresh packet generation and sealed local-equality predictions."""

from collections import Counter
import random
from pathlib import Path
import sys
import time

from corpus import CELLS, MODES, SECTIONS, SOURCES, crop, inventory, load_books, read_json, starts, train_roots
from decompose import calibrate, combined
from decompose_run import DATA as PREVIOUS, EVAL_COUNT, draw as previous_draw, reserve_fresh
from local_corpus import load_tales
from local_shape import LocalModel, local_log_table, score_baseline, score_local, train_baseline, train_local
from model import predict
from run import BULK, NOTE, cell_name, export, pack, pin, save, unpack, utc


DATA = BULK / "local"
HERE = Path(__file__).resolve().parent
WIDTHS = (10, 20, 24, 50)
MENU = tuple((mode, width) for mode in MODES for width in WIDTHS)
METHODS = ("pooled", "distinct", "local", "combined")
SOURCE_BOOKS = SOURCES + ("TALES_EN", "TALES_FI")
N_SHUFFLES = 8


def stream(*items):
    return random.Random(":".join(map(str, ("20261205:W363:local",) + items)))


def freeze():
    DATA.mkdir()
    with (DATA / "protocol.md").open("xb") as file:
        file.write(NOTE.read_bytes())
    files = ("corpus.py", "model.py", "run.py", "replay.py", "evaluate.py", "decompose.py",
             "decompose_run.py", "decompose_replay.py", "local_shape.py", "local_corpus.py",
             "local_run.py", "local_replay.py", "local_eval.py")
    save(DATA / "freeze.json", dict(utc=utc(), protocol=pin(DATA / "protocol.md"),
                                    code={name: pin(HERE / name) for name in files}))


def check_frozen():
    frozen = read_json(DATA / "freeze.json")
    assert frozen["protocol"] == pin(DATA / "protocol.md")
    for name, metadata in frozen["code"].items():
        assert metadata == pin(HERE / name)
    return frozen


def local_roots(source, book, prior):
    if source == "KIVI":
        cut = 2 * sum(map(len, book.values())) // 3
        cursor, candidates = 0, []
        for section, text in book.items():
            candidates.extend((section, lo, hi) for lo, hi in starts(text) if cursor + lo >= cut)
            cursor += len(text)
        stream("draw", source).shuffle(candidates)
        return reserve_fresh(candidates, prior, EVAL_COUNT)
    if source in ("EN", "FI"):
        quotas = {s: 8 if s <= 42 else 7 for s in SECTIONS}
    elif source == "TALES_EN":
        quotas = {s: 4 if s <= 6 else 3 for s in book}
    else:
        quotas = {s: 4 if s <= 42 else 3 for s in book}
    roots = []
    for section, quota in quotas.items():
        candidates = [(section, lo, hi) for lo, hi in starts(book[section])]
        stream("draw", source, section).shuffle(candidates)
        roots.extend(reserve_fresh(candidates, prior, quota))
    assert len(roots) == EVAL_COUNT
    return roots


def training_texts(book):
    return [book[i] for i in range(1, 17)]


def prepare():
    began = time.monotonic()
    check_frozen()
    books, pins = load_books()
    prose, prose_pins = load_tales()
    books.update(prose)
    pins.update(prose_pins)
    priors = {name: {} for name in SOURCE_BOOKS}
    primary_path = BULK / "evaluator.json.gz"
    dev_input = PREVIOUS / "prepare.json"
    for ticket in unpack(primary_path).values():
        section, lo, hi = ticket["position"]
        priors[ticket["source"]].setdefault(section, []).append((lo, hi))
    earlier = read_json(dev_input)
    for source in SOURCES:
        _, reserved = previous_draw(books[source], source, priors[source])
        assert dict(Counter(str(row[0]) for row in reserved)) == earlier["test_chapters"][source]
        for section, lo, hi in reserved:
            priors[source].setdefault(section, []).append((lo, hi))
    positions = {source: local_roots(source, books[source], priors[source]) for source in SOURCE_BOOKS}
    vocabularies = {source: {mode: inventory(books[source], mode) for mode in MODES}
                    for source in SOURCE_BOOKS}
    training = {source: training_texts(books[source]) for source in ("EN", "FI")}
    dev_positions = read_json(dev_input)["dev_roots"]
    training_roots = {source: train_roots(books[source]) for source in training}
    known_batches = {
        source: {cell_name(mode, width): [crop(books[source][section], lo, hi, mode, width)
                                          for section, lo, hi in training_roots[source]]
                 for mode, width in MENU}
        for source in training
    }
    dev_batches = {
        source: {cell_name(mode, width): [crop(books[source][section], lo, hi, mode, width)
                                          for section, lo, hi in dev_positions[source]]
                 for mode, width in MENU}
        for source in training
    }
    draws = [(source, i) for source in SOURCE_BOOKS for i in range(EVAL_COUNT)]
    stream("tickets").shuffle(draws)
    test, evaluator = {}, {}
    for ticket, (source, index) in enumerate(draws):
        tag = str(ticket)
        section, lo, hi = positions[source][index]
        test[tag], namings = {}, {}
        for mode, width in MENU:
            key = cell_name(mode, width)
            body = crop(books[source][section], lo, hi, mode, width)
            alphabet = vocabularies[source][mode]
            keys = stream("names", source, index, mode, width).sample(range(1, 65), len(alphabet))
            mapping = dict(zip(alphabet, keys))
            test[tag][key] = [0] + [mapping[ch] for ch in body]
            namings[key] = keys
        evaluator[tag] = dict(source=source, index=index, position=[section, lo, hi], names=namings)
    payloads = (("texts", training), ("pool_train", known_batches), ("dev", dev_batches),
                ("test", test), ("evaluator", evaluator))
    for name, data in payloads:
        pack(DATA / f"{name}.json.gz", data)
    save(DATA / "prepare.json", dict(
        utc=utc(), seconds=time.monotonic()-began, sources=pins,
        primary_truth=pin(primary_path), previous_enrollment=pin(dev_input),
        files={name: pin(DATA / f"{name}.json.gz") for name, _ in payloads},
        alphabets={source: {mode: "".join(v) for mode, v in modes.items()}
                   for source, modes in vocabularies.items()},
        test_sizes={source: dict(Counter(row[0] for row in values)) for source, values in positions.items()},
    ))


def fit_thresholds(calibration, values):
    scored = {source: sorted(combined(*v, calibration) for v in rows) for source, rows in values.items()}
    lower, upper = scored["FI"][2], scored["EN"][-3]
    if lower > upper:
        lower = upper = (lower + upper) / 2
    assert sum(value < lower for value in scored["FI"]) <= 2
    assert sum(value > upper for value in scored["EN"]) <= 2
    return [lower, upper]


def prune_call(score, thresholds):
    return int(score - thresholds[1] > 1e-12) - int(thresholds[0] - score > 1e-12)


def score():
    began = time.monotonic()
    check_frozen()
    pre = read_json(DATA / "prepare.json")
    names = ("texts", "pool_train", "dev", "test")
    for name in names:
        assert pre["files"][name] == pin(DATA / f"{name}.json.gz")
    texts, training, dev, test = [unpack(DATA / f"{name}.json.gz") for name in names]
    local_counts = {
        mode: [
            train_local(texts[source] if mode == "spaced" else
                        [text.replace(" ", "") for text in texts[source]])
            for source in ("EN", "FI")
        ] for mode in MODES
    }
    local = {mode: local_log_table([LocalModel(counts) for counts in table])
             for mode, table in local_counts.items()}
    baseline, pooled_counts, fits, thresholds = {}, {}, {}, {}
    for mode, width in MENU:
        key = cell_name(mode, width)
        baseline[key], pooled_counts[key] = train_baseline([training[s][key] for s in ("EN", "FI")], width)
        rows = {source: [(score_local(body, local[mode]), score_baseline(body, baseline[key])[0])
                         for body in dev[source][key]] for source in ("EN", "FI")}
        fits[key] = calibrate(rows["EN"] + rows["FI"], [0] * len(rows["EN"]) + [1] * len(rows["FI"]))
        thresholds[key] = fit_thresholds(fits[key], rows)
    predict_frames = {}
    for ticket, frames in test.items():
        predict_frames[ticket] = {}
        for mode, width in MENU:
            key = cell_name(mode, width)
            marker, *body = frames[key]
            assert marker == 0 and all(0 < ch <= 64 for ch in body) and len(body) == width

            def trial(cells):
                pooled, distinct = score_baseline(cells, baseline[key])
                local_val = score_local(cells, local[mode])
                return [pooled, distinct, local_val, combined(local_val, pooled, fits[key])]

            scores = trial(body)
            control_rng = stream("histogram", ticket, key)
            controls = []
            for _ in range(N_SHUFFLES):
                decoy = body.copy()
                control_rng.shuffle(decoy)
                perm_scores = trial(decoy)
                assert Counter(body) == Counter(decoy) and scores[1] == perm_scores[1]
                controls.append(perm_scores)
            predict_frames[ticket][key] = {
                "scores": scores, "calls": list(map(predict, scores)),
                "prune": prune_call(scores[-1], thresholds[key]), "controls": controls,
                "prune_controls": [prune_call(row[-1], thresholds[key]) for row in controls],
            }
    pack(DATA / "predictions.json.gz", predict_frames)
    pack(DATA / "counts.json.gz", {
        "local": {mode: [[[key.hex(), amount] for key, amount in sorted(bank.items())] for bank in table]
                  for mode, table in local_counts.items()},
        "baseline": {key: {method: [export(bank) for bank in tables] for method, tables in methods.items()}
                     for key, methods in pooled_counts.items()},
    })
    save(DATA / "calibration.json", dict(fits=fits, thresholds=thresholds))
    save(DATA / "seal.json", dict(
        utc=utc(), seconds=time.monotonic()-began,
        inputs={name: pre["files"][name] for name in names},
        outputs={name: pin(DATA / name) for name in ("predictions.json.gz", "counts.json.gz", "calibration.json")},
    ))


if __name__ == "__main__":
    {"freeze": freeze, "prepare": prepare, "score": score}[sys.argv[1]]()

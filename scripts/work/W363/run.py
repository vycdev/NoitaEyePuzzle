"""Generate, score, and seal the W363 test without joining evaluation labels."""

from collections import Counter
import gzip
import json
from pathlib import Path
import subprocess
import sys
import time

from corpus import (
    CELLS, MODES, ROOT, SOURCES, crop, digest, eval_roots, inventory, label_window,
    load_books, read_json, rng, ticket_order, train_roots,
)
from model import (
    Multinomials, SHAPE_SUPPORTS, add_counts, distinct_counts, margin, named_counts,
    predict, shape_counts,
)


HERE = Path(__file__).resolve().parent
BULK = ROOT / "generated/work_W363"
RESULTS = ROOT / "results/work/W363"
NOTE = ROOT / "notes/work/WORK_W363.md"
N_SHUFFLES = 32


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def cell_name(mode, width):
    return f"{mode}-{width}"


def save(path, value):
    with path.open("x", encoding="utf-8") as file:
        json.dump(value, file, ensure_ascii=False, indent=2, allow_nan=False)
        file.write("\n")


def pack(path, value):
    with path.open("xb") as file:
        contents = json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        file.write(gzip.compress(contents.encode("utf-8"), mtime=0))


def unpack(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def pin(path):
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": digest(data)}


def dense(counts):
    return [[family[i] for i in range(size)]
            for family, size in zip(counts, SHAPE_SUPPORTS)]


def export(counts):
    return [sorted(family.items()) for family in counts]


def fingerprint(body):
    first = {}
    return [first.setdefault(symbol, len(first)) for symbol in body]


def freeze():
    names = ("corpus.py", "model.py", "run.py", "replay.py", "evaluate.py")
    snapshot = BULK / "primary_protocol.md"
    with snapshot.open("xb") as file:
        file.write(NOTE.read_bytes())
    save(BULK / "freeze.json", {
        "utc": utc(),
        "protocol": pin(snapshot),
        "code": {name: pin(HERE / name) for name in names},
    })


def verify_freeze():
    manifest = read_json(BULK / "freeze.json")
    assert manifest["protocol"] == pin(BULK / "primary_protocol.md")
    for name, metadata in manifest["code"].items():
        assert metadata == pin(HERE / name), name
    return manifest


def prepare():
    began = time.monotonic()
    verify_freeze()
    books, pins = load_books()
    alphabets = {source: {mode: inventory(books[source], mode) for mode in MODES}
                 for source in SOURCES}
    training_roots = {source: train_roots(books[source]) for source in ("EN", "FI")}
    testing_roots = {source: eval_roots(source, books[source]) for source in SOURCES}
    training = {
        source: {cell_name(mode, width): [
            crop(books[source][section], lo, hi, mode, width)
            for section, lo, hi in training_roots[source]
        ] for mode, width in CELLS}
        for source in training_roots
    }
    anonymous, named, evaluator = {}, {}, {}
    for ticket, (source, index) in enumerate(ticket_order()):
        ticket = str(ticket)
        section, lo, hi = testing_roots[source][index]
        anonymous[ticket], named[ticket] = {}, {}
        namings = {}
        for mode, width in CELLS:
            key = cell_name(mode, width)
            body = crop(books[source][section], lo, hi, mode, width)
            anonymous[ticket][key], namings[key] = label_window(
                body, alphabets[source][mode], source, index, mode, width,
            )
            named[ticket][key] = body
        evaluator[ticket] = {
            "source": source, "index": index, "position": [section, lo, hi],
            "namings": namings,
        }
    for name, payload in (
        ("train", training), ("anonymous", anonymous), ("named", named), ("evaluator", evaluator),
    ):
        pack(BULK / f"{name}.json.gz", payload)
    save(BULK / "prepared.json", {
        "utc": utc(), "seconds": time.monotonic() - began, "sources": pins,
        "alphabets": alphabets,
        "section_sizes": {source: list(map(len, book.values())) for source, book in books.items()},
        "training_roots": training_roots,
        "evaluation_counts": {source: dict(Counter(row[0] for row in roots))
                              for source, roots in testing_roots.items()},
        "files": {name: pin(BULK / f"{name}.json.gz")
                  for name in ("train", "anonymous", "named", "evaluator")},
    })


def classifiers(training):
    models, counts, vocabularies = {}, {}, {}
    for mode, width in CELLS:
        key = cell_name(mode, width)
        by_language = [training[source][key] for source in ("EN", "FI")]
        vocabulary = set().union(*(set("".join(bodies)) for bodies in by_language))
        vocabularies[key] = vocabulary
        named_size = len(vocabulary) + 1
        counts[key] = {
            "repeat": [add_counts(map(shape_counts, bodies)) for bodies in by_language],
            "distinct": [add_counts(map(distinct_counts, bodies)) for bodies in by_language],
            "known": [add_counts(named_counts(body, vocabulary) for body in bodies)
                      for bodies in by_language],
        }
        supports = {"repeat": SHAPE_SUPPORTS, "distinct": (width,),
                    "known": tuple(named_size ** order for order in (1, 2, 3))}
        models[key] = {
            method: [Multinomials(language_counts, supports[method])
                     for language_counts in banks]
            for method, banks in counts[key].items()
        }
    return models, counts, vocabularies


def score():
    began = time.monotonic()
    verify_freeze()
    prepared = read_json(BULK / "prepared.json")
    for name in ("train", "anonymous", "named"):
        assert prepared["files"][name] == pin(BULK / f"{name}.json.gz")
    training = unpack(BULK / "train.json.gz")
    anonymous = unpack(BULK / "anonymous.json.gz")
    named = unpack(BULK / "named.json.gz")
    models, counts, vocabularies = classifiers(training)
    output = {}
    for ticket, rows in anonymous.items():
        output[ticket] = {}
        for key, packet in rows.items():
            assert packet[0] == 0 and 0 not in packet[1:]
            body = packet[1:]
            features = shape_counts(body)
            distinct = distinct_counts(body)
            natural = {
                "repeat": margin(models[key]["repeat"], features),
                "distinct": margin(models[key]["distinct"], distinct),
                "known": margin(models[key]["known"], named_counts(named[ticket][key], vocabularies[key])),
            }
            shuffles = []
            shuffle_rng = rng("histogram", ticket, key)
            natural_shape = fingerprint(body)
            for _ in range(N_SHUFFLES):
                shuffled = body.copy()
                shuffle_rng.shuffle(shuffled)
                assert distinct_counts(shuffled) == distinct
                shuffled_features = shape_counts(shuffled)
                shuffles.append([
                    margin(models[key]["repeat"], shuffled_features),
                    dense(shuffled_features), fingerprint(shuffled) == natural_shape,
                ])
            output[ticket][key] = {
                "margin": natural, "call": {k: predict(v) for k, v in natural.items()},
                "repeat_counts": dense(features), "distinct": len(set(body)), "histogram": shuffles,
            }
    pack(BULK / "predictions.json.gz", output)
    pack(BULK / "counts.json.gz", {
        cell: {method: [export(bank) for bank in banks] for method, banks in table.items()}
        for cell, table in counts.items()
    })
    save(BULK / "seal.json", {
        "utc": utc(), "seconds": time.monotonic() - began,
        "inputs": {name: prepared["files"][name] for name in ("train", "anonymous", "named")},
        "outputs": {name: pin(BULK / f"{name}.json.gz") for name in ("predictions", "counts")},
    })


if __name__ == "__main__":
    {"freeze": freeze, "prepare": prepare, "score": score}[sys.argv[1]]()

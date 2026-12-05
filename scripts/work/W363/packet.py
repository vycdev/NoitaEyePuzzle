"""Generate and score short packets with specified template dependence."""

from collections import Counter
import math
from pathlib import Path
import random
import sys
import time

from corpus import MODES, SECTIONS, SOURCES, crop, inventory, load_books, read_json
from model import distinct_counts, margin, predict, shape_counts
from oracle import starts_by_section
from run import BULK, NOTE, classifiers, dense, fingerprint, pack, pin, save, unpack, utc


DATA = BULK / "packets"
HERE = Path(__file__).resolve().parent
SIZES = (1, 2, 3, 5, 9)
REGIMES = {"independent": 9, "three_roots": 3, "one_root": 1}
N_CASES = 1536
METHODS = ("repeat", "distinct")


def stream(*items):
    return random.Random(":".join(map(str, ("20261205:W363:packets",) + items)))


def freeze():
    DATA.mkdir()
    with (DATA / "protocol.md").open("xb") as file:
        file.write(NOTE.read_bytes())
    files = ("corpus.py", "model.py", "run.py", "replay.py", "oracle.py", "evaluate.py",
             "packet.py", "packet_replay.py", "packet_eval.py")
    save(DATA / "freeze.json", dict(utc=utc(), protocol=pin(DATA / "protocol.md"),
                                    code={name: pin(HERE / name) for name in files}))


def check_frozen():
    manifest = read_json(DATA / "freeze.json")
    assert pin(DATA / "protocol.md") == manifest["protocol"]
    for script, metadata in manifest["code"].items():
        assert pin(HERE / script) == metadata
    return manifest


def allowed_starts(books, previous):
    exclusions = {source: {} for source in SOURCES}
    for answer in previous.values():
        section, lo, hi = answer["position"]
        exclusions[answer["source"]].setdefault(section, []).append((lo, hi))
    return {
        source: {section: [(section, lo, hi) for lo, hi in rows if all(
            hi <= a or b <= lo for a, b in exclusions[source].get(section, ())
        )] for section, rows in starts_by_section(source, book).items()}
        for source, book in books.items()
    }


def packet(eligible, source, index):
    randomizer = stream("draw", source, index)
    pooled = [row for section in eligible.values() for row in section] if source == "KIVI" else None
    runos = [r for r in SECTIONS for _ in range(4 if r <= 46 else 3)]
    result = []
    for _ in range(4096):
        candidate = randomizer.choice(pooled if source == "KIVI" else eligible[randomizer.choice(runos)])
        group, lo, hi = candidate
        if all(group != s or hi <= a or b <= lo for s, a, b in result):
            result.append(candidate)
            if len(result) == 9:
                return result
    raise RuntimeError(f"No nonoverlapping 9-opening packet: {source} {index}")


def prepare():
    began = time.monotonic()
    check_frozen()
    books, pins = load_books()
    earlier = BULK / "evaluator.json.gz"
    available = allowed_starts(books, unpack(earlier))
    alpha = {source: {mode: inventory(book, mode) for mode in MODES}
             for source, book in books.items()}
    ticket_order = [(source, i) for source in SOURCES for i in range(N_CASES)]
    stream("tickets").shuffle(ticket_order)
    frames, answer = {}, {}
    for ticket, (source, index) in enumerate(ticket_order):
        tag = str(ticket)
        anchors = packet(available[source], source, index)
        frames[tag] = {}
        for mode in MODES:
            roots = [crop(books[source][section], lo, hi, mode, 10) for section, lo, hi in anchors]
            names_needed = alpha[source][mode]
            frames[tag][mode] = {}
            for regime, distinct in REGIMES.items():
                windows = []
                for i in range(9):
                    selected = stream("names", source, index, mode, regime, i).sample(range(1, 65), len(names_needed))
                    mapping = dict(zip(names_needed, selected))
                    windows.append([0] + [mapping[ch] for ch in roots[i % distinct]])
                frames[tag][mode][regime] = windows
        answer[tag] = dict(source=source, index=index, positions=anchors)
    pack(DATA / "anonymous.json.gz", frames)
    pack(DATA / "evaluator.json.gz", answer)
    save(DATA / "prepare.json", dict(
        utc=utc(), seconds=time.monotonic()-began, source_pins=pins,
        prior_truth=pin(earlier), files={name: pin(DATA / f"{name}.json.gz") for name in ("anonymous", "evaluator")},
        eligible_by_section={source: {i: len(rows) for i, rows in book.items()} for source, book in available.items()},
    ))


def aggregate(rows, stop, dedup=False):
    selected, seen = [], set()
    for row in rows[:stop]:
        signature = tuple(row[0])
        if dedup and signature in seen:
            continue
        selected.append(row[1])
        seen.add(signature)
    return [predict(math.fsum(values)) for values in zip(*selected)]


def score():
    began = time.monotonic()
    check_frozen()
    pre = read_json(DATA / "prepare.json")
    path = DATA / "anonymous.json.gz"
    assert pre["files"]["anonymous"] == pin(path)
    frames = unpack(path)
    trained, _, _ = classifiers(unpack(BULK / "train.json.gz"))
    predictions = {}
    seen_cache = {mode: {} for mode in MODES}
    for ticket, modes in frames.items():
        predictions[ticket] = {}
        for mode, regimes in modes.items():
            table = trained[f"{mode}-10"]
            cache = seen_cache[mode]
            window_scores, results = {}, {}
            for regime, windows in regimes.items():
                shape_and_scores = []
                for frame in windows:
                    marker, *body = frame
                    assert marker == 0 and len(body) == 10 and all(0 < ch <= 64 for ch in body)
                    key = bytes(fingerprint(body))
                    if key not in cache:
                        score_features = shape_counts(body)
                        cache[key] = [
                            margin(table["repeat"], score_features),
                            margin(table["distinct"], distinct_counts(body)),
                        ]
                    shape_and_scores.append([list(key), cache[key]])
                window_scores[regime] = shape_and_scores
                results[regime] = [aggregate(shape_and_scores, m) for m in SIZES]
            one, three, independent = (results[key] for key in ("one_root", "three_roots", "independent"))
            assert all(call == independent[0] for call in one)
            assert three[-1] == independent[2] == three[2]
            results["three_oracle"] = [aggregate(window_scores["three_roots"], min(m, 3)) for m in SIZES]
            results["three_dedup_shape"] = [aggregate(window_scores["three_roots"], m, True) for m in SIZES]
            predictions[ticket][mode] = results
    pack(DATA / "predictions.json.gz", predictions)
    pack(DATA / "margins.json.gz", {
        mode: {key.hex(): row for key, row in cache.items()} for mode, cache in seen_cache.items()
    })
    save(DATA / "seal.json", dict(
        utc=utc(), seconds=time.monotonic()-began,
        prediction=pin(DATA / "predictions.json.gz"), margins=pin(DATA / "margins.json.gz"),
        inputs={"anonymous": pin(path), "train": pin(BULK / "train.json.gz")},
        pattern_cache_size={mode: len(cache) for mode, cache in seen_cache.items()},
    ))


if __name__ == "__main__":
    {"freeze": freeze, "prepare": prepare, "score": score}[sys.argv[1]]()

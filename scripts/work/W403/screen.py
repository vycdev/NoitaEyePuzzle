"""Frozen W403 synthetic offered-text benchmark."""

from collections import Counter, defaultdict
from dataclasses import dataclass
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W403"
BULK = ROOT / "generated/work_W403"
NOTE = ROOT / "notes/work/WORK_W403.md"
SEED = "20261205:W403"
LENGTHS = (98, 117, 136)
PREFIX = 24
TAIL = 40
DRAWS = 64
ARMS = ("bigram", "trigram", "splice")
MODES = ("whole", "tail")
LANGUAGE = {"epic_en": "EN", "epic_fi": "FI", "tales_fi": "FI"}
TALES = "data/raw/gutenberg_45046_finnish.txt"

sys.path.insert(0, str(ROOT / "scripts/work/W372"))
from model import ALPHABET, PALETTES, SOURCES, TRAIN
from samples import EulerSampler, counts_for, load_books as load_w372, load_w214
from selector import tables_for

sys.path.insert(0, str(ROOT / "scripts/work/W268"))
from experiment import read_tales

RANK = {letter: n for n, letter in enumerate(ALPHABET)}


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def rng(*parts):
    return random.Random(":".join(map(str, (SEED, *parts))))


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(path):
    raw = path.read_bytes()
    return {"size": len(raw), "sha256": digest(raw)}


def read(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def write(path, value):
    raw = (json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
           + "\n").encode()
    with path.open("xb") as stream:
        return stream.write(gzip.compress(raw, mtime=0) if path.suffix == ".gz" else raw)


@dataclass
class Section:
    words: list
    body: str
    starts: list
    boundaries: set

    @classmethod
    def from_words(cls, words):
        starts = []
        offset = 0
        for word in words:
            starts.append(offset)
            offset += len(word)
        return cls(words, "".join(words), starts, set(starts))

    def render(self, start, length):
        end = start + length
        breaks = [start] + [n for n in self.starts if start < n < end] + [end]
        return " ".join(self.body[lo:hi] for lo, hi in zip(breaks, breaks[1:]))


def data_sources():
    train_books = load_w372()
    spaced = load_w214()
    tales, tales_hash = read_tales()
    manifests = read(ROOT / "data/reference_texts/kalevala_manifest.json")
    pins, books = {}, {}
    for language, path in SOURCES.items():
        relative = str(path.relative_to(ROOT))
        item, = (row for row in manifests if row["path"] == relative)
        pins[relative] = pin(path)
        assert pins[relative] == {"size": item["size_bytes"], "sha256": item["sha256"]}
        sections = {}
        for number, line in spaced[language].items():
            text = "".join((ALPHABET + " ")[rank] for rank in line)
            section = Section.from_words(text.split())
            assert bytes(map(RANK.__getitem__, section.body)) == train_books[language][number]
            sections[number] = section
        books["epic_" + language.lower()] = sections
    books["tales_fi"] = {n: Section.from_words(text.split()) for n, text in enumerate(tales, 1)}
    pins[TALES] = pin(ROOT / TALES)
    assert pins[TALES]["sha256"] == tales_hash
    return books, train_books, pins


def disjoint(start, width, intervals):
    return all(start + width <= lo or start >= hi for lo, hi in intervals)


def choose_roots(sections, source, phase):
    occupied = defaultdict(list)
    result = {}
    for width in LENGTHS:
        if phase == "cal":
            numbers = [n for n in range(17, 26) for _ in range(4 if n <= 21 else 3)]
        else:
            options = range(1, 51) if source == "tales_fi" else range(26, 51)
            numbers = rng("sections", source, width).sample(options, 16)
        rows = []
        for slot, n in enumerate(numbers):
            section = sections[n]
            choices = [start for start in section.starts if start + width <= len(section.body)
                       and start + PREFIX in section.boundaries
                       and disjoint(start, width, occupied[n])]
            if not choices:
                raise RuntimeError(f"No root at {phase} {source} {width} {n} slot {slot}")
            start = rng("root", phase, source, width, slot).choice(choices)
            occupied[n].append((start, start + width))
            rows.append((n, start))
        result[width] = rows
    return result, occupied


def gram_counts(body, order):
    return Counter(body[i:i + order] for i in range(len(body) - order + 1))


def vertices(suffix, order):
    size = order - 1
    return [suffix[i:i + size] for i in range(len(suffix) - size + 1)]


def connected(remaining, start):
    """Residual degrees are already fixed by the consumed walk prefix."""
    incident = defaultdict(set)
    for (a, b), multiplicity in remaining.items():
        if multiplicity:
            incident[a].add(b)
            incident[b].add(a)
    if not incident:
        return True
    visit = {start}
    pending = [start]
    while pending:
        for node in incident[pending.pop()] - visit:
            visit.add(node)
            pending.append(node)
    return incident.keys() <= visit


def first_departure(walk):
    """Return one certified alternative first edge, or prove there is none."""
    edges = Counter(zip(walk, walk[1:]))
    options = defaultdict(set)
    for left, right in edges:
        options[left].add(right)
    for i, (left, actual) in enumerate(zip(walk, walk[1:])):
        for other in sorted(options[left] - {actual}):
            if edges[left, other] == 0:
                continue
            edges[left, other] -= 1
            feasible = connected(edges, other)
            edges[left, other] += 1
            if feasible:
                return i, other
        edges[left, actual] -= 1
    return None


def euler_offers(clean, order, stream):
    walk = vertices(clean[PREFIX:], order)
    witness = first_departure(walk)
    if witness is None:
        return {"status": "immobile", "offers": []}
    sampler = EulerSampler(walk)
    result, attempts = [], []
    for _ in range(DRAWS):
        for attempt in range(1, 513):
            try:
                trail = sampler.draw(stream, verify=False)
            except RuntimeError as err:
                return {"status": "unknown", "offers": result, "attempts": attempts,
                        "witness": witness, "error": str(err)}
            candidate = clean[:PREFIX] + trail[0] + "".join(v[-1] for v in trail[1:])
            if candidate != clean:
                result.append(candidate)
                attempts.append(attempt)
                break
        else:
            return {"status": "unknown", "offers": result, "attempts": attempts,
                    "witness": witness, "error": "nonidentity cap"}
    return {"status": "complete", "offers": result, "attempts": attempts, "witness": witness}


def splice_offers(clean, donor_n, sections, occupied, stream):
    section = sections[donor_n]
    width = len(clean) - PREFIX
    pool = {}
    for start in section.starts:
        if start + width > len(section.body):
            break
        if disjoint(start, width, occupied[donor_n]):
            tail = section.body[start:start + width]
            if tail != clean[PREFIX:]:
                pool.setdefault(tail, start)
    if len(pool) < DRAWS:
        return {"status": "unavailable", "offers": [], "donor": donor_n, "pool": len(pool)}
    tails = stream.sample(list(pool), DRAWS)
    return {"status": "complete", "offers": [clean[:PREFIX] + tail for tail in tails],
            "donor": donor_n, "starts": [pool[tail] for tail in tails], "pool": len(pool)}


def local_mean(body, table):
    values, unseen = table
    terms = [values.get(quad, values.get(quad[:3], unseen))
             for quad in zip(body, body[1:], body[2:], body[3:])]
    return math.fsum(terms) / len(terms)


def score(text, tables):
    ranks = tuple(map(RANK.__getitem__, text))
    scores = []
    for region in (ranks, ranks[-TAIL:]):
        maximum = max(region)
        scores.append([local_mean(region, tables[language]) if maximum < PALETTES[language] else None
                       for language in PALETTES])
    return scores


def nominee(scores):
    index = max((i for i, value in enumerate(scores) if value is not None), key=scores.__getitem__)
    return index, scores[index]


def choose(scored, cutoffs, mode):
    nominations = [nominee(scores[mode]) for scores in scored]
    slot = max(range(len(scored)), key=lambda index: nominations[index][1])
    language, value = nominations[slot]
    return {"slot": slot, "lang": tuple(PALETTES)[language], "value": value,
            "accept": value >= cutoffs[language][mode],
            "ties": sum(s == value for _, s in nominations)}


def thresholds(books, tables):
    calibration, cutoffs = {}, {}
    for language in PALETTES:
        source = "epic_" + language.lower()
        index = tuple(PALETTES).index(language)
        picks, _ = choose_roots(books[source], source, "cal")
        calibration[language] = {}
        for width, rows in picks.items():
            calibration[language][width] = [
                {"loc": [n, start], "scores": score(books[source][n].body[start:start + width], tables)}
                for n, start in rows
            ]
        cutoffs[language] = {
            width: [sorted(row["scores"][mode][index] for row in rows)[3] for mode in range(2)]
            for width, rows in calibration[language].items()
        }
    return calibration, cutoffs


def make_test(books, tables, cutoffs):
    all_rows = []
    for source, sections in books.items():
        picks, occupied = choose_roots(sections, source, "test")
        for width, roots in picks.items():
            limits = [cutoffs[language][width] for language in PALETTES]
            for slot, (n, start) in enumerate(roots):
                root_id = f"{source}/{width}/{slot:02d}"
                original = sections[n].body[start:start + width]
                clean = score(original, tables)
                row = {"id": root_id, "source": source, "width": width, "root": [n, start],
                       "text": original, "clean": clean, "menus": {}}
                for arm in ARMS:
                    stream = rng("menu", root_id, arm)
                    if arm == "splice":
                        donor_n = roots[(slot + 1) % len(roots)][0]
                        menu = splice_offers(original, donor_n, sections, occupied, stream)
                    else:
                        order = 2 if arm == "bigram" else 3
                        menu = euler_offers(original, order, stream)
                    menu["scores"] = [score(candidate, tables) for candidate in menu["offers"]]
                    if menu["status"] == "complete":
                        menu["selected"] = [choose(menu["scores"], limits, mode) for mode in range(2)]
                    row["menus"][arm] = menu
                all_rows.append(row)
    return all_rows


def freeze():
    code = ["scripts/work/W403/screen.py", "scripts/work/W372/model.py",
            "scripts/work/W372/samples.py", "scripts/work/W372/selector.py",
            "scripts/work/W214/core.py", "scripts/work/W214/source.py",
            "scripts/work/W060/solver.py", "scripts/work/W268/experiment.py",
            "scripts/work/W268/metrics.py", "scripts/work/W089/decoys.py",
            "scripts/work/W028/hidden_cuts.py", "scripts/lag4_isomorph_precision.py",
            "scripts/class_xgak.py", "data/reference_texts/kalevala_manifest.json",
            "data/raw/manifest.json"]
    protocol = NOTE.read_text().split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("\n## What was run\n", 1)[0].strip()
    return {"utc": utc(), "seed": SEED, "python": sys.version.split()[0],
            "protocol_sha256": digest(protocol.encode()),
            "code": {relative: pin(ROOT / relative) for relative in code}}


def main():
    start = time.perf_counter()
    parent = freeze()
    write(OUT / "primary_freeze.json", parent)
    books, train_books, source_pins = data_sources()
    training_counts = counts_for(train_books)
    tables = tables_for(training_counts)
    calibration, cutoffs = thresholds(books, tables)
    rows = make_test(books, tables, cutoffs)
    bulk = BULK / "primary_scores.json.gz"
    write(bulk, {"calibration": calibration, "cutoffs": cutoffs, "rows": rows})
    write(OUT / "primary_seal.json", {
        "utc": utc(), "freeze": pin(OUT / "primary_freeze.json"), "sources": source_pins,
        "regenerate": "python3 -B scripts/work/W403/screen.py",
        "bulk": {str(bulk.relative_to(ROOT)): pin(bulk)}, "root_count": len(rows),
        "training_grams": {language: sum(row[-1] for row in counts)
                           for language, counts in training_counts.items()},
        "wall_seconds": time.perf_counter() - start,
    })


if __name__ == "__main__":
    main()

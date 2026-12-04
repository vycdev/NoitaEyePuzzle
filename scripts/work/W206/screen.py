"""Frozen W206 comparison. No key search or decryption."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import gzip
from hashlib import sha256
import json
from pathlib import Path
import random
import re
from statistics import median
import subprocess
import sys
from time import perf_counter
import unicodedata

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from prepare_kalevala_cribs import BOOKS

RESULT = ROOT / "results/work/W206"
BULK = ROOT / "generated/work_W206"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
CORPUS = ROOT / "data/derived"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
GLYPHS = range(83)
GLYPH_SET = frozenset(GLYPHS)
ALPHABETS = {"EN": "ABCDEFGHIJKLMNOPQRSTUVWXYZ ", "FI": "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "}
BOOK_KEYS = {"EN": "english_pg5186", "FI": "finnish_pg7000"}
CAP = 1024
TILE = max(LENGTHS)
HALF = 24
LAGS = range(2, 9)
WIDTHS = range(6, 11)
FEATURE_NAMES = [f"lag_{k}" for k in LAGS] + [f"repeat_{k}" for k in WIDTHS]
CORE_ROW = re.compile(r"^\| P(\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\) \|", re.M)


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def stream(language, role):
    return random.Random(f"W206:base:{language}:{role}")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return {"bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def save_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def seal_packets(name, data):
    raw = json.dumps(data, separators=(",", ":"), allow_nan=False).encode()
    contents = gzip.compress(raw, mtime=0)
    path = BULK / f"{name}.json.gz"
    path.write_bytes(contents)
    return {"path": str(path.relative_to(ROOT)), **digest(contents)}


def protected_addresses():
    rows = CORE_ROW.findall(ATLAS.read_text(encoding="utf-8"))
    check([int(row[0]) for row in rows] == list(range(1, 19)), "atlas catalogue")
    cells = {name: set(range(24)) for name in NAMES}
    for _, first, start, stop, second, other_start, other_stop in rows:
        a, b = int(start), int(stop)
        c, d = int(other_start), int(other_stop)
        check(b - a == d - c and 25 <= b - a <= 34, "atlas endpoint lengths")
        cells[first].update(range(a, b))
        cells[second].update(range(c, d))
    return cells


def read_canonical():
    """Check JSON/CSV consistency without reporting feature values."""
    source = json.loads((CORPUS / "messages.json").read_text(encoding="utf-8"))["messages"]
    primary = tuple(bytes(source[("east" if name[0] == "E" else "west") + name[1]]["values"]) for name in NAMES)
    indexed = defaultdict(dict)
    with (CORPUS / "trigrams.csv").open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            index, value = int(row["index"]), int(row["value"])
            series = indexed[row["message"]]
            check(index not in series and value == int(row["digits_base5"], 5), "CSV index/value")
            series[index] = value
    from_csv = tuple(bytes(indexed[name][i] for i in range(len(indexed[name])))
                     for name in ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"))
    check(primary == from_csv, "canonical JSON/CSV agreement")
    check(tuple(len(row) - 1 for row in primary) == LENGTHS, "body lengths")
    check({body[1] for body in primary} == {66}, "shared body opening")
    return tuple(body[1:] for body in primary)


@dataclass(frozen=True)
class Layout:
    protected: tuple
    free: tuple
    lag_starts: tuple
    window_starts: tuple


def make_layout(canonical):
    mask = protected_addresses()
    layouts = []
    for name, body in zip(NAMES, canonical):
        blocked = mask[name]
        check(all(0 <= i < len(body) for i in blocked), "atlas address in bounds")
        protected = tuple((i, body[i]) for i in sorted(blocked))
        free = tuple(i for i in range(len(body)) if i not in blocked)
        free_set = set(free)
        lag_starts = tuple(tuple(i for i in free if i + lag in free_set) for lag in LAGS)
        window_starts = tuple(
            tuple(i for i in free if all(j in free_set for j in range(i + 1, i + width)))
            for width in WIDTHS
        )
        layouts.append(Layout(protected, free, lag_starts, window_starts))
    return tuple(layouts)


def read_runes(language):
    path, size, expected = BOOKS[BOOK_KEYS[language]]
    raw = (ROOT / path).read_bytes()
    check(digest(raw) == {"bytes": size, "sha256": expected}, f"source pin {language}")
    lines = raw.decode("utf-8-sig").splitlines()
    heading = r"RUNE [IVXLCDM]+\." if language == "EN" else r" +[A-ZÅÄÖ][a-zåäö]+ runo"
    bounds = [i for i, line in enumerate(lines) if re.fullmatch(heading, line)]
    check(len(bounds) == 50, f"rune count {language}")
    end = next(i for i in range(bounds[-1], len(lines))
               if lines[i].startswith("*** END OF THE PROJECT GUTENBERG EBOOK") or lines[i] in ("EPILOGUE", "THE END"))
    alphabet = {letter: i for i, letter in enumerate(ALPHABETS[language])}
    runes = []
    for a, b in zip(bounds, bounds[1:] + [end]):
        content = [line.strip() for line in lines[a + 1:b] if line.strip()]
        if language == "EN":
            check(content[0].isupper(), f"expected English rune title at line {a + 2}")
            content.pop(0)
        normalized = unicodedata.normalize("NFC", " ".join(content)).upper()
        text = " ".join("".join(c if c in alphabet else " " for c in normalized).split())
        runes.append(bytes(alphabet[c] for c in text))
    return runes, {"path": path, **digest(raw), "rune_lengths": list(map(len, runes))}


def tile_windows(language, runes, role, rune_ids, count=HALF, seed_fn=stream):
    rng = seed_fn(language, role)
    tiles = [(index, start) for index in rune_ids for start in range(0, len(runes[index]) - TILE + 1, TILE)]
    check(len(tiles) >= 9 * count, f"tiling capacity {language}/{role}")
    rng.shuffle(tiles)
    packets = []
    for packet in range(count):
        specs = []
        for body, length in enumerate(LENGTHS):
            index, tile = tiles[9 * packet + body]
            start = tile + rng.randrange(TILE - length + 1)
            specs.append((index, start, length))
        packets.append(specs)
    return packets, len(tiles)


def no_doubles(body):
    return all(a != b for a, b in zip(body, body[1:]))


def legal(packet):
    return set().union(*packet) == GLYPH_SET and all(map(no_doubles, packet))


def plant_body(tokens, layout, alphabet_size, rng):
    image = rng.sample(GLYPHS, alphabet_size)
    edit = rng.sample(layout.free, 2 * (8 * len(layout.free) // 200))
    chars = bytearray(tokens)
    for a, b in zip(edit[::2], edit[1::2]):
        chars[a], chars[b] = chars[b], chars[a]
    encoded = bytearray((image[value] + i) % 83 for i, value in enumerate(chars))
    for i, value in layout.protected:
        encoded[i] = value
    return bytes(encoded), image, edit


def uniform_control(parent, layouts, rng, cap=CAP):
    """Parallel rejection rounds over independent bodies, with absorbing accepts."""
    unresolved = set(range(len(parent)))
    lists = [[body[i] for i in layout.free] for body, layout in zip(parent, layouts)]
    partner = list(parent)
    calls = [0] * len(parent)
    for round_number in range(1, cap + 1):
        for j in sorted(unresolved):
            positions, values = layouts[j].free, lists[j]
            rng.shuffle(values)
            calls[j] += 1
            candidate = bytearray(parent[j])
            for i, value in zip(positions, values):
                candidate[i] = value
            if no_doubles(candidate):
                partner[j] = bytes(candidate)
                unresolved.remove(j)
        if not unresolved:
            return tuple(partner), round_number, calls
    return None, cap, calls


def make_pair(language, packet_id, specs, runes, layouts):
    parent_rng = stream(language, f"packet:{packet_id}:rank")
    null_rng = stream(language, f"packet:{packet_id}:null")
    sources = [runes[r][start:start + size] for r, start, size in specs]
    record = {"id": packet_id, "specs": specs}
    for proposal in range(1, CAP + 1):
        trials = [plant_body(source, layout, len(ALPHABETS[language]), parent_rng)
                  for source, layout in zip(sources, layouts)]
        parent, images, edits = zip(*trials)
        if legal(parent):
            break
    else:
        return {**record, "status": "edited_cap", "parent_proposals": CAP}
    control, rounds, counts = uniform_control(parent, layouts, null_rng, CAP - proposal)
    record.update(parent_proposals=proposal, null_rounds=rounds, null_draws_by_body=counts)
    if control is None:
        return {**record, "status": "template_cap"}
    return {**record, "status": "ok", "edited": [list(body) for body in parent],
            "template": [list(body) for body in control], "rank_images": images, "edits": edits}


def partition(word):
    labels = {}
    return bytes(labels.setdefault(value, len(labels)) for value in word)


def feature_vector(packet, layouts):
    lag_totals = [0] * len(LAGS)
    repeat_totals = [0] * len(WIDTHS)
    for body, layout in zip(packet, layouts):
        for k, (lag, addresses) in enumerate(zip(LAGS, layout.lag_starts)):
            lag_totals[k] += sum(body[i] == body[i + lag] for i in addresses)
        for k, (width, addresses) in enumerate(zip(WIDTHS, layout.window_starts)):
            by_partition = defaultdict(list)
            for start in addresses:
                word = bytes(body[start:start + width])
                if len(set(word)) == width:
                    continue
                peers = by_partition[partition(word)]
                repeat_totals[k] += sum(start - other >= width and word != previous for other, previous in peers)
                peers.append((start, word))
    return lag_totals + repeat_totals


def exposures(layouts):
    lag = [sum(len(cell.lag_starts[k]) for cell in layouts) for k in range(len(LAGS))]
    pairs = [sum(sum(b - a >= width for index, a in enumerate(cell.window_starts[k])
                     for b in cell.window_starts[k][index + 1:]) for cell in layouts)
             for k, width in enumerate(WIDTHS)]
    return dict(zip(FEATURE_NAMES, lag + pairs))


def fitted_distances(vector, fit):
    return {arm: sum(abs(x - m) / scale for x, m, scale in zip(vector, center, fit["scale"]))
            for arm, center in fit["centers"].items()}


def range_by_column(vectors):
    return [[min(col), max(col)] for col in zip(*vectors)]


def grade(records):
    ok = [record for record in records if record["status"] == "ok"]
    if len(ok) != 2 * HALF:
        return {"pass": False, "reason": "acceptance cap", "accepted": len(ok)}
    training = [record["features"] for record in ok[:HALF]]
    pool = [row[arm] for row in training for arm in ("edited", "template")]
    scales = [max(1, median(abs(x - median(col)) for x in col)) for col in zip(*pool)]
    centers = {arm: [median(col) for col in zip(*(row[arm] for row in training))]
               for arm in ("edited", "template")}
    fit = {"centers": centers, "scale": scales}
    readouts = [
        {arm: fitted_distances(vector, fit) for arm, vector in record["features"].items()}
        for record in ok
    ]
    info = {"fit": fit, "counts": {}, "ranges": {}, "distances": readouts}
    for split, indices in (("train", range(HALF)), ("hold", range(HALF, 2 * HALF))):
        info["counts"][split] = {}
        info["ranges"][split] = {}
        for arm, other in (("edited", "template"), ("template", "edited")):
            distances = [readouts[j][arm] for j in indices]
            info["counts"][split][arm] = {
                "correct": sum(row[arm] < row[other] for row in distances),
                "ties": sum(row[arm] == row[other] for row in distances),
                "total": len(distances),
            }
            info["ranges"][split][arm] = {
                "features": range_by_column([ok[j]["features"][arm] for j in indices]),
                "own_distance": [min(row[arm] for row in distances), max(row[arm] for row in distances)],
                "edited_margin": [min(row["template"] - row["edited"] for row in distances),
                                  max(row["template"] - row["edited"] for row in distances)],
            }
    info["pass"] = all(arm["correct"] >= 18 for arm in info["counts"]["hold"].values())
    return info


def validate_pair(parent, partner, layouts):
    check(legal(parent) and legal(partner), "edited/template acceptance")
    for a, b, layout in zip(parent, partner, layouts):
        check(all(a[i] == b[i] == g for i, g in layout.protected), "fixed cells mismatch")
        check(Counter(a) == Counter(b), "body histogram mismatch")


def calibrate():
    started = utc()
    tick = perf_counter()
    canonical = read_canonical()
    layouts = make_layout(canonical)
    receipt = {"started_utc": started, "features": FEATURE_NAMES, "exposures": exposures(layouts),
               "free_cells_by_body": dict(zip(NAMES, [len(row.free) for row in layouts])), "editions": {}}
    bulk = {}
    for language in ALPHABETS:
        runes, source = read_runes(language)
        first, train_tiles = tile_windows(language, runes, "train", range(25))
        second, hold_tiles = tile_windows(language, runes, "hold", range(25, 50))
        pairs = []
        for packet_id, specs in enumerate(first + second):
            record = make_pair(language, packet_id, specs, runes, layouts)
            if record["status"] == "ok":
                validate_pair(record["edited"], record["template"], layouts)
                record["features"] = {arm: feature_vector(record[arm], layouts) for arm in ("edited", "template")}
            pairs.append(record)
        bulk[language] = pairs
        scores = grade(pairs)
        receipt["editions"][language] = {
            "source": source, "tiles": [train_tiles, hold_tiles], "scores": scores,
            "records": [{k: v for k, v in row.items() if k not in ("edited", "template", "edits", "rank_images")}
                        for row in pairs],
        }
    receipt["calibration_pass"] = all(x["scores"]["pass"] for x in receipt["editions"].values())
    receipt["bulk"] = seal_packets("calibration", bulk)
    receipt["runtime_seconds"] = perf_counter() - tick
    receipt["ended_utc"] = utc()
    save_json(RESULT / "calibration.json", receipt)
    print(json.dumps({language: {k: v for k, v in data["scores"].items() if k in ("pass", "reason", "accepted", "counts")}
                      for language, data in receipt["editions"].items()}, indent=2))


def eye():
    receipt = json.loads((RESULT / "calibration.json").read_text())
    audit = json.loads((RESULT / "replay.json").read_text())
    check(receipt["calibration_pass"] and audit["status"] == "pass" and
          audit["calibration_receipt"] == digest((RESULT / "calibration.json").read_bytes()),
          "Eye scoring requires successful independently replayed calibration")
    path = RESULT / "eye.json"
    check(not path.exists(), "Eye score already exists")
    start = utc()
    tick = perf_counter()
    canonical = read_canonical()
    layouts = make_layout(canonical)
    check(legal(canonical), "canonical support or no-double assumption")
    fits = {language: data["scores"]["fit"] for language, data in receipt["editions"].items()}

    def evaluate(packet):
        vector = feature_vector(packet, layouts)
        distances = {language: fitted_distances(vector, fit) for language, fit in fits.items()}
        maximum = max(d["template"] - d["edited"] for d in distances.values())
        return {"features": vector, "distances": distances, "maximum": maximum}

    observed = evaluate(canonical)
    null = []
    capped = []
    for index in range(399):
        shuffled, rounds, calls = uniform_control(
            canonical, layouts, random.Random(f"W206:base:eye-null:{index}")
        )
        if shuffled is None:
            capped.append(index)
            continue
        validate_pair(canonical, shuffled, layouts)
        null.append({"index": index, "rounds": rounds, "draws_by_body": calls, **evaluate(shuffled)})
    tail = sum(x["maximum"] >= observed["maximum"] for x in null)
    p = (1 + tail) / 400 if not capped else None
    fit_ranges = {}
    for language, data in receipt["editions"].items():
        distance = observed["distances"][language]["edited"]
        margin = observed["distances"][language]["template"] - distance
        population = data["scores"]["ranges"]["hold"]["edited"]
        lo, hi = population["own_distance"]
        left, right = population["edited_margin"]
        fit_ranges[language] = {"own_distance_in_held_range": lo <= distance <= hi,
                                "margin_in_held_range": left <= margin <= right}
    result = {"observed": observed, "fit_ranges": fit_ranges, "inclusive_tail": tail,
              "p": p, "signal": p is not None and observed["maximum"] > 0 and p <= .05,
              "null": null, "capped": capped, "started_utc": start, "ended_utc": utc(),
              "runtime_seconds": perf_counter() - tick}
    save_json(path, result)
    print(json.dumps({k: v for k, v in result.items() if k != "null"}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("calibrate", "eye"))
    phase = parser.parse_args().phase
    if phase == "calibrate":
        calibrate()
    else:
        eye()


if __name__ == "__main__":
    main()

"""Fixed two-line Kalevala crib screen for W306."""

import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
import io
import json
from pathlib import Path
import random
import subprocess
from time import perf_counter
import unicodedata

from scripts.work.W281.inputs import atlas_rows
from scripts.work.W306 import replay

ROOT = Path(__file__).resolve().parents[3]
ATLAS = "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
TRIGRAMS = "data/derived/trigrams.csv"
MESSAGES = "data/derived/messages.json"
SOURCE_PATH = "data/reference_texts/kalevala_finnish_pg7000.txt"
RESULTS = ROOT / "results/work/W306"
NAMES = dict(zip(
    ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"),
    ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"),
))
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
MASK = 24
HEAD_LENGTH, TAIL_LENGTH = 19, 20
STEM = "SILMÄ"
STEMS = (4, 0)
LAWS = ("stationary", "repeat")
PLANT_SEED = 30601
NULL_SEED = 20261204306
DRAWS = 199


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def normalize(line):
    normalized = unicodedata.normalize("NFC", unicodedata.normalize("NFC", line).upper())
    return "".join(char for char in normalized if char in ALPHABET)


def load_source(blob):
    lines = blob.decode("utf-8").splitlines()
    assert lines[7567].strip() == "Kahdeksastoista runo"
    assert lines[8279].strip() == "Yhdeksästoista runo"
    pair = lines[7894:7896]
    assert [line.strip() for line in pair] == [
        "pesi silmät sirkeäksi,", "silmäkulmat kukkeaksi,",
    ]
    source = tuple(map(normalize, pair))
    assert source == ("PESISILMÄTSIRKEÄKSI", "SILMÄKULMATKUKKEAKSI")
    return source


@dataclass(frozen=True, order=True)
class Frame:
    panel: str
    head: int
    tail: int

    def positions(self):
        return (*range(self.head, self.head + HEAD_LENGTH),
                *range(self.tail, self.tail + TAIL_LENGTH))

    def extract(self, values):
        return tuple(values[index] for index in self.positions())


def frames_for(lengths, starts, legs):
    origins = defaultdict(list)
    accounting = Counter()

    def register(frame, arm, origin):
        accounting[f"{arm}_proposals"] += 1
        if frame.head < MASK or frame.tail < frame.head + HEAD_LENGTH:
            accounting[f"{arm}_overlap_or_mask"] += 1
        elif frame.tail + TAIL_LENGTH > lengths[frame.panel]:
            accounting[f"{arm}_overrun"] += 1
        else:
            accounting[f"{arm}_eligible_origins"] += 1
            origins[frame].append(origin)

    for panel, seams in starts.items():
        for head, tail in zip(seams, seams[1:]):
            if head >= MASK:
                register(Frame(panel, head, tail), "row", "row")
    for passage, endpoints in legs:
        for i, (panel, head, _) in enumerate(endpoints):
            register(Frame(panel, head, head + HEAD_LENGTH), "atlas", f"{passage}.{i + 1}")
    return origins, accounting


def load_target(csv_blob):
    names_to_panel = {name: panel for panel, name in NAMES.items()}
    grouped = {panel: [] for panel in NAMES}
    for row in csv.DictReader(io.StringIO(csv_blob.decode("utf-8"))):
        panel = names_to_panel[row["message"]]
        assert int(row["index"]) == len(grouped[panel])
        grouped[panel].append(row)
    bodies, starts = {}, {}
    for panel, rows in grouped.items():
        bodies[panel] = tuple(int(row["value"]) for row in rows[1:])
        assert bodies[panel][0] == 66
        starts[panel] = [i - 1 for i in range(1, len(rows))
                         if rows[i]["row_pair"] != rows[i - 1]["row_pair"]]
    assert sum(map(len, bodies.values())) == 1027
    assert set().union(*map(set, bodies.values())) == set(range(83))
    return bodies, starts, grouped


def encode_tags(source, law):
    tokens = []
    previous = None
    for letter in "".join(source):
        tokens.append((letter, int(law == "repeat" and letter == previous)))
        previous = letter
    return tuple(tokens)


def extend(tags, glyphs, start, stop, forward, inverse):
    for i in range(start, stop):
        tag, glyph = tags[i], glyphs[i]
        if tag in forward and glyphs[forward[tag]] != glyph:
            return forward[tag], i, "binding"
        if glyph in inverse and tags[inverse[glyph]] != tag:
            return inverse[glyph], i, "glyph"
        forward.setdefault(tag, i)
        inverse.setdefault(glyph, i)
    return None


def grade(tags, glyphs):
    assert len(tags) == len(glyphs) == HEAD_LENGTH + TAIL_LENGTH
    forward, inverse = {}, {}
    conflict = extend(tags, glyphs, 0, HEAD_LENGTH, forward, inverse)
    if conflict:
        return {"head_exact": False, "conflict": conflict, "qualifies": False}
    forecasts = {
        i - HEAD_LENGTH: glyphs[forward[tags[i]]]
        for i in range(HEAD_LENGTH, len(tags)) if tags[i] in forward
    }
    hits = [i for i, predicted in forecasts.items()
            if predicted == glyphs[HEAD_LENGTH + i]]
    distinct = len({tags[HEAD_LENGTH + i] for i in hits})
    outside = len({tags[HEAD_LENGTH + i] for i in hits if i >= len(STEM)})
    conflict = extend(tags, glyphs, HEAD_LENGTH, len(tags), forward.copy(), inverse.copy())
    return {
        "head_exact": True, "conflict": conflict, "forecasts": forecasts, "hits": hits,
        "distinct_hits": distinct, "outside_distinct_hits": outside,
        "qualifies": conflict is None and len(hits) >= 8 and distinct >= 4 and outside >= 3,
    }


def shuffle_source(source, rng):
    shuffled = []
    for line, anchor in zip(source, STEMS):
        movable = list(line[:anchor] + line[anchor + len(STEM):])
        rng.shuffle(movable)
        shuffled.append("".join(movable[:anchor]) + STEM + "".join(movable[anchor:]))
    return tuple(shuffled)


def run_controls(source):
    rng = random.Random(PLANT_SEED)
    controls = []
    for law in LAWS:
        tags = encode_tags(source, law)
        assert tags == replay.tags_for(source, law)
        for arm in ("row", "atlas"):
            for i in range(4):
                first = 25 + 26 * (i % 3) if arm == "row" else 31 + 14 * i
                second = first + (26 if arm == "row" else HEAD_LENGTH)
                frame = Frame("plant", first, second)
                origins, _ = frames_for({"plant": 129}, {"plant": [25, 51, 77, 103]},
                                        [("P00", (("plant", first, 99),))] if arm == "atlas" else [])
                assert frame in origins
                symbols = tuple(dict.fromkeys(tags))
                labels = rng.sample(range(83), len(symbols) + 1)
                chart, spare = dict(zip(symbols, labels)), labels[-1]
                raw = [rng.randrange(83) for _ in range(130)]
                for position, tag in zip(frame.positions(), tags):
                    raw[position + 1] = chart[tag]
                plant = replay.physical_cells(replay.paint_carrier(raw))
                assert tuple(cell.value for cell in plant) == tuple(raw)
                assert [j - 1 for j in range(1, len(plant))
                        if plant[j].row_pair != plant[j - 1].row_pair] == [25, 51, 77, 103]
                glyphs = frame.extract(tuple(cell.value for cell in plant[1:]))
                exact = grade(tags, glyphs)
                assert exact == replay.check(source, law, glyphs)
                assert exact["qualifies"]
                mutation = 5 if i < 2 else 12
                raw[second + mutation + 1] = spare
                negative = replay.physical_cells(replay.paint_carrier(raw))
                changed = frame.extract(tuple(cell.value for cell in negative[1:]))
                rejected = grade(tags, changed)
                assert rejected == replay.check(source, law, changed)
                assert rejected["conflict"][1:] == (HEAD_LENGTH + mutation, "binding")
                assert len(exact["hits"]) - len(rejected["hits"]) == int(mutation == 5)
                controls.append({
                    "law": law, "arm": arm, "head": first, "tail": second,
                    "changed_tail_offset": mutation, "positive": exact, "negative": rejected,
                })
    inverse = grade(encode_tags(source, "repeat"), (42,) * (HEAD_LENGTH + TAIL_LENGTH))
    assert inverse["conflict"] == (0, 1, "glyph")
    assert inverse == replay.check(source, "repeat", (42,) * (HEAD_LENGTH + TAIL_LENGTH))
    return controls


def summarize(rows):
    return {
        law: {
            "heads": sum(row["head_exact"] for row in rows if row["law"] == law),
            "pairs": sum(row["conflict"] is None for row in rows if row["law"] == law),
            "qualified": sum(row["qualifies"] for row in rows if row["law"] == law),
        } for law in LAWS
    }


def main():
    start, begun = utc(), perf_counter()
    source_blob = (ROOT / SOURCE_PATH).read_bytes()
    source = load_source(source_blob)
    controls = run_controls(source)
    blobs = {path: (ROOT / path).read_bytes() for path in (TRIGRAMS, MESSAGES, ATLAS)}
    atlas = blobs[ATLAS].decode("utf-8")
    bodies, starts, csv_rows = load_target(blobs[TRIGRAMS])
    legs = atlas_rows(atlas)
    frames, accounting = frames_for({p: len(bodies[p]) for p in NAMES}, starts, legs)
    geometry, independent_frames = replay.audit_geometry(
        blobs[MESSAGES], atlas, NAMES, csv_rows, starts, frames)
    receipt_rows = []
    observed = {frame: frame.extract(bodies[frame.panel]) for frame in frames}
    for law in LAWS:
        tags = encode_tags(source, law)
        assert tags == replay.tags_for(source, law)
        for frame, glyphs in observed.items():
            first = grade(tags, glyphs)
            assert first == replay.check(source, law, independent_frames[frame])
            row = {
                "panel": frame.panel, "head": frame.head, "tail": frame.tail,
                "origins": frames[frame], "law": law, **first,
            }
            if first["conflict"]:
                row["witness"] = []
                for i in first["conflict"][:2]:
                    body_index = frame.positions()[i]
                    cell = geometry[frame.panel][body_index]
                    row["witness"].append({
                        "source_index": i, "tag": tags[i], "body_index": body_index,
                        "glyph": cell.value, "pupils": cell.coordinates,
                    })
            else:
                row["replayed_source"] = source
            receipt_rows.append(row)

    decoys = []
    rng = random.Random(NULL_SEED)
    for _ in range(DRAWS):
        decoy = shuffle_source(source, rng)
        for line, original, index in zip(decoy, source, STEMS):
            assert line[index:index + len(STEM)] == STEM and Counter(line) == Counter(original)
        counts = Counter()
        for law in LAWS:
            tags = encode_tags(decoy, law)
            for glyphs in observed.values():
                result = grade(tags, glyphs)
                assert result == replay.check(decoy, law, glyphs)
                for key, keep in (("head", result["head_exact"]), ("pair", result["conflict"] is None),
                                  ("qualified", result["qualifies"])):
                    counts[f"{law}_{key}"] += int(keep)
        decoys.append({"source": decoy, **counts})

    observed_score = sum(row["qualifies"] for row in receipt_rows)
    matches = sum(sum(decoy[f"{law}_qualified"] for law in LAWS) >= observed_score for decoy in decoys)
    result = {
        "start_utc": start, "end_utc": utc(), "seconds": perf_counter() - begun,
        "source": source, "laws": LAWS, "seeds": {"plants": PLANT_SEED, "nulls": NULL_SEED},
        "inputs": {name: {"bytes": len(blob), "sha256": sha256(blob).hexdigest()}
                   for name, blob in {SOURCE_PATH: source_blob, **blobs}.items()},
        "tagged_source": {law: encode_tags(source, law) for law in LAWS},
        "accounting": accounting, "unique_frames": len(frames),
        "body_lengths": {panel: len(body) for panel, body in bodies.items()},
        "row_pair_starts": starts,
        "target_summary": summarize(receipt_rows), "target_score": observed_score,
        "tail_numerator": 1 + matches, "tail_denominator": 1 + DRAWS,
        "controls": controls, "decoys": decoys, "target": receipt_rows,
    }
    (RESULTS / "primary.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in
                      ("seconds", "accounting", "unique_frames", "target_summary", "tail_numerator")},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()

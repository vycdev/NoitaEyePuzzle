"""Fresh public-prose transfer of the two known-clock conditional studies."""
from __future__ import annotations

import argparse
import codecs
from collections import Counter
import gzip
import json
import random
import re
from time import perf_counter
import unicodedata

import clock_control as clock
import literal
import replay
import screen
import transitions
import trigrams

BOOKS = {"EN": 1400, "FI": 11940}
ANCHOR = {"EN": r"My father['’]s family name being Pirrip", "FI": r"Jukolan talo, eteläisessä Hämeessä"}
CHAPTER = {"EN": r"^ *Chapter [IVXLCDM]+\.? *$", "FI": r"^ *[A-ZÅÄÖ]+ LUKU\.? *$"}
WIDTHS = {"bigrams": (3, 4, 5), "trigrams": (4, 5, 6)}
CASES = 32


def stream(language, role):
    return random.Random(f"W206:prose:{language}:{role}")


def excerpt_metadata(language):
    book = BOOKS[language]
    path = screen.BULK / f"pg{book}_first98304.txt"
    raw = path.read_bytes()
    assert len(raw) == 98304
    text = codecs.getincrementaldecoder("utf-8-sig")().decode(raw, final=False)
    return text, {"public_book": book, "path": str(path.relative_to(screen.ROOT)),
                  "url": f"https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt", **screen.digest(raw)}


def chapters(language, independent=False):
    text, source = excerpt_metadata(language)
    text = text.replace("\r\n", "\n")
    start = re.search(ANCHOR[language], text, flags=re.IGNORECASE).start()
    alphabet = screen.ALPHABETS[language]
    pieces = re.split(CHAPTER[language], text[start:], flags=re.IGNORECASE | re.MULTILINE)
    clean = []
    for piece in pieces:
        normalized = unicodedata.normalize("NFC", piece).upper()
        if independent:
            letters = " ".join(re.findall(f"[{alphabet.strip()}]+", normalized))
        else:
            letters = " ".join("".join(c if c in alphabet else " " for c in normalized).split())
        if letters:
            clean.append(letters)
    source.update(chapters=list(map(len, clean)), narrative_start=start)
    return clean, source


def case(language, index, spec, text, layouts, address_book):
    records = clock.parent_record(language, index, spec, text, layouts, seed_fn=stream)
    if records["status"] != "ok":
        return records
    parent = tuple(bytes(body) for body in records.pop("edited"))
    inverse = clock.inverse(parent)
    records["parent"] = literal.pack(parent)
    records["families"] = {}
    plans = {"bigrams": transitions.prepare_fibers(parent, layouts)[0],
             "trigrams": trigrams.prepare(parent, layouts)[0]}
    for family, sampler in (("bigrams", transitions.draw_from_fibers), ("trigrams", trigrams.draw)):
        positions, widths = address_book[family], WIDTHS[family]
        rng = stream(language, f"packet:{index}:{family}")
        samples, vectors, attempts = [], [], 0
        for _ in range(literal.DRAWS):
            sample, draws = sampler(parent, plans[family], rng)
            attempts += draws
            if sample is None:
                break
            samples.append(literal.pack(sample))
            vectors.append(literal.repeat_counts(clock.inverse(sample), positions, widths))
        family_row = {"status": "ok" if len(samples) == literal.DRAWS else "cap",
                      "samples": samples, "vectors": vectors, "attempts": attempts}
        if family_row["status"] == "ok":
            authentic = literal.repeat_counts(inverse, positions, widths)
            bank = [sum(v) for v in vectors[1:]]
            family_row["authentic"] = authentic
            family_row["tails"] = {"authentic": 1 + sum(n >= sum(authentic) for n in bank),
                                   "pseudo_parent": 1 + sum(n >= sum(vectors[0]) for n in bank)}
            pseudo = literal.unpack(samples[0])
            family_row["moved"] = sum(a != b for p, q in zip(parent, pseudo) for a, b in zip(p, q))
        records["families"][family] = family_row
    return records


def run():
    start = screen.utc()
    tick = perf_counter()
    layouts = screen.make_layout(screen.read_canonical())
    addresses = {name: literal.opportunities(layouts, widths) for name, widths in WIDTHS.items()}
    bulk, compact = {}, {"started_utc": start, "editions": {}}
    for language in screen.ALPHABETS:
        chapters_text, source = chapters(language)
        alphabet = screen.ALPHABETS[language]
        chapter_ranks = [bytes(alphabet.index(c) for c in chapter) for chapter in chapters_text]
        specs, available = screen.tile_windows(language, chapter_ranks, "tile", range(len(chapter_ranks)),
                                               count=CASES, seed_fn=stream)
        rows = [case(language, j, spec, chapter_ranks, layouts, addresses) for j, spec in enumerate(specs)]
        bulk[language] = rows
        outcome = {}
        for family in WIDTHS:
            valid = [row["families"][family] for row in rows
                     if row["status"] == "ok" and row["families"][family]["status"] == "ok"]
            counts = {name: sum(row["tails"][name] <= 5 for row in valid) for name in ("authentic", "pseudo_parent")}
            counts.update(total=len(valid), moved=sum(row["moved"] >= 112 for row in valid))
            counts["pass"] = counts["total"] == CASES and counts["authentic"] >= 24 and counts["pseudo_parent"] <= 2
            outcome[family] = counts
        thin = []
        for row in rows:
            summary = {k: v for k, v in row.items() if k not in ("parent", "edits", "rank_images", "families")}
            if row["status"] == "ok":
                summary["families"] = {name: {k: v for k, v in report.items() if k not in ("samples", "vectors")}
                                       for name, report in row["families"].items()}
            thin.append(summary)
        compact["editions"][language] = {"source": source, "available_tiles": available,
                                         "scores": outcome, "rows": thin}
    compact["bulk"] = screen.seal_packets("prose", bulk)
    compact["runtime_seconds"] = perf_counter() - tick
    compact["ended_utc"] = screen.utc()
    screen.save_json(screen.RESULT / "prose.json", compact)
    print(json.dumps({language: data["scores"] for language, data in compact["editions"].items()}, indent=2))


def constraints(ranks, spans, family):
    return [[literal.graph_keys(body, [interval])[0] if family == "bigrams"
             else trigrams.constraint_signature(body[interval[0]:interval[1]])
             for interval in runs] for body, runs in zip(ranks, spans)]


def audit():
    start = screen.utc()
    tick = perf_counter()
    compact = json.loads((screen.RESULT / "prose.json").read_text())
    spec = compact["bulk"]
    encoded = (screen.ROOT / spec["path"]).read_bytes()
    assert replay.checksum(encoded) == {key: spec[key] for key in ("bytes", "sha256")}
    cohort = json.loads(gzip.decompress(encoded))
    canonical, masks, _ = replay.load_frame()
    spans = [[(m.start(), m.end()) for m in re.finditer(r"1+", "".join("0" if f else "1" for f in mask))]
             for mask in masks]
    receipt = {"started_utc": start, "editions": {}}
    for language, rows in cohort.items():
        chapter_values, source = chapters(language, independent=True)
        assert compact["editions"][language]["source"] == source
        tiles, seen = set(), set()
        totals = {family: Counter() for family in WIDTHS}
        for row, expected in zip(rows, compact["editions"][language]["rows"]):
            assert row["status"] == expected["status"]
            for chapter, address, length in row["specs"]:
                tile = chapter, address // 136
                assert tile not in tiles and address + length <= len(chapter_values[chapter])
                tiles.add(tile)
            if row["status"] != "ok":
                continue
            parent = literal.unpack(row["parent"])
            assert tuple(parent) not in seen
            seen.add(tuple(parent))
            replay.paired_audit({**row, "edited": parent, "template": parent}, canonical, masks,
                                language, chapter_values, split_at=None)
            source_ranks = literal.direct_ranks(parent)
            for family, widths in WIDTHS.items():
                record = row["families"][family]
                saved = expected["families"][family]
                assert record["status"] == saved["status"]
                if record["status"] != "ok":
                    continue
                bank_constraints = constraints(source_ranks, spans, family)
                authentic = literal.direct_repeat_counts(source_ranks, masks, widths)
                assert authentic == saved["authentic"]
                verified = []
                for serial, (payload, vector) in enumerate(zip(record["samples"], record["vectors"])):
                    candidate = literal.unpack(payload)
                    assert {g for body in candidate for g in body} == set(range(83))
                    assert all(a != b for body in candidate for a, b in zip(body, body[1:]))
                    assert all(a == b for p, c, f in zip(parent, candidate, masks)
                               for a, b, fixed in zip(p, c, f) if fixed)
                    ranks = literal.direct_ranks(candidate)
                    assert constraints(ranks, spans, family) == bank_constraints
                    assert literal.direct_repeat_counts(ranks, masks, widths) == vector
                    verified.append(vector)
                    totals[family]["null_packets"] += 1
                    if serial == 0:
                        moved = sum(a != b for p, c in zip(parent, candidate) for a, b in zip(p, c))
                        assert moved == saved["moved"]
                        totals[family]["moved"] += moved >= 112
                assert len(verified) == literal.DRAWS
                for role, candidate in (("authentic", authentic), ("pseudo_parent", verified[0])):
                    others = sorted(sum(v) for v in [candidate, *verified[1:]])
                    tail = len(others) - others.index(sum(candidate))
                    assert tail == saved["tails"][role]
                    totals[family][role] += tail <= 5
        for family, counts in totals.items():
            assert all(compact["editions"][language]["scores"][family][key] == counts[key]
                       for key in ("authentic", "pseudo_parent", "moved"))
        receipt["editions"][language] = totals
    receipt["status"] = "pass"
    receipt["runtime_seconds"] = perf_counter() - tick
    receipt["ended_utc"] = screen.utc()
    screen.save_json(screen.RESULT / "prose_replay.json", receipt)
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("run", "replay"))
    options = parser.parse_args()
    if options.phase == "run":
        run()
    else:
        audit()

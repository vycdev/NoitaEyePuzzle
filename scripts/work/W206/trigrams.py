"""Stronger conditional control based on fixed source trigrams in each free run."""
from __future__ import annotations

import argparse
from collections import Counter
import gzip
from itertools import product
import json
from math import log2, prod
import random
import re
from time import perf_counter

import clock_control as clock
import literal
import replay
import screen
import transitions

WIDTHS = (4, 5, 6)
COUNT = 32


def stream(language, role):
    return random.Random(f"W206:trigrams:{language}:{role}")


def pair_graph(word):
    pairs = list(dict.fromkeys(zip(word, word[1:])))
    indices = {pair: j for j, pair in enumerate(pairs)}
    encoded = bytes(indices[p] for p in zip(word, word[1:]))
    return pairs, encoded, transitions.edges_for(encoded)


def draw_run(pairs, encoded, graph, rng):
    trail = transitions.uniform_trail(graph, encoded[0], encoded[-1], len(encoded), rng)
    resolved = [pairs[i] for i in trail]
    assert all(a[1] == b[0] for a, b in zip(resolved, resolved[1:]))
    return bytes([resolved[0][0], *(b for _, b in resolved)])


def key_trigrams(word):
    return word[:2], word[-2:], tuple(sorted(Counter(zip(word, word[1:], word[2:])).items()))


def finite_checks():
    rng = random.Random("W206:trigrams:finite")
    n_words, n_fibers = 0, 0
    for length in range(2, 10):
        counts, examples = Counter(), {}
        for word in product(range(3), repeat=length):
            condition = key_trigrams(word)
            if condition not in examples:
                examples[condition] = word
            counts[condition] += 1
        for key, count in counts.items():
            bindings, edges, graph = pair_graph(examples[key])
            assert transitions.fiber_size(edges) == count
            assert key_trigrams(tuple(draw_run(bindings, edges, graph, rng))) == key
        n_words += 3 ** length
        n_fibers += len(counts)
    return {"ternary_words": n_words, "distinct_fibers": n_fibers}


def prepare(parent, layouts):
    body_plans, fiber_sizes = [], []
    for row, layout in zip(clock.inverse(parent), layouts):
        plans, sizes = [], []
        for interval in transitions.runs(layout):
            if len(interval) == 1:
                sizes.append(1)
                continue
            word = row[interval.start:interval.stop]
            pairs, encoded, graph = pair_graph(word)
            plans.append((interval, pairs, encoded, graph))
            sizes.append(transitions.fiber_size(encoded))
        body_plans.append(plans)
        fiber_sizes.append(sizes)
    return body_plans, fiber_sizes


def draw(parent, plans, rng):
    for attempt in range(1, screen.CAP + 1):
        sample = []
        for base, runs in zip(parent, plans):
            current = bytearray(base)
            for interval, pairs, encoded, graph in runs:
                new = draw_run(pairs, encoded, graph, rng)
                current[interval.start:interval.stop] = bytes((c + i) % 83 for i, c in zip(interval, new))
            assert screen.no_doubles(current)
            sample.append(bytes(current))
        if set().union(*sample) == screen.GLYPH_SET:
            return sample, attempt
    return None, screen.CAP


def case(language, index, spec, runes, layouts, addresses):
    row = clock.parent_record(language, index + 100, spec, runes, layouts, seed_fn=stream)
    if row["status"] != "ok":
        return row
    parent = tuple(bytes(body) for body in row.pop("edited"))
    plans, sizes = prepare(parent, layouts)
    base = literal.repeat_counts(clock.inverse(parent), addresses, WIDTHS)
    rng = stream(language, f"packet:{index}:trigram")
    stored, vectors, movements = [], [], []
    rounds = 0
    for _ in range(literal.DRAWS):
        sample, attempts = draw(parent, plans, rng)
        rounds += attempts
        if sample is None:
            row["status"] = "fiber_cap"
            break
        stored.append(literal.pack(sample))
        vectors.append(literal.repeat_counts(clock.inverse(sample), addresses, WIDTHS))
        movements.append(sum(a != b for p, q in zip(parent, sample) for a, b in zip(p, q)))
    row.update(parent=literal.pack(parent), samples=stored, sample_vectors=vectors, attempts=rounds,
               fiber_sizes=sizes, product_fiber_log2=log2(prod(prod(body) for body in sizes)), parent_vector=base)
    if row["status"] == "ok":
        bank = [sum(v) for v in vectors[1:]]
        a_tail = 1 + sum(value >= sum(base) for value in bank)
        n_tail = 1 + sum(value >= sum(vectors[0]) for value in bank)
        row["result"] = {
            "authentic_tail": a_tail, "pseudo_parent_tail": n_tail,
            "authentic_hit": a_tail <= 10, "pseudo_parent_hit": n_tail <= 10,
            "pseudo_parent_movement": movements[0], "mean_movement": sum(movements) / len(movements),
        }
    return row


def run():
    start = screen.utc()
    tick = perf_counter()
    small = finite_checks()
    layouts = screen.make_layout(screen.read_canonical())
    addresses = literal.opportunities(layouts, WIDTHS)
    compact = {"started_utc": start, "finite_control": small, "editions": {}}
    bulk = {}
    for language in screen.ALPHABETS:
        runes, source = screen.read_runes(language)
        specifications = clock.fresh_windows(language, runes, "hold", range(25, 50),
                                              skip=1296, count=COUNT, seed_fn=stream)
        rows = [case(language, j, spec, runes, layouts, addresses) for j, spec in enumerate(specifications)]
        valid = [row for row in rows if row["status"] == "ok"]
        hits = sum(row["result"]["authentic_hit"] for row in valid)
        controls = sum(row["result"]["pseudo_parent_hit"] for row in valid)
        moved = sum(row["result"]["pseudo_parent_movement"] >= 112 for row in valid)
        compact["editions"][language] = {
            "source": source, "counts": {"authentic": hits, "pseudo_parent": controls, "total": len(valid),
                                        "moved": moved, "pass": len(valid) == COUNT and hits >= 24 and controls <= 3,
                                        "mobile_negative": len(valid) == COUNT and moved >= 28},
            "rows": [{key: value for key, value in row.items()
                      if key not in ("parent", "samples", "sample_vectors", "rank_images", "edits")}
                     for row in rows],
        }
        bulk[language] = rows
    compact["bulk"] = screen.seal_packets("trigrams", bulk)
    compact["runtime_seconds"] = perf_counter() - tick
    compact["ended_utc"] = screen.utc()
    screen.save_json(screen.RESULT / "trigrams.json", compact)
    print(json.dumps({language: data["counts"] for language, data in compact["editions"].items()}, indent=2))


def constraint_signature(word):
    return (word[:2], word[-2:], Counter(word),
            Counter(word[i:i + 2] for i in range(len(word) - 1)),
            Counter(word[i:i + 3] for i in range(len(word) - 2)))


def audit():
    start = screen.utc()
    tick = perf_counter()
    compact = json.loads((screen.RESULT / "trigrams.json").read_text())
    spec = compact["bulk"]
    encoded = (screen.ROOT / spec["path"]).read_bytes()
    assert replay.checksum(encoded) == {key: spec[key] for key in ("bytes", "sha256")}
    pairs = json.loads(gzip.decompress(encoded))
    canonical, masks, _ = replay.load_frame()
    spans = [[(m.start(), m.end()) for m in re.finditer(r"1+", "".join("0" if f else "1" for f in flags))]
             for flags in masks]
    filenames = ("calibration", "clock", "transitions", "literal", "conditional")
    earlier = [json.loads((screen.RESULT / f"{name}.json").read_text()) for name in filenames]
    summary = {"started_utc": start, "editions": {}}
    for language, rows in pairs.items():
        seen = set()
        for prior, key in zip(earlier, ("records", "rows", "rows", "rows", "rows")):
            for row in prior["editions"][language][key]:
                seen.update((rune, start // 136) for rune, start, _ in row["specs"])
        counts = Counter()
        runes = replay.book_runes(language, compact["editions"][language]["source"])
        run_fibers = checked = small_sizes = 0
        for row, saved in zip(rows, compact["editions"][language]["rows"]):
            assert row["status"] == saved["status"]
            for rune, address, _ in row["specs"]:
                tile = rune, address // 136
                assert rune >= 25 and tile not in seen
                seen.add(tile)
            if row["status"] != "ok":
                continue
            parent = literal.unpack(row["parent"])
            replay.paired_audit({**row, "edited": parent, "template": parent}, canonical, masks,
                                language, runes)
            raw = literal.direct_ranks(parent)
            base = literal.direct_repeat_counts(raw, masks, WIDTHS)
            assert base == saved["parent_vector"]
            expected = []
            for sequence, runs, sizes in zip(raw, spans, row["fiber_sizes"]):
                signatures = []
                for (a, b), size in zip(runs, sizes):
                    subword = sequence[a:b]
                    signatures.append(constraint_signature(subword))
                    if len(subword) == 1:
                        assert size == 1
                    elif len(subword) <= 9 or size <= 4:
                        edges = list(zip(subword[:-1], subword[1:]))
                        transitions.verify_small_counts(edges, size)
                        small_sizes += 1
                expected.append(signatures)
            valid = []
            for index, (encoded, predicted) in enumerate(zip(row["samples"], row["sample_vectors"])):
                candidate = literal.unpack(encoded)
                assert {g for body in candidate for g in body} == set(range(83))
                assert not any(a == b for body in candidate for a, b in zip(body, body[1:]))
                assert all(a == b for p, c, mask in zip(parent, candidate, masks)
                           for a, b, fixed in zip(p, c, mask) if fixed)
                unclocked = literal.direct_ranks(candidate)
                actual = [[constraint_signature(wire[a:b]) for a, b in runs]
                          for wire, runs in zip(unclocked, spans)]
                assert actual == expected
                run_fibers += sum(map(len, spans))
                vector = literal.direct_repeat_counts(unclocked, masks, WIDTHS)
                assert vector == predicted, (language, row["id"], index)
                valid.append(vector)
                checked += 1
                if index == 0:
                    movement = sum(a != b for p, c in zip(parent, candidate) for a, b in zip(p, c))
                    assert movement == saved["result"]["pseudo_parent_movement"]
                    counts["moved"] += movement >= 112
            assert len(valid) == literal.DRAWS
            for role, vector in (("authentic", base), ("pseudo_parent", valid[0])):
                scores = sorted(sum(other) for other in [vector, *valid[1:]])
                tail = len(scores) - scores.index(sum(vector))
                assert tail == saved["result"][f"{role}_tail"]
                counts[role] += tail <= 10
        assert all(compact["editions"][language]["counts"][key] == n for key, n in counts.items())
        summary["editions"][language] = {
            "replayed_nulls": checked, "matched_trigram_fibers": run_fibers,
            "small_fiber_counts_replayed": small_sizes, "counts": counts,
        }
    summary["status"] = "pass"
    summary["runtime_seconds"] = perf_counter() - tick
    summary["ended_utc"] = screen.utc()
    screen.save_json(screen.RESULT / "trigrams_replay.json", summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("run", "replay"))
    options = parser.parse_args()
    if options.phase == "run":
        run()
    else:
        audit()

"""Test literal source windows for the independently phased carried pairs."""

import json
from pathlib import Path
from time import perf_counter, process_time

from carry import OUTPUT as CARRY_RECEIPT, grammar
from source_masks import count_patterns, equalities
from source_openings import OUTPUT as OPENING_RECEIPT, max_depths, prefix_library, relationships, resolve
from structure import phase_wire
from trial import LENGTHS, RESERVED, ROOT, eye_bodies, make_chart, sha256, source_texts

OUTPUT = ROOT / "results/work/W238/relaxed_pairs.json"
PLANTED = RESERVED[1]


def pattern(wire, pair):
    assert wire[0] not in pair
    return bytes(rank in pair for rank in wire[1:])


def test_plant(stream, offset, prefixes):
    chart, _ = make_chart("", PLANTED)
    inverse = {letter: rank for rank, letter in chart.items()}
    texts = [stream[offset:offset + length] for length in LENGTHS]
    wires = [phase_wire(text, inverse, PLANTED if j % 2 == 0 else PLANTED[::-1], True)
             for j, text in enumerate(texts)]
    assert grammar(wires, PLANTED)[2]
    pairs = relationships(wires)
    depths = max_depths(wires, pairs)
    domains = []
    for wire, depth, text in zip(wires, depths, texts):
        mask = pattern(wire, PLANTED)
        assert mask == equalities(text)
        domain, occurrences = prefixes(mask, depth)
        assert occurrences and text[:depth] in domain
        domains.append(domain)
    root = min(depth for _, _, depth in pairs)
    assert texts[0][:root] in resolve(wires, domains, pairs)


def main():
    start, cpu = perf_counter(), process_time()
    _, wires, _ = eye_bodies()
    pairs = relationships(wires)
    depths = max_depths(wires, pairs)
    carried_run = json.loads(CARRY_RECEIPT.read_text(encoding="utf-8"))
    candidates = [tuple(row["pair"]) for row in carried_run["results"] if row["free_body_start_legal"]]
    assert all(grammar(wires, pair)[2] for pair in candidates)
    openings = json.loads(OPENING_RECEIPT.read_text(encoding="utf-8"))
    streams = source_texts()
    arms = []
    for arm in openings["arms"]:
        language, view = arm["language"], arm["view"]
        spaced = streams[language]
        stream = spaced if view == "collapsed spaces" else spaced.replace(" ", "")
        prefixes = prefix_library(stream)
        rows = [{"pair": pair, "domains": [], "counts": []} for pair in candidates]
        equality = equalities(stream)
        for wire, depth in zip(wires, depths):
            masks = [pattern(wire, pair) for pair in candidates]
            verified = count_patterns(equality, set(masks))
            for row, mask in zip(rows, masks):
                domain, count = prefixes(mask, depth)
                assert count == verified[mask]
                row["domains"].append(domain)
                row["counts"].append(count)
        for row in rows:
            row["all_nine_masks"] = all(row["counts"])
            row["shared_opening"] = bool(resolve(wires, row.pop("domains"), pairs))
        for plant in arm["known_marker_plants"]:
            test_plant(stream, plant["offset"], prefixes)
        arms.append({
            "language": language, "view": view, "rows": rows,
            "known_pair_plants": len(arm["known_marker_plants"]),
        })
        prefixes.cache_clear()
    receipt = {
        "script_sha256": sha256(Path(__file__).read_bytes()), "arms": arms,
        "wall_seconds": perf_counter() - start, "cpu_seconds": process_time() - cpu,
    }
    OUTPUT.write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    for arm in arms:
        print(arm["language"], arm["view"],
              sum(row["all_nine_masks"] for row in arm["rows"]),
              sum(row["shared_opening"] for row in arm["rows"]))


if __name__ == "__main__":
    main()

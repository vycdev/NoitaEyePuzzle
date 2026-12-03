"""Verify physical swaps, independent supplied-key decoding and arrow certificates."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W121"
ORDER = 83
VERTICES = 13
WINDOW = 24
BOOKS = {
    "en": "kalevala_english_pg5186.txt",
    "fi": "kalevala_finnish_pg7000.txt",
}


def edge_index(a, b):
    a, b = min(a, b), max(a, b)
    return a * (2 * VERTICES - a - 1) // 2 + b - a - 1


def edge_swaps(a, b):
    return [(edge_index(a, i), edge_index(b, i)) for i in range(VERTICES) if i not in (a, b)]


def checked_tape(tape):
    assert [i for i, _ in tape] == list(range(ORDER - 1, 0, -1))
    assert all(0 <= j <= i for i, j in tape)
    return tape


def receive(outputs, key, override=None, override_tape=None):
    """Decrypt by physical glyph location, applying literal in-place swaps."""
    deck = list(key["deck"])
    assert sorted(deck) == list(range(ORDER))
    readers = {site: letter for letter, site in key["readers"].items()}
    assert len(readers) == len(key["readers"]) == len(key["vertex_swaps"])
    assert readers.keys() <= set(range(ORDER))
    shared = checked_tape(key["shared_swap_tape"])
    if override is not None:
        override_tape = checked_tape(override_tape)
    actions = {}
    for letter, (a, b) in key["vertex_swaps"].items():
        assert 0 <= a < b < VERTICES
        actions[letter] = edge_swaps(a, b)
        assert len(set(i for pair in actions[letter] for i in pair)) == 22
    decoded = []
    frames = []
    for glyph in outputs:
        site = deck.index(glyph)
        letter = readers[site]
        decoded.append(letter)
        frames.append(deck[:])
        for i, j in shared:
            deck[i], deck[j] = deck[j], deck[i]
        chosen = override_tape if letter == override else actions[letter]
        for i, j in chosen:
            deck[i], deck[j] = deck[j], deck[i]
    return "".join(decoded), frames


def unordered_components(pairs):
    adjacent = {}
    for a, b in pairs:
        adjacent.setdefault(a, set()).add(b)
        adjacent.setdefault(b, set()).add(a)
    pending = set(adjacent)
    while pending:
        component = {pending.pop()}
        boundary = list(component)
        while boundary:
            for new in adjacent[boundary.pop()] & pending:
                pending.remove(new)
                component.add(new)
                boundary.append(new)
        yield component


def classify(rows):
    pairs = {(a, b) for _, _, a, b in rows}
    domain = {a for a, _ in pairs}
    image = {b for _, b in pairs}
    assert len(domain) == len(image) == len(pairs)
    paths = Counter()
    cycles = Counter()
    for component in unordered_components(pairs):
        sizes = cycles if component <= domain and component <= image else paths
        sizes[str(len(component))] += 1
    kinds = set()
    if any(int(size) >= 4 for size in paths):
        kinds.add("open_chain")
    if any(int(size) >= 4 for size in cycles):
        kinds.add("long_cycle")
    if cycles["2"] and cycles["3"]:
        kinds.add("mixed_cycles")
    return len(pairs), paths, cycles, kinds


def check_view(view, rows):
    distinct, paths, cycles, kinds = classify(rows)
    assert distinct == view["distinct"]
    assert paths == view["path_lengths"] and cycles == view["cycle_lengths"]
    assert kinds == view["witnesses"].keys()
    known = set(map(tuple, rows))
    count = 0
    for kind, chains in view["witnesses"].items():
        lengths = []
        for chain in chains:
            assert all(tuple(row) in known for row in chain)
            assert all(a[3] == b[2] for a, b in zip(chain, chain[1:]))
            assert len({row[2] for row in chain}) == len(chain)
            closed = chain[0][2] == chain[-1][3]
            assert closed == (kind != "open_chain")
            if not closed:
                assert chain[-1][3] not in {row[2] for row in chain}
            lengths.append(len(chain))
        if kind == "open_chain":
            assert lengths == [3]
        elif kind == "long_cycle":
            assert len(lengths) == 1 and lengths[0] >= 4
        else:
            assert lengths == [2, 3]
        count += sum(lengths)
    return count


def check_packets(cases):
    counters = Counter()
    for case in cases:
        left, left_frames = receive(case["left_outputs"], case["key"])
        assert left == case["left"]
        assert len(left) == WINDOW + case["width"]
        counters["left_characters"] += len(left)
        suffix = left[WINDOW:]
        donor = case["arms"]["single"]["source"][23]
        assert donor not in left
        for name, result in case["arms"].items():
            override = donor if name == "unrestricted" else None
            right, right_frames = receive(
                result["outputs"], case["key"], override, case["key"]["unrestricted_swap_tape"]
            )
            assert right == result["source"] and right[WINDOW:] == suffix
            diffs = [i for i, (a, b) in enumerate(zip(left, right)) if a != b]
            assert diffs == ([19, 23] if name == "double" else [23])
            if name == "double":
                assert right[19] not in left and right[19] != donor
            assert right[23] == donor
            fixed_rows = []
            oracle_rows = []
            for i in range(WINDOW, len(left)):
                a, b = case["left_outputs"][i], result["outputs"][i]
                site = left_frames[i].index(a)
                assert site == right_frames[i].index(b)
                fixed_rows.append((i, site, a, b))
                assert all(result["oracle_map"][x] == y for x, y in zip(left_frames[i], right_frames[i]))
                if i == WINDOW:
                    oracle_rows = [(i, s, x, y) for s, (x, y) in enumerate(zip(left_frames[i], right_frames[i]))]
                counters["oracle_arrow_clocks"] += ORDER
            counters["certificate_arrows"] += check_view(result["fixed"], fixed_rows)
            counters["certificate_arrows"] += check_view(result["oracle"], oracle_rows)
            counters["fixed_arrow_clocks"] += len(fixed_rows)
            counters["right_characters"] += len(right)
            counters["packets"] += 1
    return counters


def check_all_13_vertex_pairs():
    """Explicitly move edge labels by vertex swaps and count fixed points and powers."""
    swaps = list(combinations(range(VERTICES), 2))
    tapes = {swap: edge_swaps(*swap) for swap in swaps}
    counts = Counter()
    for a in swaps:
        for b in swaps:
            moved = list(range(ORDER))
            for i, j in tapes[a] + tapes[b]:
                moved[i], moved[j] = moved[j], moved[i]
            fixed = sum(i == j for i, j in enumerate(moved))
            if a == b:
                assert fixed == ORDER
                counts["identity"] += 1
            elif set(a) & set(b):
                assert fixed == 50 and all(moved[moved[moved[i]]] == i for i in range(ORDER))
                counts["3^11"] += 1
            else:
                assert fixed == 43 and all(moved[moved[i]] == i for i in range(ORDER))
                counts["2^20"] += 1
    return counts


def main():
    start = perf_counter()
    raw = (OUT / "main.json").read_bytes()
    main_receipt = json.loads(raw)
    for lang, filename in BOOKS.items():
        path = ROOT / "data/reference_texts" / filename
        assert sha256(path.read_bytes()).hexdigest() == main_receipt["source_sha256"][lang]
    assert sha256(Path(__file__).with_name("screen.py").read_bytes()).hexdigest() == main_receipt["script_sha256"]
    result = {
        "main_sha256": sha256(raw).hexdigest(),
        "packets": check_packets(main_receipt["cases"]),
        "all_13_vertex_pairs": check_all_13_vertex_pairs(),
        "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "seconds_before_write": perf_counter() - start,
    }
    with (OUT / "replay.json").open("x", encoding="utf-8") as handle:
        json.dump(result, handle, sort_keys=True, indent=2)
        handle.write("\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

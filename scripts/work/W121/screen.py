"""Screen the relative edge-card permutation after a known fork."""

from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations, product
import json
from pathlib import Path
from random import Random
import re
from time import perf_counter
import unicodedata


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W121"
BOOKS = {
    "en": ("kalevala_english_pg5186.txt", "abcdefghijklmnopqrstuvwxyz"),
    "fi": ("kalevala_finnish_pg7000.txt", "abcdefghijklmnopqrstuvwxyzäöå"),
}
ROMANS = (
    "XXVI XXVII XXVIII XXIX XXX XXXI XXXII XXXIII XXXIV XXXV XXXVI XXXVII XXXVIII "
    "XXXIX XL XLI XLII XLIII XLIV XLV XLVI XLVII XLVIII XLIX L"
).split()
WIDTHS = (25, 26, 27, 28, 28, 30, 33, 34)
WINDOW = 24
EARLIER, FINAL = 19, 23
ORDER = 83
VERTICES = 13
ARMS = ("single", "double", "unrestricted")


def save(name, value):
    with (OUT / name).open("x", encoding="utf-8") as handle:
        json.dump(value, handle, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
        handle.write("\n")


def book_path(language):
    return ROOT / "data/reference_texts" / BOOKS[language][0]


def read_runes(language):
    # This verse extraction follows the section boundaries used by W109.
    raw = book_path(language).read_bytes()
    lines = raw.decode("utf-8-sig").splitlines()
    if language == "en":
        headings = [lines.index(f"RUNE {name}.") for name in ROMANS]
        end = lines.index("EPILOGUE", headings[-1])
    else:
        start = lines.index("    Kuudeskolmatta runo")
        end = next(i for i, line in enumerate(lines) if line.startswith("*** END OF"))
        headings = [i for i in range(start, end) if re.fullmatch(r"    \S+ runo", lines[i])]
        assert lines[headings[-1]] == "    Viideskymmenes runo"
    assert len(headings) == len(ROMANS) and headings == sorted(headings)
    alphabet = set(BOOKS[language][1])
    runes = {}
    for number, (a, b) in enumerate(zip(headings, headings[1:] + [end]), 26):
        if language == "en":
            title_end = next(i for i in range(a + 1, b) if not lines[i].strip())
            assert all(line.isupper() for line in lines[a + 1:title_end])
            a = title_end
        verse = unicodedata.normalize("NFC", "\n".join(lines[a + 1:b]).lower())
        runes[number] = "".join(letter for letter in verse if letter in alphabet)
    return runes, sha256(raw).hexdigest()


def rng(language, rune, role, cohort="main"):
    material = f"W121/v1/{cohort}/{language}/{rune}/{role}".encode("ascii")
    return Random(int.from_bytes(sha256(material).digest(), "big"))


def compose(left, right):
    return tuple(left[i] for i in right)


def transposition(size, pair):
    images = list(range(size))
    a, b = pair
    images[a], images[b] = b, a
    return tuple(images)


def edge_permutation(vertices, vertex_map, padding):
    edges = list(combinations(range(vertices), 2))
    indices = {edge: i for i, edge in enumerate(edges)}
    images = tuple(indices[tuple(sorted((vertex_map[x], vertex_map[y])))] for x, y in edges)
    return images + tuple(range(len(edges), len(edges) + padding))


def shuffled(size, generator):
    moves = [(i, generator.randrange(i + 1)) for i in range(size - 1, 0, -1)]
    images = list(range(size))
    for i, j in moves:
        images[i], images[j] = images[j], images[i]
    return tuple(images), moves


def relative(left, right):
    relation = [None] * len(left)
    for a, b in zip(left, right):
        relation[a] = b
    return tuple(relation)


def decompose(arrows):
    """Return canonical open paths and closed cycles, omitting unused labels."""
    incoming = set(arrows.values())
    assert len(incoming) == len(arrows)
    seen = set()
    paths = []
    for start in sorted(arrows.keys() - incoming):
        path = [start]
        while path[-1] in arrows:
            path.append(arrows[path[-1]])
        seen.update(path)
        paths.append(path)
    cycles = []
    for start in sorted(arrows):
        if start in seen:
            continue
        cycle = [start]
        while arrows[cycle[-1]] != start:
            cycle.append(arrows[cycle[-1]])
        seen.update(cycle)
        cycles.append(cycle)
    return paths, cycles


def obstruction_vertices(paths, cycles):
    for path in paths:
        if len(path) >= 4:
            yield "open_chain", [path[:4]]
            break
    for cycle in cycles:
        if len(cycle) >= 4:
            yield "long_cycle", [cycle + [cycle[0]]]
            break
    two = next((cycle for cycle in cycles if len(cycle) == 2), None)
    three = next((cycle for cycle in cycles if len(cycle) == 3), None)
    if two is not None and three is not None:
        yield "mixed_cycles", [two + [two[0]], three + [three[0]]]


def witnessed_map(rows):
    """Rows are (clock, site, left glyph, right glyph) from one disclosure mode."""
    arrows = {}
    first = {}
    for clock, site, left, right in rows:
        if left in arrows:
            assert arrows[left] == right
        else:
            arrows[left] = right
            first[left] = (clock, site, left, right)
    paths, cycles = decompose(arrows)
    return {
        "distinct": len(arrows),
        "path_lengths": dict(Counter(map(len, paths))),
        "cycle_lengths": dict(Counter(map(len, cycles))),
        "witnesses": {
            kind: [[first[a] for a in chain[:-1]] for chain in chains]
            for kind, chains in obstruction_vertices(paths, cycles)
        },
    }


def predicted_shape(vertices, padding, a, b):
    size = vertices * (vertices - 1) // 2 + padding
    if a == b:
        return {1: size}
    if set(a).isdisjoint(b):
        fixed = (vertices - 4) * (vertices - 5) // 2 + 2 + padding
        return {1: fixed, 2: (size - fixed) // 2}
    fixed = (vertices - 3) * (vertices - 4) // 2 + padding
    return {1: fixed, 3: (size - fixed) // 3}


def toy_actions():
    cases = Counter()
    for vertices in (4, 5):
        size = vertices * (vertices - 1) // 2 + 1
        swaps = list(combinations(range(vertices), 2))
        shifts = [tuple((i + change) % size for i in range(size)) for change in (0, 1, -1)]
        deck = tuple(reversed(range(size)))
        for a, b in product(swaps, repeat=2):
            ta, tb = (transposition(vertices, swap) for swap in (a, b))
            physical_a = compose(deck, edge_permutation(vertices, ta, 1))
            physical_b = compose(deck, edge_permutation(vertices, tb, 1))
            at_physical_a = {glyph: i for i, glyph in enumerate(deck)}
            vertex_product = edge_permutation(vertices, compose(tb, ta), 1)
            predicted = tuple(deck[vertex_product[at_physical_a[glyph]]] for glyph in range(size))
            for shift in shifts:
                observed = relative(compose(physical_a, shift), compose(physical_b, shift))
                assert observed == predicted
                paths, cycles = decompose(dict(enumerate(observed)))
                assert not paths and Counter(map(len, cycles)) == predicted_shape(vertices, 1, a, b)
                cases[str(vertices)] += 1
    return cases


def tiny_completions():
    """An exhaustive extension oracle by projection of every six-label permutation."""
    size = 6
    domains = [d for width in range(size + 1) for d in combinations(range(size), width)]
    completions = {}
    for full in permutations(range(size)):
        square = tuple(full[full[i]] for i in range(size))
        valid = all(i == square[i] for i in range(size)) or all(
            i == full[square[i]] for i in range(size)
        )
        for domain in domains:
            view = tuple((i, full[i]) for i in domain)
            completions[view] = valid or completions.get(view, False)
    counts = Counter()
    misses = {}
    for view, valid in completions.items():
        paths, cycles = decompose(dict(view))
        witnesses = dict(obstruction_vertices(paths, cycles))
        assert not (witnesses and valid)
        name = "obstructed" if witnesses else "completable" if valid else "missed"
        counts[name] += 1
        if name == "missed" and "first" not in misses:
            misses["first"] = view
    return {"size": size, "counts": counts, "examples": misses}


def emit(source, key, actions):
    deck = tuple(key["deck"])
    outputs = []
    frames = []
    for letter in source:
        outputs.append(deck[key["readers"][letter]])
        frames.append(deck)
        deck = compose(deck, actions[letter])
    return outputs, frames


def packet(language, rune, verse, width, cohort="main"):
    alphabet = BOOKS[language][1]
    source_rng = rng(language, rune, "source", cohort)
    offset = source_rng.randrange(len(verse) - WINDOW - width + 1)
    left = verse[offset:offset + WINDOW + width]
    donors = "".join(letter for letter in alphabet if letter not in left)
    early, late = source_rng.sample(donors, 2)
    single = left[:FINAL] + late + left[FINAL + 1:]
    double = single[:EARLIER] + early + single[EARLIER + 1:]

    deck_rng = rng(language, rune, "deck", cohort)
    step_rng = rng(language, rune, "shuffle", cohort)
    action_rng = rng(language, rune, "edge-actions", cohort)
    readers_rng = rng(language, rune, "readers", cohort)
    card_rng = rng(language, rune, "unrestricted", cohort)
    possible_swaps = tuple(combinations(range(VERTICES), 2))
    vertex_swaps = {letter: action_rng.choice(possible_swaps) for letter in alphabet}
    shared, shared_tape = shuffled(ORDER, step_rng)
    card_action, card_tape = shuffled(ORDER, card_rng)
    actions = {
        letter: compose(shared, edge_permutation(VERTICES, transposition(VERTICES, swap), 5))
        for letter, swap in vertex_swaps.items()
    }
    key = {
        "deck": deck_rng.sample(range(ORDER), ORDER),
        "readers": dict(zip(alphabet, readers_rng.sample(range(ORDER), len(alphabet)))),
        "vertex_swaps": vertex_swaps,
        "shared_swap_tape": shared_tape,
        "unrestricted_swap_tape": card_tape,
    }
    left_outputs, left_frames = emit(left, key, actions)
    results = {}
    for arm, source in zip(ARMS, (single, double, single)):
        arm_actions = actions
        if arm == "unrestricted":
            arm_actions = {**actions, late: compose(shared, card_action)}
        right_outputs, right_frames = emit(source, key, arm_actions)
        oracle = relative(left_frames[WINDOW], right_frames[WINDOW])
        assert all(relative(a, b) == oracle for a, b in zip(left_frames[WINDOW:], right_frames[WINDOW:]))
        if arm == "single":
            expected = predicted_shape(VERTICES, 5, vertex_swaps[left[FINAL]], vertex_swaps[late])
            assert Counter(map(len, decompose(dict(enumerate(oracle)))[1])) == expected
        fixed_rows = [
            (i, key["readers"][left[i]], left_outputs[i], right_outputs[i])
            for i in range(WINDOW, len(left))
        ]
        results[arm] = {
            "source": source,
            "outputs": right_outputs,
            "fixed": witnessed_map(fixed_rows),
            "oracle": witnessed_map([
                (WINDOW, site, a, b)
                for site, (a, b) in enumerate(zip(left_frames[WINDOW], right_frames[WINDOW]))
            ]),
            "oracle_map": oracle,
        }
    return {
        "language": language, "rune": rune, "offset": offset, "width": width,
        "left": left, "left_outputs": left_outputs, "key": key, "arms": results,
    }


def summarize(packets):
    result = {}
    for arm in packets[0]["arms"]:
        summary = {}
        for mode in ("fixed", "oracle"):
            selected = [p for p in packets if p["arms"][arm][mode]["witnesses"]]
            summary[mode] = {
                "obstructions": len(selected),
                "by_language": Counter(p["language"] for p in selected),
                "by_type": Counter(kind for p in selected for kind in p["arms"][arm][mode]["witnesses"]),
            }
        summary["oracle_only"] = sum(
            bool(p["arms"][arm]["oracle"]["witnesses"]) and not p["arms"][arm]["fixed"]["witnesses"]
            for p in packets
        )
        result[arm] = summary
    return result


def main():
    start = perf_counter()
    toy = toy_actions()
    tiny = tiny_completions()
    preflight_seconds = perf_counter() - start
    cases = []
    hashes = {}
    for language in BOOKS:
        runes, hashes[language] = read_runes(language)
        for rune, width in enumerate(WIDTHS, 26):
            cases.append(packet(language, rune, runes[rune], width))
    receipt = {
        "source_sha256": hashes,
        "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "toy": toy,
        "tiny": tiny,
        "cases": cases,
        "summary": summarize(cases),
        "preflight_seconds": preflight_seconds,
        "seconds_before_write": perf_counter() - start,
    }
    save("main.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "cases"}, indent=2))


if __name__ == "__main__":
    main()

"""Verify when guarded emissions are safe inputs to the edge-card certificate."""

from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from time import perf_counter

from inventory import allowed, as_fisher_yates, complete, shape_by_powers, tape_to_map
from replay import classify, edge_index, edge_swaps
from screen import (
    BOOKS, ORDER, OUT, VERTICES, WINDOW, compose, decompose, edge_permutation,
    obstruction_vertices, packet, read_runes, relative, rng, save, transposition,
)


VARIANTS = {
    "context": (3, False), "context_guard": (3, True), "fixed_guard": (0, True),
}
EXTENSION_CAP = 200_000


def emit_step(deck, previous, history, letter, readers, spare, guard, actions):
    reader = (sum(history) - letter) % len(readers) if history else letter
    site = readers[reader]
    if guard and deck[site] == previous:
        site = spare
    glyph = deck[site]
    updated = (compose(deck, actions[letter]), glyph, (history + (letter,))[1:])
    return glyph, site, updated


def emit_trace(source, opening, readers, spare, context, guard, actions):
    state = (opening, None, (0,) * context)
    positions = []
    outputs = []
    decks = []
    for letter in source:
        decks.append(state[0])
        glyph, site, state = emit_step(*state, letter, readers, spare, guard, actions)
        positions.append(site)
        outputs.append(glyph)
    return outputs, positions, decks


def receive_trace(outputs, opening, readers, spare, context, guard, shared, moves):
    """Decode by glyph location and physically execute the independent swap tapes."""
    deck = list(opening)
    previous = None
    history = [0] * context
    text = []
    sites = []
    for glyph in outputs:
        site = deck.index(glyph)
        sites.append(site)
        nominal = deck.index(previous) if guard and site == spare else site
        read_index = readers.index(nominal)
        letter = (sum(history) - read_index) % len(readers) if context else read_index
        if guard:
            assert glyph != previous
            assert (nominal != site) == (deck[nominal] == previous)
        text.append(letter)
        history = (history + [letter])[1:]
        previous = glyph
        for i, j in shared + moves[letter]:
            deck[i], deck[j] = deck[j], deck[i]
    return text, sites


def grade_slice(left, right, oracle, size, inventory=None):
    arrows = list(zip(left, right))
    mapping = dict(arrows)
    backwards = {b: a for a, b in arrows}
    wrong = sum(oracle[a] != b for a, b in arrows)
    if len(mapping) != len(backwards) or len(set(arrows)) != len(mapping):
        return {"conflict": True, "wrong_clocks": wrong, "distinct": len(mapping)}
    paths, cycles = decompose(mapping)
    kinds = dict(obstruction_vertices(paths, cycles))
    assert classify([(0, a, a, b) for a, b in arrows])[3] == kinds.keys()
    result = {"primary": sorted(kinds), "wrong_clocks": wrong, "distinct": len(mapping)}
    if inventory is not None:
        result["exact"] = not complete(mapping, size, inventory)[0]
    return result


def source_grades(case):
    key = case["key"]
    alphabet = BOOKS[case["language"]][1]
    sources = [
        [alphabet.index(letter) for letter in branch]
        for branch in (case["left"], case["arms"]["single"]["source"])
    ]
    readers = [key["readers"][letter] for letter in alphabet]
    spare = min(set(range(ORDER)) - set(readers))
    shared = tape_to_map(key["shared_swap_tape"])
    moves = [edge_swaps(*key["vertex_swaps"][letter]) for letter in alphabet]
    actions = [compose(shared, edge_permutation(
        VERTICES, transposition(VERTICES, key["vertex_swaps"][letter]), 5
    )) for letter in alphabet]
    inventory = allowed(VERTICES, 5)
    oracle = case["arms"]["single"]["oracle_map"]
    results = {}
    for name, (context, guard) in VARIANTS.items():
        outputs = []
        sites = []
        for source in sources:
            ciphertext, visited, decks = emit_trace(source, tuple(key["deck"]), readers, spare,
                                                    context, guard, actions)
            assert receive_trace(ciphertext, key["deck"], readers, spare, context, guard,
                                 key["shared_swap_tape"], moves) == (source, visited)
            outputs.append(ciphertext)
            sites.append(visited)
            if len(outputs) == 1:
                left_decks = decks
            else:
                assert relative(left_decks[WINDOW], decks[WINDOW]) == oracle
        clock = next((i for i in range(WINDOW + context, len(outputs[0])) if sites[0][i] == sites[1][i]),
                     len(outputs[0]))
        assert sites[0][clock:] == sites[1][clock:]
        views = {
            label: grade_slice(outputs[0][start:], outputs[1][start:], oracle, ORDER, inventory)
            for label, start in (("full", WINDOW), ("skip3", WINDOW + 3), ("coindexed", clock))
        }
        assert not views["coindexed"].get("conflict") and not views["coindexed"]["wrong_clocks"]
        assert not views["coindexed"]["primary"] and not views["coindexed"]["exact"]
        views["coindex_clock"] = clock - WINDOW
        results[name] = views
    return results


def fixed_step(state, letter, readers, spare, actions):
    glyph, _, updated = emit_step(*state, letter, readers, spare, True, actions)
    return glyph, updated


def extend_witness(word, left, right, arrows, readers, spare, actions, visited):
    failures = set()

    def search(prefix, a_state, b_state, seen):
        if len(prefix) == 34:
            return prefix
        identity = (len(prefix), a_state, b_state, tuple(sorted(seen.items())))
        if identity in failures:
            return None
        if visited["extension_states"] >= EXTENSION_CAP:
            raise TimeoutError("guard witness extension")
        visited["extension_states"] += 1
        inverse = {b: a for a, b in seen.items()}
        for letter in range(4):
            a, new_a = fixed_step(a_state, letter, readers, spare, actions)
            b, new_b = fixed_step(b_state, letter, readers, spare, actions)
            if seen.get(a, b) != b or inverse.get(b, a) != a:
                continue
            result = search(prefix + (letter,), new_a, new_b, {**seen, a: b})
            if result is not None:
                return result
        failures.add(identity)
        return None

    return search(word, left, right, arrows)


def toy_search():
    readers = (0, 1, 2, 3)
    spare = 4
    opening = tuple(range(7))
    initial = (opening, None, ())
    variants = [(a, b) for a in range(4) for b in range(a + 1, 4)]
    counts = Counter()
    witness = None
    for case in range(128):
        generator = rng("toy", case, "guard", "known-fork")
        shared = tuple(generator.sample(range(7), 7))
        first, second = generator.sample(variants, 2)
        swaps = [first, second, generator.choice(variants), generator.choice(variants)]
        actions = tuple(compose(shared, edge_permutation(4, transposition(4, pair), 1)) for pair in swaps)
        _, start_a = fixed_step(initial, 0, readers, spare, actions)
        _, start_b = fixed_step(initial, 1, readers, spare, actions)
        for word in product(range(4), repeat=5):
            counts["five_clock_words"] += 1
            a_state, b_state = start_a, start_b
            a_stream, b_stream = [], []
            for letter in word:
                a, a_state = fixed_step(a_state, letter, readers, spare, actions)
                b, b_state = fixed_step(b_state, letter, readers, spare, actions)
                a_stream.append(a)
                b_stream.append(b)
            arrows = dict(zip(a_stream, b_stream))
            if len(arrows) != len(set(zip(a_stream, b_stream))) or len(set(arrows.values())) != len(arrows):
                continue
            if not any(obstruction_vertices(*decompose(arrows))):
                continue
            counts["short_obstructions"] += 1
            try:
                witness = extend_witness(word, a_state, b_state, arrows, readers, spare, actions, counts)
            except TimeoutError:
                return {"status": "UNKNOWN", "counts": counts, "reason": "extension cap"}
            if witness is not None:
                return verify_lift(witness, opening, readers, spare, shared, swaps, case, counts)
    return {"status": "UNKNOWN", "counts": counts, "reason": "no witness in the finite menu"}


def verify_lift(word, opening, readers, spare, shared, swaps, case, counts):
    embed = [edge_index(a, b) for a in range(4) for b in range(a + 1, 4)] + [78]
    lifted_shuffle = list(range(ORDER))
    for source, target in enumerate(shared):
        lifted_shuffle[embed[source]] = embed[target]
    full_actions = [
        compose(lifted_shuffle, edge_permutation(VERTICES, transposition(VERTICES, pair), 5))
        for pair in swaps
    ]
    toy_actions = [compose(shared, edge_permutation(4, transposition(4, pair), 1)) for pair in swaps]
    full_outputs = []
    full_frames = []
    for fork in (0, 1):
        source = (fork, *word)
        toy_output, _, _ = emit_trace(source, opening, readers, spare, 0, True, toy_actions)
        full_output, visits, frames = emit_trace(source, tuple(range(ORDER)), [embed[i] for i in readers],
                                                embed[spare], 0, True, full_actions)
        assert full_output == [embed[i] for i in toy_output]
        received, physical = receive_trace(
            full_output, range(ORDER), [embed[i] for i in readers], embed[spare], 0, True,
            as_fisher_yates(tuple(lifted_shuffle)), [edge_swaps(*pair) for pair in swaps],
        )
        assert received == list(source) and physical == visits
        full_outputs.append(full_output)
        full_frames.append(frames)
    oracle = relative(full_frames[0][1], full_frames[1][1])
    assert all(relative(a, b) == oracle for a, b in zip(full_frames[0][1:], full_frames[1][1:]))
    inventory = allowed(VERTICES, 5)
    assert shape_by_powers(oracle, inventory)
    grades = {}
    for length in (25, 34):
        left, right = (output[1:length + 1] for output in full_outputs)
        view = grade_slice(left, right, oracle, ORDER, inventory)
        assert not view.get("conflict") and view["primary"] and view["wrong_clocks"] and view["exact"]
        grades[length] = view
    return {
        "status": "WITNESS", "counts": counts, "key_index": case, "suffix": word, "shared": shared,
        "swaps": swaps, "oracle_map": oracle, "lifted_outputs": full_outputs, "grades": grades,
    }


def summarize(results):
    combined = {}
    for variant in VARIANTS:
        counts = {}
        for stage in ("full", "skip3", "coindexed"):
            views = [packet[variant][stage] for packet in results]
            counts[stage] = {
                "conflicts": sum(view.get("conflict", False) for view in views),
                "false_primary": sum(bool(view.get("primary")) for view in views),
                "false_exact": sum(bool(view.get("exact")) for view in views),
                "wrong_clocks": sum(view["wrong_clocks"] for view in views),
                "cases_with_wrong_clocks": sum(bool(view["wrong_clocks"]) for view in views),
            }
        counts["coindex_clock"] = dict(Counter(packet[variant]["coindex_clock"] for packet in results))
        combined[variant] = counts
    return combined


def main():
    started = perf_counter()
    raw = (OUT / "inventory.json").read_bytes()
    source = {language: read_runes(language)[0] for language in BOOKS}
    rows = json.loads(raw)["fresh_cases"]
    results = []
    for row in rows:
        verse = source[row["language"]][row["rune"]]
        quarter = row["quarter"]
        low, high = (i * len(verse) // 4 for i in (quarter, quarter + 1))
        plant = packet(row["language"], row["rune"], verse[low:high], row["width"], f"inventory/{quarter}")
        assert plant["arms"]["single"]["oracle_map"] == tuple(row["answers"]["single"]["oracle_map"])
        results.append(source_grades(plant))
    summary = {
        "source_receipt_sha256": sha256(raw).hexdigest(),
        "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "source_cases": len(results), "summary": summarize(results),
        "toy": toy_search(),
        "seconds_before_write": perf_counter() - started,
    }
    save("observer.json", {**summary, "cases": results})
    print(json.dumps({key: value for key, value in summary.items() if key != "toy"}, indent=2))
    print({key: value for key, value in summary["toy"].items() if key in ("status", "counts", "key_index", "grades", "reason")})


if __name__ == "__main__":
    main()

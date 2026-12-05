"""Exhaustive split-start physical oracles and adversarial certificate checks."""

from collections import Counter
from itertools import permutations, product
from time import process_time

from split_start import decide, overlap, replay_certificate
from commute_controls import canonical, commute, five_point_control, full_patterns
from commute_linear import prefix_system
from verify_receipts import coefficients


def trace(words, maps, reset):
    # Reuse actual deck pullbacks within each prefix of the binary word tree.
    decks = {(): reset}
    traces = {}
    identity_mask = 0
    masks = {(): identity_mask}
    for word in words:
        deck = tuple(decks[word[:-1]][site] for site in maps[word[-1]])
        decks[word] = deck
        previous = traces[word[:-1]][0] if len(word) > 1 else ()
        masks[word] = masks[word[:-1]] | (1 << deck[0])
        traces[word] = previous + (deck[0],), masks[word]
    return [traces[word] for word in words]


def physical_oracle(prime):
    sites = tuple(range(prime))
    perms = tuple(permutations(sites))
    words = tuple(word for length in range(1, 4) for word in product(range(2), repeat=length))
    menus = tuple(product(range(len(words)), repeat=2))
    unlimited = {menu: set() for menu in menus}
    split = {menu: set() for menu in menus}
    shared = {menu: set() for menu in menus}
    commuting_keys = 0
    full = (1 << prime) - 1
    for maps in product(perms, repeat=2):
        abelian = commute(maps, prime)
        commuting_keys += abelian
        # The first start is 0 by conjugation and simultaneous renaming.
        # Move the read index for panel 2 by conjugating the pullbacks.
        left_traces = trace(words, maps, sites)
        for start in sites:
            if start == 0:
                right_traces = left_traces
            else:
                renamed = tuple(tuple((p[(i + start) % prime] - start) % prime for i in sites)
                                for p in maps)
                reset = tuple((i + start) % prime for i in sites)
                right_traces = trace(words, renamed, reset)
            for i, j in menus:
                left, left_mask = left_traces[i]
                right, right_mask = right_traces[j]
                if (left_mask | right_mask) != full or not (left_mask & right_mask):
                    continue
                pattern = canonical(left + right)
                unlimited[i, j].add(pattern)
                if abelian:
                    split[i, j].add(pattern)
                    if start == 0:
                        shared[i, j].add(pattern)

    stats = Counter()
    examples = {}
    patterns = {length: full_patterns(length, prime) for length in range(2, 7)}
    for i, j in menus:
        word_pair = (words[i], words[j])
        cut = len(words[i])
        for reading in patterns[cut + len(words[j])]:
            rows = reading[:cut], reading[cut:]
            if not set(rows[0]).intersection(rows[1]):
                continue
            result = decide(word_pair, rows, word_pair, rows, prime, float("inf"),
                            overlap(rows), run_integer=False)
            status = result["status"]
            assert status in {"FEASIBLE", "COLLISION", "EXHAUSTED"}
            assert (status == "FEASIBLE") == (reading in split[i, j])
            stats["queries"] += 1
            stats[status] += 1
            if status == "FEASIBLE":
                stats["witness_observations"] += result["replay"]["physical_reads"]
            if reading in split[i, j] - shared[i, j]:
                stats["split_only"] += 1
                examples.setdefault("split_only", [word_pair, rows])
            if reading in unlimited[i, j] - split[i, j]:
                stats["noncommuting_only"] += 1
                examples.setdefault("noncommuting_only", [word_pair, rows])
    assert stats["split_only"] and stats["noncommuting_only"]
    return {"permutation_pairs": len(perms) ** 2, "commuting_pairs": commuting_keys,
            "word_menus": len(menus), "physical_trace_pairs": len(perms) ** 2 * len(menus) * prime,
            **stats, "examples": examples}


def focused():
    words, rows = ((0, 0), (0, 0)), ((1, 2), (2, 0))
    graph = overlap(rows)
    candidate = decide(words, rows, words, rows, 3, float("inf"), graph)
    assert candidate["status"] == "FEASIBLE"
    assert len(set(candidate["witness"]["starts"])) == 2
    legacy, _, _ = prefix_system(words, rows, 3)
    assert not legacy.reduce({2: 1, 3: 2})[0]
    bad = {"cards": [1, 2], "terms": [[0, 1, 1], [1, 1, 2]]}
    assert coefficients(bad, words, rows, 3) == 2
    try:
        replay_certificate(bad, words, rows, 3)
    except AssertionError:
        pass
    else:
        raise AssertionError("independent start residues must reject the false collision")
    capped = decide(words, rows, words, rows, 3, process_time() - 1, graph)
    assert capped == {"status": "UNKNOWN", "capped": True}

    # The same action is a 3-cycle on one orbit and a 2-cycle on the other.
    disconnected_rows = ((1, 2, 0, 1), (4, 3, 4))
    disconnected_words = ((0,) * 4, (0,) * 3)
    perm = (1, 2, 0, 4, 3)
    for start, readings in zip((0, 3), disconnected_rows):
        site = start
        for glyph in readings:
            site = perm[site]
            assert site == glyph
    disconnected_graph = overlap(disconnected_rows)
    separate = decide(disconnected_words, disconnected_rows, disconnected_words,
                      disconnected_rows, 5, float("inf"), disconnected_graph)
    assert separate["status"] == "UNKNOWN" and not separate["prime_reduction"]
    assert all(not x["forced_pairs"] for x in separate["component_integer_proofs"])
    return {"split_only_witness": candidate, "shared_start_false_proof_rejected": True,
            "expired_budget": capped, "disconnected_orbits": [disconnected_graph, separate],
            "noninjective_without_a_forced_pair": five_point_control()}


def controls():
    return {"focused": focused(), "physical_oracles": {p: physical_oracle(p) for p in (3, 5)}}

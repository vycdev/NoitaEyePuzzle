"""Supplied synthetic controls for the aligned-opening slot equality screen."""
from collections import Counter
from itertools import combinations, permutations, product
import json
from random import Random
import subprocess
from time import perf_counter

from openings import LENGTHS, RESULTS, dump, observed_edges, prefixes_from_edges

SIZE = 83
DRAWS = 500
ARM_NAMES = ("uniform-sparse", "repeated-label-sparse", "affine-sparse", "uniform-dense")


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def inverse(mapping):
    backwards = [0] * len(mapping)
    for site, value in enumerate(mapping):
        backwards[value] = site
    return backwards


def apply(deck, base, slot):
    shuffled = [deck[site] for site in base]
    shuffled[0], shuffled[slot] = shuffled[slot], shuffled[0]
    return shuffled


def emit_physical(base, reset, slots):
    deck = list(reset)
    glyphs = []
    for slot in slots:
        deck = apply(deck, base, slot)
        glyphs.append(deck[0])
    return glyphs


def read_physical(base, inverse_base, reset, glyphs):
    deck = list(reset)
    slots = []
    for glyph in glyphs:
        slot = inverse_base[deck.index(glyph)]
        deck = apply(deck, base, slot)
        assert deck[0] == glyph
        slots.append(slot)
    return slots


def moved_site(site, slot):
    if site == 0:
        return slot
    if site == slot:
        return 0
    return site


def emit_trace(base, reset, slots):
    # Evaluate D0 P_0 ... P_t(0) from right to left without building any deck.
    glyphs = []
    for clock, slot in enumerate(slots):
        location = base[slot]
        for prior in reversed(slots[:clock]):
            location = base[moved_site(location, prior)]
        glyphs.append(reset[location])
    return glyphs


def read_trace(inverse_base, inverse_reset, glyphs):
    # Invert D0 P_0 ... P_(t-1) one action at a time from the reset location.
    encountered = []
    for glyph in glyphs:
        location = inverse_reset[glyph]
        for prior in encountered:
            location = moved_site(inverse_base[location], prior)
        encountered.append(inverse_base[location])
    return encountered


def small_exhaustion():
    started = perf_counter()
    results = []
    for size in (3, 4, 5):
        all_permutations = list(permutations(range(size)))
        inverses = {perm: inverse(perm) for perm in all_permutations}
        source_words = [word for readers in combinations(range(1, size), 2)
                        for width in range(1, 4) for word in product(readers, repeat=width)]
        all_glyph_words = [word for width in range(1, 4)
                           for word in product(range(size), repeat=width)]
        reset_identity = tuple(range(size))
        generated = 0
        arbitrary = 0
        zero_slots = 0
        prefix_checks = 0
        witness = None
        for base in all_permutations:
            back = inverses[base]
            # Each reset only renames the arbitrary glyph words. Exhaust them
            # in identity naming and check every physical reset in the plant loop.
            prefix_slots = {}
            for word in all_glyph_words:
                physical = read_physical(base, back, reset_identity, word)
                traced = read_trace(back, reset_identity, word)
                assert traced == physical
                assert emit_trace(base, reset_identity, traced) == list(word)
                zero_slots += traced.count(0)
                for k, slot in enumerate(traced):
                    prefix = word[:k + 1]
                    assert prefix_slots.setdefault(prefix, slot) == slot
                    prefix_checks += 1
                if witness is None and len(traced) > 1 and traced[0] != traced[1]:
                    witness = {"base": base, "reset": reset_identity,
                               "glyphs": word, "slots": traced}
                arbitrary += 1
            for reset in all_permutations:
                unname = inverses[reset]
                for slots in source_words:
                    glyphs = emit_physical(base, reset, slots)
                    assert glyphs == emit_trace(base, reset, slots)
                    assert read_trace(back, unname, glyphs) == list(slots)
                    generated += 1
        assert witness is not None and zero_slots > 0
        results.append({"cards": size, "supplied_key_emissions": generated,
                        "arbitrary_glyph_words": arbitrary, "prefix_checks": prefix_checks,
                        "zero_slots": zero_slots, "shifted_mismatch": witness})
    dump("small_exhaustion.json", {"arms": results, "wall_seconds": perf_counter() - started})
    print(json.dumps(results))


def plant_source(groups, rng, bank, repeat_tokens):
    panels = [[] for _ in LENGTHS]
    for clock, groups_at_clock in enumerate(groups):
        siblings = {}
        for panel, node in groups_at_clock.items():
            parent = groups[clock - 1][panel] if clock else None
            siblings.setdefault(parent, set()).add(node)
        advance = {}
        for child_nodes in siblings.values():
            children = sorted(child_nodes)
            tokens = ([(clock % 2 + ordinal) % len(bank) for ordinal in range(len(children))]
                      if repeat_tokens else rng.sample(range(len(bank)), len(children)))
            advance.update(zip(children, (bank[token] for token in tokens)))
        for panel, node in groups_at_clock.items():
            panels[panel].append(advance[node])
    return panels


def count_matches(panels, menu):
    return sum(panels[a][t] == panels[b][u] for (a, t), (b, u) in menu)


def first_result_witness(panels, menu, equal):
    for (a, t), (b, u) in menu:
        left, right = panels[a][t], panels[b][u]
        if (left == right) == equal:
            return {"cells": [[a, t], [b, u]], "slots": [left, right]}
    return None


def one_sided_lower(successes, draws, alpha):
    """Exact binomial inversion by bisection. Only the standard library is needed."""
    from math import comb, exp, fsum, log, log1p

    assert 0 <= successes <= draws and draws > 0 and 0 < alpha < 1
    if successes == 0:
        return 0.0
    if successes == draws:
        return alpha ** (1 / draws)
    log_coefficients = [(k, log(comb(draws, k))) for k in range(successes, draws + 1)]
    lo, hi = 0.0, 1.0
    for _ in range(55):
        p = (lo + hi) / 2
        log_p, log_q = log(p), log1p(-p)
        upper = fsum(exp(c + k * log_p + (draws - k) * log_q)
                     for k, c in log_coefficients)
        if upper > alpha:
            hi = p
        else:
            lo = p
    return (lo + hi) / 2


def make_plant(arm, groups):
    key_rng = Random(424001 + arm)
    names = range(SIZE)
    base = ([(i + 26) * 3 % SIZE for i in names] if arm == 2
            else key_rng.sample(names, SIZE))
    forbidden = {0, base.index(0)}
    eligible = [slot for slot in names if slot not in forbidden]
    bank = key_rng.sample(eligible, len(eligible) if arm == 3 else 27)
    reset = key_rng.sample(names, SIZE)
    sources = plant_source(groups, key_rng, bank, repeat_tokens=arm == 1)
    ciphertext = [emit_physical(base, reset, source) for source in sources]
    return base, reset, bank, sources, ciphertext


def calibrate_arm(arm, groups, menus, width):
    key_seed, candidate_seed = 424001 + arm, 424101 + arm
    candidate_rng = Random(candidate_seed)
    names = range(SIZE)
    base, reset, bank, sources, ciphertext = make_plant(arm, groups)
    unname = inverse(reset)
    planted_back = inverse(base)
    assert all(emit_trace(base, reset, source) == output
               and read_trace(planted_back, unname, output) == source
               and read_physical(base, planted_back, reset, output) == source
               for source, output in zip(sources, ciphertext))
    assert all(x != y for output in ciphertext for x, y in zip(output, output[1:]))
    observed, _ = observed_edges(ciphertext)
    assert set(observed) == set(menus["aligned"])
    prefixes = [panel[:width] for panel in ciphertext]

    # Guaranteed break of the target pair, with the entire prior prefix intact.
    mutation_pair = max(edge for edge in menus["aligned"]
                        if edge[0][0] == 0 and edge[1][0] == 1)
    (a, clock), (b, _) = mutation_pair
    mutated = prefixes[b].copy()
    replacement = next(glyph for glyph in names
                       if glyph not in prefixes[b][max(0, clock - 1):clock + 2])
    mutated[clock] = replacement

    scores = {name: Counter() for name in menus}
    bank_membership = Counter()
    witnesses = {}
    candidate_records = []
    for draw in range(DRAWS):
        candidate = candidate_rng.sample(names, SIZE)
        back = inverse(candidate)
        trace_back = tuple(candidate.index(site) for site in names)
        unname_independent = tuple(reset.index(glyph) for glyph in names)
        slots = [read_physical(candidate, back, reset, panel) for panel in prefixes]
        traced = [read_trace(trace_back, unname_independent, panel) for panel in prefixes]
        assert slots == traced
        fault_physical = read_physical(candidate, back, reset, mutated)
        fault_traced = read_trace(trace_back, unname_independent, mutated)
        assert fault_physical == fault_traced
        assert slots[a][:clock] == fault_traced[:clock]
        assert slots[a][clock] != fault_traced[clock]

        pass_counts = {label: count_matches(slots, menu) for label, menu in menus.items()}
        for name, count in pass_counts.items():
            scores[name][count] += 1
        bank_violations = sum(slot not in bank for panel in slots for slot in panel)
        bank_membership[bank_violations] += 1
        candidate_records.append([*pass_counts.values(), bank_violations])
        if draw == 0:
            witnesses = {
                "draw_zero_base": candidate,
                "aligned_pass": first_result_witness(slots, menus["aligned"], equal=True),
                "shifted_fail": first_result_witness(
                    slots, menus["shifted_right_plus_one"], equal=False),
                "fault_fail": {"cells": mutation_pair,
                               "old_glyph": prefixes[b][clock], "new_glyph": replacement,
                               "slots": [slots[a][clock], fault_traced[clock]]},
            }
    assert all(witnesses[name] is not None for name in ("aligned_pass", "shifted_fail"))

    passes = {name: scores[name][len(menu)] for name, menu in menus.items()}
    return {
        "arm": ARM_NAMES[arm], "key_seed": key_seed, "candidate_seed": candidate_seed,
        "draws": DRAWS, "fixed_base": base, "fixed_reset": reset, "fixed_bank": bank,
        "full_plant_cells_verified": sum(map(len, sources)),
        "natural_shape_exact": True,
        "planted_base_scores": {name: count_matches(sources, menu)
                                for name, menu in menus.items()},
        "candidate_scores": {name: dict(sorted(scores[name].items())) for name in menus},
        "all_pass": passes,
        "candidates_all_slots_in_bank": bank_membership[0],
        "outside_bank_cells_histogram": dict(sorted(bank_membership.items())),
        "aligned_lower_95": one_sided_lower(passes["aligned"], DRAWS, 0.05),
        "aligned_simultaneous_lower_95": one_sided_lower(passes["aligned"], DRAWS, 0.05 / 4),
        "fault_replays": DRAWS, "witnesses": witnesses,
        "candidate_records": candidate_records,
    }


def main():
    start_utc = utc()
    started = perf_counter()
    registration = json.loads((RESULTS / "registration.json").read_text(encoding="utf-8"))
    menu_names = ("aligned", "shifted_right_plus_one", "matched_aligned")
    menus = {name: [tuple(map(tuple, item)) for item in registration[name]]
             for name in menu_names}
    groups = prefixes_from_edges(menus["aligned"], LENGTHS)
    width = max(row[2] for row in registration["pair_depths"])
    arms = [calibrate_arm(arm, groups, menus, width) for arm in range(len(ARM_NAMES))]
    total_pass = sum(arm["all_pass"]["aligned"] for arm in arms)
    total_draws = sum(arm["draws"] for arm in arms)
    receipt = {
        "utc_start": start_utc, "utc_end": utc(), "wall_seconds": perf_counter() - started,
        "menu_sizes": {name: len(menu) for name, menu in menus.items()},
        "candidate_record_columns": [*menu_names, "outside_bank_cells"],
        "synthetic_opening_width_per_panel": width,
        "synthetic_opening_slots_replayed": total_draws * width * len(LENGTHS),
        "all_aligned_pass": total_pass, "total_draws": total_draws,
        "pooled_aligned_lower_95_common_probability": one_sided_lower(total_pass, total_draws, .05),
        "arms": arms,
    }
    dump("calibration.json", receipt)
    for arm in arms:
        print(arm["arm"], arm["planted_base_scores"], arm["all_pass"],
              arm["candidates_all_slots_in_bank"])
    print(f"Calibrated in {receipt['wall_seconds']:.2f} seconds.")


if __name__ == "__main__":
    import sys

    {"small": small_exhaustion, "main": main}[sys.argv[1]]()

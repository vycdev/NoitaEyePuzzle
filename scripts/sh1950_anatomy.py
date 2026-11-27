"""Summarize the capped puzzle searches and certify ordinary-name ambiguity."""

from collections import Counter
from math import factorial, perm
from statistics import median

from cd1917_intake import encode
from fm1577_common import decrypt
from ft1578_runtime import environment, read, write
from ra1941_model import A, N
from sh1950_intake import OUT, WORK, clock
from sh1950_run import DEV, KINDS, RUNG, read_case


def sizes(snapshot):
    if snapshot is None:
        return None
    d = snapshot["reset_sizes_by_glyph"]
    return dict(min=min(d), median=median(d), max=max(d), singletons=d.count(1),
                total=sum(d), bank_candidates=snapshot["banks_consistent_with_membership_bounds"],
                bank_required=snapshot["required_reader_sites"],
                bank_possible=snapshot["possible_reader_sites"],
                space_site_domain=snapshot["named_site_domain_sizes"][-1],
                connected_prefix_cells=snapshot["connected_prefix_cells"],
                last_connected_clock_0_based=snapshot["last_connected_clock_0_based"],
                forced_actions=snapshot["forced_actions"], forced_spaces=snapshot["forced_spaces"],
                node=snapshot["search_node"])


def ordinary_orbits(info, label):
    answer = read_case(WORK / f"{label}-answer.json", info["answer"])
    packet = read_case(WORK / f"{label}-plant.json", info["packets"]["plant"])
    rows = [list(range(N))] * (A - 1) + [answer["separator_row"]]
    truth = answer["plaintext"]
    frequencies = Counter(x for line in truth for x in line if x != A - 1)
    result = {}
    for clues in (0, 120):
        grounded = {x for line in packet["crib"] for x in line
                    if x is not None and x != A - 1} if clues else set()
        free = set(range(A - 1)) - grounded
        named = free & frequencies.keys()
        orbit = dict(letters_supplied=clues, anchored_ordinary_names=len(grounded),
                     free_ordinary_names=len(free), free_names_used_in_text=len(named),
                     maximum_equivalent_character_differences=(
                         sum(frequencies[x] for x in free) if len(free) > 1 else 0),
                     exact_labelled_keys_in_this_orbit=factorial(len(free)),
                     exact_distinct_texts_in_this_orbit=perm(len(free), len(named)))
        if len(free) > 1:
            order = sorted(free)
            sites = answer["sites"].copy()
            for x, y in zip(order, order[1:] + order[:1], strict=True):
                sites[x] = answer["sites"][y]
            alternative = decrypt(packet["ciphertext"], answer["q"], rows, sites)
            assert alternative is not None
            assert encode(sites, answer["q"], rows, alternative) == packet["ciphertext"]
            if clues:
                assert all(hint is None or guess == hint
                           for words, hints in zip(alternative, packet["crib"], strict=True)
                           for guess, hint in zip(words, hints, strict=True))
            changed = sum(a != b for aa, bb in zip(truth, alternative, strict=True)
                          for a, b in zip(aa, bb, strict=True))
            assert changed == orbit["maximum_equivalent_character_differences"]
            orbit["independent_cycle_check"] = dict(names=order, differing_characters=changed,
                                                    exact_replayed_messages=len(truth))
        result[str(clues)] = orbit
    return dict(space_site=answer["sites"][-1], by_letters=result)


def run():
    environment(WORK)
    now = clock()
    intake = read(OUT / "STAGE0.json")
    ladder = read(OUT / "STAGE2.json")
    observations = {}
    for rung in RUNG:
        if rung not in ladder["rungs"]:
            continue
        cases = read(OUT / f"RUNG_{rung}.json")["cases"]
        assert len(cases) == len(DEV) * len(KINDS)
        observations[rung] = {}
        for name, grade in cases.items():
            s = grade["solver"]
            observations[rung][name] = dict(
                status=grade["grade"], cap=s["cap_reason"], cpu_seconds=s["cpu_seconds"],
                mechanical_keys=s["mechanical_keys"], labelled_keys_at_least=s["labelled_keys"],
                distinct_texts_at_least=s["distinct_texts_at_least"], root=sizes(s["root"]),
                deepest_prefix=sizes(s["deepest_prefix"]), tightest_reset=sizes(s["tightest_reset"]),
                most_forced_actions=sizes(s["most_forced_actions"]), nodes=s["nodes"],
                branches=dict(zip(("space_site", "reader_membership", "move_destination",
                                   "space_trigger", "reset_position"), s["decision_counts"], strict=True)))
    orbits = {label: ordinary_orbits(intake["plants"][label], label) for label in DEV}
    if "B" in observations:
        for label in DEV:
            record = observations["B"][f"{label}-plant"]
            if record["root"]["space_site_domain"] == N:
                number_entered = record["branches"]["space_site"]
                record["space_candidates_entered_in_order"] = list(range(number_entered))
                record["planted_space_candidate_entered"] = orbits[label]["space_site"] < number_entered
    write(OUT / "ANATOMY.json", dict(status="PASS", measured_at=now, rungs=observations,
        conditional_orbits=orbits,
        orbit_scope="One known mechanical key with its space site kept fixed. Ordinary reader names can be permuted freely except for anchored clues. Counts are exact within each orbit and lower bounds across all mechanical keys.",
        snapshot_scope="Each non-root snapshot is one consistent propagation state during the search. Its reset and bank domain sizes are local cardinalities and do not count joint surviving keys."))


if __name__ == "__main__":
    run()

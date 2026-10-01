"""Key-free tail-preserving deck-history bounds and conditional Eye conflicts.

Stdlib only.  No plaintext, numerical alphabet or initial deck is inferred.
The registered action equalities are a conditional hypothesis, not a fact
about the Eye plaintext.  The result is an exclusion of that hypothesis.
"""
from __future__ import annotations

from collections import defaultdict
from itertools import permutations, product
import hashlib
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
SIZE = 83
OMITTED = 2


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def pattern(seq):
    labels = {}
    return [labels.setdefault(x, len(labels)) for x in seq]


def load_inputs():
    source = ROOT / "data/derived/messages.json"
    messages = json.loads(source.read_text(encoding="utf-8"))["messages"]
    bodies = {name: row["values"][1:] for name, row in messages.items()}
    contexts = json.loads((ROOT / "results/nonlinear_feedback.json").read_text(encoding="utf-8"))["registered_contexts"]
    specs = []
    for family, rows in contexts.items():
        first = rows[0]
        for other in rows[1:]:
            for row in (first, other):
                assert messages[row["message"]]["values"][row["start"]:row["start"] + len(row["values"])] == row["values"]
            assert len(first["values"]) == len(other["values"])
            assert pattern(first["values"]) == pattern(other["values"])
            specs.append({"map_index": len(specs), "family": family,
                          "reference": [first["message"], first["start"]-1],
                          "other": [other["message"], other["start"]-1],
                          "original_reference_start": first["start"],
                          "original_other_start": other["start"],
                          "length": len(first["values"])})
    assert len(specs) == 14
    assert sum(s["length"]-OMITTED for s in specs) == 177
    assert sum(s["length"]-OMITTED for s in specs if s["reference"][0] != "east5" and s["other"][0] != "east5") == 112
    return bodies, specs, {"messages_path": "data/derived/messages.json",
                           "messages_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                           "registered_contexts_path": "results/nonlinear_feedback.json",
                           "registered_contexts_canonical_sha256": digest(contexts)}


def physical_transition(deck, p):
    """Literal reverse-through-selected, then cyclic left one."""
    current = list(reversed(deck[:p+1])) + list(deck[p+1:])
    return current[1:] + current[:1]


def encode(ranks, initial):
    deck, cipher = list(initial), []
    for p in ranks:
        cipher.append(deck[p])
        deck = physical_transition(deck, p)
    return cipher


def decode(cipher, initial):
    deck, ranks = list(initial), []
    for c in cipher:
        p = deck.index(c)
        ranks.append(p)
        deck = physical_transition(deck, p)
    return ranks


def backwards_distinct_suffix(seq):
    """Independent definition, not the forward state update used below."""
    seen, reverse = set(), []
    for c in reversed(seq):
        if c in seen:
            break
        seen.add(c)
        reverse.append(c)
    return list(reversed(reverse))


def bounds(card, suffix, n):
    if card in suffix:
        p = n-len(suffix)+suffix.index(card)
        return p, p
    return 0, n-len(suffix)-1


def advance(suffix, card):
    return suffix[suffix.index(card)+1:]+[card] if card in suffix else suffix+[card]


def history_domains(cipher, n):
    suffix, rows = [], []
    for i, card in enumerate(cipher):
        assert suffix == backwards_distinct_suffix(cipher[:i])
        lo, hi = bounds(card, suffix, n)
        assert 0 <= lo <= hi < n
        rows.append({"body_index": i, "original_index": i+1, "card": card,
                     "rank_min": lo, "rank_max": hi,
                     "suffix_before": list(suffix)})
        suffix = advance(suffix, card)
    return rows


class UnionFind:
    def __init__(self, events):
        self.parent = {e: e for e in events}

    def find(self, event):
        if self.parent[event] != event:
            self.parent[event] = self.find(self.parent[event])
        return self.parent[event]

    def join(self, a, b):
        a, b = self.find(a), self.find(b)
        if a != b:
            self.parent[max(a, b)] = min(a, b)


def action_classes(lengths, specs):
    uf = UnionFind((name, i) for name, length in lengths.items() for i in range(length))
    equalities = []
    for spec in specs:
        (a, ai), (b, bi) = spec["reference"], spec["other"]
        for k in range(OMITTED, spec["length"]):
            x, y = (a, ai+k), (b, bi+k)
            uf.join(x, y)
            equalities.append({"map_index": spec["map_index"], "relative_column": k,
                               "reference_event": list(x), "other_event": list(y)})
    return uf, equalities


def audit_classes(bodies, specs):
    domains = {name: history_domains(cipher, SIZE) for name, cipher in bodies.items()}
    uf, equalities = action_classes({name: len(seq) for name, seq in bodies.items()}, specs)
    grouped = defaultdict(list)
    for name, seq in bodies.items():
        for i in range(len(seq)):
            grouped[uf.find((name, i))].append((name, i))
    bad = []
    for members in grouped.values():
        low = max(domains[n][i]["rank_min"] for n, i in members)
        high = min(domains[n][i]["rank_max"] for n, i in members)
        if low > high:
            bad.append({"members": [{"message": n, **domains[n][i]} for n, i in members],
                        "intersection_min": low, "intersection_max": high})
    direct = []
    for equality in equalities:
        a, ai = equality["reference_event"]
        b, bi = equality["other_event"]
        x, y = domains[a][ai], domains[b][bi]
        if max(x["rank_min"], y["rank_min"]) > min(x["rank_max"], y["rank_max"]):
            direct.append(equality)
    return domains, bad, direct


def endpoint_trace(name, index, bodies, domains):
    row = domains[name][index]
    suffix = row["suffix_before"]
    # The whole observed prefix is small and allows a verifier to start with no
    # known deck positions.  The trailing distinct suffix is the compact proof.
    return {"message": name, **row,
            "observed_body_prefix_through_event": bodies[name][:index+1],
            "suffix_original_indices": list(range(index-len(suffix)+1, index+1)),
            "forced_slot_assignments": [[c, SIZE-len(suffix)+j] for j, c in enumerate(suffix)],
            "selected_is_in_known_suffix": row["card"] in suffix}


def direct_certificate(map_index, column, bodies, specs, domains):
    spec = specs[map_index]
    assert OMITTED <= column < spec["length"]
    (a, ai), (b, bi) = spec["reference"], spec["other"]
    x, y = endpoint_trace(a, ai+column, bodies, domains), endpoint_trace(b, bi+column, bodies, domains)
    assert max(x["rank_min"], y["rank_min"]) > min(x["rank_max"], y["rank_max"])
    return {"registered_window": spec, "relative_column": column,
            "entry_action_columns_omitted": OMITTED,
            "conditional_equality": f"p({a},{ai+column}) = p({b},{bi+column})",
            "reference": x, "other": y,
            "intersection_empty": True,
            "common_initial_deck_used": False, "literal_cipher_prefix_equalities_used": False,
            "other_window_equalities_used": False,
            "first_endpoint_alone_forces_rank": x["rank_min"] == x["rank_max"]}


def invariant_controls():
    # Exhaustive literal controls contain immediate repeats and rank N-1;
    # neither is an extra assumption of the history invariant.
    words, events = 0, 0
    for n in (3, 4, 5):
        for initial in permutations(range(n)):
            for word in product(range(n), repeat=3):
                deck, seen, suffix = list(initial), [], []
                for p in word:
                    c = deck[p]
                    assert suffix == backwards_distinct_suffix(seen)
                    assert deck[n-len(suffix):] == suffix
                    lo, hi = bounds(c, suffix, n)
                    assert lo <= p <= hi
                    deck = physical_transition(deck, p)
                    seen.append(c)
                    suffix = advance(suffix, c)
                    assert deck[n-len(suffix):] == suffix
                    events += 1
                assert decode(seen, initial) == list(word)
                assert encode(word, initial) == seen
                words += 1
    rng = random.Random(8312101)
    random_rows = []
    for n in (5, 11, 83):
        for rule in ("reverse-prefix", "identity-prefix", "random-prefix-every-event"):
            count, forced = 0, 0
            for _ in range(30):
                deck, seen, suffix = rng.sample(range(n), n), [], []
                for _ in range(90):
                    p = rng.randrange(n)
                    c = deck[p]
                    lo, hi = bounds(c, suffix, n)
                    assert lo <= p <= hi and deck[n-len(suffix):] == suffix
                    prefix = list(deck[:p])
                    if rule == "reverse-prefix":
                        prefix.reverse()
                    elif rule == "random-prefix-every-event":
                        rng.shuffle(prefix)
                    deck = prefix + deck[p+1:] + [c]
                    seen.append(c)
                    suffix = advance(suffix, c)
                    assert suffix == backwards_distinct_suffix(seen)
                    assert deck[n-len(suffix):] == suffix
                    forced += lo == hi
                    count += 1
            random_rows.append({"size": n, "prefix_rule": rule, "independent_keys": 30,
                                "events": count, "forced_rank_events": forced,
                                "all_physical_suffix_and_domain_checks_passed": True})
    return {"exhaustive_sizes": [3, 4, 5], "all_initial_keys_and_rank_words_length3": words,
            "exhaustive_physical_events": events, "immediate_repeats_and_last_rank_included": True,
            "exhaustive_inverse_and_reencryption_passed": True,
            "broader_tail_preserving_family_random_controls": random_rows}


def two_anchor_controls():
    rng = random.Random(8312201)
    rows = []
    for n in (5, 11, 83):
        patterns, predecessors_differ = 0, 0
        for _ in range(80):
            keys = [rng.sample(range(n), n) for _ in range(2)]
            priors = [[rng.randrange(n-1) for _ in range(5)] for _ in range(2)]
            entries = [[0, n-2], [1, n-3]]
            common = [rng.randrange(n-1) for _ in range(16)]
            outputs = [encode(priors[j]+entries[j]+common, keys[j]) for j in range(2)]
            assert entries[0][0] != entries[1][0] and entries[0][1] != entries[1][1]
            windows = [seq[5:] for seq in outputs]
            assert pattern(windows[0]) == pattern(windows[1])
            patterns += 1
            predecessors_differ += pattern(outputs[0][4:]) != pattern(outputs[1][4:])
        rows.append({"size": n, "independent_entry_deck_pairs": patterns,
                     "first_two_action_columns_both_differ": True,
                     "full_output_window_patterns_match": patterns,
                     "external_predecessor_pattern_mismatches": predecessors_differ})
    assert sum(row["external_predecessor_pattern_mismatches"] for row in rows) > 0
    return {"fixed_rule": "reverse-prefix-through-selected then left1",
            "suffix_actions_shared_from_relative_column": 2, "rows": rows,
            "scope": "Full L ciphertext windows have two anchor cards; an external predecessor is not an anchor under this L-2 action premise."}


def matched_positive(bodies, specs, independent_resets):
    n, seed = SIZE, 8312302 if independent_resets else 8312301
    rng = random.Random(seed)
    lengths = {name: len(seq) for name, seq in bodies.items()}
    uf, equalities = action_classes(lengths, specs)
    ranks = list(range(24)) + [79, 80, 81]
    classes = {event: uf.find(event) for event in uf.parent}
    assigned = {root: rng.choice(ranks) for root in sorted(set(classes.values()))}
    entries = []
    late = next(s for s in specs if s["family"] == "last_phase2_30")
    (a, ai), (b, bi) = late["reference"], late["other"]
    (d, di) = next(s["other"] for s in specs if s["family"] == "last_phase2_30" and s["other"][0] == "east5")
    requirements = [((a, ai), 0), ((a, ai+1), 1), ((b, bi), 5), ((b, bi+1), 6), ((d, di), 79), ((d, di+1), 80)]
    assert len({classes[e] for e, _ in requirements}) == 6
    for event, p in requirements:
        assigned[classes[event]] = p
        entries.append({"message": event[0], "body_index": event[1], "rank": p})
    plain = {name: [assigned[classes[(name, i)]] for i in range(length)] for name, length in lengths.items()}
    common = rng.sample(range(n), n)
    keys = {name: rng.sample(range(n), n) if independent_resets else list(common) for name in lengths}
    cipher = {name: encode(plain[name], keys[name]) for name in lengths}
    for name in lengths:
        assert decode(cipher[name], keys[name]) == plain[name]
        assert all(x != y for x, y in zip(cipher[name], cipher[name][1:]))
    checks = []
    for spec in specs:
        (a, ai), (b, bi), length = spec["reference"], spec["other"], spec["length"]
        assert plain[a][ai+OMITTED:ai+length] == plain[b][bi+OMITTED:bi+length]
        assert pattern(cipher[a][ai:ai+length]) == pattern(cipher[b][bi:bi+length])
        checks.append({"map_index": spec["map_index"], "equal_rank_columns": length-OMITTED,
                       "full_ciphertext_window_patterns_match": True,
                       "first_two_ranks_reference": plain[a][ai:ai+OMITTED],
                       "first_two_ranks_other": plain[b][bi:bi+OMITTED]})
    domains, bad, direct = audit_classes(cipher, specs)
    checked = 0
    for name, rows in domains.items():
        for i, row in enumerate(rows):
            assert row["rank_min"] <= plain[name][i] <= row["rank_max"]
            checked += 1
    assert not bad and not direct
    return {"seed": seed, "size": n, "reset_policy": "independent arbitrary decks" if independent_resets else "common arbitrary deck",
            "frozen_rank_book_before_generation": ranks,
            "events": checked, "paired_action_columns": len(equalities),
            "first_two_late_window_actions_forced_different": entries,
            "all_14_literal_window_checks": checks, "history_domain_violations": 0,
            "conditional_action_class_conflicts": 0,
            "keys": keys, "plaintext_ranks": plain, "ciphertext": cipher,
            "literal_inverse_and_reencryption_passed": True,
            "known_key_used_only_in_positive_control": True,
            "scope": "Matches the conditional retained action equalities, not the Eye within-stream repeat histories or pairwise initial-prefix topology."}


def main():
    bodies, specs, sources = load_inputs()
    domains, bad, direct = audit_classes(bodies, specs)
    assert len(bad) == 2
    certificates = [direct_certificate(0, 4, bodies, specs, domains),
                    direct_certificate(10, 3, bodies, specs, domains)]
    assert all(any(d["map_index"] == c["registered_window"]["map_index"] and d["relative_column"] == c["relative_column"] for d in direct) for c in certificates)
    result = {"status": "CONDITIONAL RETAINED-ACTION HYPOTHESIS EXCLUDED; NO EYE DECODER",
              "authored_eye_cipher_attribution": False,
              "operation_family": "Emit D[p]; append emitted card last; old positions x>p move to x-1; remaining p cards occupy slots0..p-1 in arbitrary bijective order.",
              "prefix_reverse_rule": "Dnext = reversed(D[:p]) + D[p+1:] + [D[p]]",
              "family_scope": "The history bound permits arbitrary per-event prefix permutations. Contradictions assume common numerical selected-rank codes at the stated paired events.",
              "history_invariant": "The longest distinct suffix of emitted ciphertext occupies the final r deck slots, in chronological order.",
              "rank_invariant": "For suffix R: if c=R[j], p=N-r+j; otherwise 0<=p<=N-r-1.",
              "proof": "Initially R is empty. If selected c is outside R, selected slot precedes all R and old tail shifts left, preserving R before appended c. If c=R[j], all younger cards R[j+1:] lie beyond selected slot and shift left unchanged; appended c gives the new suffix R[j+1:]+[c].",
              "source_inputs": sources,
              "index_policy": "Leading marker separate; event indices zero-based in body, original indices body+1.",
              "conditional_model": {"entry_action_columns_omitted": OMITTED, "registered_window_pairs": len(specs),
                                    "paired_action_columns_all9": 177, "paired_action_columns_first8": 112,
                                    "initial_deck_policy": "Any independent full permutation per message is allowed",
                                    "numeric_alphabet_restriction": None, "literal_prefix_equalities_used": False,
                                    "common_reset_used": False,
                                    "whole_ciphertext_patterns_establish_plaintext_equalities": False},
              "eye_event_summary": {"body_events": sum(map(len, bodies.values())),
                                    "history_forced_rank_events": sum(row["rank_min"] == row["rank_max"] for rows in domains.values() for row in rows),
                                    "maximum_distinct_suffix_length": max(len(advance(row["suffix_before"], row["card"])) for rows in domains.values() for row in rows),
                                    "contradictory_action_classes": len(bad), "direct_pair_conflicts": direct},
              "direct_certificates": certificates,
              "all_conflicting_action_classes": bad,
              "invariant_controls": invariant_controls(),
              "two_anchor_controls": two_anchor_controls(),
              "literal_matched_positives": [matched_positive(bodies, specs, False), matched_positive(bodies, specs, True)],
              "limits": ["The retained numerical-rank equalities remain a conditional same-plaintext/action hypothesis.",
                         "Equal ciphertext patterns alone do not establish that hypothesis; this result cannot exclude the family without it.",
                         "Each displayed contradiction needs only one retained equality; other windows, prefixes, initial keys and alphabet capacities are unused.",
                         "Two-anchor window isomorphism controls concern the fixed prefix-reversal rule; the broader history bound does not require fixed prefix permutations.",
                         "No plaintext, unknown codebook or initial-key recovery is claimed."]}
    output = ROOT / "results/prefix_history_probe.json"
    output.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": result["status"], "body_events": result["eye_event_summary"]["body_events"],
                      "forced_ranks": result["eye_event_summary"]["history_forced_rank_events"],
                      "direct_pair_conflicts": len(direct), "positive_events": sum(x["events"] for x in result["literal_matched_positives"]),
                      "sha256": hashlib.sha256(output.read_bytes()).hexdigest()}, indent=2))


if __name__ == "__main__":
    main()

"""Finite stationary and per-letter round-robin homophone constraints.

Registered aligned windows are CONDITIONAL equal-plaintext assumptions.
No stationary assignment produced here is called a decoder or plaintext.
All probes and proof checks use only Python's standard library.
"""
from __future__ import annotations

from collections import defaultdict
import hashlib
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
SIZE = 83


def registered_specs():
    wheel = json.loads((ROOT / "results/wheel_constraints.json").read_text("utf-8"))
    result = []
    for family, f in wheel["families"].items():
        reference = f["windows"][0]
        for w in f["windows"][1:]:
            result.append((family, reference["message"], reference["start"],
                           w["message"], w["start"], len(reference["values"])))
    result.extend([
        ("bridge17", "east4", 48, "west4", 50, 17),
        ("bridge17", "east4", 48, "east5", 49, 17),
        ("late30", "east4", 68, "west4", 71, 30),
        ("late30", "east4", 68, "east5", 69, 30),
        ("literal_resync13", "east1", 37, "west1", 37, 13),
    ])
    return result


def correspondence_pairs(specs):
    # Raw trigram position zero is the omitted marker; body index is raw-1.
    return [((a, i + k - 1), (b, j + k - 1))
            for _, a, i, b, j, length in specs for k in range(length)]


def reversed_pairs(sequences, pairs):
    return [((a, len(sequences[a]) - 1 - i), (b, len(sequences[b]) - 1 - j))
            for (a, i), (b, j) in pairs]


def stationary_probe(sequences, pairs, size=SIZE):
    parent = list(range(size))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    tree = []
    for pair_id, ((a, i), (b, j)) in enumerate(pairs):
        left, right = sequences[a][i], sequences[b][j]
        x, y = find(left), find(right)
        if x != y:
            parent[x] = y
            tree.append({"pair_id": pair_id, "symbols": [left, right],
                         "events": [[a, i], [b, j]]})
    groups = defaultdict(list)
    for symbol in range(size):
        groups[find(symbol)].append(symbol)
    components = sorted(groups.values(), key=lambda x: (-len(x), x))
    observed = {c for seq in sequences.values() for c in seq}
    nonempty = [group for group in components if any(c in observed for c in group)]
    largest = len(nonempty[0]) if nonempty else 0
    return {"components": components, "spanning_union_edges": tree,
            "observed_card_labels": len(observed),
            "minimum_possible_largest_homophone_class": largest,
            "maximum_used_plaintext_classes": len(nonempty),
            "pool_capacity_3_impossible": largest > 3,
            "pool_capacity_4_impossible": largest > 4,
            "conditional_equalities": len(pairs)}


def roundrobin_probe(sequences, components):
    """Project each forced class onto its mandatory cards.

    Merging further components cannot repair a contradiction: projecting a
    fixed cyclic homophone order onto any subset still gives one cyclic order.
    Initial per-message/per-letter phase is unrestricted.  Every occurrence
    advances its own letter's homophone counter by exactly one.
    """
    audits = []
    for group in components:
        if len(group) < 2:
            continue
        member = set(group)
        transitions = []
        for name, seq in sequences.items():
            projected = [(i, card) for i, card in enumerate(seq) if card in member]
            transitions.extend({"message": name, "from_index": i, "to_index": j,
                                "from_card": a, "to_card": b}
                               for (i, a), (j, b) in zip(projected, projected[1:]))
        successors, predecessors = defaultdict(list), defaultdict(list)
        for edge in transitions:
            successors[edge["from_card"]].append(edge)
            predecessors[edge["to_card"]].append(edge)
        certificate = None
        for card, edges in sorted(successors.items()):
            by_target = {}
            for edge in edges:
                by_target.setdefault(edge["to_card"], edge)
            if len(by_target) > 1:
                witnesses = [by_target[x] for x in sorted(by_target)[:2]]
                certificate = {"type": "conflicting_projected_successors", "card": card,
                               "edges": witnesses}
                break
        if certificate is None:
            for card, edges in sorted(predecessors.items()):
                by_source = {}
                for edge in edges:
                    by_source.setdefault(edge["from_card"], edge)
                if len(by_source) > 1:
                    certificate = {"type": "conflicting_projected_predecessors", "card": card,
                                   "edges": [by_source[x] for x in sorted(by_source)[:2]]}
                    break
        if certificate is None:
            successor = {card: edges[0] for card, edges in successors.items()}
            for start in group:
                order, position = [], {}
                card = start
                while card in successor and card not in position:
                    position[card] = len(order)
                    order.append(card)
                    card = successor[card]["to_card"]
                if card in position:
                    cycle = order[position[card]:]
                    if len(cycle) < len(group):
                        certificate = {"type": "proper_projected_subcycle", "cycle": cycle,
                                       "edges": [successor[x] for x in cycle]}
                        break
        audits.append({"mandatory_class": group, "projected_transition_count": len(transitions),
                       "consistent_with_round_robin_necessary_condition": certificate is None,
                       "certificate": certificate})
    return {"possible_under_projection_constraints": all(a["certificate"] is None for a in audits),
            "components": audits,
            "interpretation": "Passing is necessary only; no disjoint-pool assignment or language decoder is inferred."}


def verify(sequences, pairs, stationary, roundrobin, size=SIZE):
    adjacency = defaultdict(list)
    for edge in stationary["spanning_union_edges"]:
        (a, i), (b, j) = pairs[edge["pair_id"]]
        assert edge["events"] == [[a, i], [b, j]]
        left, right = sequences[a][i], sequences[b][j]
        assert edge["symbols"] == [left, right]
        adjacency[left].append(right)
        adjacency[right].append(left)
    covered = []
    for group in stationary["components"]:
        reached, todo = set(), [group[0]]
        while todo:
            c = todo.pop()
            if c in reached:
                continue
            reached.add(c)
            todo.extend(adjacency[c])
        assert reached == set(group)
        covered.extend(group)
    assert sorted(covered) == list(range(size))
    observed = {c for seq in sequences.values() for c in seq}
    largest = max((len(g) for g in stationary["components"] if set(g) & observed), default=0)
    assert largest == stationary["minimum_possible_largest_homophone_class"]
    for audit in roundrobin["components"]:
        cert = audit["certificate"]
        if cert is None:
            continue
        group = set(audit["mandatory_class"])
        assert sorted(group) in stationary["components"]
        for edge in cert["edges"]:
            seq = sequences[edge["message"]]
            i, j = edge["from_index"], edge["to_index"]
            assert i < j
            assert seq[i] == edge["from_card"] and seq[j] == edge["to_card"]
            assert seq[i] in group and seq[j] in group
            assert not any(c in group for c in seq[i + 1:j])
        if cert["type"] == "conflicting_projected_successors":
            a, b = cert["edges"]
            assert a["from_card"] == b["from_card"] == cert["card"]
            assert a["to_card"] != b["to_card"]
        elif cert["type"] == "conflicting_projected_predecessors":
            a, b = cert["edges"]
            assert a["to_card"] == b["to_card"] == cert["card"]
            assert a["from_card"] != b["from_card"]
        else:
            assert cert["type"] == "proper_projected_subcycle"
            cycle = cert["cycle"]
            assert 0 < len(cycle) < len(group) and len(set(cycle)) == len(cycle)
            assert [e["from_card"] for e in cert["edges"]] == cycle
            assert [e["to_card"] for e in cert["edges"]] == cycle[1:] + cycle[:1]
    return True


def probe_both(sequences, pairs, size=SIZE):
    result = {}
    for direction in ("forward", "reverse"):
        streams = sequences if direction == "forward" else {n: list(reversed(s)) for n, s in sequences.items()}
        correspondences = pairs if direction == "forward" else reversed_pairs(sequences, pairs)
        stationary = stationary_probe(streams, correspondences, size)
        rr = roundrobin_probe(streams, stationary["components"])
        result[direction] = {"stationary": stationary, "round_robin": rr,
                             "certificates_verified": verify(streams, correspondences, stationary, rr, size)}
    assert result["forward"]["stationary"]["components"] == result["reverse"]["stationary"]["components"]
    assert result["forward"]["round_robin"]["possible_under_projection_constraints"] == result["reverse"]["round_robin"]["possible_under_projection_constraints"]
    result["stationary_direction_invariance_verified"] = True
    return result


def planted_control(lengths, pairs, seed=831004):
    rng = random.Random(seed)
    events = [(name, i) for name, length in lengths.items() for i in range(length)]
    parent = {e: e for e in events}
    def find(e):
        while parent[e] != e:
            parent[e] = parent[parent[e]]
            e = parent[e]
        return e
    for a, b in pairs:
        parent[find(a)] = find(b)
    assignment = {find(e): rng.randrange(27) for e in events}
    plain = {name: [assignment[find((name, i))] for i in range(length)] for name, length in lengths.items()}
    cards = list(range(SIZE))
    rng.shuffle(cards)
    pools, offset = [], 0
    for letter in range(27):
        count = 4 if letter < 2 else 3
        pools.append(cards[offset:offset + count])
        offset += count
    owner = {card: letter for letter, pool in enumerate(pools) for card in pool}
    ciphertext = {}
    phases = {}
    for name, seq in plain.items():
        counters = [rng.randrange(len(pool)) for pool in pools]
        phases[name] = counters.copy()
        out = []
        for letter in seq:
            out.append(pools[letter][counters[letter]])
            counters[letter] = (counters[letter] + 1) % len(pools[letter])
        ciphertext[name] = out
    assert all(owner[ciphertext[a][i]] == owner[ciphertext[b][j]] for (a, i), (b, j) in pairs)
    valid = probe_both(ciphertext, pairs)
    for direction in ("forward", "reverse"):
        assert valid[direction]["stationary"]["minimum_possible_largest_homophone_class"] <= 4
        assert valid[direction]["round_robin"]["possible_under_projection_constraints"]
        for group in valid[direction]["stationary"]["components"]:
            assert len({owner[c] for c in group}) == 1
    # Deliberately corrupt one homophone choice while retaining its true
    # stationary plaintext class; seek an explicit projected-cycle failure.
    negative = None
    for name, seq in ciphertext.items():
        for i, original in enumerate(seq):
            letter = owner[original]
            replacement = next(c for c in pools[letter] if c != original)
            altered = {n: s.copy() for n, s in ciphertext.items()}
            altered[name][i] = replacement
            audit = probe_both(altered, pairs)
            if not audit["forward"]["round_robin"]["possible_under_projection_constraints"]:
                assert audit["forward"]["stationary"]["minimum_possible_largest_homophone_class"] <= 4
                negative = {"mutation": {"message": name, "index": i,
                                         "from_card": original, "to_card": replacement,
                                         "stationary_plaintext_class_retained": True},
                            "audit": audit}
                break
        if negative:
            break
    assert negative is not None
    return {"seed": seed, "plaintext_classes": 27, "pool_sizes": [len(p) for p in pools],
            "arbitrary_per_message_per_letter_phases": True,
            "actual_pools": pools, "actual_initial_phases": phases,
            "positive_valid_model_passes_both_directions": True,
            "positive_audit": valid,
            "mutated_static_valid_cycle_invalid_control": negative}


def main():
    path = ROOT / "data/derived/messages.json"
    data = json.loads(path.read_text("utf-8"))["messages"]
    sequences = {name: m["values"][1:] for name, m in data.items()}
    specs = registered_specs()
    pairs = correspondence_pairs(specs)
    control = planted_control({name: len(seq) for name, seq in sequences.items()}, pairs)
    eye = probe_both(sequences, pairs)
    family_audits = {}
    for family in sorted({s[0] for s in specs}):
        family_pairs = correspondence_pairs([s for s in specs if s[0] == family])
        audit = probe_both(sequences, family_pairs)
        family_audits[family] = {
            "conditional_equalities": len(family_pairs),
            "minimum_possible_largest_homophone_class": audit["forward"]["stationary"]["minimum_possible_largest_homophone_class"],
            "maximum_used_plaintext_classes": audit["forward"]["stationary"]["maximum_used_plaintext_classes"],
            "round_robin_possible": audit["forward"]["round_robin"]["possible_under_projection_constraints"],
            "stationary_direction_invariance_verified": True,
            "certificates_verified": True,
        }
    result = {"status": "FINITE CONDITIONAL HOMOPHONE AUDIT; no plaintext or decoder recovered",
              "sha256_corpus": hashlib.sha256(path.read_bytes()).hexdigest(),
              "skip_marker": True, "body_events": sum(map(len, sequences.values())),
              "conditional_specs": specs,
              "stationary_assumption": "One fixed map from ciphertext card to plaintext class; every registered aligned pair has equal plaintext.",
              "round_robin_assumption": "Disjoint per-letter pools, one fixed cyclic order per pool; every occurrence advances that letter by exactly one; arbitrary per-message per-letter starting phases. Other forced components may merge.",
              "controls": control, "eye": eye, "registered_family_audits": family_audits,
              "limits": ["Registered nonliteral isomorphs are conditional correspondences, not proven plaintext cribs.",
                         "No rejection of general randomly selected stationary homophones without these correspondences.",
                         "Dynamic pool changes, skipped counter advances, shared pools, context-dependent codes and other encodings are outside this model.",
                         "The union partition is a necessary constraint, never an inferred language codebook."]}
    output = ROOT / "results/homophone_probe.json"
    output.write_text(json.dumps(result, indent=2) + "\n", "utf-8", newline="\n")
    f = eye["forward"]
    print(json.dumps({"forced_largest_class": f["stationary"]["minimum_possible_largest_homophone_class"],
                      "maximum_used_plaintext_classes": f["stationary"]["maximum_used_plaintext_classes"],
                      "round_robin_possible": f["round_robin"]["possible_under_projection_constraints"],
                      "both_direction_controls_passed": control["positive_valid_model_passes_both_directions"]}))


if __name__ == "__main__":
    main()

"""Independent stdlib verification of fixed-hold permutation-orbit inference.

No optimizer and no fitted Eye deck. Uses a literal deck simulator and a
weighted union-find implementation, neither imported from holdswap_search.
Every plaintext correspondence remains explicitly conditional.
"""
from __future__ import annotations

from collections import Counter, defaultdict, deque
from pathlib import Path
import hashlib
import json
import math
import random
import time

ROOT = Path(__file__).resolve().parents[1]
SIZE = 83


def emit_swap_move(plain, base, hold, initial):
    deck = initial.copy()
    cipher = []
    for selected in plain:
        assert selected != hold
        cipher.append(deck[selected])
        deck[selected], deck[hold] = deck[hold], deck[selected]
        moved = [None] * len(deck)
        for old_position, card in enumerate(deck):
            moved[base[old_position]] = card
        deck = moved
    return cipher


def literal_decrypt(cipher, base, hold, initial):
    deck = initial.copy()
    plain = []
    for card in cipher:
        selected = deck.index(card)
        assert selected != hold
        plain.append(selected)
        deck[selected], deck[hold] = deck[hold], deck[selected]
        moved = [None] * len(deck)
        for old_position, value in enumerate(deck):
            moved[base[old_position]] = value
        deck = moved
    return plain


def frame(cipher, hold, size):
    """Compute rotating coordinates by literal hold-swapping a whole deck."""
    deck = list(range(size))
    coordinates = []
    for card in cipher:
        selected = deck.index(card)
        coordinates.append(selected)
        deck[selected], deck[hold] = deck[hold], deck[selected]
    return coordinates


def frames_for(sequences, size):
    return [{name: frame(seq, hold, size) for name, seq in sequences.items()}
            for hold in range(size)]


def power(base, x, distance):
    if distance < 0:
        inv = [0] * len(base)
        for old, new in enumerate(base):
            inv[new] = old
        base, distance = inv, -distance
    for _ in range(distance):
        x = base[x]
    return x


def gauge_independently(base, hold, initial):
    new_base = [None] * len(base)
    for old, image in enumerate(base):
        new_base[initial[old]] = initial[image]
    return new_base, initial[hold]


def edges_for(hold, frames, pairs):
    edges = [(hold, hold, 1, -1)]
    for pi, (left, right) in enumerate(pairs):
        if left[1] < right[1]:
            left, right = right, left
        a = frames[hold][left[0]][left[1]]
        b = frames[hold][right[0]][right[1]]
        edges.append((a, b, left[1]-right[1], pi))
    return edges


def orbit_case(hold, sequences, frames, pairs, size):
    if any(seq and seq[0] == hold for seq in sequences.values()):
        return {"hold": hold, "rejected": True,
                "certificate": {"type": "forbidden_initial_hold", "first_card": hold}}
    # weight[x] is potential(x)-potential(parent[x]); cycles constrain period.
    parent = list(range(size))
    weight = [0] * size
    gcds = [0] * size
    def find(x):
        if parent[x] == x:
            return x, 0
        root, upper = find(parent[x])
        weight[x] += upper
        parent[x] = root
        return root, weight[x]
    edges = edges_for(hold, frames, pairs)
    for a, b, distance, _ in edges:
        ra, pa = find(a)
        rb, pb = find(b)
        if ra == rb:
            gcds[ra] = math.gcd(gcds[ra], pa+distance-pb)
        else:
            parent[rb] = ra
            weight[rb] = pa+distance-pb
            gcds[ra] = math.gcd(gcds[ra], gcds[rb])
    components = defaultdict(dict)
    for vertex in range(size):
        root, potential = find(vertex)
        components[root][vertex] = potential
    forced = {}
    for root, potentials in components.items():
        period_divisor = gcds[root]
        occupied = {}
        for vertex, potential in potentials.items():
            residue = potential % period_divisor if period_divisor else potential
            if residue in occupied:
                return {"hold": hold, "rejected": True,
                        "certificate": {"type": "forced_label_collision",
                                        "labels": [occupied[residue], vertex],
                                        "component_edges": [e for e in edges if e[0] in potentials],
                                        "potential": {str(k): v for k, v in potentials.items()},
                                        "cycle_gcd": period_divisor, "same_residue": residue}}
            occupied[residue] = vertex
        # Known potentials one step apart fix that base entry even if the
        # relation component has not exposed every coordinate of its orbit.
        for residue, vertex in occupied.items():
            successor = (residue+1) % period_divisor if period_divisor else residue+1
            if successor in occupied:
                forced[vertex] = occupied[successor]
    return {"hold": hold, "rejected": False,
            "forced_base_entries": {str(k): v for k, v in sorted(forced.items())}}


def graph_for(sequences, pairs, size, frames=None):
    frames = frames if frames is not None else frames_for(sequences, size)
    cases = [orbit_case(h, sequences, frames, pairs, size) for h in range(size)]
    return {"cases": cases, "all_holds_rejected": all(c["rejected"] for c in cases),
            "surviving_holds": [c["hold"] for c in cases if not c["rejected"]]}


def verify_certificate(case, sequences, frames, pairs, size):
    h, cert = case["hold"], case["certificate"]
    assert 0 <= h < size
    if cert["type"] == "forbidden_initial_hold":
        assert cert["first_card"] == h
        assert any(seq and seq[0] == h for seq in sequences.values())
        return
    assert cert["type"] == "forced_label_collision"
    potential = {int(k): v for k, v in cert["potential"].items()}
    assert potential and all(0 <= k < size for k in potential)
    residuals = []
    path = defaultdict(set)
    expected = edges_for(h, frames, pairs)
    for edge in cert["component_edges"]:
        a, b, d, index = edge
        assert a in potential and b in potential
        assert 0 <= index < len(pairs) or index == -1
        assert tuple(edge) == expected[index+1]
        residual = potential[a]+d-potential[b]
        residuals.append(residual)
        if residual == 0:
            path[a].add(b)
            path[b].add(a)
    # A connected zero-residual subgraph proves these integer potentials.
    reached = {next(iter(potential))}
    todo = deque(reached)
    while todo:
        for neighbor in path[todo.popleft()]:
            if neighbor not in reached:
                reached.add(neighbor)
                todo.append(neighbor)
    assert reached == set(potential)
    divisor = math.gcd(*residuals)
    assert divisor == cert["cycle_gcd"]
    a, b = cert["labels"]
    assert a != b and a in potential and b in potential
    delta = potential[a]-potential[b]
    assert delta % divisor == 0 if divisor else delta == 0
    assert cert["same_residue"] == (potential[a] % divisor if divisor else potential[a])


def specs_to_pairs(specs, skip):
    return [((an, ai+k-skip), (bn, bi+k-skip))
            for _, an, ai, bn, bi, width in specs for k in range(width)]


def equality_classes(events, pairs):
    parent = {event: event for event in events}
    def find(event):
        if parent[event] != event:
            parent[event] = find(parent[event])
        return parent[event]
    for a, b in pairs:
        parent[find(a)] = find(b)
    return {event: find(event) for event in events}


def heldout_overlap(original, training, withheld):
    events = [(n, t) for n, seq in original.items() for t in range(len(seq))]
    classes = equality_classes(events, specs_to_pairs(training, 0))
    records = []
    for family, an, ai, bn, bi, width in withheld:
        implied = [k for k in range(width) if classes[(an, ai+k)] == classes[(bn, bi+k)]]
        records.append({"family": family, "withheld_columns": width,
                        "columns_already_implied_by_training": len(implied),
                        "newly_withheld_equalities": width-len(implied),
                        "implied_relative_columns": implied,
                        "new_relative_columns": [k for k in range(width) if k not in implied]})
    return records


def independent_reset_certificate(original, skip):
    """An intra-message equality/inequality is invariant under its own gauge."""
    aseq, bseq = original["east4"][skip:], original["west4"][skip:]
    acandidates = [h for h in range(SIZE) if h != aseq[0]]
    bcandidates = [h for h in range(SIZE) if h != bseq[0]]
    apairs, bpairs = {}, {}
    for h in acandidates:
        rotating = frame(aseq, h, SIZE)
        pair = [rotating[68-skip], rotating[90-skip]]
        assert pair[0] == pair[1]
        apairs[str(h)] = pair
    for h in bcandidates:
        rotating = frame(bseq, h, SIZE)
        pair = [rotating[71-skip], rotating[93-skip]]
        assert pair[0] != pair[1]
        bpairs[str(h)] = pair
    return {"same_plaintext_assumptions_original": [[["east4", 68], ["west4", 71]],
                                                    [["east4", 90], ["west4", 93]]],
            "common_displacement": 3, "intra_message_separation": 22,
            "east4_admissible_initial_hold_labels": acandidates,
            "west4_admissible_initial_hold_labels": bcandidates,
            "independent_hold_label_combinations_covered": len(acandidates)*len(bcandidates),
            "east4_canonical_frame_pairs": apairs, "west4_canonical_frame_pairs": bpairs,
            "east4_all_candidate_pairs_equal": True, "west4_all_candidate_pairs_distinct": True,
            "common_initial_deck_required": False,
            "scope": "One common physical B with fixed hold and common plaintext coordinates; initial decks may differ.",
            "proof": ["Each message has its own gauge phi_m(x)=D_initial_m[x]. Physical rotating coordinates are phi_m^-1(y_m,t).",
                      "A message-specific bijection preserves equality and inequality between its two canonical frame coordinates.",
                      "Thus physical E4 x_68=x_90 while physical W4 x_71!=x_93, for every admissible pair of initial hold cards.",
                      "The two equal-plaintext assumptions require B^3(x_W4,71)=x_E4,68 and B^3(x_W4,93)=x_E4,90.",
                      "Their equal right sides and distinct left arguments contradict injectivity of B^3."]}


def independent_reset_plants():
    rng = random.Random(8301014)
    cases = 0
    for size in [7, 17, 83]:
        for want_equal in [False, True]:
            hold = rng.randrange(size)
            moving = [i for i in range(size) if i != hold]
            images = moving.copy()
            rng.shuffle(images)
            base = list(range(size))
            for old, new in zip(moving, images):
                base[old] = new
            first = rng.choice(moving)
            second = power(base, first, 22)
            if not want_equal:
                second = rng.choice([p for p in moving if p != second])
            plains = {"A": [rng.choice(moving) for _ in range(100)],
                      "B": [rng.choice(moving) for _ in range(100)]}
            plains["A"][68], plains["A"][90] = first, second
            plains["B"][71], plains["B"][93] = first, second
            equalities = []
            for name, indices in [("A", [68, 90]), ("B", [71, 93])]:
                initial = list(range(size))
                rng.shuffle(initial)
                cipher = emit_swap_move(plains[name], base, hold, initial)
                assert literal_decrypt(cipher, base, hold, initial) == plains[name]
                y = frame(cipher, initial[hold], size)
                inv = [0] * size
                for physical, label in enumerate(initial):
                    inv[label] = physical
                for t, label in enumerate(y):
                    assert power(base, inv[label], t) == plains[name][t]
                equalities.append(y[indices[0]] == y[indices[1]])
            assert equalities == [want_equal, want_equal]
            cases += 1
    return {"plants": cases, "independent_initial_decks": True,
            "individual_inverse_gauges_and_actual_plaintexts_verified": True,
            "equal_and_unequal_frame_cases_checked": True,
            "two_true_plaintext_equalities_never_generate_an_equal_distinct_mismatch": True}


def planted_matched_independently(saved, original, all_specs, training, skip):
    rng = random.Random(saved["seed"])
    events = [(n, t) for n, seq in original.items() for t in range(len(seq)-skip)]
    classes = equality_classes(events, specs_to_pairs(all_specs, skip))
    # The original comprehension consumes one random draw per event, including
    # repeated classes; preserve this behavior to reproduce its true key.
    assigned = {}
    for event in events:
        assigned[classes[event]] = rng.randrange(26)
    labels = {n: [assigned[classes[(n, t)]] for t in range(len(seq)-skip)]
              for n, seq in original.items()}
    hold = rng.randrange(SIZE)
    moving = [i for i in range(SIZE) if i != hold]
    images = moving.copy()
    rng.shuffle(images)
    base = list(range(SIZE))
    for old, new in zip(moving, images):
        base[old] = new
    codes = rng.sample(moving, 26)
    cipher = {n: emit_swap_move([codes[p] for p in plain], base, hold, list(range(SIZE)))
              for n, plain in labels.items()}
    assert base == saved["true_base"] and hold == saved["true_hold"]
    pairs = specs_to_pairs(training, skip)
    f = frames_for(cipher, SIZE)
    graph = graph_for(cipher, pairs, SIZE, f)
    assert hold in graph["surviving_holds"]
    forced = graph["cases"][hold]["forced_base_entries"]
    assert all(base[int(k)] == v for k, v in forced.items())
    assert graph["surviving_holds"] == saved["orbit_graph_summary"]["surviving_holds"]
    assert len(forced) == int(saved["orbit_graph_summary"]["forced_entries_per_surviving_hold"][str(hold)])
    for case in graph["cases"]:
        if case["rejected"]:
            verify_certificate(case, cipher, f, pairs, SIZE)
    for name, sequence in cipher.items():
        assert literal_decrypt(sequence, base, hold, list(range(SIZE))) == [codes[p] for p in labels[name]]
    return {"seed": saved["seed"], "true_hold": hold, "true_key_not_rejected": True,
            "surviving_holds": graph["surviving_holds"], "true_base_entries_forced": len(forced),
            "partial_key_only": len(forced) < SIZE,
            "all_saved_exact_summary_counts_reproduced": True,
            "training_and_withheld_true_plaintext_replay_verified": True}


def planted_supervised(saved):
    """Reproduce the nontrivial original 83-key plant with an independent encoder."""
    rng = random.Random(saved["seed"])
    size = saved["size"]
    hold = rng.randrange(size)
    moving = [i for i in range(size) if i != hold]
    images = moving.copy()
    rng.shuffle(images)
    base = list(range(size))
    for old, new in zip(moving, images):
        base[old] = new
    assert any(base[i] != i for i in moving)
    initial = list(range(size))
    rng.shuffle(initial)
    codes = rng.sample(moving, saved["alphabet_size"])
    messages = saved["training_messages"]+saved["withheld_messages"]
    labels = {f"control_{m}": [rng.randrange(len(codes)) for _ in range(saved["sequence_length"])]
              for m in range(messages)}
    cipher = {n: emit_swap_move([codes[p] for p in plain], base, hold, initial)
              for n, plain in labels.items()}
    gauged, gh = gauge_independently(base, hold, initial)
    assert gauged == saved["true_gauged_base"] == saved["base"]
    assert gh == saved["true_gauged_hold"] == saved["hold"]
    for name, seq in cipher.items():
        expected = [initial[codes[c]] for c in labels[name]]
        assert literal_decrypt(seq, gauged, gh, list(range(size))) == expected
        rotating = frame(seq, gh, size)
        assert [power(gauged, x, t) for t, x in enumerate(rotating)] == expected
    groups = defaultdict(list)
    training = {n: s for n, s in cipher.items() if n != f"control_{messages-1}"}
    for name in training:
        for t, label in enumerate(labels[name]):
            groups[label].append((name, t))
    pairs = []
    for events in groups.values():
        ordered = sorted(events, key=lambda e: (e[1], e[0]))
        pairs.extend(zip(ordered, ordered[1:]))
    f = frames_for(training, size)
    graph = graph_for(training, pairs, size, f)
    assert graph["surviving_holds"] == [gh]
    case = graph["cases"][gh]
    assert len(case["forced_base_entries"]) == size
    assert [case["forced_base_entries"][str(i)] for i in range(size)] == gauged
    for case in graph["cases"]:
        if case["rejected"]:
            verify_certificate(case, training, f, pairs, size)
    return {"seed": saved["seed"], "size": size, "nontrivial_true_B": True,
            "arbitrary_initial_gauge_verified": True, "rotating_invariant_verified": True,
            "surviving_holds": graph["surviving_holds"], "all_base_entries_recovered": True,
            "heldout_messages_verified": saved["withheld_messages"],
            "conditional_equalities": len(pairs), "rejection_certificates_verified": size-1}


def repeated_gaps(sequences):
    gaps = defaultdict(list)
    for name, sequence in sequences.items():
        indices = defaultdict(list)
        for index, card in enumerate(sequence):
            indices[card].append(index)
        for card, occurrences in indices.items():
            for previous, current in zip(occurrences, occurrences[1:]):
                gaps[current-previous].append((name, previous, current, card))
    return gaps


def verify_orbit_bound(corpus, saved):
    policies = {}
    for policy, skip in [("marker_separate", 1), ("marker_in_cipher", 0)]:
        sequences = {n: m["values"][skip:] for n, m in corpus.items()}
        gaps = repeated_gaps(sequences)
        original = saved["reading_policies"][policy]
        assert {str(d): len(w) for d, w in sorted(gaps.items())} == original["gap_counts"]
        permitted = [length for length in range(1, 84) if length not in gaps]
        assert permitted == original["admissible_hold_cycle_lengths"]
        for candidate in original["candidates"]:
            length = candidate["hold_cycle_length"]
            assert candidate["impossible_for_any_codebook"] == (length in gaps)
            assert candidate["common_plaintext_coordinate_count_at_least"] == sum(d < length for d in gaps)
            for witness in candidate["short_gap_witnesses"] + ([candidate["forbidden_return_witness"]]
                            if "forbidden_return_witness" in candidate else []):
                item = (witness["message"], witness["previous"], witness["current"], witness["card"])
                assert item in gaps[witness["gap"]]
        lower = min(sum(d < length for d in gaps) for length in permitted if length > 1)
        assert lower == original["moving_hold_alphabet_lower_bound"]
        policies[policy] = {"admissible_hold_cycle_lengths": permitted,
                            "moving_hold_alphabet_lower_bound": lower,
                            "all_saved_witnesses_verified": True}
    # Reproduce all 138 root plants through this independent deck simulator.
    rng = random.Random(8301003)
    plants, identities = 0, 0
    for size in [7, 17, 31, 83]:
        for length in range(1, size+1):
            hold = rng.randrange(size)
            others = [i for i in range(size) if i != hold]
            rng.shuffle(others)
            orbit = [hold]+others[:length-1]
            base = list(range(size))
            for old, new in zip(orbit, orbit[1:]+orbit[:1]):
                base[old] = new
            remaining = others[length-1:]
            images = remaining.copy()
            rng.shuffle(images)
            for old, new in zip(remaining, images):
                base[old] = new
            codes = rng.sample(others, min(26, size-1))
            cipher, plain = {}, {}
            for mi in range(3):
                initial = list(range(size))
                rng.shuffle(initial)
                plain[str(mi)] = [rng.choice(codes) for _ in range(180)]
                cipher[str(mi)] = emit_swap_move(plain[str(mi)], base, hold, initial)
            gaps = repeated_gaps(cipher)
            assert length not in gaps
            for distance, witnesses in gaps.items():
                if distance < length:
                    for name, _, t, _ in witnesses:
                        assert plain[name][t] == power(base, hold, distance)
                        identities += 1
            assert sum(d < length for d in gaps) <= len(codes)
            assert Counter({d: len(w) for d, w in gaps.items()}) == Counter({
                d: len(w) for d, w in repeated_gaps({n: seq[::-1] for n, seq in cipher.items()}).items()})
            plants += 1
    assert plants == saved["controls"]["planted_cases"]
    return {"derivation_valid": True, "policies": policies,
            "independent_plants": plants, "short_gap_actual_coordinate_identities_checked": identities,
            "independent_initial_decks": True, "reverse_gap_counts_verified": True}


def main():
    started = time.perf_counter()
    corpus_path = ROOT / "data/derived/messages.json"
    corpus = json.loads(corpus_path.read_text("utf-8"))["messages"]
    saved = json.loads((ROOT / "results/holdswap_search.json").read_text("utf-8"))
    specs = saved["conditional_specs"]
    original = {n: m["values"] for n, m in corpus.items()}
    for _, an, ai, bn, bi, width in specs:
        assert 0 <= ai and ai+width <= len(original[an])
        assert 0 <= bi and bi+width <= len(original[bn])
    withheld = saved["eye_fit"]["withheld_specs"]
    training = [s for s in specs if s not in withheld]
    overlap = heldout_overlap(original, training, withheld)
    recorded_overlap = saved["eye_fit"].get("holdout_overlap")
    if recorded_overlap:
        for key in ["withheld_columns", "columns_already_implied_by_training", "newly_withheld_equalities"]:
            assert overlap[0][key] == recorded_overlap[key]
    policy_results = {}
    saved_checks = 0
    for skip in [0, 1]:
        sequences = {n: seq[skip:] for n, seq in original.items()}
        assert not any(a == b for seq in sequences.values() for a, b in zip(seq, seq[1:]))
        f = frames_for(sequences, SIZE)
        pairs = specs_to_pairs(training, skip)
        graph = graph_for(sequences, pairs, SIZE, f)
        assert graph["all_holds_rejected"]
        if skip == int(saved["skip_marker"]):
            recorded = saved["eye_fit"]["orbit_graph"]
            assert sorted(c["hold"] for c in recorded["cases"]) == list(range(SIZE))
            assert recorded["surviving_holds"] == graph["surviving_holds"] == []
            for case in recorded["cases"]:
                assert case["rejected"]
                verify_certificate(case, sequences, f, pairs, SIZE)
                saved_checks += 1
        subsets = {"training": training,
                   "without_literal": [s for s in training if s[0] != "literal_resync13"],
                   "without_same_time_copies": [s for s in training if s[2] != s[4]]}
        subsets.update({family: [s for s in training if s[0] == family]
                        for family in sorted({s[0] for s in training})})
        sensitivity = {}
        for label, subset in subsets.items():
            p = specs_to_pairs(subset, skip)
            g = graph_for(sequences, p, SIZE, f)
            sensitivity[label] = {"equalities": len(p), "surviving_holds": g["surviving_holds"]}
        redundancy = []
        for family, an, ai, bn, bi, width in training:
            if ai != bi:
                continue
            counts = [sum(f[h][an][ai+k-skip] == f[h][bn][bi+k-skip] for k in range(width))
                      for h in range(SIZE)]
            redundancy.append({"family": family, "original_start": ai, "length": width,
                               "all_holds_automatically_equal": min(counts) == width,
                               "minimum_automatic_equalities": min(counts),
                               "holds_with_additional_assumptions": [h for h in range(SIZE) if counts[h] < width]})
        # Produce a small universal subset; greedy irredundancy is not global minimality.
        small_pairs = pairs.copy()
        pi = 0
        while pi < len(small_pairs):
            candidate = small_pairs[:pi]+small_pairs[pi+1:]
            if graph_for(sequences, candidate, SIZE, f)["all_holds_rejected"]:
                small_pairs = candidate
            else:
                pi += 1
        small_graph = graph_for(sequences, small_pairs, SIZE, f)
        for case in small_graph["cases"]:
            verify_certificate(case, sequences, f, small_pairs, SIZE)
        detailed_pairs = []
        for a, b in small_pairs:
            source_specs = [s for s in training if s[1] == a[0] and s[3] == b[0]
                            and a[1]+skip-s[2] == b[1]+skip-s[4]
                            and 0 <= a[1]+skip-s[2] < s[5]]
            assert source_specs
            detailed_pairs.append({"reference_original": [a[0], a[1]+skip],
                                   "other_original": [b[0], b[1]+skip],
                                   "source_specs": source_specs})
        policy_results["marker_separate" if skip else "marker_in_cipher"] = {
            "saved_certificate_checks": SIZE if skip == int(saved["skip_marker"]) else 0,
            "training_equalities": len(pairs), "all_holds_rejected": graph["all_holds_rejected"],
            "family_sensitivity": sensitivity, "copied_rows_redundancy": redundancy,
            "irredundant_universal_pairs": detailed_pairs,
            "irredundant_subset_graph": small_graph,
            "all_new_certificates_verified": True}
        policy_results["marker_separate" if skip else "marker_in_cipher"]["independent_reset_two_pair_certificate"] = independent_reset_certificate(original, skip)
    bound_saved = json.loads((ROOT / "results/deck_orbit_bound.json").read_text("utf-8"))
    result = {"status": "INDEPENDENT HOLDSWAP VERIFICATION; no Eye decoder",
              "corpus_sha256": hashlib.sha256(corpus_path.read_bytes()).hexdigest(),
              "holdswap_result_sha256": hashlib.sha256((ROOT / "results/holdswap_search.json").read_bytes()).hexdigest(),
              "model": "emit D[p]; swap D[p],D[h]; then move old x to B[x]; B[h]=h; p!=h",
              "saved_hold_certificates_verified": saved_checks,
              "all_conditional_specs_original_coordinates": specs,
              "withheld_specs": withheld,
              "holdout_overlap": overlap,
              "common_initial_gauge_derivation_valid": True,
              "independent_supervised_control": planted_supervised(saved["supervised_control"]),
              "independent_matched_control": planted_matched_independently(saved["matched_control"], original, specs, training, int(saved["skip_marker"])),
              "independent_reset_frame_controls": independent_reset_plants(),
              "reading_policies": policy_results,
              "moving_hold_bound_review": verify_orbit_bound(corpus, bound_saved),
              "limits": ["The common identity reset gauge is justified only for one common initial deck and one common coordinate codebook.",
                         "Window isomorphism does not establish identical plaintext; every nonredundant listed equality is conditional.",
                         "Literal same-time E1/W1 rows are redundant with marker separate, but can add assumptions with marker included.",
                         "Removing all copied same-time rows still rejects all holds for both marker policies.",
                         "The saved full graph uses a common reset deck; the new two-pair certificate separately excludes independent reset decks with common physical B/h/codebook.",
                         "A moving hold, extra swaps, symbol-driven B or alternative readout is outside the fixed-hold graph model.",
                         "Rich supervised-control key recovery does not establish recovery from sparse Eye constraints.",
                         "The graph tests sufficient contradictions and complete forced components; a surviving incomplete case is not a recovered key.",
                         "Greedy irredundant correspondence subsets are not asserted globally smallest."]}
    elapsed = round(time.perf_counter()-started, 3)
    (ROOT / "results/holdswap_verify.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({"saved_certificates_verified": saved_checks,
                      "policies": {p: {"all_holds_rejected": v["all_holds_rejected"],
                                       "irredundant_pairs": len(v["irredundant_universal_pairs"])}
                                   for p, v in policy_results.items()},
                      "supervised_control": result["independent_supervised_control"],
                      "matched_control": result["independent_matched_control"],
                      "holdout_overlap": overlap,
                      "independent_reset_frame_controls": result["independent_reset_frame_controls"],
                      "moving_hold_bound_review": result["moving_hold_bound_review"],
                      "elapsed_seconds": elapsed}, indent=2))


if __name__ == "__main__":
    main()

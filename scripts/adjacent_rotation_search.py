"""Unknown initial order for rotate-to-selected, swap top with successor.

Known-position supervised recovery is exact and independent of the key.
Optional hidden-position array SMT is bounded; timeout never excludes Eye.
"""
from __future__ import annotations

from pathlib import Path
import argparse
import hashlib
import json
import random
import sys
import tempfile
import time

import affine_action_probe as registered

ROOT = Path(__file__).resolve().parents[1]
SIZE = 83


def load_body():
    raw, specs = registered.load_contexts()
    bodies = {n: seq[1:] for n, seq in raw.items()}
    body_specs = [{**s, "reference": [s["reference"][0], s["reference"][1]-1],
                   "other": [s["other"][0], s["other"][1]-1]} for s in specs]
    assert all(s["reference"][1] >= 0 and s["other"][1] >= 0 for s in body_specs)
    return bodies, body_specs


def encode_positions(positions, initial):
    deck, cipher = list(initial), []
    assert sorted(deck) == list(range(SIZE))
    for position in positions:
        assert 0 <= position < SIZE and position != 1
        cipher.append(deck[position])
        deck = deck[position:]+deck[:position]
        deck[0], deck[1] = deck[1], deck[0]
    return cipher


def decode_positions(ciphertext, initial):
    deck, plain = list(initial), []
    assert sorted(deck) == list(range(SIZE))
    for card in ciphertext:
        position = deck.index(card)
        plain.append(position)
        deck = deck[position:]+deck[:position]
        deck[0], deck[1] = deck[1], deck[0]
    return plain


def absolute_initial(initial):
    anchor = initial.index(0)
    positions = [(initial.index(card)-anchor) % SIZE for card in range(SIZE)]
    labels = [initial[(slot+anchor) % SIZE] for slot in range(SIZE)]
    return positions, labels, -anchor % SIZE


def absolute_decode_state(ciphertext, positions, labels, pointer):
    positions, labels = list(positions), list(labels)
    output = []
    for card in ciphertext:
        selected = positions[card]
        output.append((selected-pointer) % SIZE)
        successor = (selected+1) % SIZE
        neighbor = labels[successor]
        positions[card], positions[neighbor] = successor, selected
        labels[selected], labels[successor] = neighbor, card
        pointer = selected
        assert labels[positions[card]] == card and labels[positions[neighbor]] == neighbor
    return output


def absolute_decode(ciphertext, initial):
    return absolute_decode_state(ciphertext, *absolute_initial(initial))


def recover_order_known_positions(ciphertext, positions):
    """Initial-index trajectories depend only on known ranks, never labels."""
    assert set(ciphertext) == set(positions)
    initial, witnesses = [None]*SIZE, {}
    for name, cipher in ciphertext.items():
        indices = list(range(SIZE))
        assert len(cipher) == len(positions[name])
        for event, (card, position) in enumerate(zip(cipher, positions[name])):
            assert 0 <= position < SIZE and position != 1
            original_index = indices[position]
            if initial[original_index] is not None:
                assert initial[original_index] == card
            else:
                assert card not in initial
                initial[original_index] = card
                witnesses[original_index] = {"message": name, "event": event, "position": position,
                                             "initial_index": original_index, "card": card}
            indices = indices[position:]+indices[:position]
            indices[0], indices[1] = indices[1], indices[0]
    complete = all(card is not None for card in initial)
    if complete:
        assert sorted(initial) == list(range(SIZE))
        for name, cipher in ciphertext.items():
            assert decode_positions(cipher, initial) == positions[name]
    return {"complete": complete, "identified_initial_positions": len(witnesses),
            "initial_order": initial, "first_identification_witnesses": list(witnesses.values())}


def verify_windows(positions, specs):
    for spec in specs:
        an, ai = spec["reference"]
        bn, bi = spec["other"]
        assert positions[an][ai:ai+spec["length"]] == positions[bn][bi:bi+spec["length"]]


def matched_plant(bodies, specs, seed=8303101):
    rng = random.Random(seed)
    initial = list(range(SIZE))
    rng.shuffle(initial)
    codebook = rng.sample([p for p in range(SIZE) if p != 1], 27)
    parent = {(n, i): (n, i) for n, seq in bodies.items() for i in range(len(seq))}
    def find(x):
        if parent[x] != x:
            parent[x] = find(parent[x])
        return parent[x]
    for spec in specs:
        an, ai = spec["reference"]
        bn, bi = spec["other"]
        for k in range(spec["length"]):
            parent[find((an, ai+k))] = find((bn, bi+k))
    classes = {event: find(event) for event in parent}
    assigned = {key: rng.choice(codebook) for key in dict.fromkeys(classes.values())}
    plain = {n: [assigned[classes[(n, i)]] for i in range(len(seq))] for n, seq in bodies.items()}
    cipher = {n: encode_positions(seq, initial) for n, seq in plain.items()}
    verify_windows(plain, specs)
    assert len({p for seq in plain.values() for p in seq}) == 27
    for n in plain:
        assert decode_positions(cipher[n], initial) == plain[n]
        assert absolute_decode(cipher[n], initial) == plain[n]
        assert all(a != b for a, b in zip(cipher[n], cipher[n][1:]))
    return {"seed": seed, "initial_order": initial, "position_codebook": codebook,
            "plaintext_positions": plain, "ciphertext": cipher}


def known_position_control(bodies, specs):
    plant = matched_plant(bodies, specs)
    names = list(bodies)
    withheld, training = names[-1], names[:-1]
    recovered = recover_order_known_positions({n: plant["ciphertext"][n] for n in training},
                                               {n: plant["plaintext_positions"][n] for n in training})
    assert recovered["complete"] and recovered["initial_order"] == plant["initial_order"]
    decoded = decode_positions(plant["ciphertext"][withheld], recovered["initial_order"])
    assert decoded == plant["plaintext_positions"][withheld]
    gauge_positions, _, pointer = absolute_initial(recovered["initial_order"])
    assert gauge_positions[0] == 0 and pointer != 0
    y, z, t = absolute_initial(recovered["initial_order"])
    for shift in range(SIZE):
        shifted_y = [(slot+shift) % SIZE for slot in y]
        shifted_z = [z[(slot-shift) % SIZE] for slot in range(SIZE)]
        assert absolute_decode_state(plant["ciphertext"][withheld], shifted_y, shifted_z, (t+shift) % SIZE) == decoded
    return {"seed": plant["seed"], "training_messages": training, "wholly_withheld_message": withheld,
            "supervision": "Known numeric position codes for first eight messages; no initial order supplied to recovery.",
            "matched_body_lengths": {n: len(s) for n, s in bodies.items()},
            "matched_registered_equality_graph": True, "position_codebook": sorted(plant["position_codebook"]),
            "recovered": recovered, "true_initial_order": plant["initial_order"],
            "absolute_label0_coordinate": 0, "absolute_initial_pointer": pointer,
            "free_pointer_gauge_verified": True, "all83_absolute_frame_rotations_verified": True,
            "withheld_ciphertext": plant["ciphertext"][withheld],
            "withheld_expected_positions": plant["plaintext_positions"][withheld], "withheld_decoded_positions": decoded,
            "withheld_exact_positions_recovered": len(decoded),
            "full_unknown_initial_order_recovered": True,
            "scope": "Supervised actual decoder recovery; not generic hidden-position or Eye recovery."}


def stress_controls(bodies, specs, count=20):
    rows = []
    names = list(bodies)
    training, withheld = names[:-1], names[-1]
    for serial in range(count):
        plant = matched_plant(bodies, specs, 8303200+serial)
        recovered = recover_order_known_positions({n: plant["ciphertext"][n] for n in training},
                                                   {n: plant["plaintext_positions"][n] for n in training})
        for i, card in enumerate(recovered["initial_order"]):
            assert card is None or card == plant["initial_order"][i]
        if recovered["complete"]:
            assert decode_positions(plant["ciphertext"][withheld], recovered["initial_order"]) == plant["plaintext_positions"][withheld]
        rows.append({"seed": plant["seed"], "identified_initial_positions": recovered["identified_initial_positions"],
                     "complete": recovered["complete"], "withheld_exactly_decoded": recovered["complete"]})
    return {"controls": rows, "all_identified_order_entries_match_truth": True,
            "all_relative_absolute_simulator_roundtrips_pass": True,
            "scope": "Known-position training, shuffled unknown initial orders; incomplete coverage is not rejected."}


def solver_probe(cipher, specs, timeout_ms, max_symbols, fixed_order, known_positions, solver_path):
    sys.path.insert(0, solver_path or str(Path(tempfile.gettempdir()) / "noita_holdswap_z3"))
    import z3
    if not hasattr(z3, "Solver"):
        raise RuntimeError("Existing isolated Z3 is unreadable; use a permitted identity or accessible --solver-path.")
    started = time.perf_counter()
    order_supplied = fixed_order is not None
    supervised_elimination = None
    if fixed_order is None and known_positions is not None:
        supervised_elimination = recover_order_known_positions({n: cipher[n] for n in known_positions}, known_positions)
        if supervised_elimination["complete"]:
            # Logical consequence of known ranks, not an oracle order input.
            fixed_order = supervised_elimination["initial_order"]
    bits = 7
    val = lambda x: z3.BitVecVal(x, bits)
    solver = z3.SolverFor("QF_AUFBV")
    solver.set(timeout=timeout_ms, random_seed=8303101)
    bound = lambda x: z3.ULT(x, val(SIZE))
    if fixed_order is None:
        initial_y = z3.Array("initial_label_positions", z3.BitVecSort(bits), z3.BitVecSort(bits))
        initial_z = z3.Array("initial_slot_labels", z3.BitVecSort(bits), z3.BitVecSort(bits))
        coordinate_vars = [z3.Select(initial_y, val(card)) for card in range(SIZE)]
        initial_pointer = z3.BitVec("initial_pointer", bits)
        solver.add(*(bound(x) for x in coordinate_vars), z3.Distinct(*coordinate_vars), coordinate_vars[0] == 0,
                   bound(initial_pointer))
        solver.add(*(z3.Select(initial_z, coordinate_vars[card]) == val(card) for card in range(SIZE)))
    else:
        y, z, pointer = absolute_initial(fixed_order)
        initial_y = z3.K(z3.BitVecSort(bits), val(0))
        initial_z = z3.K(z3.BitVecSort(bits), val(0))
        for i in range(SIZE):
            initial_y = z3.Store(initial_y, val(i), val(y[i]))
            initial_z = z3.Store(initial_z, val(i), val(z[i]))
        coordinate_vars = [val(x) for x in y]
        initial_pointer = val(pointer)
    plain_expr = {}
    for name, seq in cipher.items():
        y, z, pointer = initial_y, initial_z, initial_pointer
        ranks = []
        for event, card in enumerate(seq):
            selected = z3.Select(y, val(card))
            successor = z3.If(selected == val(SIZE-1), val(0), selected+val(1))
            # Widen before subtraction: selected+83-pointer ranges1..165.
            rank_wide = z3.URem(z3.ZeroExt(1, selected)+z3.BitVecVal(SIZE, 8)-z3.ZeroExt(1, pointer), z3.BitVecVal(SIZE, 8))
            rank = z3.Extract(bits-1, 0, rank_wide)
            neighbor = z3.Select(z, successor)
            if fixed_order is not None:
                selected, successor, rank, neighbor = map(z3.simplify, (selected, successor, rank, neighbor))
            solver.add(bound(selected), bound(neighbor), neighbor != val(card), rank != val(1))
            if known_positions is not None and name in known_positions:
                solver.add(rank == val(known_positions[name][event]))
            ranks.append(rank)
            y = z3.Store(z3.Store(y, val(card), successor), neighbor, selected)
            z = z3.Store(z3.Store(z, selected, neighbor), successor, val(card))
            pointer = selected
        plain_expr[name] = ranks
    for spec in specs:
        an, ai = spec["reference"]
        bn, bi = spec["other"]
        solver.add(*(plain_expr[an][ai+k] == plain_expr[bn][bi+k] for k in range(spec["length"])))
    if max_symbols is not None:
        allowed = z3.Array("position_codebook", z3.BitVecSort(bits), z3.BoolSort())
        solver.add(z3.Not(z3.Select(allowed, val(1))))
        solver.add(z3.PbLe([(z3.Select(allowed, val(p)), 1) for p in range(SIZE) if p != 1], max_symbols))
        solver.add(*(z3.Select(allowed, rank) for seq in plain_expr.values() for rank in seq))
    solver.set(timeout=timeout_ms)
    outcome = solver.check()
    result = {"outcome": str(outcome), "solver_version": z3.get_version_string(), "timeout_ms": timeout_ms,
              "elapsed_seconds": round(time.perf_counter()-started, 3), "body_events": sum(map(len, cipher.values())),
              "position_support_bound": max_symbols, "fixed_initial_order_supplied": order_supplied,
              "known_position_supervision_supplied": known_positions is not None,
              "known_position_supervision_messages": list(known_positions or {}),
              "supervised_order_elimination": supervised_elimination,
              "gauge": "initial Y[label0]=0; initial pointer remains free when order is unknown.",
              "array_stores_per_event": {"Y": 2, "Z": 2}, "scope": "SAT is a mechanism capacity fit; timeout is unknown."}
    if outcome == z3.unknown:
        result["reason"] = solver.reason_unknown()
    elif outcome == z3.sat:
        model = solver.model()
        coords = [model.eval(x).as_long() for x in coordinate_vars]
        pointer = model.eval(initial_pointer).as_long()
        labels = [None]*SIZE
        for card, slot in enumerate(coords):
            labels[slot] = card
        initial = [labels[(pointer+p) % SIZE] for p in range(SIZE)]
        decoded = {n: decode_positions(seq, initial) for n, seq in cipher.items()}
        solved = {n: [model.eval(x).as_long() for x in seq] for n, seq in plain_expr.items()}
        assert decoded == solved and all(1 not in seq for seq in decoded.values())
        verify_windows(decoded, specs)
        support = sorted({p for seq in decoded.values() for p in seq})
        if max_symbols is not None:
            assert len(support) <= max_symbols
        for n, seq in decoded.items():
            assert absolute_decode(cipher[n], initial) == seq
            assert encode_positions(seq, initial) == cipher[n]
        result.update(initial_order_candidate=initial, absolute_initial_pointer=pointer,
                      decoded_numeric_positions=decoded, position_support=support,
                      all_nine_exact_roundtrips_verified=True,
                      scope="Mechanism capacity fit only; no natural-language codebook or Eye solution.")
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solver-case", choices=("plant", "eye"))
    parser.add_argument("--timeout-ms", type=int, default=30000)
    parser.add_argument("--max-symbols", type=int)
    parser.add_argument("--fixed-planted-order", action="store_true")
    parser.add_argument("--known-planted-positions", action="store_true")
    parser.add_argument("--solver-path")
    args = parser.parse_args()
    bodies, specs = load_body()
    if args.solver_case:
        fixed, known = None, None
        cipher = bodies
        if args.solver_case == "plant":
            plant = matched_plant(bodies, specs)
            cipher = plant["ciphertext"]
            if args.fixed_planted_order:
                fixed = plant["initial_order"]
            if args.known_planted_positions:
                known = {n: plant["plaintext_positions"][n] for n in list(plant["plaintext_positions"])[:-1]}
        else:
            assert not args.fixed_planted_order and not args.known_planted_positions
        result = solver_probe(cipher, specs, args.timeout_ms, args.max_symbols, fixed, known, args.solver_path)
        result["case"] = args.solver_case
        folder = Path(tempfile.gettempdir()) / "noita_adjacent_rotation"
        folder.mkdir(exist_ok=True)
        path = folder / f"{args.solver_case}_{args.timeout_ms}_{args.max_symbols}_{args.fixed_planted_order}_{args.known_planted_positions}.json"
        path.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")
        print(json.dumps(result | {"temporary_evidence_path": str(path)}, indent=2))
        return
    started = time.perf_counter()
    control = known_position_control(bodies, specs)
    result = {"status": "ADJACENT ROTATION ACTUAL DECODER / SUPERVISED UNKNOWN ORDER RECOVERY; NO EYE KEY",
              "corpus_sha256": hashlib.sha256((ROOT / "data/derived/messages.json").read_bytes()).hexdigest(),
              "marker_policy": "Leading symbol separate; decode every body event.",
              "model": "emit deck[p]; rotate selected to top; swap top with successor; common initial order/reset.",
              "forbidden_repeat_position": 1, "conditional_body_index_specs": specs,
              "known_position_unknown_order_control": control,
              "additional_known_position_stress_controls": stress_controls(bodies, specs),
              "eye_status": "Unknown initial order/hidden positions not solved; no exclusion from fixed-order screens.",
              "limits": ["Known position codes supervise first eight streams for initial-order recovery.",
                         "Registered plaintext equality is conditional and does not follow from ciphertext patterns.",
                         "Optional solver timeout never excludes a cipher or supplies plaintext.",
                         "A low-support numeric position sequence still requires a language codebook and full validation."]}
    (ROOT / "results/adjacent_rotation_search.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({"initial_positions_recovered": control["recovered"]["identified_initial_positions"],
                      "withheld_positions_recovered": control["withheld_exact_positions_recovered"],
                      "absolute_initial_pointer": control["absolute_initial_pointer"],
                      "elapsed_seconds": round(time.perf_counter()-started, 3)}, indent=2))


if __name__ == "__main__":
    main()

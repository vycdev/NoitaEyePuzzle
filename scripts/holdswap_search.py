"""Constrained key inference for emit/swap/hold-fixed-base deck ciphers.

This is an optional research experiment, not an Eye decoder.  Z3 is loaded
only by the solver; the encoder, decoder and rotating-frame checks use stdlib.
The distinguished hold and the nonconsecutive plaintext coordinates are
unknown.  All messages in one fit share a reset deck.  Equal-plaintext window
correspondences are conditional assumptions, never inferred from isomorphism.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import random
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
SIZE = 83
SOURCE = "https://raw.githubusercontent.com/mvelzel/eye-vibe/0ba8ca9ed4660d74f68abafa3e4743935222e885/scripts/solve_common_base_swap.py"


def inverse(base):
    inv = [0] * len(base)
    for old, new in enumerate(base):
        inv[new] = old
    return inv


def encrypt(positions, base, hold, initial=None):
    """Emit D[p]; swap D[p],D[h]; move old coordinate x to B[x]."""
    n = len(base)
    deck = list(range(n)) if initial is None else list(initial)
    inv = inverse(base)
    if base[hold] != hold or sorted(base) != list(range(n)):
        raise ValueError("base must be a permutation fixing hold")
    out = []
    for p in positions:
        if p == hold or not 0 <= p < n:
            raise ValueError("plaintext may not select hold")
        out.append(deck[p])
        deck[p], deck[hold] = deck[hold], deck[p]
        deck = [deck[inv[q]] for q in range(n)]
    return out


def decrypt(ciphertext, base, hold, initial=None):
    n = len(base)
    deck = list(range(n)) if initial is None else list(initial)
    inv = inverse(base)
    out = []
    for card in ciphertext:
        p = deck.index(card)
        if p == hold:
            raise ValueError("ciphertext selects the forbidden hold position")
        out.append(p)
        deck[p], deck[hold] = deck[hold], deck[p]
        deck = [deck[inv[q]] for q in range(n)]
    return out


def gauge(base, hold, initial):
    """phi(old_coordinate)=initial[old_coordinate], B'=phi B phi^-1."""
    inv = inverse(initial)
    return [initial[base[inv[x]]] for x in range(len(base))], initial[hold]


def rotating_coordinates(ciphertext, hold, size=SIZE):
    """x_t=B^-t(position of c_t), computable without knowing B.

    In this frame the base movement cancels, and because B(h)=h each
    update is just a swap with the hold coordinate.  p_t=B^t(x_t).
    """
    position = list(range(size))
    prev = hold
    out = []
    for c in ciphertext:
        x = position[c]
        out.append(x)
        position[c], position[prev] = hold, x
        prev = c
    return out


def apply_power(base, x, power):
    for _ in range(power):
        x = base[x]
    return x


def check_invariant(ciphertext, base, hold):
    positions = decrypt(ciphertext, base, hold)
    frame = rotating_coordinates(ciphertext, hold, len(base))
    assert positions == [apply_power(base, x, t) for t, x in enumerate(frame)]
    return positions


def load_z3(path=None):
    if path:
        sys.path.insert(0, path)
    else:
        sys.path.insert(0, str(Path(tempfile.gettempdir()) / "noita_holdswap_z3"))
    try:
        import z3
        if not hasattr(z3, "Solver"):
            raise ImportError("Z3 package is not readable under current execution identity")
        return z3
    except ImportError as exc:
        raise RuntimeError("Optional z3-solver is required for exact inference; use --solver-path") from exc


def all_frames(sequences, size):
    return {name: list(zip(*(rotating_coordinates(seq, h, size) for h in range(size))))
            for name, seq in sequences.items()}


def compact_certificate(cert):
    """Keep paths justifying the collision and a gcd-generating cycle set."""
    potentials = {int(k): v for k, v in cert["potential"].items()}
    edges = cert["component_edges"]
    zero = defaultdict(list)
    residual_edges = []
    for index, (a, b, d, _) in enumerate(edges):
        residual = potentials[a] + d - potentials[b]
        if residual:
            residual_edges.append((index, residual))
        else:
            zero[a].append((b, index))
            zero[b].append((a, index))
    root = next(iter(potentials))
    parent = {root: None}
    todo = [root]
    for a in todo:
        for b, index in zero[a]:
            if b not in parent:
                parent[b] = (a, index)
                todo.append(b)
    assert len(parent) == len(potentials)
    selected, target_nodes = set(), set(cert["labels"])
    g = 0
    for index, residual in residual_edges:
        new = math.gcd(g, residual)
        if g == 0 or new < g:
            selected.add(index)
            target_nodes.update(edges[index][:2])
            g = new
        if g == cert["cycle_gcd"]:
            break
    assert g == cert["cycle_gcd"]
    for node in list(target_nodes):
        while parent[node] is not None:
            node, index = parent[node]
            selected.add(index)
            target_nodes.add(node)
    kept_edges = [e for i, e in enumerate(edges) if i in selected]
    kept_nodes = set(cert["labels"])
    kept_nodes.update(x for edge in kept_edges for x in edge[:2])
    return {**cert, "component_edges": kept_edges,
            "potential": {str(x): potentials[x] for x in sorted(kept_nodes)}}


def power_graph(sequences, pairs, size=SIZE):
    """Exact stdlib consequences of B^d(a)=b, independently of SMT.

    A connected relation graph lies in one permutation orbit.  Assigning
    integer edge distances gives potentials; every cycle residual fixes the
    orbit, so its length divides the gcd of residuals.  Distinct labeled
    vertices with equal potential modulo this gcd therefore collide.  When
    the gcd equals the component size and all residues appear, B is forced
    on that complete component.  No failing optimizer is involved.
    """
    frames = all_frames(sequences, size)
    cases = []
    for hold in range(size):
        if any(seq and seq[0] == hold for seq in sequences.values()):
            cases.append({"hold": hold, "rejected": True,
                          "certificate": {"type": "forbidden_initial_hold",
                                          "first_card": hold}})
            continue
        edges = [(hold, hold, 1, -1)]
        for i, (a, b) in enumerate(pairs):
            if a[1] < b[1]:
                a, b = b, a
            edges.append((frames[a[0]][a[1]][hold], frames[b[0]][b[1]][hold],
                          a[1] - b[1], i))
        adj = defaultdict(list)
        for a, b, distance, i in edges:
            adj[a].append((b, distance, i))
            adj[b].append((a, -distance, i))
        unseen = set(range(size))
        components = []
        collision = None
        forced = {}
        while unseen:
            root = min(unseen)
            potential = {root: 0}
            todo = [root]
            while todo:
                a = todo.pop()
                unseen.discard(a)
                for b, d, i in adj[a]:
                    if b not in potential:
                        potential[b] = potential[a] + d
                        todo.append(b)
            component_edges = [e for e in edges if e[0] in potential]
            residuals = [potential[a] + d - potential[b] for a, b, d, _ in component_edges]
            divisor = math.gcd(*residuals)
            seen_offsets = {}
            for symbol, offset in potential.items():
                residue = offset % divisor if divisor else offset
                if residue in seen_offsets and collision is None:
                    collision = {"type": "forced_label_collision", "labels": [seen_offsets[residue], symbol],
                                 "component_edges": component_edges,
                                 "potential": {str(k): v for k, v in potential.items()},
                                 "cycle_gcd": divisor, "same_residue": residue}
                seen_offsets[residue] = symbol
            # Any neighboring known offsets force a base edge, even when
            # some other orbit coordinates are still absent from this graph.
            for residue, symbol in seen_offsets.items():
                successor = (residue + 1) % divisor if divisor else residue + 1
                if successor in seen_offsets:
                    forced[symbol] = seen_offsets[successor]
            components.append({"vertices": len(potential), "cycle_gcd": divisor,
                               "complete_forced_orbit": divisor == len(potential) and len(seen_offsets) == divisor})
        case = {"hold": hold, "rejected": collision is not None,
                "forced_base_entries": {str(k): v for k, v in sorted(forced.items())},
                "components": components}
        if collision:
            case["certificate"] = compact_certificate(collision)
            del case["forced_base_entries"]
            del case["components"]
        elif len(forced) == size:
            fitted = [forced[x] for x in range(size)]
            decoded = {n: check_invariant(seq, fitted, hold) for n, seq in sequences.items()}
            case.update(base=fitted, decoded_coordinates=decoded,
                        plaintext_support=sorted({p for seq in decoded.values() for p in seq}),
                        replay_verified=True)
        cases.append(case)
    return {"method": "integer-distance permutation-orbit graph; exact necessary consequences",
            "cases": cases, "all_holds_rejected": all(c["rejected"] for c in cases),
            "complete_keys": sum("base" in c for c in cases),
            "surviving_holds": [c["hold"] for c in cases if not c["rejected"]]}


def verify_graph_certificates(graph, sequences, pairs, size=SIZE):
    """Rebuild every cited equation and independently verify each collision."""
    frames = all_frames(sequences, size)
    for case in graph["cases"]:
        if not case["rejected"]:
            continue
        h = case["hold"]
        cert = case["certificate"]
        if cert["type"] == "forbidden_initial_hold":
            assert any(seq and seq[0] == h for seq in sequences.values())
            continue
        potential = {int(k): v for k, v in cert["potential"].items()}
        residuals = []
        zero_edges = defaultdict(list)
        for a, b, d, i in cert["component_edges"]:
            if i == -1:
                assert (a, b, d) == (h, h, 1)
            else:
                left, right = pairs[i]
                if left[1] < right[1]:
                    left, right = right, left
                assert a == frames[left[0]][left[1]][h]
                assert b == frames[right[0]][right[1]][h]
                assert d == left[1] - right[1]
            residual = potential[a] + d - potential[b]
            residuals.append(residual)
            if residual == 0:
                zero_edges[a].append(b)
                zero_edges[b].append(a)
        # Potentials must be justified by actual paths, not freely assigned.
        visited, todo = set(), [next(iter(potential))]
        while todo:
            a = todo.pop()
            if a in visited:
                continue
            visited.add(a)
            todo.extend(zero_edges[a])
        assert visited == set(potential)
        g = math.gcd(*residuals)
        assert g == cert["cycle_gcd"]
        a, b = cert["labels"]
        assert a != b
        difference = potential[a] - potential[b]
        assert (difference % g == 0) if g else (difference == 0)
    return True


def solve(sequences, pairs, size=SIZE, timeout_ms=30000, max_symbols=None,
          solver_path=None, known_labels=None, seed=20261001, uniqueness=False,
          allow_smt=True):
    """Fit one unknown permutation and hold, with arbitrary code coordinates.

    A pair ((m,t),(n,u)) asserts identical plaintext at the two events.
    Since B is bijective, cancellation makes the exact constraint
    B^(t-u)(x_m,t)=x_n,u when t>=u (and symmetrically otherwise).
    known_labels is reserved for the full-supervision recovery calibration.
    """
    started = time.monotonic()
    graph = power_graph(sequences, pairs, size)
    assert verify_graph_certificates(graph, sequences, pairs, size)
    graph_summary = {"all_holds_rejected": graph["all_holds_rejected"],
                     "surviving_holds": graph["surviving_holds"],
                     "complete_keys": graph["complete_keys"],
                     "forced_entries_per_surviving_hold": {
                         str(c["hold"]): len(c["forced_base_entries"])
                         for c in graph["cases"] if not c["rejected"]}}
    if graph["all_holds_rejected"]:
        return {"outcome": "unsat", "method": "exact permutation-orbit contradiction certificates",
                "size": size, "events": sum(map(len, sequences.values())),
                "conditional_equalities": len(pairs), "max_symbols": max_symbols,
                "elapsed_seconds": round(time.monotonic() - started, 4),
                "orbit_graph": graph, "certificates_independently_verified": True}
    survivors = [c for c in graph["cases"] if not c["rejected"]]
    if known_labels is None and all("base" in c for c in survivors):
        candidates = [c for c in survivors if max_symbols is None or len(c["plaintext_support"]) <= max_symbols]
        if candidates:
            found = candidates[0]
            return {"outcome": "sat", "method": "exact complete permutation-orbit recovery",
                    "size": size, "timeout_ms": timeout_ms,
                    "events": sum(map(len, sequences.values())), "conditional_equalities": len(pairs),
                    "max_symbols": max_symbols, "orbit_graph_summary": graph_summary,
                    "base": found["base"], "hold": found["hold"],
                    "decoded_coordinates": found["decoded_coordinates"],
                    "plaintext_support": found["plaintext_support"], "replay_verified": True,
                    "key_uniqueness": "unsat" if len(candidates) == 1 else "sat",
                    "elapsed_seconds": round(time.monotonic() - started, 4)}
    if not allow_smt:
        return {"outcome": "unknown", "method": "partial exact orbit inference",
                "reason": "Graph consequences leave unspecified base entries; optional SMT search disabled",
                "size": size, "events": sum(map(len, sequences.values())),
                "conditional_equalities": len(pairs), "max_symbols": max_symbols,
                "orbit_graph_summary": graph_summary,
                "elapsed_seconds": round(time.monotonic() - started, 4)}
    z3 = load_z3(solver_path)
    bits = max(1, size.bit_length())
    sort = z3.BitVecSort(bits)
    value = lambda x: z3.BitVecVal(x, bits)
    solver = z3.SolverFor("QF_AUFBV")
    solver.set(timeout=timeout_ms, random_seed=seed)
    hold = z3.BitVec("hold", bits)
    base = z3.Array("base", sort, sort)
    entries = [z3.Select(base, value(x)) for x in range(size)]
    solver.add(z3.ULT(hold, value(size)))
    solver.add(*(z3.ULT(x, value(size)) for x in entries))
    solver.add(z3.Distinct(*entries))
    solver.add(z3.Select(base, hold) == hold)
    solver.add(z3.Or(*(hold == value(h) for h in graph["surviving_holds"])))
    for case in graph["cases"]:
        if case["rejected"]:
            continue
        for old, new in case["forced_base_entries"].items():
            solver.add(z3.Implies(hold == value(case["hold"]), entries[int(old)] == value(new)))
    for seq in sequences.values():
        if seq:
            solver.add(hold != value(seq[0]))
        if any(a == b for a, b in zip(seq, seq[1:])):
            solver.add(z3.BoolVal(False))
    frames = all_frames(sequences, size)
    symbolic_x = {}
    def coord(event):
        if event not in symbolic_x:
            name, t = event
            choices = frames[name][t]
            common = Counter(choices).most_common(1)[0][0]
            expr = value(common)
            for h, x in enumerate(choices):
                if x != common:
                    expr = z3.If(hold == value(h), value(x), expr)
            symbolic_x[event] = expr
        return symbolic_x[event]
    # Repeated squaring keeps a 137-step membership query at seven array
    # selects instead of a deeply nested 137-select expression.  Every
    # squaring table is a bounded permutation, an implied strengthening.
    max_power = max((len(seq) - 1 for seq in sequences.values()), default=0)
    binary_powers = [base]
    for bit in range(1, max_power.bit_length()):
        previous = binary_powers[-1]
        table = z3.Array(f"base_power_{1 << bit}", sort, sort)
        values = [z3.Select(table, value(x)) for x in range(size)]
        solver.add(*(a == z3.Select(previous, z3.Select(previous, value(x)))
                     for x, a in enumerate(values)))
        solver.add(*(z3.ULT(a, value(size)) for a in values))
        solver.add(z3.Distinct(*values))
        binary_powers.append(table)
    powers = {}
    def power(x, t):
        key = (x.sexpr(), t)
        if key not in powers:
            expr = x
            for bit, table in enumerate(binary_powers):
                if t & (1 << bit):
                    expr = z3.Select(table, expr)
            powers[key] = expr
        return powers[key]
    for i, (left, right) in enumerate(pairs):
        if left[1] < right[1]:
            left, right = right, left
        solver.assert_and_track(power(coord(left), left[1] - right[1]) == coord(right),
                                z3.Bool(f"correspondence_{i}"))
    alphabet = []
    if max_symbols is not None:
        alphabet = [z3.BitVec(f"code_{i}", bits) for i in range(max_symbols)]
        solver.add(*(z3.ULT(x, value(size)) for x in alphabet))
        solver.add(*(x != hold for x in alphabet))
        solver.add(*(z3.ULT(a, b) for a, b in zip(alphabet, alphabet[1:])))
        for name, seq in sequences.items():
            for t in range(len(seq)):
                p = power(coord((name, t)), t)
                solver.add(z3.Or(*(p == a for a in alphabet)))
    if known_labels is not None:
        codes = {label: z3.BitVec(f"label_code_{label}", bits)
                 for label in sorted({c for seq in known_labels.values() for c in seq})}
        solver.add(z3.Distinct(*codes.values()))
        solver.add(*(z3.ULT(c, value(size)) for c in codes.values()))
        solver.add(*(c != hold for c in codes.values()))
        for name, labels in known_labels.items():
            for t, label in enumerate(labels):
                solver.add(power(coord((name, t)), t) == codes[label])
    outcome = solver.check()
    result = {"outcome": str(outcome), "size": size, "timeout_ms": timeout_ms,
              "solver_version": z3.get_version_string(), "events": sum(map(len, sequences.values())),
              "conditional_equalities": len(pairs), "max_symbols": max_symbols,
              "elapsed_seconds": round(time.monotonic() - started, 4),
              "orbit_graph_summary": graph_summary}
    if outcome == z3.unknown:
        result["reason"] = solver.reason_unknown()
    elif outcome == z3.unsat:
        result["unsat_core_correspondences"] = [str(x) for x in solver.unsat_core()]
    else:
        model = solver.model()
        fitted = [model.eval(x).as_long() for x in entries]
        h = model.eval(hold).as_long()
        decoded = {name: check_invariant(seq, fitted, h) for name, seq in sequences.items()}
        assert all(decoded[a][i] == decoded[b][j] for (a, i), (b, j) in pairs)
        support = sorted({x for seq in decoded.values() for x in seq})
        if max_symbols is not None:
            assert len(support) <= max_symbols
        result.update(base=fitted, hold=h, decoded_coordinates=decoded,
                      plaintext_support=support, replay_verified=True)
        if known_labels is not None:
            result["label_codes"] = {str(k): model.eval(v).as_long() for k, v in codes.items()}
        if uniqueness:
            solver.add(z3.Or(hold != value(h), *(entry != value(x) for entry, x in zip(entries, fitted))))
            other = solver.check()
            result["key_uniqueness"] = str(other)
            if other == z3.unknown:
                result["uniqueness_reason"] = solver.reason_unknown()
    return result


def label_pairs(labels):
    groups = defaultdict(list)
    for name, seq in labels.items():
        for t, label in enumerate(seq):
            groups[label].append((name, t))
    out = []
    for events in groups.values():
        ordered = sorted(events, key=lambda x: (x[1], x[0]))
        out.extend(zip(ordered, ordered[1:]))
    return out


def planted_supervised(size, messages, length, alphabet, timeout_ms, solver_path, seed, allow_smt=True):
    """Unknown arbitrary B, hold, initial order and arbitrary code positions.

    Supervision uses equal-plaintext relations in training sequences only.
    The final sequence is withheld entirely.  This checks recoverability
    with rich exact correspondences; it does NOT calibrate sparse Eye fits.
    """
    rng = random.Random(seed)
    hold = rng.randrange(size)
    moving = [x for x in range(size) if x != hold]
    shuffled = moving.copy()
    rng.shuffle(shuffled)
    base = list(range(size))
    for a, b in zip(moving, shuffled):
        base[a] = b
    initial = list(range(size))
    rng.shuffle(initial)
    codes = rng.sample(moving, alphabet)
    labels = {f"control_{m}": [rng.randrange(alphabet) for _ in range(length)] for m in range(messages)}
    ciphertext = {n: encrypt([codes[c] for c in seq], base, hold, initial) for n, seq in labels.items()}
    gauged, gauged_hold = gauge(base, hold, initial)
    for n, seq in labels.items():
        decoded = check_invariant(ciphertext[n], gauged, gauged_hold)
        assert decoded == [initial[codes[c]] for c in seq]
    training_labels = {n: seq for n, seq in labels.items() if n != f"control_{messages - 1}"}
    training = {n: ciphertext[n] for n in training_labels}
    pairs = label_pairs(training_labels)
    fit = solve(training, pairs, size=size, timeout_ms=timeout_ms,
                solver_path=solver_path, uniqueness=True, seed=seed, allow_smt=allow_smt)
    fit.update(seed=seed, training_messages=messages - 1, withheld_messages=1,
               sequence_length=length, alphabet_size=alphabet,
               arbitrary_initial_gauge_verified=True,
               true_gauged_base=gauged, true_gauged_hold=gauged_hold,
               training_supervision="all equal-plaintext classes, code positions themselves unknown")
    if fit["outcome"] == "sat":
        fitted_codes = {}
        for name, plain in training_labels.items():
            for label, code in zip(plain, fit["decoded_coordinates"][name]):
                if label in fitted_codes:
                    assert fitted_codes[label] == code
                fitted_codes[label] = code
        name = f"control_{messages - 1}"
        try:
            heldout = decrypt(ciphertext[name], fit["base"], fit["hold"])
            fit["heldout_sequence_recovered"] = heldout == [fitted_codes[x] for x in labels[name]]
        except ValueError:
            fit["heldout_sequence_recovered"] = False
        fit["exact_gauged_key_recovered"] = fit["base"] == gauged and fit["hold"] == gauged_hold
    else:
        fit["heldout_sequence_recovered"] = False
        fit["exact_gauged_key_recovered"] = False
    return fit


def eye_specs():
    """Registered context locations; every correspondence remains conditional."""
    wheel = json.loads((ROOT / "results/wheel_constraints.json").read_text("utf-8"))
    specs = []
    for name, f in wheel["families"].items():
        ws = f["windows"]
        ref = ws[0]
        for w in ws[1:]:
            specs.append((name, ref["message"], ref["start"], w["message"], w["start"], len(ref["values"])))
    specs.extend([
        ("bridge17", "east4", 48, "west4", 50, 17),
        ("bridge17", "east4", 48, "east5", 49, 17),
        ("late30", "east4", 68, "west4", 71, 30),
        ("late30", "east4", 68, "east5", 69, 30),
        ("literal_resync13", "east1", 37, "west1", 37, 13),
    ])
    return specs


def spec_pairs(specs, skip):
    return [((a, i + k - skip), (b, j + k - skip))
            for _, a, i, b, j, length in specs for k in range(length)]


def holdout_metadata(training, withheld):
    parent = {e: e for pair in training + withheld for e in pair}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b in training:
        parent[find(a)] = find(b)
    implied = sum(find(a) == find(b) for a, b in withheld)
    return {"withheld_columns": len(withheld),
            "columns_already_implied_by_training": implied,
            "newly_withheld_equalities": len(withheld) - implied}


def planted_matched(seqs, specs, skip, timeout_ms, solver_path, seed, allow_smt=True):
    """Same event lengths and training/withheld correspondence graph as Eye.

    Random plaintext alphabet is 26, and B is an arbitrary 83-permutation
    fixing unknown hold.  No known code position or plaintext is given to fit.
    """
    rng = random.Random(seed)
    events = [(n, t) for n, seq in seqs.items() for t in range(len(seq))]
    parent = {e: e for e in events}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    all_pairs = spec_pairs(specs, skip)
    for a, b in all_pairs:
        parent[find(a)] = find(b)
    assigned = {find(e): rng.randrange(26) for e in events}
    labels = {n: [assigned[find((n, t))] for t in range(len(seq))] for n, seq in seqs.items()}
    hold = rng.randrange(SIZE)
    moving = [x for x in range(SIZE) if x != hold]
    shuffled = moving.copy()
    rng.shuffle(shuffled)
    base = list(range(SIZE))
    for a, b in zip(moving, shuffled):
        base[a] = b
    codes = rng.sample(moving, 26)
    ciphertext = {n: encrypt([codes[x] for x in seq], base, hold) for n, seq in labels.items()}
    training_specs = [s for s in specs if not (s[0] == "late30" and s[3] == "east5")]
    withheld_specs = [s for s in specs if s not in training_specs]
    training_pairs = spec_pairs(training_specs, skip)
    planted_positions = {n: [codes[x] for x in seq] for n, seq in labels.items()}
    assert all(planted_positions[a][i] == planted_positions[b][j] for (a, i), (b, j) in all_pairs)
    graph = power_graph(ciphertext, training_pairs)
    assert not graph["cases"][hold]["rejected"]
    assert all(base[int(old)] == new for old, new in graph["cases"][hold]["forced_base_entries"].items())
    fit = solve(ciphertext, spec_pairs(training_specs, skip), timeout_ms=timeout_ms,
                solver_path=solver_path, max_symbols=26, seed=seed, allow_smt=allow_smt)
    fit.update(seed=seed, matched_event_lengths=True, matched_correspondence_graph=True,
               withheld_specs=withheld_specs, true_base=base, true_hold=hold,
               plaintext_alphabet=26, supervision="registered training windows only + support<=26",
               true_key_training_and_withheld_replay_verified=True,
               true_key_not_rejected_by_exact_graph=True,
               true_key_forced_entries_verified=True)
    fit["holdout_overlap"] = holdout_metadata(training_pairs, spec_pairs(withheld_specs, skip))
    if fit["outcome"] == "sat":
        decoded = fit["decoded_coordinates"]
        heldout = spec_pairs(withheld_specs, skip)
        fit["heldout_context_recovered"] = all(decoded[a][i] == decoded[b][j] for (a, i), (b, j) in heldout)
        fit["exact_key_recovered"] = fit["base"] == base and fit["hold"] == hold
        fitted_codes = defaultdict(set)
        for n, seq in labels.items():
            for label, p in zip(seq, decoded[n]):
                fitted_codes[label].add(p)
        fit["all_plaintext_classes_recovered"] = (all(len(s) == 1 for s in fitted_codes.values()) and
                                                   len({next(iter(s)) for s in fitted_codes.values()}) == 26)
    else:
        fit.update(heldout_context_recovered=False, exact_key_recovered=False,
                   all_plaintext_classes_recovered=False)
    return fit


def unconditional_alphabet_probe(timeout_ms=30000, solver_path=None,
                                 output=ROOT / "results/holdswap_solver_attempt.json"):
    """Optional actual-model K27 inference, without any motif correspondences.

    The planted positive has arbitrary unknown B83, hold, common shuffled
    initial deck and 27 arbitrary code positions, with the same nine lengths.
    Both searches use zero equal-plaintext assumptions.  Unknown/timeout is
    an inference limit, never a cipher exclusion.
    """
    data = json.loads((ROOT / "data/derived/messages.json").read_text("utf-8"))["messages"]
    seqs = {n: m["values"][1:] for n, m in data.items()}
    rng = random.Random(8301003)
    hold = rng.randrange(SIZE)
    moving = [x for x in range(SIZE) if x != hold]
    shuffled = moving.copy()
    rng.shuffle(shuffled)
    base = list(range(SIZE))
    for a, b in zip(moving, shuffled):
        base[a] = b
    initial = list(range(SIZE))
    rng.shuffle(initial)
    codes = rng.sample(moving, 27)
    plaintext = {n: [rng.choice(codes) for _ in seq] for n, seq in seqs.items()}
    ciphertext = {n: encrypt(plain, base, hold, initial) for n, plain in plaintext.items()}
    gauged, gauged_hold = gauge(base, hold, initial)
    planted_decoded = {n: check_invariant(seq, gauged, gauged_hold) for n, seq in ciphertext.items()}
    assert all(planted_decoded[n] == [initial[p] for p in plain] for n, plain in plaintext.items())
    support = sorted({p for plain in planted_decoded.values() for p in plain})
    assert len(support) <= 27
    output = Path(output)
    result = json.loads(output.read_text("utf-8")) if output.exists() else {}
    probe = {"status": "UNKNOWN KEY INFERENCE; neither timeout nor partial search excludes the model",
             "plaintext_support_bound": 27, "conditional_equalities": 0,
             "common_reset_deck": True, "skip_marker": True,
             "positive_seed": 8301003, "positive_true_key_replay_verified": True,
             "positive_true_key_support": support,
             "positive_true_gauged_base": gauged, "positive_true_gauged_hold": gauged_hold}
    print("Starting K27 positive without any motif equalities", flush=True)
    probe["positive_unknown_key_search"] = solve(ciphertext, [], timeout_ms=timeout_ms,
                                               max_symbols=27, solver_path=solver_path,
                                               seed=8301003)
    result["unconditional_alphabet_probe"] = probe
    output.write_text(json.dumps(result, indent=2) + "\n", "utf-8", newline="\n")
    print(json.dumps({"positive": probe["positive_unknown_key_search"]["outcome"]}), flush=True)
    print("Starting K27 Eye search without any motif equalities", flush=True)
    probe["eye_unknown_key_search"] = solve(seqs, [], timeout_ms=timeout_ms,
                                          max_symbols=27, solver_path=solver_path,
                                          seed=8301003)
    output.write_text(json.dumps(result, indent=2) + "\n", "utf-8", newline="\n")
    print(json.dumps({"eye": probe["eye_unknown_key_search"]["outcome"]}), flush=True)
    return probe


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("calibrate", "eye", "all", "certificates"), default="all")
    parser.add_argument("--timeout-ms", type=int, default=30000)
    parser.add_argument("--solver-path")
    parser.add_argument("--skip-marker", action="store_true")
    parser.add_argument("--max-symbols", type=int)
    parser.add_argument("--output")
    parser.add_argument("--control-size", type=int, default=83)
    parser.add_argument("--control-messages", type=int, default=9)
    parser.add_argument("--control-length", type=int, default=115)
    parser.add_argument("--control-alphabet", type=int, default=26)
    args = parser.parse_args()
    allow_smt = args.mode != "certificates"
    if args.output is None:
        args.output = str(ROOT / "results" / ("holdswap_solver_attempt.json" if allow_smt else "holdswap_search.json"))
    def save():
        def frozen(value):
            if isinstance(value, dict):
                return {k: frozen(v) for k, v in value.items() if k not in
                        ("elapsed_seconds", "solver_version", "timeout_ms")}
            if isinstance(value, list):
                return [frozen(v) for v in value]
            return value
        output = result if allow_smt else frozen(result)
        Path(args.output).write_text(json.dumps(output, indent=2) + "\n", "utf-8", newline="\n")
    skip = int(args.skip_marker)
    data = json.loads((ROOT / "data/derived/messages.json").read_text("utf-8"))["messages"]
    seqs = {n: m["values"][skip:] for n, m in data.items()}
    specs = eye_specs()
    result = {"status": "CONSTRAINED HOLDSWAP RESEARCH; no Eye solve claimed",
              "transition": "emit D[p]; swap D[p],D[h]; move each old position x to B[x]; B[h]=h; p!=h",
              "gauge": "phi(x)=D_initial[x]; B'=phi B phi^-1; h'=phi(h); code'=phi(code). Identity reset is valid only for a common initial deck, with arbitrary unknown hold and arbitrary code positions.",
              "invariant": "p_t=B^t(x_t), where x_t is computed by hold swaps in the rotating frame without B",
              "source_prior_model": SOURCE,
              "source_scope": "Pinned prior exact solver uses apply B then swap and permits B(top)!=top. Its non-exhaustive optimizer is not an exact exclusion of this hold-fixed transition.",
              "skip_marker": bool(skip), "conditional_specs": specs,
              "sha256_corpus": hashlib.sha256((ROOT / "data/derived/messages.json").read_bytes()).hexdigest(),
              "interpretation": "Conditional window equalities do not follow merely from matching equality patterns. Timeouts and uncalibrated optimization failures are not evidence against the family."}
    if args.mode in ("calibrate", "all", "certificates"):
        print("Starting arbitrary-key supervised calibration", flush=True)
        result["supervised_control"] = planted_supervised(args.control_size, args.control_messages,
            args.control_length, args.control_alphabet, args.timeout_ms, args.solver_path, 8301001, allow_smt)
        print(json.dumps({"supervised": {k: result["supervised_control"].get(k) for k in
                                        ("outcome", "exact_gauged_key_recovered", "heldout_sequence_recovered")}}), flush=True)
        save()
        print("Starting matched 83-position planted calibration", flush=True)
        result["matched_control"] = planted_matched(seqs, specs, skip, args.timeout_ms,
                                                   args.solver_path, 8301002, allow_smt)
        print(json.dumps({"matched": {k: result["matched_control"].get(k) for k in
                                      ("outcome", "exact_key_recovered", "heldout_context_recovered", "all_plaintext_classes_recovered")}}), flush=True)
        result["eye_failure_calibration_passed"] = bool(result["matched_control"].get("all_plaintext_classes_recovered") and
                                                       result["matched_control"].get("heldout_context_recovered"))
        save()
    if args.mode in ("eye", "all", "certificates"):
        training_specs = [s for s in specs if not (s[0] == "late30" and s[3] == "east5")]
        withheld_specs = [s for s in specs if s not in training_specs]
        print("Starting conditional Eye fit", flush=True)
        result["eye_fit"] = solve(seqs, spec_pairs(training_specs, skip),
                                  timeout_ms=args.timeout_ms, max_symbols=args.max_symbols,
                                  solver_path=args.solver_path, allow_smt=allow_smt)
        result["eye_fit"]["withheld_specs"] = withheld_specs
        result["eye_fit"]["holdout_overlap"] = holdout_metadata(
            spec_pairs(training_specs, skip), spec_pairs(withheld_specs, skip))
        if result["eye_fit"]["outcome"] == "sat":
            decoded = result["eye_fit"]["decoded_coordinates"]
            result["eye_fit"]["withheld_context_equalities"] = sum(decoded[a][i] == decoded[b][j]
                for (a, i), (b, j) in spec_pairs(withheld_specs, skip))
        print(json.dumps({"eye": {k: result["eye_fit"].get(k) for k in
                                  ("outcome", "hold", "plaintext_support", "withheld_context_equalities")}}), flush=True)
        save()


if __name__ == "__main__":
    main()

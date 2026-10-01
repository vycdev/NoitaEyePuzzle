"""A full affine-action GAK decoder and supervised key-recovery controls.

The ciphertext label->coordinate map is arbitrary and injective.  It is not
assumed to equal the displayed numerical labels.  Random-key action recovery
is conditional on supplying that map; a separate 83-card translation-orbit
control recovers the unknown shuffled map as well.  No Eye key is claimed.
"""
from __future__ import annotations

from collections import defaultdict
import hashlib
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]


def primitive_root(q):
    for g in range(2, q):
        if len({pow(g, i, q) for i in range(q - 1)}) == q - 1:
            return g
    raise ValueError("modulus must admit the expected prime-field primitive root")


def normalize_coordinates(coordinates, q):
    scale = pow((coordinates[1] - coordinates[0]) % q, -1, q)
    shift = -scale * coordinates[0] % q
    return [(scale * x + shift) % q for x in coordinates], scale, shift


def encrypt_labels(plaintext, actions, coordinates, q, initial_top=0):
    labels = {coordinate: label for label, coordinate in enumerate(coordinates)}
    u, v = 1, initial_top
    result = []
    for p in plaintext:
        action = actions[str(p)]
        v = (v + u * action["r"]) % q
        u = u * pow(action["a"], -1, q) % q
        if v not in labels:
            raise ValueError("action emits an unlabeled coordinate")
        result.append(labels[v])
    return result


def materialized_encrypt(plaintext, actions, coordinates, q):
    """Independent full-deck replay in unnormalized physical coordinates."""
    deck = [None] * q
    for label, coordinate in enumerate(coordinates):
        deck[coordinate] = label
    unused_label = len(coordinates)
    for x, label in enumerate(deck):
        if label is None:
            deck[x] = unused_label
            unused_label += 1
    out = []
    for p in plaintext:
        action = actions[str(p)]
        a, b = action["a"], action["b"]
        inv = pow(a, -1, q)
        deck = [deck[((x - b) * inv) % q] for x in range(q)]
        out.append(deck[0])
    return out


def decrypt_labels(ciphertext, key):
    q = key["modulus"]
    coordinates = key["label_coordinates"]
    actions = key["actions"]
    by_r = {a["r"]: p for p, a in actions.items()}
    if len(by_r) != len(actions):
        raise ValueError("colliding selector r prevents one-step unique decoding")
    u, v = 1, key["initial_top_coordinate"]
    plaintext = []
    for card in ciphertext:
        coordinate = coordinates[card]
        r = (coordinate - v) * pow(u, -1, q) % q
        if r not in by_r:
            raise ValueError("ciphertext selector is outside recovered codebook")
        p = by_r[r]
        plaintext.append(p)
        v = coordinate
        u = u * pow(actions[p]["a"], -1, q) % q
    return plaintext


def recover_actions(ciphertext, plaintext, coordinates, q):
    """Recover every affine action given shuffled coordinates and plaintext.

    Coordinate normalization may move the initial-top coordinate, so it is
    inferred rather than set to zero.  For t>=2, observed successive nonzero
    differences give R_current - T_previous = log(Delta_t/Delta_(t-1)),
    where R=log(r), T=log(a)+R.  A connected bipartite distance graph gives
    all R/T up to one common additive constant.  Delta_1 and a_first anchor
    that constant.  Neither 82 nor 100 is treated as a prime modulus.
    """
    if len(set(coordinates)) != len(coordinates):
        raise ValueError("coordinate map is not injective")
    if any(x not in range(q) for x in coordinates):
        raise ValueError("coordinate outside field")
    g = primitive_root(q)
    logarithm = {pow(g, exponent, q): exponent for exponent in range(q - 1)}
    modulus = q - 1
    letters = sorted({str(p) for seq in plaintext.values() for p in seq})
    adjacency = defaultdict(list)
    edges = []
    deltas = {}
    for name, seq in ciphertext.items():
        plain = [str(p) for p in plaintext[name]]
        if len(plain) != len(seq):
            raise ValueError("plaintext/ciphertext length mismatch")
        ds = [None] + [(coordinates[seq[t]] - coordinates[seq[t - 1]]) % q
                       for t in range(1, len(seq))]
        if any(d == 0 for d in ds[1:]):
            raise ValueError("zero difference violates nonzero affine selector")
        deltas[name] = ds
        for t in range(2, len(seq)):
            distance = (logarithm[ds[t]] - logarithm[ds[t - 1]]) % modulus
            left, right = ("T", plain[t - 1]), ("R", plain[t])
            edges.append({"message": name, "position": t,
                          "previous_plaintext": plain[t - 1], "current_plaintext": plain[t],
                          "distance_mod_q_minus_1": distance})
            adjacency[left].append((right, distance))
            adjacency[right].append((left, -distance))
    if not adjacency:
        raise ValueError("no second-order transitions for key recovery")
    root = min(adjacency)
    potentials = {root: 0}
    todo = [root]
    for a in todo:
        for b, distance in adjacency[a]:
            candidate = (potentials[a] + distance) % modulus
            if b in potentials:
                if potentials[b] != candidate:
                    raise ValueError("coordinate map and supervised plaintext violate affine digraph law")
            else:
                potentials[b] = candidate
                todo.append(b)
    needed = {(kind, p) for p in letters for kind in ("R", "T")}
    if not needed <= set(potentials):
        raise ValueError("action graph is disconnected or incomplete; key is underidentified")
    anchor_name = next(name for name, seq in ciphertext.items() if len(seq) >= 2)
    first, second = map(str, plaintext[anchor_name][:2])
    exponent_a_first = (potentials[("T", first)] - potentials[("R", first)]) % modulus
    shift = (logarithm[deltas[anchor_name][1]] + exponent_a_first - potentials[("R", second)]) % modulus
    actions = {}
    for p in letters:
        exponent_r = (potentials[("R", p)] + shift) % modulus
        exponent_a = (potentials[("T", p)] - potentials[("R", p)]) % modulus
        a, r = pow(g, exponent_a, q), pow(g, exponent_r, q)
        actions[p] = {"a": a, "r": r, "b": -a * r % q}
    initial_coordinates = {(coordinates[seq[0]] - actions[str(plaintext[name][0])]["r"]) % q
                           for name, seq in ciphertext.items() if seq}
    if len(initial_coordinates) != 1:
        raise ValueError("training streams do not share one affine reset state")
    initial = next(iter(initial_coordinates))
    key = {"modulus": q, "label_coordinates": list(coordinates),
           "initial_top_coordinate": initial, "actions": actions}
    for name, seq in ciphertext.items():
        plain = list(map(str, plaintext[name]))
        assert encrypt_labels(plain, actions, coordinates, q, initial) == seq
        assert decrypt_labels(seq, key) == plain
    return {"key": key, "primitive_root": g, "discrete_log_modulus": modulus,
            "supervised_ratio_equations": len(edges), "bipartite_vertices": len(potentials),
            "action_graph_connected": True, "actions_recovered": len(actions),
            "training_replay_verified": True,
            "training_decoded": {name: decrypt_labels(seq, key) for name, seq in ciphertext.items()}}


def recover_translation_coordinates(ciphertext, plaintext, q):
    """Special unknown-map calibration: a supervised q-cycle affine orbit.

    An affine action with q distinct points followed by its first point has
    order q.  Over F_q, this forces a=1 and a nonzero translation.  Naming
    its step r=1 gauges the entire coordinate map, without seeing the true
    initial shuffled deck.  This selector is NOT observed or assumed in Eye.
    """
    for name, seq in ciphertext.items():
        plain = list(map(str, plaintext[name]))
        if len(seq) <= q or len(set(plain[:q + 1])) != 1:
            continue
        if len(set(seq[:q])) == q and seq[q] == seq[0]:
            coordinates = [None] * q
            for t, card in enumerate(seq[:q]):
                coordinates[card] = (t + 1) % q
            if any(x is None for x in coordinates):
                raise ValueError("orbit does not cover all q known card labels")
            return {"label_coordinates": coordinates, "witness_message": name,
                    "supervised_repeated_plaintext": plain[0], "orbit_length": q,
                    "forced_multiplier": 1, "chosen_translation_scale": 1,
                    "initial_top_coordinate": 0}
    raise ValueError("no supervised full-prime translation orbit; unknown map remains unsolved")


def build_control(q, lengths, seed, unknown_map_orbit=False):
    rng = random.Random(seed)
    coordinates = rng.sample(range(q), 83)
    selectors = rng.sample(range(1, q), 26)
    actions = {}
    for p, r in enumerate(selectors):
        a = 1 if unknown_map_orbit and p == 0 else rng.randrange(1, q)
        actions[str(p)] = {"a": a, "r": r, "b": -a * r % q}
    allowed = set(coordinates)
    plaintext, ciphertext = {}, {}
    names = list(lengths)
    for name, length in lengths.items():
        u, v = 1, 0
        plain = []
        for t in range(length):
            if unknown_map_orbit and name == names[0]:
                choices = ["0"]
            else:
                choices = [p for p, act in actions.items() if (v + u * act["r"]) % q in allowed]
            if not choices:
                raise AssertionError("no admissible known-label action in positive control")
            p = rng.choice(choices)
            plain.append(p)
            act = actions[p]
            v = (v + u * act["r"]) % q
            u = u * pow(act["a"], -1, q) % q
        plaintext[name] = plain
        ciphertext[name] = encrypt_labels(plain, actions, coordinates, q)
        assert materialized_encrypt(plain, actions, coordinates, q) == ciphertext[name]
        assert all(a != b for a, b in zip(ciphertext[name], ciphertext[name][1:]))
    withheld_name = names[-1]
    training_plain = {n: seq for n, seq in plaintext.items() if n != withheld_name}
    training_cipher = {n: seq for n, seq in ciphertext.items() if n != withheld_name}
    map_recovery = None
    if unknown_map_orbit:
        map_recovery = recover_translation_coordinates(training_cipher, training_plain, q)
        supplied = map_recovery["label_coordinates"]
        scale, shift = pow(selectors[0], -1, q), 0
        assert supplied == [(scale * x + shift) % q for x in coordinates]
    else:
        supplied, scale, shift = normalize_coordinates(coordinates, q)
    recovered = recover_actions(training_cipher, training_plain, supplied, q)
    key = recovered["key"]
    exact_actions = all(key["actions"][p]["a"] == a["a"] and
                        key["actions"][p]["r"] == scale * a["r"] % q and
                        key["actions"][p]["b"] == scale * a["b"] % q
                        for p, a in actions.items())
    assert exact_actions and key["initial_top_coordinate"] == shift
    heldout = decrypt_labels(ciphertext[withheld_name], key)
    assert heldout == plaintext[withheld_name]
    return {"seed": seed, "modulus": q, "ciphertext_label_count": 83,
            "plaintext_action_count": 26, "message_lengths": lengths,
            "training_messages": names[:-1], "wholly_withheld_message": withheld_name,
            "coordinate_map_treatment": "Recovered from supervised full83-card translation orbit" if unknown_map_orbit else
                                        "Oracle map supplied after two-label affine normalization; action recovery only",
            "full_unknown_coordinate_map_recovered": unknown_map_orbit,
            "translation_orbit_map_recovery": map_recovery,
            "true_label_coordinates": coordinates, "true_actions": actions,
            "coordinate_scale": scale, "coordinate_shift": shift,
            "recovered": recovered, "exact_actions_recovered_up_to_coordinate_gauge": exact_actions,
            "heldout_plaintext": plaintext[withheld_name], "heldout_ciphertext": ciphertext[withheld_name],
            "heldout_decoded": heldout, "wholly_heldout_stream_recovered": True,
            "materialized_deck_replay_verified_all9": True}


def main():
    path = ROOT / "data/derived/messages.json"
    messages = json.loads(path.read_text("utf-8"))["messages"]
    lengths = {n: len(m["values"]) - 1 for n, m in messages.items()}
    controls = {"random83_given_coordinates": build_control(83, lengths, 8302001),
                "random101_given_coordinates": build_control(101, lengths, 10102001),
                "unknown83_coordinates_translation_orbit": build_control(83, lengths, 8302002, True)}
    result = {"status": "AFFINE GAK DECODER AND SUPERVISED RECOVERY CONTROLS; NO EYE KEY CLAIMED",
              "sha256_corpus": hashlib.sha256(path.read_bytes()).hexdigest(),
              "action": "B_p(old_position)=a_p*old_position+b_p; apply action then emit new top0; r_p=-b_p/a_p nonzero",
              "state": "S_t(current_position)=u_t*current_position+v_t; u_next=u_t/a_p; v_next=v_t+u_t*r_p; output_coordinate=v_next",
              "ratio": "Delta_t/Delta_(t-1)=r_current/(a_previous*r_previous), t>=1; with unknown initial top use observed ratios t>=2",
              "log_law": "R_current-T_previous=log(Delta_t/Delta_(t-1)) modulo q-1; R=log r, T=log a+R",
              "gauge": "Unknown initial deck is an arbitrary label-to-physical-coordinate map. Only a global affine normalization is applied; it also changes the initial-top coordinate and selector scale.",
              "decoder_condition": "Distinct nonzero r_p permits one-step recovery from current affine state; colliding r_p is outside this deterministic decoder",
              "controls": controls,
              "eye_status": "Awaiting independently justified coordinate map and action/plaintext assignment. No Eye fit, language inference or decoder claimed.",
              "limits": ["Random controls supply the coordinate map as an oracle; they calibrate exact action recovery, not simultaneous generic unknown-map inference.",
                         "The full unknown-map control uses a deliberately constructed q83 translation orbit absent from the observed Eye correspondence premises.",
                         "q101 controls restrict adaptive plaintext choices to the83 observed coordinates; hidden18 coordinates remain genuine unused deck positions.",
                         "Plaintext supervision is supplied for eight training streams; the ninth contributes no recovery equations."]}
    (ROOT / "results/affine_gak.json").write_text(json.dumps(result, indent=2) + "\n", "utf-8", newline="\n")
    print(json.dumps({n: {"actions_recovered": c["recovered"]["actions_recovered"],
                         "unknown_map_recovered": c["full_unknown_coordinate_map_recovered"],
                         "heldout_recovered": c["wholly_heldout_stream_recovered"]}
                      for n, c in controls.items()}))


if __name__ == "__main__":
    main()

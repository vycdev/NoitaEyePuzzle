"""All-key phase-inventory bound for the specified period-four collision cipher."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/collision_period_inventory_v1"


def encode(plain, key, n, scale=1, initial=0):
    previous, last, cipher, corrections = None, initial, [], []
    for i, p in enumerate(plain):
        raw = (scale * (p + last) + key[i % 4]) % n
        correction = int(raw == previous)
        previous = (raw + correction) % n
        cipher.append(previous)
        corrections.append(correction)
        last = p
    return tuple(cipher), tuple(corrections)


def phase_inventory(tapes):
    return max(len({p for tape in tapes for p in tape[r::4]}) for r in range(4))


def signed_integral(cipher, corrections, n):
    total, values = 0, []
    for i, (c, correction) in enumerate(zip(cipher, corrections)):
        total = (total + (1 if i % 2 == 0 else -1) * (c - correction)) % n
        values.append(total)
    return tuple(values)


def integral_choices(cipher, n):
    assert cipher and all(0 <= c < n for c in cipher)
    assert all(a != b for a, b in zip(cipher, cipher[1:]))
    positions = [i for i in range(1, len(cipher)) if cipher[i] == (cipher[i - 1] + 1) % n]
    choices = []
    for bits in itertools.product((0, 1), repeat=len(positions)):
        corrections = [0] * len(cipher)
        for i, bit in zip(positions, bits):
            corrections[i] = bit
        choices.append(signed_integral(cipher, corrections, n))
    return choices, len(positions)


def bound(tapes, n, deadline):
    prepared = [integral_choices(c, n) for c in tapes]
    by_drift = []
    for drift in range(n):
        alternatives = []
        for integrals, _ in prepared:
            options = []
            for values in integrals:
                masks = [0] * 4
                for i, value in enumerate(values):
                    masks[i % 4] |= 1 << ((value - (i // 4) * drift) % n)
                options.append(tuple(masks))
            alternatives.append(options)
        best = n
        for selection in itertools.product(*alternatives):
            union = [0] * 4
            for masks in selection:
                for r in range(4):
                    union[r] |= masks[r]
            best = min(best, max(mask.bit_count() for mask in union))
            assert time.monotonic() < deadline, "Budget exhausted: no exclusion."
        by_drift.append(best)
    return {"lower_bound": min(by_drift), "phase_bound_by_drift": by_drift,
            "opportunities_by_body": [count for _, count in prepared]}


def controls(protocol):
    deadline = time.monotonic() + protocol["control_budget_seconds"]
    oracle_packets = encoder_cases = 0
    # Literal enumeration of encodings supplies an independent minimum over all
    # keys/plaintexts, before comparison to the signed-integral relaxation.
    for n in protocol["control_moduli"]:
        for bodies, length in ((1, 6), (2, 4)):
            words = list(itertools.product(range(n), repeat=length))
            if bodies == 2:
                words = [word for word in words if word[0] == 0]
            oracle = {}
            for key in itertools.product(range(n), repeat=4):
                encodings = [(word, encode(word, key, n)[0]) for word in words]
                for selected in itertools.product(encodings, repeat=bodies):
                    plain = tuple(row[0] for row in selected)
                    packet = tuple(row[1] for row in selected)
                    score = phase_inventory(plain)
                    oracle[packet] = min(oracle.get(packet, n), score)
                    encoder_cases += 1
                assert time.monotonic() < deadline
            for packet, minimum in oracle.items():
                assert bound(packet, n, deadline)["lower_bound"] == minimum
                oracle_packets += 1
    rng = random.Random(protocol["control_seed"])
    affine_events = 0
    for scale in protocol["large_control_scales"]:
        n, key, initial = 83, [rng.randrange(83) for _ in range(4)], rng.randrange(83)
        drift = sum((1 if j % 2 == 0 else -1) * k for j, k in enumerate(key)) % n
        partial = [sum((1 if j % 2 == 0 else -1) * key[j] for j in range(r + 1)) for r in range(4)]
        for _ in range(4):
            plain = [rng.randrange(n) for _ in range(137)]
            cipher, eps = encode(plain, key, n, scale, initial)
            values = signed_integral(cipher, eps, n)
            for i, p in enumerate(plain):
                assert (values[i] - (i // 4) * drift) % n == (scale * initial + partial[i % 4] + (-1) ** i * scale * p) % n
                affine_events += 1
    assert time.monotonic() < deadline
    return {"status": "PASS_LITERAL_ENCODER_ORACLES", "literal_encoder_cases": encoder_cases,
            "complete_packet_minima_compared": oracle_packets,
            "large_scale_reset_identity_events": affine_events,
            "scope": "Visible deterministic controls; not a planted unknown-key recovery gate."}


def actual(protocol, protocol_hash):
    receipt = json.loads((OUT / "CONTROLS.json").read_text())
    assert receipt["status"] == "PASS_LITERAL_ENCODER_ORACLES"
    assert receipt["protocol_sha256"] == protocol_hash
    deadline = time.monotonic() + protocol["actual_budget_seconds"]
    raw = (ROOT / protocol["packet_path"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == protocol["packet_sha256"]
    rows = json.loads(raw)["body_rows"]
    canonical = {"east1": "E1", "west1": "W1", "east2": "E2", "west2": "W2", "east3": "E3", "west3": "W3", "east4": "E4", "west4": "W4"}
    normalized = [name.lower().replace('_', '').replace('-', '').replace(' ', '') for name, _ in rows]
    names = [canonical.get(name, name.upper()) for name in normalized]
    assert names == protocol["body_names"]
    tapes = [tuple(body) for _, body in rows]
    result = bound(tapes, 83, deadline)
    assert result["opportunities_by_body"] == protocol["historical_opportunities"]
    result.update({"status": "SMALL_BOOK_FAMILY_REJECTED" if result["lower_bound"] > protocol["codebook_cap"] else "PHASE_BOUND_INCONCLUSIVE",
                   "codebook_cap": protocol["codebook_cap"], "bodies": names,
                   "events": sum(map(len, tapes)), "packet_sha256": protocol["packet_sha256"],
                   "correction_path_combinations": 2 ** sum(result["opportunities_by_body"]),
                   "drift_count": 83,
                   "scope": "All period-four keys, nonzero scales, common previous-plaintext resets and arbitrary rank subsets. Body-local phase zero, first output unbumped. This is a necessary inventory bound; it does not find a complete codebook, key or plaintext."})
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("controls", "eye"))
    args = parser.parse_args()
    raw = (OUT / "PROTOCOL.json").read_bytes()
    protocol, digest = json.loads(raw), hashlib.sha256(raw).hexdigest()
    for path, expected in protocol["source_sha256"].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected
    result = controls(protocol) if args.mode == "controls" else actual(protocol, digest)
    result["protocol_sha256"] = digest
    rendered = (json.dumps(result, indent=2) + "\n").encode()
    target = OUT / ("CONTROLS.json" if args.mode == "controls" else "RESULT.json")
    if target.exists():
        assert target.read_bytes() == rendered, "Preserve the historical result."
    else:
        with target.open("xb") as handle:
            handle.write(rendered)
    print(rendered.decode(), end="")


if __name__ == "__main__":
    main()

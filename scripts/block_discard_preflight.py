"""103 exact front-block discard mechanism: correctness, then lag witnesses.

No literal-key decoder/source-corpus input. Python standard library only.
"""
from __future__ import annotations
from datetime import datetime, timezone
import gzip
import hashlib
import json
from math import gcd
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/tier1_block_discard_20261016"
GEN = OUT / "generated"
CANON = ROOT / "data/derived/messages.json"
CANON_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SIZES = (27, 30, 31, 34)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pin(path):
    data = path.read_bytes()
    return {"path": path.relative_to(ROOT).as_posix(), "bytes": len(data), "sha256": sha(data)}


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(obj, ensure_ascii=True, indent=2) + "\n").encode()
    with path.open("xb") as f:
        f.write(gzip.compress(data, mtime=0) if path.suffix == ".gz" else data)


def update(deck, size, j):
    assert len(deck) == 83 and 0 <= j < size
    return deck[size:] + deck[j:size] + deck[:j]


def oracle(deck, size, j):
    result = [None] * 83
    for old, card in enumerate(deck):
        pos = 83-size+(old-j) % size if old < size else old-size
        result[pos] = card
    assert None not in result
    return result


def controls():
    basis = list(range(83))
    action_checks = pair_checks = 0
    cycles = []
    for size in SIZES:
        h = 83-size
        for j in range(size):
            direct = update(basis, size, j)
            assert direct == oracle(basis, size, j)
            assert direct[h] == basis[j] and h >= size
            action_checks += 1
        # An arbitrary post-output state: label h is the just-emitted card.
        for a in range(size):
            after_one = update(basis, size, a)
            assert after_one.index(h) == 83-2*size
            if size == 27:
                assert h not in after_one[:size]
            for b in range(size):
                after_two = update(after_one, size, b)
                assert after_two == oracle(oracle(basis, size, a), size, b)
                if size >= 28:
                    assert (after_one[b] == h) == (b == 83-2*size)
                    assert h not in after_two[:size]
                else:
                    assert after_two.index(h) == 83-3*size
                pair_checks += 1
        deck, outputs = basis[:], []
        for _ in range(83):
            outputs.append(deck[0])
            deck = update(deck, size, 0)
        assert gcd(size, 83) == 1 and len(set(outputs)) == 83 and deck == basis
        cycles.append({"N": size, "distinct_outputs": 83, "reset_after": 83})
    cases, bulk = [], []
    for k, size in enumerate(SIZES):
        rng = random.Random(103300+k)
        deck = basis[:]
        rng.shuffle(deck)
        initial, other, wire, ranks = deck[:], deck[:], [], []
        for _ in range(512):
            j = rng.randrange(size)
            wire.append(deck[j])
            ranks.append(j)
            assert other[j] == wire[-1]
            deck = update(deck, size, j)
            other = oracle(other, size, j)
            assert deck == other
        assert all(a != b for a, b in zip(wire, wire[1:]))
        for t in range(2, len(wire)):
            if size == 27:
                assert wire[t] != wire[t-2]
            else:
                assert (wire[t] == wire[t-2]) == (ranks[t] == 83-2*size)
        if size >= 28:
            assert all(wire[t] != wire[t-3] for t in range(3, len(wire)))
        cases.append({"N": size, "seed": 103300+k, "state_events": 512,
                      "no_adjacent_repeat": True, "return_laws": "PASS"})
        bulk.append({"N": size, "seed": 103300+k, "initial_deck": initial,
                     "plaintext_indices": ranks, "ciphertext": wire})
    assert action_checks == 122 and pair_checks == 3746
    save(GEN / "PUBLIC_CONTROLS.json.gz", bulk)
    receipt = {"status": "PASS", "time_utc": datetime.now(timezone.utc).isoformat(),
               "action_oracles": action_checks, "subsequent_choice_pairs": pair_checks,
               "cycles": cycles, "cases": cases, "blind_fitted_key_gate_credit": 0}
    save(OUT / "CONTROL.json", receipt)
    return receipt


def returns(values, lag, global_start):
    hits = []
    for t in range(lag, len(values)):
        if values[t] == values[t-lag]:
            hits.append({"c_indices": [global_start+t-lag, global_start+t],
                         "labels_inclusive": values[t-lag:t+1]})
    return hits


def actual():
    raw = CANON.read_bytes()
    assert len(raw) == 834847 and sha(raw) == CANON_SHA
    doc = json.loads(raw)
    assert isinstance(doc["messages"], dict)
    all_hits, body_hits, counts = {}, {}, {}
    for lag in (2, 3):
        full, body = [], []
        by_name = {}
        for name in NAMES:
            values = doc["messages"][name]["values"]
            assert all(0 <= c < 83 for c in values)
            hits = returns(values[1:], lag, 1)
            body_only = returns(values[16:], lag, 16)
            by_name[name] = {"full": len(hits), "body_only": len(body_only)}
            full.extend({"name": name, **h} for h in hits)
            body.extend({"name": name, **h} for h in body_only)
        all_hits[str(lag)], body_hits[str(lag)] = full, body
        counts[str(lag)] = by_name
    sizes = []
    for size in SIZES:
        forbidden = 2 if size == 27 else 3
        hits = all_hits[str(forbidden)]
        sizes.append({"N": size, "forbidden_lag": forbidden,
                      "status": "PRECLUDED" if hits else "OPEN_FOR_SEPARATE_LITERAL_RELEASE",
                      "first_witness": hits[0] if hits else None,
                      "first_body_only_witness": body_hits[str(forbidden)][0] if body_hits[str(forbidden)] else None})
    precluded = all(row["status"] == "PRECLUDED" for row in sizes)
    result = {"status": "PRECLUDED_BY_RETURN_LAW" if precluded else "OPEN_LITERAL_RELEASE_REQUIRED",
              "time_utc": datetime.now(timezone.utc).isoformat(), "canonical": pin(CANON),
              "frame": "c0metadata/c1text/header15carry; within-message only",
              "counts_by_lag": counts, "total_returns": {k: len(v) for k, v in all_hits.items()},
              "all_full_witnesses": all_hits, "inventory_verdicts": sizes,
              "actual_mechanism_checks": 1, "literal_keys_tested": 0, "source_cribs": 0,
              "no_plaintext_or_decryption_signal": True,
              "scope": "D_new=D[N:]+D[j:N]+D[:j],N27/30/31/34; ANY starting deck/label/letter assignment; other block actions/sizes open"}
    save(OUT / "RESULT.json", result)
    return result


def main():
    GEN.mkdir(parents=True, exist_ok=False)
    source = Path(__file__).read_bytes()
    (GEN / "EXECUTED_SOURCE.py").write_bytes(source)
    control = controls()
    assert control["status"] == "PASS"
    result = actual()
    save(OUT / "MANIFEST.json", {"source": pin(Path(__file__)), "canonical": pin(CANON),
                                "files": [pin(GEN / "EXECUTED_SOURCE.py"), pin(GEN / "PUBLIC_CONTROLS.json.gz")],
                                "seeds": list(range(103300, 103304)), "dependencies": "Python3 standard library",
                                "regeneration": "python scripts/block_discard_preflight.py (fresh OUT; preserve old evidence)"})
    print(json.dumps({"controls": control, "actual": result}, ensure_ascii=True))


if __name__ == "__main__":
    main()

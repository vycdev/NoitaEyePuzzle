"""95: one unequal-ring literal decoder. No imports of historical workflows."""
import argparse
import gzip
import hashlib
import json
import random
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/tier1_compact_ring_chaocipher_20261016"
EYE = ROOT / "data/derived/messages.json"
EYE_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
WORDS = ("LUMIKKI", "KOLMISILMÄ", "NOITA", "SAMPO", "KALEVALA", "VÄINÄMÖINEN", "ILMARINEN", "LOUHI")
EN = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
FI = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABETS = {"EN27": EN, "FI30": FI, "EN31": EN + ".,!?", "FI34": FI + ".,!?"}
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pin(path):
    data = path.read_bytes()
    return {"path": path.relative_to(ROOT).as_posix(), "bytes": len(data), "sha256": sha(data)}


def save(name, obj):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(path)
    data = (json.dumps(obj, ensure_ascii=True, indent=2) + "\n").encode()
    path.write_bytes(gzip.compress(data, mtime=0) if name.endswith(".gz") else data)


def load(name):
    return json.loads((OUT / name).read_bytes())


def snapshot():
    path = OUT / "generated/EXECUTED_SOURCE.py"
    data = Path(__file__).read_bytes()
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        assert path.read_bytes() == data
    else:
        path.write_bytes(data)


def rotate(seq, j):
    j %= len(seq)
    return seq[j:] + seq[:j]


def canonical(right):
    return rotate(right, right.index(None))


def update(left, right, j):
    assert right[0] is None and 1 <= j < len(right)
    left = rotate(left, j)
    left.insert(41, left.pop(1))
    right = rotate(right, j + 1)
    right.insert(len(right) // 2, right.pop(2))
    return left, canonical(right)


def oracle_update(left, right, j):
    # Closed index maps, independent of rotate/pop/insert implementation.
    a = [left[(j + (1 if i == 41 else i + 1 if 1 <= i < 41 else i)) % 83]
         for i in range(83)]
    m, h = len(right), len(right) // 2
    indices = [(j + 1 + (2 if i == h else i + 1 if 2 <= i < h else i)) % m
               for i in range(m)]
    zero = indices.index(0)
    b = [right[indices[(i + zero) % m]] for i in range(m)]
    return a, b


def books(word, alphabet):
    front = list(dict.fromkeys(ord(ch) % 83 for ch in word))
    left = front + [i for i in range(83) if i not in front]
    prefix = list(dict.fromkeys(ch for ch in word if ch in alphabet))
    right = [None] + prefix + [ch for ch in alphabet if ch not in prefix]
    assert sorted(left) == list(range(83)) and len(right) == len(alphabet) + 1
    return left, right


def encode(text, left, right, check=False):
    wire, after_header = [], None
    for i, ch in enumerate(text):
        j = right.index(ch)
        assert j > 0
        wire.append(left[j])
        new = update(left, right, j)
        if check:
            assert new == oracle_update(left, right, j)
        left, right = new
        if i == 14:
            after_header = (left[:], right[:])
    assert all(a != b for a, b in zip(wire, wire[1:]))
    return wire, (left, right), after_header


def decode(wire, left, right):
    plain, after_header = [], None
    for i, card in enumerate(wire):
        j = left.index(card)
        if j == 0 or j >= len(right):
            return "".join(plain), {"event": i, "c_index": i + 1, "card": card,
                                     "rank": j}, (left, right), after_header
        plain.append(right[j])
        left, right = update(left, right, j)
        if i == 14:
            after_header = (left[:], right[:])
    return "".join(plain), None, (left, right), after_header


def controls():
    snapshot()
    rows, rank_checks, nonrepeat_checks, pin_checks = [], 0, 0, 0
    reach = {}
    for name, alphabet in ALPHABETS.items():
        n = len(alphabet)
        left, right = list(range(83)), [None] + list(alphabet)
        generators = []
        for j in range(1, n + 1):
            a, b = update(left, right, j)
            assert (a, b) == oracle_update(left, right, j)
            assert a[0] == j and sorted(a) == left
            assert b[0] is None and set(b) == set(right)
            assert all(a[k] != j for k in range(1, n + 1))
            rank_checks += 1
            nonrepeat_checks += n
            generators.append(a)
        for shift in range(n + 1):
            assert canonical(rotate(right, shift)) == right
            pin_checks += 1
        seen = set(range(1, n + 1))
        while True:
            new = seen | {g[i] for g in generators for i in seen}
            if new == seen:
                break
            seen = new
        assert seen == set(range(83))
        reach[name] = len(seen)
    for k, (name, alphabet) in enumerate(ALPHABETS.items()):
        rng = random.Random(95300 + k)
        base, right = books(WORDS[k], alphabet)
        rho = rng.randrange(83)
        left = rotate(base, rho)
        body = ("THE EYES KEEP A SECRET AND THIS IS A KNOWN TEXT " if k % 2 == 0 else
                "TÄMÄ ON TUNNETTU TEKSTI JA SALAINEN VIESTI JATKUU ")
        text = body + alphabet * 2 + body + "".join(rng.choice(alphabet) for _ in range(137))
        assert set(text) <= set(alphabet)
        wire, end, after = encode(text, left, right, check=True)
        plain, fail, dec_end, dec_after = decode(wire, left, right)
        assert fail is None and plain == text and end == dec_end and after == dec_after
        j0 = right.index(text[0])
        derived = (base.index(wire[0]) - j0) % 83
        assert derived == rho
        assert encode(text[15:], *after)[0] == wire[15:]
        sigma = lambda card: (3 * card + 11) % 83
        relabeled = encode(text, [sigma(c) for c in left], right)[0]
        assert relabeled == [sigma(c) for c in wire]
        invalids = []
        for rank in (0, len(right)):
            p, failure, state, header = decode([left[rank]], left, right)
            assert p == "" and failure["rank"] == rank and state == (left, right) and header is None
            invalids.append(rank)
        assert decode([], left, right)[:2] == ("", None)
        rows.append({"seed": 95300 + k, "inventory": name, "word": WORDS[k],
                     "characters": len(text), "rho": rho, "derived_rho": derived,
                     "given_key_roundtrip": True, "carried_body": True,
                     "independent_state_events": len(text), "invalid_ranks": invalids,
                     "distinct_wire_labels": len(set(wire))})
    result = {"status": "PASS", "utc": datetime.now(timezone.utc).isoformat(),
              "source": pin(Path(__file__)), "rows": rows,
              "rank_oracles": rank_checks, "nonrepeat_pairs": nonrepeat_checks,
              "sentinel_pin_cases": pin_checks, "left_reachable_positions": reach,
              "Eye_inputs": 0, "blind_fitted_key_credit": 0}
    save("CONTROL.json", result)
    print(json.dumps(result))


def actual():
    snapshot()
    control = load("CONTROL.json")
    assert control["status"] == "PASS" and control["source"] == pin(Path(__file__))
    data = EYE.read_bytes()
    assert len(data) == 834847 and sha(data) == EYE_SHA
    corpus = json.loads(data)["messages"]
    wires = {name: corpus[name]["values"][1:] for name in NAMES}
    keys, aliases, seen = [], [], {}
    for word in WORDS:
        for name, alphabet in ALPHABETS.items():
            base, right = books(word, alphabet)
            for first in alphabet:
                j0 = right.index(first)
                rho = (base.index(wires["east1"][0]) - j0) % 83
                left = rotate(base, rho)
                assert left[j0] == wires["east1"][0]
                fingerprint = sha(json.dumps([left, right], ensure_ascii=True, separators=(",", ":")).encode())
                key_id = f"K{len(keys) + 1:04d}"
                origin = {"word": word, "inventory": name, "first": first, "rho": rho}
                if fingerprint in seen:
                    aliases.append({**origin, "alias": seen[fingerprint]})
                    continue
                seen[fingerprint] = key_id
                keys.append({"id": key_id, **origin, "left": left, "right": right, "fingerprint": fingerprint})
    assert len(keys) + len(aliases) == 976
    trials, readings = [], []
    pair_counts = Counter()
    for key in keys:
        decoded, failed = {}, None
        replay_events = 0
        for name in NAMES:
            plain, failure, _, _ = decode(wires[name], key["left"], key["right"])
            replay = encode(plain, key["left"], key["right"])[0]
            assert replay == wires[name][:len(plain)]
            replay_events += len(replay)
            if failure is not None:
                failed = {"message": name, **failure, "prefix_characters": len(plain)}
                break
            decoded[name] = plain
        row = {"id": key["id"], "word": key["word"], "inventory": key["inventory"],
               "rho": key["rho"], "first": key["first"], "failure": failed,
               "fully_valid_messages": len(decoded), "ordinary_prefix_replay_events": replay_events}
        trials.append(row)
        pair_counts[(key["word"], "invalid" if failed else "full_valid")] += 1
        if failed is None:
            readings.append({"id": key["id"], "word": key["word"], "inventory": key["inventory"],
                             "rho": key["rho"], "plain": decoded, "ordinary_reencryption": True})
    summary = []
    for word in WORDS:
        own = [row for row in trials if row["word"] == word]
        summary.append({"word": word, "nominal": 122, "distinct_keys": len(own),
                        "aliases": sum(row["word"] == word for row in aliases),
                        "invalid": sum(row["failure"] is not None for row in own),
                        "valid_allnine": sum(row["failure"] is None for row in own)})
    failure_hist = Counter(f'{row["failure"]["message"]}:c{row["failure"]["c_index"]}'
                           for row in trials if row["failure"] is not None)
    save("generated/KEYS.json.gz", {"keys": keys, "aliases": aliases})
    save("generated/TRIALS.json.gz", trials)
    save("generated/READINGS.json.gz", readings)
    result = {"status": "FULL_VALID_REQUIRES_READING" if readings else "NOTHING_LITERAL_MENU",
              "utc": datetime.now(timezone.utc).isoformat(), "source": pin(Path(__file__)),
              "input": pin(EYE), "nominal_first_char_keys": 976, "distinct_keys": len(keys),
              "aliases": len(aliases), "literal_pairs": summary,
              "failure_histogram": dict(sorted(failure_hist.items())),
              "complete_E1_keys": sum(row["fully_valid_messages"] >= 1 for row in trials),
              "complete_allnine_keys": len(readings), "reading_items": len(readings),
              "ordinary_prefix_replay_events": sum(row["ordinary_prefix_replay_events"] for row in trials),
              "new_actual_batches": 1, "unknown_card_filling": False, "blind_gate_credit": 0,
              "scope": "Exactly eight words/four compact right rings/first-char derived left rotations; no family exclusion"}
    save("RESULT.json", result)
    print(json.dumps(result))


def manifest():
    files = [Path(__file__), OUT / "CONTROL.json", OUT / "RESULT.json"]
    files += [OUT / "generated" / name for name in ("EXECUTED_SOURCE.py", "KEYS.json.gz", "TRIALS.json.gz", "READINGS.json.gz")]
    save("MANIFEST.json", {"files": [pin(path) for path in files], "dependencies": "Python3.12 standard library",
                           "commands": ["python scripts/tier1_compact_ring_chaocipher.py controls",
                                        "python scripts/tier1_compact_ring_chaocipher.py actual",
                                        "python scripts/tier1_compact_ring_chaocipher.py manifest"],
                           "rerun_rule": "fresh result directory/checkout only; existing receipts cannot be overwritten"})
    print("manifest saved")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "actual", "manifest"))
    args = parser.parse_args()
    {"controls": controls, "actual": actual, "manifest": manifest}[args.stage]()

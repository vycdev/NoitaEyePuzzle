"""100 control-only exact fixed-prefix-flip three-crib identifiability.

No canonical/source text reads or actual-input mode. Python standard library.
"""
from __future__ import annotations
import ast
from collections import deque
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import random
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/tier1_prefix_flip_three_cribs_20261016"
GEN = OUT / "generated"
PRIOR = ROOT / "scripts/tier1_compact_three_cribs.py"
PRIOR_SHA = "a0ff65bc680189f822db5bc9f0aba87c36a83120c0c01c53fd7a05e4dea96b2e"
GEOMETRY = ROOT / "results/tier1_header_iv_ksa_20261016/GEOMETRY.json"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
CRIBS = NAMES[:3]
MASKS = dict(zip(NAMES[3:], (15, 15, 15, 20, 20, 20)))
EN = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
FI = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "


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


def literals():
    data = PRIOR.read_bytes()
    assert sha(data) == PRIOR_SHA
    wanted = {"KNOWN_EN", "KNOWN_FI", "TAIL_EN", "TAIL_FI"}
    result = {}
    for node in ast.parse(data.decode("utf-8")).body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in wanted:
                    result[target.id] = ast.literal_eval(node.value)
    assert set(result) == wanted
    return result


def normalize(text, fmt):
    upper = unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).upper())
    letters = set(FI[:-1])
    if fmt == "L":
        return "".join(c for c in upper if c in letters)
    return " ".join("".join(c if c in letters else " " for c in upper).split())


def flip(deck, rank):
    return deck[:rank + 1][::-1] + deck[rank + 1:]


def oracle(deck, rank):
    result = [None] * 83
    for origin, label in enumerate(deck):
        result[rank - origin if origin <= rank else origin] = label
    return result


def encrypt(text, deck, alphabet, offset, check=False):
    deck = deck[:]
    other, result = deck[:], []
    for char in text:
        rank = offset + alphabet.index(char)
        result.append(deck[rank])
        deck = flip(deck, rank)
        if check:
            assert other[rank] == result[-1]
            other = oracle(other, rank)
            assert deck == other
    assert all(a != b for a, b in zip(result, result[1:]))
    for t in range(2, len(result)):
        assert (result[t] == result[t-2]) == (text[t] == text[t-1])
    for t in range(3, len(result)):
        assert (result[t] == result[t-3]) == (text[t] == text[t-2] and alphabet.index(text[t-2]) > alphabet.index(text[t-1]))
    return result


def bind(plaintexts, wires, alphabet, offset):
    mapping, inverse, events = {}, {}, 0
    for name in plaintexts:
        assert len(plaintexts[name]) == len(wires[name])
        state = list(range(83))
        for t, (char, card) in enumerate(zip(plaintexts[name], wires[name])):
            rank = offset + alphabet.index(char)
            token = state[rank]
            if token in mapping and mapping[token] != card:
                return mapping, {"kind": "TOKEN", "name": name, "index": t}, events
            if card in inverse and inverse[card] != token:
                return mapping, {"kind": "CARD", "name": name, "index": t}, events
            mapping[token], inverse[card] = card, token
            state = flip(state, rank)
            events += 1
    return mapping, None, events


def sole_complement(mapping):
    result = dict(mapping)
    if len(result) == 82:
        token, = set(range(83)) - set(result)
        card, = set(range(83)) - set(result.values())
        result[token] = card
    return result


def project(wire, mapping, alphabet, offset):
    inverse = {card: token for token, card in mapping.items()}
    assert len(inverse) == len(mapping)
    state, chars = list(range(83)), []
    for i, card in enumerate(wire):
        if card not in inverse:
            return "".join(chars), {"kind": "UNKNOWN", "index": i, "card": card}
        rank = state.index(inverse[card])
        p = rank - offset
        if not 0 <= p < len(alphabet):
            return "".join(chars), {"kind": "INVALID", "index": i, "rank": rank}
        chars.append(alphabet[p])
        state = flip(state, rank)
    return "".join(chars), None


def lcp(texts):
    for i, values in enumerate(zip(*texts)):
        if len(set(values)) != 1:
            return i
    return min(map(len, texts))


def headers(geometry, rng, alphabet):
    # Per-trie-node edge substitution preserves prefix lengths, not equality
    # of repeated labels at different nodes. Headers are public toy letters.
    raw = {n: geometry["rows"][n]["iv"] for n in NAMES}
    assignments = {}
    for i in range(15):
        for name in NAMES:
            prefix = tuple(raw[name][:i])
            if prefix in assignments:
                continue
            children = sorted({raw[n][i] for n in NAMES if tuple(raw[n][:i]) == prefix})
            options = list(alphabet[:-1])
            rng.shuffle(options)
            assignments[prefix] = dict(zip(children, options))
    result = {n: "".join(assignments[tuple(raw[n][:i])][raw[n][i]] for i in range(15)) for n in NAMES}
    for a in NAMES:
        for b in NAMES:
            assert lcp([raw[a], raw[b]]) == lcp([result[a], result[b]])
    assert lcp(list(result.values())) == 2
    return result


def make_case(k, geometry, texts):
    language, fmt = ("EN" if k % 2 == 0 else "FI"), ("S" if k < 2 else "L")
    alphabet = EN if language == "EN" else FI
    offset = 83 - len(alphabet)
    rng = random.Random(100300 + k)
    preambles = headers(geometry, rng, alphabet)
    deck = list(range(83))
    rng.shuffle(deck)
    known = [normalize(t, fmt) for t in texts["KNOWN_" + language]]
    tail = normalize(texts["TAIL_" + language], fmt)
    common1 = normalize("THE EYES SHOW THE WAY " if language == "EN" else "KATSO TÄHÄN KUN AAMU SAAPUU ", fmt)[:9]
    common2 = normalize("LOOK AT THIS " if language == "EN" else "TÄSSÄ ON TIE ", fmt)[:5]
    plain = {}
    for i, (name, length) in enumerate(zip(NAMES, LENGTHS)):
        if name in CRIBS:
            body = common1 + known[CRIBS.index(name)] * 3
        else:
            start = common2 if name in NAMES[6:] else ""
            pos = (i * 23) % 113
            content = tail[pos:] + (" " if fmt == "S" else "") + tail[:pos]
            body = start + content * 3
        plain[name] = preambles[name] + body[:length-15]
        assert len(plain[name]) == length and set(plain[name]) <= set(alphabet)
    assert lcp([plain[n] for n in NAMES]) == 2
    assert all(plain[n][:24] == plain["east1"][:24] for n in CRIBS)
    assert all(plain[n][:20] == plain["east4"][:20] for n in NAMES[6:])
    wires = {n: encrypt(plain[n], deck, alphabet, offset, True) for n in NAMES}
    return {"seed": 100300+k, "language": language, "format": fmt,
            "alphabet": alphabet, "offset": offset, "deck": deck, "plain": plain, "wire": wires}


def small_checks():
    basis = list(range(83))
    assert all(flip(basis, r) == oracle(basis, r) for r in range(1, 83))
    for r in range(1, 83):
        deck = flip(basis, r)
        for s in range(1, 83):
            assert (deck[s] == 0) == (r == s)
    for r in range(53, 83):
        for s in range(53, 83):
            deck = flip(flip(basis, r), s)
            for u in range(53, 83):
                assert (deck[u] == 0) == (r > s and u == r)
    seen, queue = {0}, deque([0])
    while queue:
        i = queue.popleft()
        for r in (81, 82):
            j = r-i if i <= r else i
            if j not in seen:
                seen.add(j)
                queue.append(j)
    assert len(seen) == 83
    _, failure, _ = bind({"toy": "AAA"}, {"toy": [1, 2, 3]}, FI, 53)
    assert failure == {"kind": "TOKEN", "name": "toy", "index": 2}
    _, failure, _ = bind({"toy": "AA"}, {"toy": [1, 1]}, FI, 53)
    assert failure == {"kind": "CARD", "name": "toy", "index": 1}
    assert project([1], {}, FI, 53)[1]["kind"] == "UNKNOWN"
    assert project([0], dict(enumerate(basis)), FI, 53)[1]["kind"] == "INVALID"
    assert len(sole_complement(dict(enumerate(basis[:81])))) == 81
    assert sole_complement(dict(enumerate(basis[:82]))) == dict(enumerate(basis))
    return {"update_oracles": 82, "involution_rank_pairs": 6724, "large_rank_triples": 27000, "reachable_slots": len(seen),
            "conflict_toys": 2, "stop_toys": 2, "complement_toys": 2}


def main():
    if (OUT / "CONTROL.json").exists():
        raise FileExistsError("Do not overwrite historical control evidence")
    GEN.mkdir(parents=True, exist_ok=False)
    source = Path(__file__).read_bytes()
    (GEN / "EXECUTED_SOURCE.py").write_bytes(source)
    tests = small_checks()
    texts = literals()
    geometry = json.loads(GEOMETRY.read_text(encoding="utf-8"))
    assert geometry["all_nine_c1_lcp"] == 2
    cases, rows, projections = [], [], []
    for k in range(4):
        case = make_case(k, geometry, texts)
        mapping, failure, events = bind({n: case["plain"][n] for n in CRIBS}, case["wire"], case["alphabet"], case["offset"])
        assert failure is None and events == 317
        bound_before = len(mapping)
        mapping = sole_complement(mapping)
        assert all(case["deck"][token] == card for token, card in mapping.items())
        novel = longest = 0
        readings = {}
        for name in NAMES:
            text, stop = project(case["wire"][name], mapping, case["alphabet"], case["offset"])
            assert text == case["plain"][name][:len(text)]
            assert encrypt(text, case["deck"], case["alphabet"], case["offset"]) == case["wire"][name][:len(text)]
            if name in CRIBS:
                assert stop is None and text == case["plain"][name]
            else:
                count = max(0, len(text) - MASKS[name])
                novel += count
                longest = max(longest, count)
            readings[name] = {"text": text, "stop": stop}
        passed = novel >= 24 and longest >= 12
        rows.append({"seed": case["seed"], "language": case["language"], "format": case["format"],
                     "bound_before_complement": bound_before, "bound_after_complement": len(mapping),
                     "full_key": len(mapping) == 83, "crib_events": events,
                     "state_oracle_events": sum(LENGTHS), "novel_characters": novel,
                     "longest_novel_span": longest, "utility_pass": passed,
                     "stops": {n: readings[n]["stop"] for n in NAMES if n not in CRIBS}})
        cases.append(case)
        projections.append(readings)
    save(GEN / "PUBLIC_CONTROLS.json.gz", cases)
    save(GEN / "PUBLIC_PROJECTIONS.json.gz", projections)
    passes = sum(r["utility_pass"] for r in rows)
    result = {"status": "PASS" if passes >= 3 else "FAILED_UTILITY_GATE_NO_ACTUAL_RELEASE",
              "time_utc": datetime.now(timezone.utc).isoformat(), "small_checks": tests,
              "public_utility_cases_passed": passes, "required_cases": 3, "cases": rows,
              "actual_input_batches": 0, "blind_fitted_key_gate_credit": 0,
              "no_full_key_filling": True, "source": pin(Path(__file__)),
              "geometry_scope": "Actual15header prefix-trie lengths only; not within-header equality patterns or natural-language header strings"}
    save(OUT / "CONTROL.json", result)
    files = [GEN / "EXECUTED_SOURCE.py", GEN / "PUBLIC_CONTROLS.json.gz", GEN / "PUBLIC_PROJECTIONS.json.gz"]
    save(OUT / "MANIFEST.json", {"source": pin(Path(__file__)), "public_text_source": pin(PRIOR),
                               "header_geometry": pin(GEOMETRY), "files": [pin(p) for p in files],
                               "seeds": list(range(100300, 100304)), "dependencies": "Python3 standard library",
                               "regeneration": "python scripts/tier1_prefix_flip_three_cribs.py (fresh OUT path; do not overwrite original evidence)"})
    print(json.dumps(result, ensure_ascii=True))


if __name__ == "__main__":
    main()

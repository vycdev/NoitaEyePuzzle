"""104: fixed sparse FI30 meanings, known tail-faro, complete literal decks.

No source corpus, unknown deck fitting or unknown shuffle inference.
Stages are controls -> actual -> manifest; every receipt is append-only.
"""
from __future__ import annotations
import argparse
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
OUT = ROOT / "results/tier1_sparse_faro_literal_20261016"
GEN = OUT / "generated"
PRIOR = ROOT / "scripts/tier1_header_iv_ksa.py"
PRIOR_SHA = "8e22cf6d5bce4131a0e445100c541238c15c8bbb76befa488a315b6eaf5591fd"
CANON = ROOT / "data/derived/messages.json"
CANON_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
WORDS = ("LUMIKKI", "KOLMISILMÄ", "NOITA", "SAMPO", "KALEVALA", "VÄINÄMÖINEN", "ILMARINEN", "LOUHI")
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
ALPHABET = LETTERS + " "
READ = {i+1: char for i, char in enumerate(LETTERS)} | {82: " "}
RANK = {char: pos for pos, char in READ.items()}
Q = [0] + [value for i in range(1, 42) for value in (i, i+41)]
QINV = [0] + [2*i-1 if i <= 41 else 2*(i-41) for i in range(1, 83)]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pin(path):
    data = path.read_bytes()
    return {"path": path.relative_to(ROOT).as_posix(), "bytes": len(data), "sha256": sha(data)}


def save(name, obj):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(obj, ensure_ascii=True, indent=2) + "\n").encode()
    with path.open("xb") as f:
        f.write(gzip.compress(data, mtime=0) if path.suffix == ".gz" else data)


def snapshot():
    GEN.mkdir(parents=True, exist_ok=True)
    data = Path(__file__).read_bytes()
    path = GEN / "EXECUTED_SOURCE.py"
    if path.exists():
        assert path.read_bytes() == data, "Executed source changed"
    else:
        with path.open("xb") as f:
            f.write(data)


def helpers():
    data = PRIOR.read_bytes()
    assert len(data) == 14389 and sha(data) == PRIOR_SHA
    names = {"update", "oracle_update"}
    nodes = [n for n in ast.parse(data.decode("utf-8")).body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes} == names
    scope = {"Q": Q}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), "99::pure-deck-only", "exec"), scope)
    return scope


def book(word):
    key = unicodedata.normalize("NFC", unicodedata.normalize("NFC", word).upper())
    values = list(dict.fromkeys(ord(c) % 83 for c in key))
    return values + [i for i in range(83) if i not in values]


def rotate(base, rho):
    return base[rho:] + base[:rho]


def candidates(first):
    rows, aliases, seen = [], [], {}
    for word in WORDS:
        base = book(word)
        for char in ALPHABET:
            rho = (base.index(first) - RANK[char]) % 83
            initial = rotate(base, rho)
            ident = tuple(initial)
            meta = {"word": word, "rho": rho, "first_plaintext": char}
            if ident in seen:
                aliases.append({**meta, "representative": seen[ident]})
            else:
                seen[ident] = len(rows)
                rows.append({**meta, "initial_deck": initial})
    assert len(rows) + len(aliases) == 240
    return rows, aliases


def encode(text, initial, h, check=False):
    deck, other, wire, ranks = initial[:], initial[:], [], []
    for char in text:
        r = RANK[char]
        wire.append(deck[r])
        ranks.append(r)
        deck = h["update"](deck, r)
        if check:
            assert other[r] == wire[-1]
            other = h["oracle_update"](other, r)
            assert deck == other
    assert all(a != b for a, b in zip(wire, wire[1:]))
    return wire, deck, ranks


def decode(wire, initial, h):
    deck, chars = initial[:], []
    for i, card in enumerate(wire):
        r = deck.index(card)
        if r not in READ:
            text = "".join(chars)
            assert encode(text, initial, h)[0] == wire[:i]
            return {"full": False, "prefix": text, "stop_c_index": i+1, "invalid_rank": r}
        chars.append(READ[r])
        deck = h["update"](deck, r)
    text = "".join(chars)
    assert encode(text, initial, h)[0] == wire
    return {"full": True, "prefix": text, "stop_c_index": None, "invalid_rank": None}


def run(wires, h):
    keys, aliases = candidates(wires["east1"][0])
    trials = []
    for key in keys:
        readings = {}
        for name in NAMES:
            result = decode(wires[name], key["initial_deck"], h)
            readings[name] = result
            if not result["full"]:
                break
        full = len(readings) == 9 and all(r["full"] for r in readings.values())
        trials.append({"key": key, "readings": readings, "all_nine_full": full})
    return trials, aliases


def geometry_checks(h):
    basis = list(range(83))
    assert len(READ) == 30 and set(Q) == set(QINV) == set(basis)
    assert all(Q[QINV[i]] == i for i in basis)
    assert [i for i in basis if Q[i] == i] == [0, 1, 82]
    for r in range(1, 83):
        assert h["update"](basis, r) == h["oracle_update"](basis, r)
        assert h["update"](basis, r)[0] == r
    orbit, todo = {0}, deque([0])
    while todo:
        pos = todo.popleft()
        for r in READ:
            swapped = r if pos == 0 else 0 if pos == r else pos
            nxt = QINV[swapped]
            if nxt not in orbit:
                orbit.add(nxt)
                todo.append(nxt)
    assert len(orbit) == 83
    intervals = 0
    for size in (27, 30, 31, 34):
        for start in range(1, 84-size):
            assert not {1, 82} <= set(range(start, start+size))
            intervals += 1
    assert intervals == 210
    return {"physical_update_oracles": 82, "sparse_action_orbit": len(orbit),
            "old_dense_intervals_precluded_by_fixed_endpoints": intervals,
            "fixed_positions": [0, 1, 82]}


def return_checks(wire, ranks):
    previous, checked = {}, 0
    for u, card in enumerate(wire):
        if card in previous:
            s = previous[card]
            assert u-s >= 2
            predicted = ranks[s+1]
            for _ in range(u-s-1):
                predicted = QINV[predicted]
            assert predicted == ranks[u]
            checked += 1
        previous[card] = u
    return checked


def controls(h):
    snapshot()
    tests = geometry_checks(h)
    prose = (
        "THE HIDDEN WORDS TELL A STORY ABOUT THE WORLD AND THE PATH THAT LEADS BACK TO THE RIVER ",
        "VANHAT SANAT KERTOVAT TIEN VUORELLE KUN VALO KULKEE METSÄN LÄPI JA PORTTI AVAUTUU ",
        "FOLLOW THE SIGNS BESIDE THE WATER AND REMEMBER THE LETTERS WRITTEN ON THE QUIET STONES ",
        "KATSO TÄHÄN KUN AAMU SAAPUU JA SEURAA TÄHTIÄ KUNNES VIIMEINEN SANA LÖYTYY ",
    )
    cases, summaries, checks = [], [], 0
    for k in range(4):
        word, seed = WORDS[k], 104300+k
        rho = random.Random(seed).randrange(83)
        initial = rotate(book(word), rho)
        plain, wires = {}, {}
        for i, (name, length) in enumerate(zip(NAMES, LENGTHS)):
            base = prose[k]
            pos = (i*11) % len(base)
            content = base[pos:] + base[:pos]
            suffix = " " + ALPHABET
            needed = length-len(suffix)
            text = (content * (needed // len(content)+1))[:needed] + suffix
            assert len(text) == length and set(text) <= set(ALPHABET)
            wire, _, ranks = encode(text, initial, h, True)
            assert decode(wire, initial, h)["prefix"] == text
            checks += return_checks(wire, ranks)
            header_wire, body_state, _ = encode(text[:15], initial, h, True)
            assert header_wire == wire[:15]
            body_result = decode(wire[15:], body_state, h)
            assert body_result["full"] and body_result["prefix"] == text[15:]
            plain[name], wires[name] = text, wire
        trials, aliases = run(wires, h)
        full = [r for r in trials if r["all_nine_full"]]
        true = [r for r in full if r["key"]["initial_deck"] == initial]
        assert len(true) == 1
        assert all(true[0]["readings"][n]["prefix"] == plain[n] for n in NAMES)
        cases.append({"seed": seed, "word": word, "rho": rho, "plain": plain, "wire": wires})
        summaries.append({"seed": seed, "word": word, "rho": rho,
                          "known_state_events": sum(LENGTHS), "carried_bodies": 9,
                          "nominal_keys": 240, "distinct_keys": len(trials), "aliases": len(aliases),
                          "all_nine_valid_keys": len(full), "true_complete_key_retained": True,
                          "additional_full_valid_keys": [r["key"] for r in full if r not in true]})
    save("generated/PUBLIC_CONTROLS.json.gz", cases)
    result = {"status": "PASS", "time_utc": datetime.now(timezone.utc).isoformat(),
              "checks": tests, "consecutive_return_checks": checks,
              "cases": summaries, "blind_fitted_key_gate_credit": 0,
              "source": pin(Path(__file__)), "pure_helper_source": pin(PRIOR),
              "note": "Public known-literal controls with coverage suffixes; not actual geometry/source-grammar or blind recovery"}
    save("CONTROL.json", result)
    print(json.dumps(result, ensure_ascii=True))


def actual(h):
    snapshot()
    assert json.loads((OUT / "CONTROL.json").read_text())["status"] == "PASS"
    raw = CANON.read_bytes()
    assert len(raw) == 834847 and sha(raw) == CANON_SHA
    doc = json.loads(raw)
    wires = {n: doc["messages"][n]["values"][1:] for n in NAMES}
    assert tuple(len(wires[n]) for n in NAMES) == LENGTHS
    trials, aliases = run(wires, h)
    save("generated/ACTUAL_TRIALS.json.gz", {"trials": trials, "aliases": aliases})
    full = [r for r in trials if r["all_nine_full"]]
    e1 = [r["readings"]["east1"] for r in trials]
    result = {"status": "NOTHING" if not full else "FULL_OUTPUT_READING_REQUIRED",
              "time_utc": datetime.now(timezone.utc).isoformat(), "canonical": pin(CANON),
              "model": "swap0/r then Q=[0,1,42,...,41,82],FI letters1..29/SPACE82,c0metadata/c1text/header15carry/commonreset",
              "nominal_keys": 240, "distinct_complete_keys": len(trials), "aliases": len(aliases),
              "initial_rotations_first_card_invalid_not_run": 424,
              "full_e1": sum(r["full"] for r in e1), "full_all_nine": len(full),
              "longest_e1_prefix": max(map(lambda r: len(r["prefix"]), e1)),
              "first_invalid_c_indices": sorted({r["stop_c_index"] for r in e1 if not r["full"]}),
              "valid_prefix_reencryption": "PASS for every trial",
              "full_outputs": [{"key": r["key"], "texts": {n: v["prefix"] for n, v in r["readings"].items()}} for r in full],
              "unknown_deck_or_shuffle_fits": 0, "source_cribs": 0, "source": pin(Path(__file__))}
    save("RESULT.json", result)
    print(json.dumps(result, ensure_ascii=True))


def manifest():
    snapshot()
    paths = [GEN / "EXECUTED_SOURCE.py", GEN / "PUBLIC_CONTROLS.json.gz", GEN / "ACTUAL_TRIALS.json.gz"]
    fresh = "results/tier1_sparse_faro_literal_20261016/generated/reproduction"
    save("MANIFEST.json", {"source": pin(Path(__file__)), "pure_helper_source": pin(PRIOR),
                           "files": [pin(p) for p in paths], "seeds": list(range(104300, 104304)),
                           "dependencies": "Python3 standard library; pinned99 pure functions only",
                           "regeneration": [f"python scripts/tier1_sparse_faro_literal.py {stage} --out {fresh}" for stage in ("controls", "actual", "manifest")]})
    print(json.dumps({"manifest": (OUT / "MANIFEST.json").relative_to(ROOT).as_posix(), "source": pin(Path(__file__))}))


def main():
    global OUT, GEN
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "actual", "manifest"))
    parser.add_argument("--out", default=OUT.relative_to(ROOT).as_posix())
    args = parser.parse_args()
    OUT = (ROOT / args.out).resolve()
    assert OUT.is_relative_to(ROOT / "results")
    GEN = OUT / "generated"
    if args.stage == "manifest":
        manifest()
    else:
        h = helpers()
        {"controls": controls, "actual": actual}[args.stage](h)


if __name__ == "__main__":
    main()

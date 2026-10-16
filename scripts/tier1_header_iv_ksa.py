"""Screen99: opaque c1..15 -> mod83 KSA -> held-head tail-faro body.

Python standard library. See notes/HEADER_IV_KSA_20261016.md for exact scope.
Stages never overwrite receipts; sources and public bulk remain in generated/.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import random
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/tier1_header_iv_ksa_20261016"
GEN = OUT / "generated"
CANON = ROOT / "data/derived/messages.json"
CANON_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
ALPHABETS = {
    "EN27": "ABCDEFGHIJKLMNOPQRSTUVWXYZ ",
    "FI30": "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ",
    "EN31": "ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?",
    "FI34": "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ .,!?",
}
Q = [0] + [x for i in range(1, 42) for x in (i, i + 41)]


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def snapshot():
    GEN.mkdir(parents=True, exist_ok=True)
    data = Path(__file__).read_bytes()
    saved = GEN / "EXECUTED_SOURCE.py"
    if saved.exists():
        assert saved.read_bytes() == data, "Executed source changed; do not overwrite"
    else:
        saved.write_bytes(data)
    return {"bytes": len(data), "sha256": digest(data)}


def corpus():
    raw = CANON.read_bytes()
    assert len(raw) == 834847 and digest(raw) == CANON_SHA
    doc = json.loads(raw)
    result = {n: doc["messages"][n]["values"] for n in NAMES}
    assert [len(result[n]) - 1 for n in NAMES] == [98, 102, 117, 101, 136, 123, 118, 119, 113]
    assert all(isinstance(c, int) and 0 <= c < 83 for v in result.values() for c in v)
    return result


def lcp(values):
    for i, col in enumerate(zip(*values)):
        if len(set(col)) != 1:
            return i
    return min(map(len, values))


def ksa(iv, size=83):
    assert iv
    deck, j = list(range(size)), 0
    for i in range(size):
        j = (j + deck[i] + iv[i % len(iv)]) % size
        deck[i], deck[j] = deck[j], deck[i]
    return deck


def oracle_ksa(iv, size=83):
    # Separate keyed-position representation; never calls the list KSA.
    slots = dict(enumerate(range(size)))
    cursor = 0
    for pos, keybyte in zip(range(size), itertools.cycle(iv)):
        cursor = (cursor + slots[pos] + keybyte) % size
        a, b = slots[pos], slots[cursor]
        slots[pos] = b
        slots[cursor] = a
    return [slots[i] for i in range(size)]


def update(deck, rank):
    assert 1 <= rank <= 82
    work = deck[:]
    work[0], work[rank] = work[rank], work[0]
    return [work[i] for i in Q]


def oracle_update(deck, rank):
    # Map each original position forward; do not use Q or gather implementation.
    result = [None] * 83
    for original, label in enumerate(deck):
        swapped = rank if original == 0 else 0 if original == rank else original
        target = 0 if swapped == 0 else 2 * swapped - 1 if swapped <= 41 else 2 * (swapped - 41)
        result[target] = label
    assert None not in result
    return result


def reference_rc4():
    deck = ksa([1, 2, 3, 4, 5], 256)
    i = j = 0
    output = []
    for _ in range(32):
        i = (i + 1) % 256
        j = (j + deck[i]) % 256
        deck[i], deck[j] = deck[j], deck[i]
        output.append(deck[(deck[i] + deck[j]) % 256])
    expected = bytes.fromhex("b2396305f03dc027ccc3524a0a1118a86982944f18fc82d589c403a47a0d0919")
    assert bytes(output) == expected
    return {"url": "https://www.rfc-editor.org/rfc/rfc6229.txt", "key_hex": "0102030405", "matched_bytes": 32}


def encode(text, iv, alphabet, offset, check=False):
    deck = ksa(iv)
    other = oracle_ksa(iv) if check else None
    assert not check or deck == other
    output = []
    for char in text:
        rank = offset + alphabet.index(char)
        output.append(deck[rank])
        if check:
            assert other[rank] == output[-1]
            other = oracle_update(other, rank)
        deck = update(deck, rank)
        assert not check or deck == other
    assert all(a != b for a, b in zip(output, output[1:]))
    return output


def decode(cipher, iv, alphabet, offset):
    deck, chars = ksa(iv), []
    for i, label in enumerate(cipher):
        rank = deck.index(label)
        p = rank - offset
        if not 0 <= p < len(alphabet):
            text = "".join(chars)
            assert encode(text, iv, alphabet, offset) == cipher[:i]
            return {"full": False, "prefix": text, "stop_body_index": i,
                    "stop_c_index": 16 + i, "invalid_rank": rank}
        chars.append(alphabet[p])
        deck = update(deck, rank)
    text = "".join(chars)
    assert encode(text, iv, alphabet, offset) == cipher
    return {"full": True, "prefix": text, "stop_body_index": None,
            "stop_c_index": None, "invalid_rank": None}


def pairs():
    for tag, alphabet in ALPHABETS.items():
        assert len(alphabet) == int(tag[2:]) and len(set(alphabet)) == len(alphabet)
        for offset in range(1, 84 - len(alphabet)):
            yield tag, alphabet, offset


def geometry():
    source = snapshot()
    data = corpus()
    rows = {n: {"marker": data[n][0], "iv": data[n][1:16], "text_length": len(data[n])-1,
                "body_length": len(data[n])-16} for n in NAMES}
    result = {"status": "FRAMING_FACT_ONLY", "time_utc": now(), "source": source,
              "canonical_sha256": CANON_SHA, "rows": rows,
              "all_nine_c1_lcp": lcp([data[n][1:] for n in NAMES]),
              "pairwise_c1_lcp": {a+"/"+b: lcp([data[a][1:], data[b][1:]])
                                  for a, b in itertools.combinations(NAMES, 2)}}
    result["header_classes"] = [[n for n in NAMES if tuple(rows[n]["iv"]) == iv]
                                for iv in sorted({tuple(v["iv"]) for v in rows.values()})]
    write_json(OUT / "GEOMETRY.json", result)
    print(json.dumps({k: result[k] for k in ("status", "all_nine_c1_lcp", "header_classes")}, ensure_ascii=False))


def control_texts(tag, lengths):
    en = {
        "east1": "THE EYES ARE OPEN AND THE OLD STONES REMEMBER THE LIGHT ",
        "west1": "THE EYES HIDE A PATH THROUGH THE MOUNTAIN UNDER THE RIVER ",
        "east2": "THE EYES WATCH THE TRAVELLER WHO READS EVERY SIGN ",
        "west2": "WE FOLLOW THE WORDS UNTIL THE LAST GATE OPENS ",
        "east3": "A SMALL KEY CAN TURN THE WHEEL AND CHANGE THE WHOLE ORDER ",
        "west3": "NOW THE LETTERS RETURN TO THEIR PLACES BESIDE THE FIRE ",
        "east4": "LOOK AT THE WATER WHERE THE QUIET SIGNS APPEAR ",
        "west4": "LOOK BEFORE THE SUN RETURNS AND THE STARS WILL GUIDE YOU ",
        "east5": "LOOK CLOSER TO FIND THE NEXT WORD IN THE DARKNESS ",
    }
    fi = {
        "east1": "KATSO TÄHÄN KUN VANHA KIVI KERTOO TIEN VALOON ",
        "west1": "KATSO TÄHTIÄ JA SEURAA NIIDEN VALOA VUORELLE ",
        "east2": "KATSO TÄHDEN SUUNTAA KUN ILTA SAAPUU METSÄÄN ",
        "west2": "ME KULJEMME JOEN RANTAA KUNNES PORTTI AVAUTUU ",
        "east3": "PIENI AVAIN KÄÄNTÄÄ PYÖRÄÄ JA MUUTTAA JÄRJESTYSTÄ ",
        "west3": "NYT SANAT PALAAVAT OMILLE PAIKOILLEEN TULEN ÄÄREEN ",
        "east4": "TÄSSÄ ON VANHA MERKKI JOKA NÄYTTÄÄ SEURAAVAN ASKELEEN ",
        "west4": "TÄSSÄKIN TARINASSA VALO KULKEE METSÄN LÄPI ",
        "east5": "TÄSSÄHÄN ODOTTAA VIIMEINEN SANA JA UUSI AAMU ",
    }
    alphabet = ALPHABETS[tag]
    bases = en if tag.startswith("EN") else fi
    texts = {}
    for name in NAMES:
        assert set(bases[name]) <= set(alphabet)
        count = lengths[name] - len(alphabet) - 1
        assert count > 9
        texts[name] = (bases[name] * (count // len(bases[name]) + 1))[:count] + " " + alphabet
        assert len(texts[name]) == lengths[name]
    assert lcp([texts[n] for n in NAMES[:3]]) == 9
    assert lcp([texts[n] for n in NAMES[6:]]) == 5
    return texts


def controls():
    source = snapshot()
    geo = load_json(OUT / "GEOMETRY.json")
    reference = reference_rc4()
    assert all(update(list(range(83)), r) == oracle_update(list(range(83)), r) for r in range(1, 83))
    cases, summaries = [], []
    for index, (tag, true_offset) in enumerate(zip(ALPHABETS, (1, 12, 32, 47))):
        seed = 99300 + index
        permutation = list(range(83))
        random.Random(seed).shuffle(permutation)
        ivs = {n: [permutation[c] for c in geo["rows"][n]["iv"]] for n in NAMES}
        lengths = {n: geo["rows"][n]["body_length"] for n in NAMES}
        texts = control_texts(tag, lengths)
        alphabet = ALPHABETS[tag]
        ciphers = {n: encode(texts[n], ivs[n], alphabet, true_offset, check=True) for n in NAMES}
        assert all(decode(ciphers[n], ivs[n], alphabet, true_offset)["prefix"] == texts[n] for n in NAMES)
        first_rank = ksa(ivs["east1"]).index(ciphers["east1"][0])
        assert first_rank - alphabet.index(texts["east1"][0]) == true_offset
        assert lcp([ivs[n] + ciphers[n] for n in NAMES]) == geo["all_nine_c1_lcp"]
        assert lcp([ciphers[n] for n in NAMES[:3]]) == 9
        assert lcp([ciphers[n] for n in NAMES[6:]]) == 5
        surviving = []
        for candidate_tag, candidate_alpha, offset in pairs():
            if all(decode(ciphers[n], ivs[n], candidate_alpha, offset)["full"] for n in NAMES):
                surviving.append([candidate_tag, offset])
        same_inventory = [v for t, v in surviving if t == tag]
        assert same_inventory == [true_offset]
        boundaries = [n for n in NAMES if ivs[n][-1] == ciphers[n][0]]
        cases.append({"tag": tag, "seed": seed, "offset": true_offset, "ivs": ivs,
                      "texts": texts, "ciphers": ciphers})
        summaries.append({"tag": tag, "seed": seed, "true_offset": true_offset,
                          "body_characters": sum(lengths.values()), "oracle_events": sum(lengths.values()),
                          "global_valid_pairs": surviving, "same_inventory_recovery": "EXACT",
                          "header_body_boundary_repeats": boundaries})
    payload = json.dumps(cases, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    with (GEN / "PUBLIC_CONTROLS.json.gz").open("xb") as f:
        f.write(gzip.compress(payload, mtime=0))
    receipt = {"status": "PASS", "time_utc": now(), "source": source, "rfc6229": reference,
               "rank_update_oracles": 82, "cases": summaries,
               "blind_fitted_key_gate_credit": 0,
               "interpretation": "Public known-rule controls; actual header equality geometry, alphabet-coverage suffixes"}
    write_json(OUT / "CONTROL.json", receipt)
    print(json.dumps(receipt, ensure_ascii=False))


def actual():
    source = snapshot()
    control = load_json(OUT / "CONTROL.json")
    assert control["status"] == "PASS" and len(control["cases"]) == 4
    data = corpus()
    rows, full = [], []
    for tag, alphabet, offset in pairs():
        readings = {}
        for name in NAMES:
            result = decode(data[name][16:], data[name][1:16], alphabet, offset)
            readings[name] = result
            if not result["full"]:
                break
        record = {"alphabet": tag, "offset": offset, "readings": readings,
                  "all_nine_full": len(readings) == 9 and all(r["full"] for r in readings.values())}
        rows.append(record)
        if record["all_nine_full"]:
            full.append(record)
    assert len(rows) == 210
    with (GEN / "ACTUAL_READINGS.json.gz").open("xb") as f:
        f.write(gzip.compress(json.dumps(rows, ensure_ascii=False, separators=(",", ":")).encode("utf-8"), mtime=0))
    summaries = {}
    for tag in ALPHABETS:
        part = [r for r in rows if r["alphabet"] == tag]
        e1 = [r["readings"]["east1"] for r in part]
        summaries[tag] = {"offsets": len(part), "full_e1": sum(r["full"] for r in e1),
                          "longest_e1_prefix": max(len(r["prefix"]) for r in e1),
                          "first_invalid_c_indices": sorted({r["stop_c_index"] for r in e1 if not r["full"]})}
    result = {"status": "NOTHING" if not full else "READ_COMPLETE_OUTPUTS_BEFORE_VERDICT",
              "time_utc": now(), "source": source, "canonical_sha256": CANON_SHA,
              "model_pairs": len(rows), "inventories": ALPHABETS, "by_inventory": summaries,
              "full_all_nine_pairs": len(full), "complete_outputs": full,
              "scope": "Exactly c1..15 numeric mod83 KSA IV, identity, no PRGA, c16 body, held-head tail-faro, one nonwrapped contiguous rank offset"}
    write_json(OUT / "RESULT.json", result)
    print(json.dumps(result, ensure_ascii=False))


def manifest():
    source = snapshot()
    paths = [GEN / "EXECUTED_SOURCE.py", GEN / "PUBLIC_CONTROLS.json.gz", GEN / "ACTUAL_READINGS.json.gz"]
    files = [{"path": str(p.relative_to(ROOT)).replace("\\", "/"), "bytes": p.stat().st_size,
              "sha256": digest(p.read_bytes())} for p in paths]
    write_json(OUT / "MANIFEST.json", {"time_utc": now(), "source": source, "files": files,
               "dependencies": "Python3 standard library", "seeds": list(range(99300, 99304)),
               "reproduction": ["Use a fresh output directory by changing OUT; preserve the historical receipts.",
                                "python scripts/tier1_header_iv_ksa.py geometry",
                                "python scripts/tier1_header_iv_ksa.py controls",
                                "python scripts/tier1_header_iv_ksa.py actual",
                                "python scripts/tier1_header_iv_ksa.py manifest"]})
    print(json.dumps({"manifest_files": len(files), "source": source}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("geometry", "controls", "actual", "manifest"))
    args = parser.parse_args()
    {"geometry": geometry, "controls": controls, "actual": actual, "manifest": manifest}[args.stage]()

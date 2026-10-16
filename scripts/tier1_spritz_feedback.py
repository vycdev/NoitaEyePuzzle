"""115: one literal Spritz83 plaintext-feedback/nonzero-gap adaptation."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from math import gcd, isqrt
from pathlib import Path
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/tier1_spritz_feedback_20261016"
ALPHABETS = {
    "EN27": "ABCDEFGHIJKLMNOPQRSTUVWXYZ ",
    "FI30": "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ",
    "EN31": "ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?",
    "FI34": "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ .,!?",
}
WORDS = ("LUMIKKI", "KOLMISILMÄ", "NOITA", "SAMPO", "KALEVALA",
         "VÄINÄMÖINEN", "ILMARINEN", "LOUHI")
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
INPUT = "data/derived/messages.json"
INPUT_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
DEADLINE = datetime(2026, 10, 16, 20, 15, tzinfo=timezone.utc)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def pin(p):
    b = p.read_bytes()
    return {"path": p.relative_to(ROOT).as_posix(), "bytes": len(b), "sha256": digest(b)}


def write(p, value):
    if p.exists():
        raise FileExistsError(f"Preserve existing artifact: {p}")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


class Spritz:
    def __init__(self, n):
        assert n > 2
        self.n, self.d = n, isqrt(n - 1) + 1
        self.i = self.j = self.k = self.z = self.a = 0
        self.w = 1
        self.s = list(range(n))

    def state(self):
        return (self.n, self.i, self.j, self.k, self.z, self.w, self.a, tuple(self.s))

    def update(self):
        n, s = self.n, self.s
        self.i = (self.i + self.w) % n
        self.j = (self.k + s[(self.j + s[self.i]) % n]) % n
        self.k = (self.i + self.k + s[self.j]) % n
        s[self.i], s[self.j] = s[self.j], s[self.i]

    def whip(self, count):
        for _ in range(count):
            self.update()
        # Advance ONCE after all Updates, Figure2 and section3.2 prose.
        self.w = (self.w + 1) % self.n
        while gcd(self.w, self.n) != 1:
            self.w = (self.w + 1) % self.n

    def crush(self):
        for v in range(self.n // 2):
            q = self.n - 1 - v
            if self.s[v] > self.s[q]:
                self.s[v], self.s[q] = self.s[q], self.s[v]

    def shuffle(self):
        self.whip(2 * self.n)
        self.crush()
        self.whip(2 * self.n)
        self.crush()
        self.whip(2 * self.n)
        self.a = 0

    def nibble(self, x):
        assert 0 <= x < self.d
        if self.a == self.n // 2:
            self.shuffle()
        q = self.n // 2 + x
        self.s[self.a], self.s[q] = self.s[q], self.s[self.a]
        self.a += 1

    def absorb_byte(self, b):
        assert 0 <= b < self.n
        self.nibble(b % self.d)
        self.nibble(b // self.d)

    def absorb(self, values):
        for b in values:
            self.absorb_byte(b)

    def stop(self):
        if self.a == self.n // 2:
            self.shuffle()
        self.a += 1

    def drip(self):
        if self.a:
            self.shuffle()
        self.update()
        n, s = self.n, self.s
        self.z = s[(self.j + s[(self.i + s[(self.z + self.k) % n]) % n]) % n]
        return self.z


# Immutable-state oracle for generic-N operations; no production method calls.
def reference(t, operation, value=None):
    n, i, j, k, z, w, a, cards = t
    s = list(cards)
    if operation == "update":
        ni = (i + w) % n
        nj = (k + cards[(j + cards[ni]) % n]) % n
        nk = (ni + k + cards[nj]) % n
        s[ni], s[nj] = cards[nj], cards[ni]
        return (n, ni, nj, nk, z, w, a, tuple(s))
    if operation == "whip":
        for _ in range(value):
            t = reference(t, "update")
        n, i, j, k, z, w, a, cards = t
        for candidate in range(w + 1, w + n + 1):
            if gcd(candidate, n) == 1:
                return (n, i, j, k, z, candidate % n, a, cards)
        raise AssertionError("no next unit")
    if operation == "crush":
        for left in range(n // 2):
            right = n - 1 - left
            s[left], s[right] = sorted((cards[left], cards[right]))
        return (n, i, j, k, z, w, a, tuple(s))
    if operation == "shuffle":
        for op, v in (("whip", 2*n), ("crush", None), ("whip", 2*n),
                      ("crush", None), ("whip", 2*n)):
            t = reference(t, op, v)
        n, i, j, k, z, w, _, cards = t
        return (n, i, j, k, z, w, 0, cards)
    if operation in ("nibble", "stop"):
        if a == n // 2:
            t = reference(t, "shuffle")
            n, i, j, k, z, w, a, cards = t
            s = list(cards)
        if operation == "nibble":
            target = n // 2 + value
            s[a], s[target] = cards[target], cards[a]
        return (n, i, j, k, z, w, a + 1, tuple(s))
    if operation == "byte":
        d = isqrt(n - 1) + 1
        return reference(reference(t, "nibble", value % d), "nibble", value // d)
    if operation == "drip":
        if a:
            t = reference(t, "shuffle")
        t = reference(t, "update")
        n, i, j, k, z, w, a, cards = t
        first = cards[(z + k) % n]
        second = cards[(i + first) % n]
        nz = cards[(j + second) % n]
        return (n, i, j, k, nz, w, a, cards)
    raise ValueError(operation)


def setup(word):
    assert unicodedata.normalize("NFC", word).upper() == word
    s = Spritz(83)
    s.absorb(ord(ch) % 83 for ch in word)
    s.stop()
    return s


def primer(word, first_p, first_c):
    z = setup(word).drip() % 82
    return (first_c - 1 - ((first_p + z) % 82)) % 83


def encode_ids(ids, s, h):
    out = []
    for p in ids:
        z = s.drip() % 82
        h = (h + 1 + ((p + z) % 82)) % 83
        out.append(h)
        s.absorb_byte(p)
    return out, h


def decode(cipher, alphabet, word, h):
    s = setup(word)
    out = []
    for index, c in enumerate(cipher):
        z = s.drip() % 82
        delta = (c - h) % 83
        if not delta:
            return "".join(out), index, "ZERO_GAP"
        p = (delta - 1 - z) % 82
        if p >= len(alphabet):
            return "".join(out), index, "OUTSIDE_PLAINTEXT_INVENTORY"
        out.append(alphabet[p])
        s.absorb_byte(p)
        h = c
    return "".join(out), None, None


def controls():
    kats = (("ABC", "779a8e01f9e9cbc0", "028fa2b48b934a18"),
            ("spam", "f0609a1df143cebf", "acbba0813f300d3a"),
            ("arcfour", "1afa8b5ee337dbc7", "ff8cf268094c87b9"))
    for key, stream, hash_prefix in kats:
        s = Spritz(256)
        s.absorb(key.encode("ascii"))
        assert bytes(s.drip() for _ in range(8)).hex() == stream
        s = Spritz(256)
        s.absorb(key.encode("ascii"))
        s.stop()
        s.absorb_byte(32)
        assert bytes(s.drip() for _ in range(8)).hex() == hash_prefix
    s = Spritz(83)
    t, oracle_checks = s.state(), 0
    ops = [("byte", b) for b in range(83)] + [("stop", None)]
    for v in range(96):
        ops.extend((("drip", None), ("byte", v % 34)))
    for op, v in ops:
        if op == "byte": s.absorb_byte(v)
        elif op == "stop": s.stop()
        else: s.drip()
        t = reference(t, op, v)
        assert s.state() == t
        assert sorted(s.s) == list(range(83)) and gcd(s.w, 83) == 1
        oracle_checks += 1
    packets, events, carried = [], 0, 0
    for case, (aid, alphabet) in enumerate(ALPHABETS.items()):
        word, h = WORDS[case], (7, 19, 41, 77)[case]
        root = "SE" if aid.startswith("FI") else "TH"
        g1 = (root + "ESE LETTERS CARRY A COMMON OPENING WITH A MESSAGE ")[:24]
        g2 = (root + "ANOTHER GROUP SHARES THIS OPENING ")[:20]
        body = ("NAMA SANAT OVAT TESTIA VARTEN JA VIESTI JATKUU TASSA ÄÄNI ÖIN Å "
                if aid.startswith("FI") else
                "THESE WORDS ARE A PUBLIC TEST AND THE REST OF THIS MESSAGE IS KNOWN ")
        if len(alphabet) in (31, 34):
            body += "YES, IT WORKS. WHY? GOOD! "
        texts, ciphers = {}, {}
        for m, (name, length) in enumerate(zip(NAMES, LENGTHS)):
            if m in (0, 1, 2): prefix = g1
            elif m in (6, 7, 8): prefix = g2
            else: prefix = root
            tail = chr(65 + m) + (body[m:] + body[:m]) * 4
            text = (prefix + tail)[:length]
            assert len(text) == length and set(text) <= set(alphabet)
            ids = [alphabet.index(ch) for ch in text]
            cipher, _ = encode_ids(ids, setup(word), h)
            assert all(a != b for a, b in zip([h] + cipher, cipher))
            derived = primer(word, ids[0], cipher[0])
            assert derived == h
            recovered, failure, _ = decode(cipher, alphabet, word, derived)
            assert recovered == text and failure is None
            carry_state = setup(word)
            prefix_cipher, hp = encode_ids(ids[:15], carry_state, h)
            body_cipher, _ = encode_ids(ids[15:], carry_state, hp)
            assert prefix_cipher + body_cipher == cipher
            texts[name], ciphers[name] = text, cipher
            events += len(cipher)
            carried += 1
        assert len({tuple(c[:2]) for c in ciphers.values()}) == 1
        assert len({c[2] for c in ciphers.values()}) > 1
        for indices, length in (((0, 1, 2), 24), ((6, 7, 8), 20)):
            arrays = [ciphers[NAMES[m]] for m in indices]
            assert len({tuple(c[:length]) for c in arrays}) == 1
            assert len({c[length] for c in arrays}) == 3
        assert len({tuple(c[:15]) for c in ciphers.values()}) == 5
        packets.append({"alphabet": aid, "word": word, "primer": h,
                        "texts": texts, "ciphertexts": ciphers})
    write(OUT / "generated/PUBLIC_CONTROLS.json", packets)
    write(OUT / "CONTROL.json", {
        "status": "PASS", "published_N256_stream_prefixes": 3,
        "published_N256_hash_prefixes": 3, "published_bytes": 48,
        "N83_immutable_oracle_state_comparisons": oracle_checks,
        "known_key_cases": 4, "given_key_events": events,
        "exact_full_messages": 36, "exact_carried_bodies": carried,
        "geometry": "allnine common2; G1=24/G2=20; five15-symbol headers",
        "blind_fitted_key_recovery_credit": False,
        "source": pin(Path(__file__)),
        "public_packet": pin(OUT / "generated/PUBLIC_CONTROLS.json"),
    })


def actual():
    control = json.loads((OUT / "CONTROL.json").read_text(encoding="utf-8"))
    assert control["status"] == "PASS"
    assert pin(Path(__file__)) == control["source"]
    assert datetime.now(timezone.utc) < DEADLINE
    source = ROOT / INPUT
    b = source.read_bytes()
    assert len(b) == 834847 and digest(b) == INPUT_SHA
    data = json.loads(b)["messages"]
    cipher = {name: data[name]["values"][1:] for name in NAMES}
    assert tuple(map(len, cipher.values())) == LENGTHS
    write(OUT / "ACTUAL_STARTED.json", {
        "utc": datetime.now(timezone.utc).isoformat(),
        "source": control["source"], "input": {"path": INPUT, "sha256": INPUT_SHA},
        "controls_passed_before_input": True,
    })
    trials, counts, groups = [], Counter(), defaultdict(list)
    full_keys, perword = [], Counter()
    for word in WORDS:
        for aid, alphabet in ALPHABETS.items():
            for first in range(len(alphabet)):
                h = primer(word, first, cipher["east1"][0])
                key_id = f"S{len(trials)+1:04d}"
                text, failure, reason = decode(cipher["east1"], alphabet, word, h)
                assert text and text[0] == alphabet[first]
                replay, _ = encode_ids([alphabet.index(ch) for ch in text], setup(word), h)
                assert replay == cipher["east1"][:len(text)]
                row = {"key_id": key_id, "word": word, "alphabet": aid, "primer": h,
                       "first_plaintext": alphabet[first], "east1_valid_prefix": text,
                       "first_invalid_c_index": None if failure is None else failure + 1,
                       "reason": reason, "prefix_reencryption": True}
                if failure is None:
                    full_keys.append(key_id)
                    row["allnine"] = {}
                    for name in NAMES:
                        full, fail, why = decode(cipher[name], alphabet, word, h)
                        reen, _ = encode_ids([alphabet.index(ch) for ch in full], setup(word), h)
                        assert reen == cipher[name][:len(full)]
                        row["allnine"][name] = {"text": full, "invalid_c_index":
                                               None if fail is None else fail + 1, "reason": why}
                trials.append(row)
                counts["FULL_E1" if failure is None else str(failure + 1)] += 1
                perword[word] += 1
                groups[text].append(key_id)
    write(OUT / "generated/TRIALS.json", trials)
    reading = []
    for no, (text, aliases) in enumerate(groups.items(), 1):
        reading.append(f"R{no:04d} keys={','.join(aliases)} text={json.dumps(text, ensure_ascii=False)}")
    reading_path = OUT / "generated/READINGS.txt"
    reading_path.write_text("\n".join(reading) + "\n", encoding="utf-8")
    write(OUT / "RESULT.json", {
        "status": "UNREVIEWED TEXT" if full_keys else "NOTHING for exact literal model",
        "complete_semantic_keys": len(trials), "per_literal_word": dict(perword),
        "failure_c_index_histogram": dict(counts), "complete_E1_keys": full_keys,
        "longest_valid_E1_prefix": max(len(r["east1_valid_prefix"]) for r in trials),
        "retained_E1_prefix_characters": sum(len(r["east1_valid_prefix"]) for r in trials),
        "distinct_E1_reading_strings": len(groups),
        "distinct_E1_reading_characters": sum(map(len, groups)),
        "new_actual_batches": 1, "other_messages_decoded_only_for_full_E1": True,
        "scope": "8 words, 4 small alphabets, primer from first letter; fixed Spritz83/plaintext-feedback/gap/frame",
        "no_generic_isomorph_mod101_or_security_claim": True,
        "no_fitted_recovery_credit": True,
    })


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("controls", "actual"))
    mode = parser.parse_args().mode
    assert datetime.now(timezone.utc) < DEADLINE, "local research cap reached"
    snapshot = OUT / f"generated/EXECUTED_SOURCE_{mode}.py"
    snapshot.parent.mkdir(parents=True, exist_ok=True)
    if snapshot.exists(): raise FileExistsError(snapshot)
    snapshot.write_bytes(Path(__file__).read_bytes())
    if mode == "controls": controls()
    else: actual()
    artifacts = [p for p in (OUT / "generated/PUBLIC_CONTROLS.json",
                             OUT / "generated/TRIALS.json", OUT / "generated/READINGS.txt",
                             OUT / "generated/EXECUTED_SOURCE_controls.py", snapshot) if p.is_file()]
    if mode == "actual":
        write(OUT / "MANIFEST.json", {
            "script": pin(Path(__file__)), "generated": [pin(p) for p in dict.fromkeys(artifacts)],
            "regenerate_in_fresh_output_location": ["python scripts/tier1_spritz_feedback.py controls",
                                                      "python scripts/tier1_spritz_feedback.py actual"],
            "dependencies": "Python standard library only", "random_seeds": None,
            "primary_source": "https://people.csail.mit.edu/rivest/pubs/RS14.pdf",
            "source_sections": "Figure2, section3.2, AppendixE; PDF viewed through web, not locally byte-pinned",
        })
    print((OUT / ("CONTROL.json" if mode == "controls" else "RESULT.json")).read_text(encoding="utf-8"))


if __name__ == "__main__": main()

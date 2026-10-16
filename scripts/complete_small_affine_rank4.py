"""116: exact finite nonlinear completion, with public algebra controls."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random

P = 83
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/small_affine_rank4_completion_20261016"
ALPHABETS = {
    "EN27": "ABCDEFGHIJKLMNOPQRSTUVWXYZ ", "FI30": "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ",
    "EN31": "ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?", "FI34": "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ .,!?",
}
CRIB = "TONTTU"
CRIB_IDS = [19, 14, 13, 19, 19, 20]


def inv(x):
    if x % P == 0: raise ZeroDivisionError("zero field denominator")
    return pow(x, -1, P)


def roots(coefficients):
    c, b, a = (x % P for x in coefficients)
    if a == 0:
        if b: return {(-c * inv(b)) % P}
        return set(range(P)) if c == 0 else set()
    d = (b*b - 4*a*c) % P
    s = pow(d, (P+1)//4, P)
    if s*s % P != d: return set()
    return {((-b+s)*inv(2*a)) % P, ((-b-s)*inv(2*a)) % P}


def linear_system(rows):
    a = [[x % P for x in row] for row in rows]
    pivots, at = [], 0
    for col in range(5):
        choice = next((j for j in range(at, len(a)) if a[j][col]), None)
        if choice is None: continue
        a[at], a[choice] = a[choice], a[at]
        scalar = inv(a[at][col])
        a[at] = [x * scalar % P for x in a[at]]
        for j in range(len(a)):
            if j != at:
                scale = a[j][col]
                a[j] = [(x - scale*y) % P for x, y in zip(a[j], a[at])]
        pivots.append(col)
        at += 1
        if at == len(a): break
    inconsistent = any(not any(row[:5]) and row[5] for row in a)
    if inconsistent or len(pivots) != 4:
        return {"rank": len(pivots), "inconsistent": inconsistent, "rref": a}
    free = next(i for i in range(5) if i not in pivots)
    base, direction = [0]*5, [0]*5
    direction[free] = 1
    for j, pivot in enumerate(pivots):
        base[pivot] = a[j][5]
        direction[pivot] = -a[j][free] % P
    return {"rank": 4, "inconsistent": False, "base": base,
            "direction": direction, "free_column": free, "rref": a}


def lift_roots(base, direction):
    r, v, q, w, z = base
    nr, nv, nq, nw, nz = direction
    f = [(w-r*q) % P, (nw-r*nq-nr*q) % P, -nr*nq % P]
    g = [(z-v*q) % P, (nz-v*nq-nv*q) % P, -nv*nq % P]
    ts = sorted(roots(f) & roots(g))
    candidates = [[(x+t*y) % P for x, y in zip(base, direction)] for t in ts]
    assert all(w == r*q % P and z == v*q % P for r, v, q, w, z in candidates)
    return {"f": f, "g": g, "t": ts, "lifted_candidates": candidates}


def crib_rows(ids, cipher):
    assert len(ids) == len(cipher) and len(ids) >= 3
    differences = [(b-a) % P for a, b in zip(cipher, cipher[1:])]
    if not all(differences): raise ValueError("zero text gap")
    rows = []
    for at in range(1, len(differences)):
        ratio = differences[at] * inv(differences[at-1]) % P
        prev, current = ids[at], ids[at+1]
        rows.append([prev*current % P, current, -ratio % P, prev, 1, ratio*prev % P])
    return rows


def complete(lifted, first_cipher, first_ids, size):
    r, v, q, w, z = lifted
    if r == 0: return None, "R_ZERO"
    if any((r*p+v) % P == 0 for p in range(size)):
        return None, "INVALID_GAIN"
    if any((p+q) % P == 0 for p in range(size)):
        return None, "INVALID_CUT_ROOT"
    delta = (first_cipher[1]-first_cipher[0]) % P
    denominator = ((r*first_ids[0]+v)*(first_ids[1]+q)) % P
    if delta == 0 or denominator == 0: return None, "ZERO_DENOMINATOR_OR_GAP"
    s = delta * inv(denominator) % P
    u = s*q % P
    rho = (first_cipher[0]-s*first_ids[0]-u) % P
    if s == 0: return None, "S_ZERO"
    return [rho, r, v, s, u], None


def encode(ids, key, physical=False):
    rho, r, v, s, u = key
    a, c = 1, rho
    deck = [(i+rho) % P for i in range(P)]
    cipher = []
    for p in ids:
        gain, cut = (r*p+v) % P, (s*p+u) % P
        assert gain and cut
        old_a, old_c = a, c
        a, c = a*gain % P, (c+a*cut) % P
        if physical:
            deck = [deck[(gain*i+cut) % P] for i in range(P)]
            assert deck == [(a*i+c) % P for i in range(P)]
            assert deck[0] == c and c != old_c
        cipher.append(c)
    return cipher


def decode(cipher, key, alphabet):
    rho, r, v, s, u = key
    a, c = 1, rho
    text = []
    for index, observed in enumerate(cipher):
        p = (((observed-c) * inv(a)-u)*inv(s)) % P
        if p >= len(alphabet): return "".join(text), index
        text.append(alphabet[p])
        gain = (r*p+v) % P
        assert gain and (s*p+u) % P
        a, c = a*gain % P, observed
    return "".join(text), None


def digest(b): return hashlib.sha256(b).hexdigest()


def pin(path):
    b = path.read_bytes()
    return {"path": path.relative_to(ROOT).as_posix(), "bytes": len(b), "sha256": digest(b)}


def write(path, value):
    if path.exists(): raise FileExistsError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


def controls():
    rng = random.Random(116061)
    polynomials = [[0,0,0], [1,0,0], [2,1,0], [0,0,1], [1,2,1], [1,0,1]]
    polynomials += [[rng.randrange(P) for _ in range(3)] for _ in range(2000)]
    for c, b, a in polynomials:
        expected = {t for t in range(P) if (c+b*t+a*t*t) % P == 0}
        assert roots([c,b,a]) == expected
    for _ in range(2000):
        base = [rng.randrange(P) for _ in range(5)]
        direction = [rng.randrange(P) for _ in range(5)]
        result = lift_roots(base, direction)
        expected = []
        for t in range(P):
            r,v,q,w,z = [(x+t*y) % P for x,y in zip(base,direction)]
            if w == r*q % P and z == v*q % P: expected.append(t)
        assert result["t"] == expected
    # Zero/constant/linear identities and inseparable double root of a lift.
    special_lines = [([1,1,1,1,1],[0,0,0,0,0]),
                     ([1,1,1,2,1],[0,0,0,0,0]),
                     ([1,1,1,1,1],[0,0,0,1,0]),
                     ([0,0,0,0,0],[1,1,1,0,0])]
    for base,direction in special_lines:
        result = lift_roots(base,direction)
        expected = []
        for t in range(P):
            r,v,q,w,z = [(x+t*y) % P for x,y in zip(base,direction)]
            if w == r*q % P and z == v*q % P: expected.append(t)
        assert result["t"] == expected
    keys = ([9,7,36,11,4], [27,13,60,19,8], [42,23,3,31,29], [68,37,23,43,61])
    cases, events = [], 0
    for (aid,alphabet), key in zip(ALPHABETS.items(), keys):
        assert [alphabet.index(ch) for ch in CRIB] == CRIB_IDS
        assert all((key[1]*p+key[2]) % P and (key[3]*p+key[4]) % P for p in range(len(alphabet)))
        cipher = encode(CRIB_IDS,key,physical=True)
        system = linear_system(crib_rows(CRIB_IDS,cipher))
        assert system["rank"] == 4 and not system["inconsistent"]
        result = lift_roots(system["base"],system["direction"])
        derived = []
        for lifted in result["lifted_candidates"]:
            candidate, reason = complete(lifted,cipher[:2],CRIB_IDS[:2],len(alphabet))
            if candidate is not None:
                assert encode(CRIB_IDS,candidate) == cipher
                derived.append(candidate)
        assert list(key) in derived
        body = "TAMA ON JULKINEN TESTI VIESTIN LOPPU ON TUNNETTU " if aid.startswith("FI") else "THIS IS A PUBLIC TEST THE REST OF THE MESSAGE IS KNOWN "
        texts, ciphers = [], []
        for m,length in enumerate((98,102,117,101,136,123,118,119,113)):
            text = (CRIB + chr(65+m) + body*4)[:length]
            ids = [alphabet.index(ch) for ch in text]
            ct = encode(ids,key,physical=True)
            recovered, fail = decode(ct,key,alphabet)
            assert recovered == text and fail is None
            assert encode([alphabet.index(ch) for ch in recovered],key) == ct
            texts.append(text); ciphers.append(ct); events += length
        cases.append({"alphabet":aid,"key":key,"rank":4,"line":system,
                      "lift_roots":result,"admissible_complete_keys":derived,
                      "texts":texts,"ciphertexts":ciphers})
    # Explicit invalid gain/cut/r/nonzero-denominator guards.
    assert complete([0,1,1,0,1],[1,2],[0,1],27)[1] == "R_ZERO"
    assert complete([1,0,1,1,0],[1,2],[0,1],27)[1] == "INVALID_GAIN"
    assert complete([1,50,0,0,0],[1,2],[0,1],27)[1] == "INVALID_CUT_ROOT"
    write(OUT/"generated/PUBLIC_CONTROLS.json",cases)
    write(OUT/"CONTROL.json",{
        "status":"PASS","polynomial_oracles":len(polynomials),
        "random_line_oracles":2000,"special_line_oracles":len(special_lines),
        "field_values_per_oracle":83,"known_rank4_key_cases":4,
        "true_complete_keys_retained":4,"given_key_full_messages":36,
        "literal_deck_event_oracles":events+24,
        "alternative_admissible_key_counts":[len(x["admissible_complete_keys"])-1 for x in cases],
        "blind_fitted_key_recovery_credit":False,
        "source":pin(Path(__file__)),"public_packet":pin(OUT/"generated/PUBLIC_CONTROLS.json")})


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("mode",choices=("controls",))
    parser.parse_args()
    assert datetime.now(timezone.utc)<datetime(2026,10,16,20,20,tzinfo=timezone.utc)
    target=OUT/"generated/EXECUTED_SOURCE_controls.py"
    target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists(): raise FileExistsError(target)
    target.write_bytes(Path(__file__).read_bytes())
    controls()
    print((OUT/"CONTROL.json").read_text(encoding="utf-8"))


if __name__=="__main__": main()

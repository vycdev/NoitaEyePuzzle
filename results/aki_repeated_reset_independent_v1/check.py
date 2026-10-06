"""Independent equality-only window matcher and synthetic Aki-shaped control."""
from __future__ import annotations
import hashlib, json, random, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = 20261006
BODY_LENGTHS = [115, 115, 114, 114, 114, 114, 114, 114]
ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ"  # 25 symbols

def compatible(ids, chars):
    if len(ids) != len(chars):
        return False
    seen = {}
    for identity, char in zip(ids, chars):
        if identity in seen and seen[identity] != char:
            return False
        seen[identity] = char
    return True

def direct_pair_oracle(ids, chars):
    if len(ids) != len(chars):
        return False
    return all(ids[i] != ids[j] or chars[i] == chars[j]
               for i in range(len(ids)) for j in range(i))

def starts(ids, source):
    width = len(ids)
    return [i for i in range(len(source) - width + 1)
            if compatible(ids, source[i:i + width])]

# Independent transcription of the five new-position <- old-position maps.
def permutation_tables():
    rows = []
    p = list(range(25)); p[9], p[2], p[11], p[18] = 2, 11, 18, 9; rows.append(tuple(p))
    p = list(range(25))
    for i in range(1, 10): p[15 + i] = i - 1
    for i in range(2, 9): p[i - 1] = 8 + i - 1; p[8 + i - 1] = 16 + i - 1
    p[0], p[8] = 16, 24; rows.append(tuple(p))
    p = list(range(25)); p[0] = 8
    for i in range(2, 10): p[i - 1] = i - 2
    p[9] = 15
    for i in range(11, 17): p[i - 1] = i - 2
    p[16] = 24
    for i in range(18, 26): p[i - 1] = i - 2
    rows.append(tuple(p))
    p = list(range(25))
    for i in range(1, 10): p[i - 1] = 25 - i; p[25 - i] = i - 1
    for i in range(1, 4): p[8 + i] = 16 - i; p[16 - i] = 8 + i
    p[12] = 12; rows.append(tuple(p))
    p = list(range(25))
    for i in range(1, 9): p[i - 1] = i
    p[8] = 0
    for i in range(10, 16): p[i - 1] = i
    p[15] = 9
    for i in range(17, 25): p[i - 1] = i
    p[24] = 16; rows.append(tuple(p))
    assert all(sorted(row) == list(range(25)) for row in rows)
    return rows

def emit_ids(values, phase, perms):
    state = list(range(25)); out = []
    for i, n in enumerate(values):
        for orientation in (n // 25, (n // 5) % 5, n % 5):
            state = [state[j] for j in perms[orientation]]
        out.append(state[18 if (i + phase) % 3 == 1 else 2])
    return out

def run():
    rng = random.Random(SEED)
    perms = permutation_tables()
    assert sum(BODY_LENGTHS) == 914
    bodies = []
    cursor = 0
    for bi, length in enumerate(BODY_LENGTHS):
        vals = [((cursor + j) % 83) for j in range(length)]
        cursor += length
        phase = bi % 3
        ids = emit_ids(vals, phase, perms)
        # Deliberately noninjective reset contents: each adjacent cell pair shares a character.
        key = [ALPHABET[i // 2] for i in range(25)]
        chars = [key[x] for x in ids]
        bodies.append({"values": vals, "phase": phase, "ids": ids, "chars": chars, "key": key})

    # One deterministic public-looking synthetic stream with explicit separators.
    source = "#".join("".join(b["chars"]) for b in bodies)
    offsets = []
    at = 0
    for b in bodies:
        offsets.append(at)
        at += len(b["chars"]) + 1
    assert len(source) == sum(BODY_LENGTHS) + 7
    assert set(v for b in bodies for v in b["values"]) == set(range(83))

    # Exhaustive parity on a bounded randomized menu, including repeated target chars.
    tiny_cases = 0
    for _ in range(400):
        width = rng.randrange(1, 18)
        ids = [rng.randrange(6) for _ in range(width)]
        chars = [rng.choice("ABCD") for _ in range(width)]
        assert compatible(ids, chars) == direct_pair_oracle(ids, chars)
        tiny_cases += 1

    found_by_body = []
    scanned = 0
    started = time.monotonic()
    for b, expected in zip(bodies, offsets):
        candidates = starts(b["ids"], source)
        scanned += len(source) - len(b["ids"]) + 1
        if expected not in candidates:
            raise AssertionError("planted noninjective source window was missed")
        found_by_body.append({"planted_offset": expected, "candidate_count": len(candidates), "planted_found": True})
    elapsed = time.monotonic() - started
    return {
        "status": "PASS_SYNTHETIC_ONLY",
        "seed": SEED,
        "body_lengths": BODY_LENGTHS,
        "input_value_count": sum(BODY_LENGTHS),
        "distinct_input_values": 83,
        "distinct_reset_characters": 13,
        "reset_map_is_noninjective": True,
        "tiny_pair_oracle_cases": tiny_cases,
        "window_starts_checked": scanned,
        "body_windows": found_by_body,
        "elapsed_seconds": elapsed,
        "scope": "Synthetic validation of necessary equality (same register identity implies same character). No corpus, actual input, or saved screen result read."
    }

if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, sort_keys=True, indent=2))

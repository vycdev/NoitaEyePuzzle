"""Exhaust the W060 affine-key menu on one anonymous ciphertext packet."""

from array import array
import json
import math
from pathlib import Path
import resource
import sys
from time import process_time


MODULUS = 83
HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (HEAD + "".join(chr(i) for i in range(32, 127) if chr(i) not in HEAD))[:MODULUS]
GEAR = (7, 6, 7, 5, 6, 7, 6, 8, 6, 10, 5, 6, 5, 7, 6, 5, 9)
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
CPU_LIMIT = 300
MENU_SIZE = len(GEAR) * (MODULUS - 1) * MODULUS


def gear_offsets(phase, length):
    offsets = [0]
    for t in range(length - 1):
        offsets.append((offsets[-1] + GEAR[(phase + t) % len(GEAR)]) % MODULUS)
    return offsets


def likelihood_table(text):
    counts = [0] * MODULUS**3
    totals = [0] * MODULUS**2
    for x, y, z in zip(text, text[1:], text[2:]):
        context = x * MODULUS + y
        counts[context * MODULUS + z] += 1
        totals[context] += 1
    return array("d", (
        math.log((count + 1) / (totals[i // MODULUS] + MODULUS))
        for i, count in enumerate(counts)
    ))


def translated_rows(ciphertext, phase):
    offsets = gear_offsets(phase, max(LENGTHS))
    return [bytes((c - g) % MODULUS for c, g in zip(body, offsets)) for body in ciphertext]


def inverse_chart(inverse, b):
    return bytes((inverse * (c - b)) % MODULUS for c in range(MODULUS)) + bytes(256 - MODULUS)


def best_key(ciphertext, english, finnish, start):
    if tuple(map(len, ciphertext)) != LENGTHS:
        raise ValueError("Bad packet lengths")
    if any(not 0 <= c < MODULUS for body in ciphertext for c in body):
        raise ValueError("Bad ciphertext rank")

    charts = [
        (a, [inverse_chart(pow(a, -1, MODULUS), b) for b in range(MODULUS)])
        for a in range(1, MODULUS)
    ]
    lookup_en = english.__getitem__
    lookup_fi = finnish.__getitem__
    best = -math.inf
    winner = None
    evaluated = 0
    for phase in range(len(GEAR)):
        rows = translated_rows(ciphertext, phase)
        first = b"".join(row[:-2] for row in rows)
        second = b"".join(row[1:-1] for row in rows)
        third = b"".join(row[2:] for row in rows)
        for a, shifts in charts:
            if process_time() - start >= CPU_LIMIT:
                break
            for b, chart in enumerate(shifts):
                trigrams = [x * 6889 + y * 83 + z for x, y, z in zip(
                    first.translate(chart), second.translate(chart), third.translate(chart)
                )]
                score_en = math.fsum(map(lookup_en, trigrams))
                score_fi = math.fsum(map(lookup_fi, trigrams))
                score = max(score_en, score_fi)
                evaluated += 1
                if score > best:
                    best = score
                    winner = (phase, a, b, chart, score_en, score_fi)
        else:
            continue
        break

    if evaluated != MENU_SIZE:
        return {"status": "cap", "evaluated_keys": evaluated}
    phase, a, b, chart, score_en, score_fi = winner
    plaintext = [
        "".join(ALPHABET[c] for c in row.translate(chart))
        for row in translated_rows(ciphertext, phase)
    ]
    return {
        "status": "complete", "key": [phase, a, b], "evaluated_keys": evaluated,
        "trigrams": len(first), "log_likelihoods": {"EN": score_en, "FI": score_fi},
        "plaintext": plaintext,
    }


def read_table(path):
    table = array("d")
    with path.open("rb") as stream:
        table.fromfile(stream, MODULUS**3)
        if stream.read(1):
            raise ValueError("Unexpected trailing table bytes")
    if sys.byteorder != "little":
        table.byteswap()
    return table.tolist()


def main():
    start = process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_LIMIT, CPU_LIMIT + 1))
    packet_path, english_path, finnish_path = map(Path, sys.argv[1:])
    packet = json.loads(packet_path.read_bytes())
    if set(packet) != {"id", "ciphertext"}:
        raise ValueError("Unexpected packet fields")
    result = best_key(packet["ciphertext"], read_table(english_path), read_table(finnish_path), start)
    result.update(id=packet["id"], cpu_seconds=process_time() - start)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()

"""Verify physical framing and test the frozen W088 indicator/couplet menu."""

import hashlib
import json
import random
import time

from autokey import (
    ALPHABET, MASTER_SEED, NAMES, NOTE_PATH, NULL_COUNT, PLANTS, PRIMERS, RESULTS, ROOT, SCRATCH,
    check_shuffle, constrained_shuffle, decrypt, original_menu, pin, plant_controls, read_eye,
    summarize_controls, triage, write,
)
from corpus import triangles

MESSAGES_PATH = ROOT / "data/derived/messages.json"
PREFIX = 24
COUPLET = PRIMERS[1] + PRIMERS[2]
MENU = [(1, kind, primer) for kind, primer in original_menu(PRIMERS)]
MENU += [(start, kind, primer) for start in (0, 1)
         for kind, primer in original_menu((COUPLET,))]


def physical_bodies():
    raw = MESSAGES_PATH.read_bytes()
    panels = json.loads(raw)["messages"]
    physical = {name: [tri["value"] for tri in triangles(panels[name]["rows"])] for name in NAMES}
    for name in NAMES:
        assert physical[name] == panels[name]["values"]
    return raw, physical


def decrypt_by_residue(ciphertext, primer, chart):
    plain = [""] * len(ciphertext)
    for phase, key in enumerate(primer):
        signed_sum = -ALPHABET.index(key)
        sign = 1
        for i in range(phase, len(ciphertext), len(primer)):
            signed_sum += sign * chart.index(ciphertext[i])
            plain[i] = ALPHABET[(sign * signed_sum) % 83]
            sign = -sign
    return "".join(plain)


def independent_forward(plaintext, primer, chart):
    padded = primer + plaintext
    return [chart[(ALPHABET.index(p) + ALPHABET.index(padded[i])) % 83]
            for i, p in enumerate(plaintext)]


def round_trip(full_body, start, primer, chart, ranks):
    ciphertext = full_body[start:]
    plain = decrypt(ciphertext, primer, ranks)
    assert plain == decrypt_by_residue(ciphertext, primer, chart)
    if start:
        assert full_body[:start] == [66]
    assert full_body[:start] + independent_forward(plain, primer, chart) == full_body
    return plain


def decoded(bodies, menu, chart):
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    return [[round_trip(body, start, primer, chart, ranks) for body in bodies]
            for start, _, primer in menu]


def opening_shuffled(bodies, rng):
    prefixes = [body[:PREFIX] for body in bodies]
    tails = [body[PREFIX:] for body in bodies]
    draws = []
    for _ in range(100):
        seed = rng.getrandbits(64)
        shuffled, attempts = constrained_shuffle(tails, seed)
        draws.append({"seed": seed, "attempts": attempts})
        if any(prefix[-1] == tail[0] for prefix, tail in zip(prefixes, shuffled)):
            continue
        packet = [prefix + tail for prefix, tail in zip(prefixes, shuffled)]
        assert check_shuffle(bodies, packet)
        assert [body[:PREFIX] for body in packet] == prefixes
        return packet, draws
    raise RuntimeError("Fixed packet retry budget exceeded")


def main():
    start_time = time.perf_counter()
    protocol = NOTE_PATH.read_bytes().split(b"### Follow-up 1", 1)[1]
    protocol = protocol.split(b"\n### Follow-up ", 1)[0].split(b"\n## Results\n", 1)[0].strip()
    primary = json.loads((SCRATCH / "trial.json").read_bytes())
    old_menu = [(0, kind, primer) for kind, primer in original_menu(PRIMERS)]
    distinct = original_menu((*PRIMERS, COUPLET))
    plant_controls(distinct)
    test_chart = [glyph for glyph in range(125) if glyph % 3 != 1][:83]
    ranks = {glyph: rank for rank, glyph in enumerate(test_chart)}
    for offset, _, primer in MENU:
        for plain in PLANTS:
            frame = [66] * offset + independent_forward(plain, primer, test_chart)
            assert round_trip(frame, offset, primer, test_chart, ranks) == plain

    physical_bytes, physical = physical_bodies()
    csv_bytes, csv_raw, bodies, chart = read_eye()
    assert physical == csv_raw
    # A separate route from the physical eye rows to every primary output and back.
    physical_bodies_list = [physical[name][1:] for name in NAMES]
    assert decoded(physical_bodies_list, old_menu, chart) == primary["eye"]
    eye = decoded(physical_bodies_list, MENU, chart)
    for (offset, _, primer), plaintexts in zip(MENU + old_menu, eye + primary["eye"]):
        for name, plain in zip(NAMES, plaintexts):
            assert physical[name][:1 + offset] + independent_forward(plain, primer, chart) == physical[name]

    rng = random.Random(MASTER_SEED)
    for _ in range(NULL_COUNT):
        rng.getrandbits(64)
    nulls, draws = [], []
    for _ in range(NULL_COUNT):
        packet, packet_draws = opening_shuffled(bodies, rng)
        nulls.append(decoded(packet, MENU, chart))
        draws.append(packet_draws)
    null_tails = [[[text[PREFIX - offset:] for text in texts]
                   for (offset, _, _), texts in zip(MENU, packet)] for packet in nulls]
    controls = summarize_controls(null_tails, [(kind, primer) for _, kind, primer in MENU])

    transcript = write(SCRATCH / "indicator.json", {
        "bodies": NAMES, "menu": MENU, "eye": eye, "nulls": nulls,
    })
    receipt = {
        "command": "python3 -B scripts/work/W088/indicator.py",
        "protocol_sha256": hashlib.sha256(protocol).hexdigest(),
        "inputs": [pin(MESSAGES_PATH, physical_bytes), pin(ROOT / "data/derived/trigrams.csv", csv_bytes)],
        "implementation": pin(ROOT / "scripts/work/W088/indicator.py",
                              (ROOT / "scripts/work/W088/indicator.py").read_bytes()),
        "physical_glyphs": sum(map(len, physical.values())),
        "primary_independent_replays": len(NAMES) * len(old_menu),
        "plant_roundtrips": len(distinct) * len(PLANTS),
        "framed_plant_replays": len(MENU) * len(PLANTS),
        "eye_replays": len(NAMES) * len(MENU),
        "null_replays": len(NAMES) * len(MENU) * NULL_COUNT,
        "menu": MENU,
        "first_master_draw": NULL_COUNT + 1,
        "frozen_prefix": PREFIX,
        "null_packet_attempts": sum(map(len, draws)),
        "shuffle_draws": draws,
        "eye_full_diagnostics": [triage(row) for row in eye],
        "null_reading_selection": controls,
        "transcript": transcript,
        "elapsed_seconds": time.perf_counter() - start_time,
    }
    write(RESULTS / "indicator.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "shuffle_draws"},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

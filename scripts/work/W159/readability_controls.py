"""Generate legal no-double controls whose source words have been shuffled."""

from collections import Counter
from hashlib import sha256
from random import Random
import signal
from time import perf_counter

import replay
from trial import (ALPHABET, BULK, NAMES, NOTE, PLAIN, ROOT, SEED, SHUFFLE_CAP,
                   errors_and_projection, menu)
from rank_transfer import pin, write


PROTOCOL_HEADER = "### Follow-up 5 as fixed before running\n"
SETTINGS = ("SALT/reused/occurrence", "SAMPO/reversed/position", "MAGNUMOPUS/reversed/occurrence",
            "TRUEKNOWLEDGE/reused/position")


def build_control(original, orders, rule, chart, rng):
    words = original.split(" ")
    for attempt in range(1, SHUFFLE_CAP + 1):
        order = words.copy()
        rng.shuffle(order)
        source = " ".join(order)
        if source == original:
            continue
        encoded = replay.grid_encode(replay.tag_stream(source, chart, ALPHABET, rule), orders)
        if any(a == b for a, b in zip(encoded, encoded[1:])):
            continue
        assert Counter(order) == Counter(words) and Counter(source) == Counter(original)
        decoded, conflicts, restored = errors_and_projection(encoded, chart, orders, rule)
        assert not conflicts and decoded == source and restored == encoded
        return decoded, {"attempts": attempt, "length": len(decoded), "words": len(words)}
    raise RuntimeError("No accepted tag-legal no-double control within the frozen cap")


def main():
    signal.alarm(120)
    started = perf_counter()
    note = NOTE.read_text(encoding="utf-8")
    protocol = note.split(PROTOCOL_HEADER, 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0].strip()
    chart = tuple(glyph for glyph in range(125) if glyph % 3 != 1)
    settings = {name: (orders, rule) for name, orders, rule in menu()}
    rng = Random(SEED + 400_000)
    outputs, cases = {}, {}
    for name in SETTINGS:
        orders, rule = settings[name]
        outputs[name], cases[name] = {}, {}
        for panel, original in zip(NAMES, PLAIN):
            text, facts = build_control(original, orders, rule, chart, rng)
            outputs[name][panel] = text
            cases[name][panel] = facts
    target = BULK / "readability_controls.json"
    write(target, outputs)
    script = ROOT / "scripts/work/W159/readability_controls.py"
    write(ROOT / "results/work/W159/readability_controls.json", {
        "protocol_sha256": sha256(protocol.encode("utf-8")).hexdigest(),
        "implementation": pin(script), "outputs": pin(target), "cases": cases,
    })
    print({"packets": len(outputs), "bodies": sum(map(len, outputs.values())),
           "max_attempts": max(row["attempts"] for data in cases.values() for row in data.values()),
           "seconds": round(perf_counter() - started, 6)})
    signal.alarm(0)


if __name__ == "__main__":
    main()

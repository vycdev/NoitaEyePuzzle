"""Trigram-count and opening-preserving controls at width 97."""

from collections import Counter
import json
import random

import cut_model as model
import exact_boundary
import run
import wider


def shuffle_body(digits, rng):
    trigrams = [digits[i:i + 3] for i in range(0, len(digits), 3)]
    prefix, tail = trigrams[:24], trigrams[24:]
    assert all(a != b for a, b in zip(trigrams, trigrams[1:]))
    for attempt in range(1, 257):
        trial = rng.sample(tail, len(tail))
        combined = prefix + trial
        if all(a != b for a, b in zip(combined, combined[1:])):
            new = b"".join(combined)
            assert Counter(combined) == Counter(trigrams)
            assert Counter(new) == Counter(digits)
            assert combined[:24] == trigrams[:24] and new != digits
            return new, attempt
    raise ValueError("fixed shuffle acceptance limit expired")


def main():
    previous = json.loads((run.RESULTS / "WIDTH96_CERTIFICATE.json").read_text())
    eye = json.loads((run.RESULTS / "EYE.json").read_text())
    bodies, hashes = run.load_eyes()
    assert hashes == eye["input_sha256"]
    budget = model.Budget(1200 - previous["seconds_cpu_combined"])
    rows = []
    for case in range(12):
        seed = 106200 + case
        rng = random.Random(seed)
        shuffled, attempts = [], []
        for digits in bodies:
            control, draws = shuffle_body(digits, rng)
            shuffled.append(control)
            attempts.append(draws)
        segment = wider.SharedLimit(budget, 12)
        try:
            row = exact_boundary.inspect_width(shuffled, 97, segment)
        except model.Capped:
            row = {"width": 97, "status": "unknown", "witness": None}
        rows.append({"seed": seed, "shuffle_draws": attempts, **row})
        print(seed, row["status"], flush=True)
    run.save(run.RESULTS / "THRESHOLD_CONTROLS.json", {
        "width": 97,
        "per_packet_cpu_seconds": 12,
        "rows": rows,
        "seconds_cpu_followup": budget.elapsed(),
        "seconds_cpu_combined": previous["seconds_cpu_combined"] + budget.elapsed(),
    })


if __name__ == "__main__":
    main()

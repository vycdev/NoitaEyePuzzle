"""Verify the shortest two-body contradiction without decoding or testing taps."""

import json

from one_shot import FROZEN, FROZEN_SHA256, OUT, RECEIPT, stamp, utc


def main():
    frozen_bytes = FROZEN.read_bytes()
    assert stamp(frozen_bytes)["sha256"] == FROZEN_SHA256
    frozen = json.loads(frozen_bytes)
    receipt_bytes = RECEIPT.read_bytes()
    receipt = json.loads(receipt_bytes)
    assert receipt["status"] == "complete" and receipt["independent_census_agrees"]
    assert not any(receipt["legal_cells"].values())
    proof = receipt["prefix_certificate"]
    finnish = proof["languages"]["FI"]
    width = finnish["joint_first_empty"]
    pair = finnish["smallest_body_subsets_at_first_empty"][0]
    assert len(pair) == 2 and width > 1
    left, right = (proof["arithmetic_prefixes"][name][:width] for name in pair)
    assert len(left) == len(right) == width
    assert left[:-1] == right[:-1] and left[-1] != right[-1]

    modulus = 83
    difference = (left[-1] - right[-1]) % modulus
    circular_distance = min(difference, modulus - difference)
    palettes = {}
    for language, palette in frozen["palettes"].items():
        differences = {(a - b) % modulus for a in palette for b in palette}
        span = max(palette) - min(palette)
        assert difference not in differences and circular_distance > span
        palettes[language] = {
            "palette_size": len(palette), "interval_span": span,
            "difference_residue_count": len(differences), "difference_permitted": False,
        }
    report = {
        "checked_utc": utc(), "source_receipt": stamp(receipt_bytes),
        "bodies": pair, "arithmetic_prefix_length": width, "shared_prefix": left[:-1],
        "differing_ranks": [left[-1], right[-1]], "difference_mod_83": difference,
        "circular_distance": circular_distance, "palettes": palettes,
    }
    with (OUT / "opening_proof.json").open("x", encoding="utf-8") as stream:
        json.dump(report, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()

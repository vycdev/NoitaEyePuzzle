"""Bound the capped English development slot from its completed longer neighbor."""

import itertools
from decimal import Decimal, ROUND_CEILING, localcontext

from clock import OUT, frame, gear, gear_audit

SOURCE = OUT / "source_risk_EN_development.json"


def tiny_shortening():
    witnesses = 0
    for word in itertools.product(range(3), repeat=5):
        for offset in (1, 2):
            ciphers = [(rank + (t % 2) + (offset if t % 4 >= 2 else 0)) % 3
                       for t, rank in enumerate(word)]
            full = [2, *ciphers]
            if any(a == b for a, b in zip(full, full[1:])):
                continue
            assert all(a != b for a, b in zip(full[:4], full[1:4]))
            witnesses += 1
    return witnesses


def main():
    report = gear.read(SOURCE)
    measured = {row["length"]: row for row in report["slot_results"]}
    assert report["status"] == "cpu-cap" and set(frame.PAYLOAD) - set(measured) == {97}
    shorter = frame.PAYLOAD[0]
    longer = min(measured)
    assert (shorter, longer) == (97, 100)
    edition = gear_audit.independent_books()["EN"]
    raw = sum(len(edition[rune]) - shorter + 1 for rune in gear.CALIBRATION)
    strict_floor = measured[longer]["min"]
    evidence = {}
    with localcontext() as ctx:
        ctx.prec, ctx.rounding = 40, ROUND_CEILING
        for stage, history in (("first", ()), ("second", frame.PAYLOAD)):
            max_overlap = sum(shorter + previous - 1 for previous in history)
            surviving = strict_floor - max_overlap
            assert surviving > 0
            raw_cap = (Decimal(max_overlap) / raw) ** 10000 * frame.SOURCE_DRAWS
            slot_upper = ((Decimal(raw - surviving) / raw) ** frame.SOURCE_DRAWS + raw_cap)
            packet = {
                metric: str(min(Decimal(1), slot_upper + sum(
                    Decimal(row["bounds"][stage][metric]) for row in measured.values()
                )))
                for metric in ("worst_key", "uniform_key_mean")
            }
            evidence[stage] = {
                "minimum_legal_uncounted_slot_lower": surviving, "raw_overlap_upper": max_overlap,
                "uncounted_slot_cap_upper": str(slot_upper), "packet_cap_upper": packet,
            }
    gear.write(OUT / "source_dominance.json", {
        "checked_utc": gear.utc(), "shorter": shorter, "longer": longer,
        "raw_shorter_starts": raw, "longer_exact_min_support": strict_floor,
        "tiny_legal_shortening_witnesses": tiny_shortening(), "evidence": evidence,
    })


if __name__ == "__main__":
    main()

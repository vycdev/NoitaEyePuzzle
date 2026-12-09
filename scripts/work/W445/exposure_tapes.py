"""Generate paired nominal and doubled six-test-body W445 exposures."""

import hashlib
from pathlib import Path
import time

from make_tapes import BULK, COUNT, LENGTHS, NOTE, build, load, rng_for, store


SEED = "20261209:W445:exposure"
CAPS = (*LENGTHS, *LENGTHS[:3])
PROFILES = ("nominal", "wide_test", "wide_train", "wide")
TRAIN = 6


def primary_roots():
    truth = load(BULK / "main_truth.json")
    return {
        edition: [root for packet in packets for root in packet["roots"]]
        for edition, packets in truth["editions"].items()
    }


def exposure_protocol():
    return NOTE.read_text().split("## Follow-up 3 —", 1)[1].split("\n## ", 1)[0].strip()


def main():
    start = time.monotonic()
    protocol = exposure_protocol()
    assert SEED in protocol and "before building" in protocol
    reservations = primary_roots()
    nominal, nominal_truth = build(SEED, COUNT, CAPS, reservations, letters=273)
    wide, wide_truth = build(SEED, COUNT, tuple(2 * width for width in CAPS), reservations, letters=273)
    assert nominal_truth["lookup"] == wide_truth["lookup"]
    for edition, packets in nominal_truth["editions"].items():
        for packet, wide_packet in zip(packets, wide_truth["editions"][edition]):
            for entry in ("roots", "naming"):
                assert packet[entry] == wide_packet[entry]
    cohort = [
        (identifier, profile) for identifier in sorted(nominal) for profile in PROFILES
    ]
    rng_for(SEED, "profiles").shuffle(cohort)
    tapes = {}
    baseline_tapes = {}
    lookup = {}
    for index, (incoming, profile) in enumerate(cohort):
        a = nominal[incoming]
        b = wide[incoming]
        if profile == "nominal":
            bodies = a
        elif profile == "wide_test":
            bodies = a[:TRAIN] + b[TRAIN:]
        elif profile == "wide_train":
            bodies = b[:TRAIN] + a[TRAIN:]
        else:
            bodies = b
        ticket = f"e{index:03d}"
        tapes[ticket] = bodies
        lookup[ticket] = incoming, profile
        if profile in ("nominal", "wide"):
            baseline_tapes[ticket] = bodies
    store(BULK / "exposure_tapes.json", tapes)
    store(BULK / "exposure_baseline_tapes.json", baseline_tapes)
    store(BULK / "exposure_truth.json", {
        "nominal": nominal_truth, "wide": wide_truth, "lookup": lookup,
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
    })
    print(f"{len(tapes)} exposure tickets, {len(baseline_tapes)} baseline tickets, "
          f"{time.monotonic() - start:.3f} s")


if __name__ == "__main__":
    main()

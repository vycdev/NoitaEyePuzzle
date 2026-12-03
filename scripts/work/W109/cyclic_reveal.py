"""Match sealed cyclic completions to the prior disclosure cases."""

from collections import Counter
from hashlib import sha256
import sys

from common import GENERATED, ORDER, RESULTS, digest, read_json, write_json
from cyclic_fixture import build_cyclic_packets


def independently_replay(cells, chart):
    x_coordinates, b_coordinates, y_coordinates = (chart[key] for key in ("row", "letter", "output"))
    assert all(sorted(axis) == list(range(ORDER)) for axis in (x_coordinates, b_coordinates, y_coordinates))
    output_by_coordinate = sorted(range(ORDER), key=y_coordinates.__getitem__)
    for x, b, y in cells:
        assert output_by_coordinate[(x_coordinates[x] + b_coordinates[b]) % ORDER] == y


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Pass the SHA-256 of cyclic_sealed.json as stored.")
    path = RESULTS / "cyclic_sealed.json"
    assert sha256(path.read_bytes()).hexdigest() == sys.argv[1]
    sealed = read_json(path)
    packet = read_json(GENERATED / "cyclic_packets.json")
    assert digest(packet) == sealed["input_sha256"]
    reconstructed, truth = build_cyclic_packets()
    assert digest(packet) == digest(reconstructed) and digest(truth) == packet["commitment"]

    counts = {}
    enriched = {}
    for packet_id, meta in truth.items():
        result = sealed["reports"][packet_id]
        status = result["status"]
        assert result["forced_pairs"] == meta["forced_pairs"] and result["forced_sha256"] == meta["forced_sha256"]
        if status == "SAT":
            independently_replay(packet["packets"][packet_id], result["primary"]["chart"])
        if meta["group"] == "completion_control":
            assert status in ("SAT", "UNKNOWN")
        if meta["group"] == "contradiction_control":
            assert status == "UNSAT" and "linear_certificate" in result
        for group in (meta["group"], meta["group"] + "/" + meta["arm"]):
            counts.setdefault(group, Counter())[status] += 1
        enriched[packet_id] = {**meta, "status": status, "cells": len(packet["packets"][packet_id])}
    quiet_resolved = counts["quiet"]["SAT"] + counts["quiet"]["UNSAT"]
    qualified = counts["completion_control"]["SAT"] == 16 and quiet_resolved >= 12
    receipt = {"seal_sha256": sys.argv[1], "cases": enriched, "summary": counts, "qualified": qualified}
    write_json(RESULTS / "cyclic_replay.json", receipt)
    print({name: dict(value) for name, value in counts.items()})
    print(f"quiet resolved {quiet_resolved}/37, qualified={qualified}")


if __name__ == "__main__":
    main()

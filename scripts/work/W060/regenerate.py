"""Restore ignored W060 artifacts from the frozen inputs and revealed seeds."""

from hashlib import sha256
import json
import sys

import gate
import solver


def restore(expected, content):
    path = gate.ROOT / expected["path"]
    assert len(content) == expected["bytes"] and sha256(content).hexdigest() == expected["sha256"]
    if path.exists():
        assert gate.pin(path) == expected
    else:
        assert gate.seal(path, content) == expected


def main():
    freeze = json.loads((gate.RESULT / "freeze.json").read_bytes())
    releases = json.loads((gate.RESULT / "release.json").read_bytes())
    selections = json.loads((gate.RESULT / "selection_seal.json").read_bytes())
    receipt = json.loads((gate.RESULT / "receipt.json").read_bytes())
    seeds = json.loads((gate.RESULT / "revealed_seeds.json").read_bytes())
    inputs = {record["path"]: record for record in freeze["inputs"]}
    for language in gate.EDITIONS:
        table_name = str((gate.BULK / (language + ".f64")).relative_to(gate.ROOT))
        table = solver.likelihood_table(gate.halves(language)[0])
        if sys.byteorder != "little":
            table.byteswap()
        restore(inputs[table_name], table.tobytes())
    gate.checked_freeze()

    cases, packets = gate.make_packets(seeds)
    for packet_pin, packet in zip(releases["packets"], packets):
        restore(packet_pin, gate.json_bytes(packet))
    restore(receipt["answer_file"], gate.json_bytes({"seeds": seeds, "cases": cases}))

    for packet_pin, output_pin, original in zip(releases["packets"], selections["outputs"], receipt["solver_runs"]):
        path = gate.ROOT / output_pin["path"]
        if path.exists():
            assert gate.pin(path) == output_pin
            continue
        result = gate.solve_packet(packet_pin)
        for field in ("cpu_seconds", "wall_seconds"):
            if field in original:
                result[field] = original[field]
        assert {k: v for k, v in result.items() if k != "plaintext"} == original
        restore(output_pin, gate.json_bytes(result))
    gate.verify()


if __name__ == "__main__":
    main()

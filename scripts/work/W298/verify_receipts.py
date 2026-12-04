"""Cross-check sealed source pins, Hamming handoffs and one-hot prefix bands."""

from collections import Counter
from itertools import accumulate, product
from pathlib import Path

from fixtures import GENERATED, PHASES, RESULTS, ROOT, TRIM, digest, dump, init, read, utc


def physical_prefix_replay(bodies, witness):
    chart = dict(witness["chart"])
    emitted = 0
    for body, phase, cut in zip(bodies, witness["phases"], witness["cuts"], strict=True):
        start = TRIM + phase
        tape = [body[i:i + 3] for i in range(start, len(body) - 2, 3)]
        if cut is not None and not 1 <= cut < len(tape):
            raise ValueError("receipt contains a cut outside the physical tape")
        for segment in ((tape,) if cut is None else (tape[:cut], tape[cut:])):
            entering = []
            for color in PHASES:
                prefix = list(accumulate((sum(chart[g] == color for g in triple) - 1
                                          for triple in segment), initial=0))
                entering.append([b for b in (0, 1) if all(0 <= b - count <= 1 for count in prefix)])
            if not any(sum(bits) == 1 for bits in product(*entering)):
                raise ValueError("physical prefix bands lack a common one-hot entering state")
        emitted += 3 * len(tape)
    return emitted


def sources(receipt, frozen_note):
    verified = 0
    for relative, expected in receipt["commitment"]["sources"].items():
        path = ROOT / relative
        if path.name == "WORK_W298.md":
            path = GENERATED / frozen_note
        if digest(path) != expected:
            raise ValueError(f"source digest mismatch: {path.name}")
        verified += 1
    return verified


def check_main(receipt, totals):
    for ticket in receipt["rows"]:
        for method in ticket["methods"].values():
            for packet in method["grades"].values():
                for query in packet["projections"]:
                    proof = query["proof"]
                    if proof is not None:
                        path = GENERATED / "proofs" / Path(proof["file"]).name
                        if digest(path) != proof["sha256"] or path.stat().st_size != proof["bytes"]:
                            raise ValueError("published proof digest or length differs")
                        totals["proof_blobs"] += 1
    for method in read(RESULTS / "interruptions.json")["methods"].values():
        for item in method["partial_proofs"]:
            proof = item["proof"]
            if digest(GENERATED / "proofs" / Path(proof["file"]).name) != proof["sha256"]:
                raise ValueError("interrupted proof digest differs")
            totals["partial_proof_blobs"] += 1


def check_lift(receipt, totals):
    packets = {p["id"]: p["bodies"] for p in read(GENERATED / "lift_packets.json")}
    truths = receipt["truth"]["packets"]
    for packet_id, rungs in receipt["rows"].items():
        truth = truths[packet_id]["witness"]
        for rung, rows in rungs.items():
            for row in rows.values():
                if row["selected"] is None:
                    continue
                witness = row["selected"]["witness"]
                if rung in ("all_phases", "projection_and_phases") and witness["phases"] != truth["phases"]:
                    raise ValueError("published lift differs from the disclosed phase vector")
                if rung == "phase_pair" and witness["phases"][1:3] != truth["phases"][1:3]:
                    raise ValueError("published lift differs from the disclosed phase pair")
                if rung == "projection_and_phases":
                    picked = {g for g, color in witness["chart"] if color == 0}
                    supplied = {g for g, color in truth["chart"] if color == 0}
                    if picked != supplied:
                        raise ValueError("published lift left the disclosed class")
                emitted = physical_prefix_replay(packets[packet_id], witness)
                if emitted != row["emission"]["emitted"]:
                    raise ValueError("lift replay length differs")
                totals["lift_witnesses"] += 1
                totals["lift_prefix_cells"] += emitted


def check_witness(receipt, totals):
    packets = {p["id"]: p["bodies"] for p in read(GENERATED / "witness_packets.json")}
    for method in receipt["rows"].values():
        for row in method.values():
            if row["full"] is None:
                continue
            full = row["full"]
            original = next(t["candidate"] for t in row["rows"] if t["slot"] == full["slot"])
            picked = full["witness"]
            base, fitted = (dict(w["chart"]) for w in (original, picked))
            distance = sum((base[g] == 0) != (fitted[g] == 0) for g in base)
            if distance != full["chart_changes"] or distance > 2:
                raise ValueError("witness departed from the printed Hamming handoff")
            if original["phases"][1:3] != picked["phases"][1:3]:
                raise ValueError("witness departed from the printed phase pair")
            emitted = physical_prefix_replay(packets[row["id"]], picked)
            if emitted != full["emission"]["emitted"] or emitted != full["independent_emission"]["emitted"]:
                raise ValueError("witness replay length differs")
            totals["hybrid_witnesses"] += 1
            totals["hybrid_prefix_cells"] += emitted


if __name__ == "__main__":
    init()
    totals = Counter()
    for name, note, verify in (
        ("benchmark", "frozen_protocol.md", check_main),
        ("lift_benchmark", "frozen_lift_protocol.md", check_lift),
        ("witness_benchmark", "frozen_witness_protocol.md", check_witness),
    ):
        result = read(RESULTS / f"{name}.json")
        totals["source_pins"] += sources(result, note)
        verify(result, totals)
    dump(RESULTS / "verification.json", {"utc": utc(), "checks": totals})
    print("sealed receipt cross-checks", totals)

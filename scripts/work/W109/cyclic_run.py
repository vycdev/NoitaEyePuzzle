"""Run the tiny exact oracle and solve answer-free cyclic completion packets."""

from collections import Counter
from time import perf_counter, process_time

from common import GENERATED, ORDER, RESULTS, digest, read_json, write_json
from cyclic_solver import complete, replay_chart
from prepare import rng_for

from compatibility import cyclic_extensions, index_cyclic_squares, reduced_squares
from dose import verify_weighted_cells
from linear import direct_equalities, first_certificate, graph_equalities, row_equations


NODE_LIMIT = 100_000
PACKET_CPU_LIMIT = 15
CPU_LIMIT = 1200


def tiny_audit():
    by_cell, full, square_count = index_cyclic_squares()
    rng = rng_for("cyclic-completion", "tiny", 1, "masks")
    totals = {}
    for dose in (8, 10, 12, 16):
        counts = Counter()
        for square in reduced_squares():
            for _ in range(8):
                cells = [
                    (index // 5, index % 5, square[index // 5][index % 5])
                    for index in sorted(rng.sample(range(25), dose))
                ]
                exact = bool(cyclic_extensions(cells, by_cell, full))
                forward = complete(cells, 5, False, NODE_LIMIT, float("inf"))
                reverse = complete(cells, 5, True, NODE_LIMIT, float("inf"))
                expected = "SAT" if exact else "UNSAT"
                assert forward["status"] == reverse["status"] == expected
                counts[expected] += 1
                counts["incompatible_without_linear"] += not exact and forward["reason"] != "linear"
        totals[dose] = counts
    return {"cyclic_squares": square_count, "counts": totals}


def run_packet(cells, deadline):
    letters = sorted({b for _, b, _ in cells})
    dense = [(x, letters.index(b), y) for x, b, y in cells]
    equations = row_equations(dense, ORDER)
    forced = graph_equalities(dense, ORDER, len(letters))
    assert forced == direct_equalities(equations, ORDER, len(letters))
    report = {"forced_pairs": len(forced), "forced_sha256": digest(forced)}
    if forced:
        cert = first_certificate(dense, equations, forced[0], ORDER, letters)
        verify_weighted_cells(dense, cert)
        return {**report, "status": "UNSAT", "linear_certificate": cert}
    if process_time() >= deadline:
        return {**report, "status": "UNKNOWN", "reason": "overall_cap"}
    begin = process_time()
    primary = complete(cells, ORDER, False, NODE_LIMIT, min(deadline, begin + PACKET_CPU_LIMIT))
    secondary = None
    status = primary["status"]
    if status == "UNSAT":
        secondary = complete(cells, ORDER, True, NODE_LIMIT, min(deadline, process_time() + PACKET_CPU_LIMIT))
        assert secondary["status"] != "SAT"
        if secondary["status"] != "UNSAT":
            status = "UNKNOWN"
    if status == "SAT":
        replay_chart(cells, primary["chart"], ORDER)
    return {**report, "status": status, "primary": primary, "secondary": secondary,
            "cpu_seconds": process_time() - begin}


def main():
    before, cpu = perf_counter(), process_time()
    tiny = tiny_audit()
    data = read_json(GENERATED / "cyclic_packets.json")
    reports = {}
    counts = Counter()
    for i, (packet, cells) in enumerate(data["packets"].items(), 1):
        reports[packet] = run_packet(cells, cpu + CPU_LIMIT)
        counts[reports[packet]["status"]] += 1
        if not i % 8:
            print(f"{i}/{len(data['packets'])} completed at {perf_counter() - before:.1f}s, {dict(counts)}", flush=True)
    receipt = {"input_sha256": digest(data), "tiny": tiny, "reports": reports,
               "cpu_seconds": process_time() - cpu, "seconds": perf_counter() - before}
    write_json(RESULTS / "cyclic_sealed.json", receipt)
    print(f"sealed {len(reports)} decisions: {dict(counts)}")
    print(f"{receipt['seconds']:.3f}s wall, {receipt['cpu_seconds']:.3f}s CPU")


if __name__ == "__main__":
    main()

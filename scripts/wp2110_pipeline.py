"""The sealable P37 per-packet reader and proof procedure."""

from pathlib import Path
from unittest.mock import patch

import sf2097_search as portfolio
from cg2100_runtime import run_case
from cp2106_engine import cpu
from ft1578_runtime import ROOT, awake, read, verify, write
from wp2110_engine import solve


def solve_packet(directory, input_pin, plan, deadline, reader_build):
    """Take one opaque packet, with its evaluator data outside this interface."""
    case = read(ROOT / verify(input_pin)["path"])
    assert case["width"] == 0 and all(len(crib) == 30 for crib in case["pattern"])
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    with patch.multiple(portfolio, BUILD=Path(reader_build), time_left=lambda: deadline - awake()):
        assert portfolio.PORTFOLIO_CAP == plan["reader"]["cap_cpu_s"]
        reader = run_case(directory / "reader", input_pin, use_refutation=False)
    sizes = plan["proof"]["sizes"]
    if reader["key"]:
        width = reader["key"]["key_size"]
        sizes = [size for size in sizes if size != width]
    proof_budget = plan["proof"]["cap_cpu_s"]
    weights = {int(width): cost for width, cost in plan["proof"]["observed_cpu_s_by_size"].items()}
    proofs = {}
    start = cpu()
    with patch("wp2110_engine.remaining", lambda: deadline - awake() + 180):
        for index, width in enumerate(sizes):
            available = proof_budget - (cpu() - start)
            allocation = available * weights[width] / sum(weights[w] for w in sizes[index:])
            if allocation <= 0 or awake() >= deadline:
                result = dict(status="OPEN", width=width, reason="SHEET_BUDGET")
            else:
                result = solve(dict(case, width=width), directory / "proof" / str(width),
                               allocation, deadline)
            proofs[width] = result
            write(directory / "progress.json", dict(reader=reader, proofs=proofs))
    record = dict(reader=reader, proofs=proofs, total_proof_cpu_s=cpu() - start,
                  keyless=reader["key"] is None and all(r["status"] == "KEYLESS" for r in proofs.values()))
    write(directory / "result.json", record)
    return record

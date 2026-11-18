"""Reuse the six sealed null restarts after correcting subprocess argument types."""

from pathlib import Path
from types import SimpleNamespace

import op1410_portfolio as portfolio
import op1410_quarter as quarter

from op1410_common import G, R, bankwrite, check_pin, checkpoint, legal, pin, read, run


def resume():
    portfolio.Path = Path
    design, freeze_commit = portfolio.verify_design()
    tag = "Q25_null"
    frozen = design["quarter"]
    packet_path = check_pin(read(R / "QUARTER_NULL_INPUT.json")["packet"])
    packet = read(packet_path)
    progress_path = R / "QUARTER_NULL_POOL_PROGRESS.json"
    progress = read(progress_path)
    restarts = progress["restarts"]
    assert progress["completed"] == len(restarts) == 6
    assert [row["seed"] for row in restarts] == frozen["pool_seeds"]
    assert [row["cap"] for row in restarts] == frozen["pool_caps"]
    keys = [read(check_pin(row["output"]))["key"] for row in restarts]
    assert all(legal(key, packet["n"], packet["a"]) for key in keys)
    pool = G / "inputs" / f"{tag}.pool"
    expected = " ".join(map(str, [len(keys)] + [v for key in keys for row in key["T"] for v in row]))
    assert pool.read_text() == expected + "\n"
    fix_path = R / "NULL_BUILD_RUNTIME_FIX.json"
    first_fix = read(fix_path)["adapter"] if fix_path.exists() else None
    checkpoint("NULL_BUILD_RUNTIME_FIX",
               issue="The saved Bridge builder passes integer flags and calls port.bankwrite.",
               correction="Convert subprocess arguments to strings and bind the frozen bank writer.",
               first_adapter=first_fix,
               adapter=pin(Path(__file__).resolve()), sealed_restarts=pin(progress_path), pool=pin(pool))

    def run_strings(args, label, cap):
        return run(list(map(str, args)), label, cap)

    quarter.run = run_strings
    quarter.SimpleNamespace = lambda **fields: SimpleNamespace(bankwrite=bankwrite, **fields)
    build = quarter.build_bridge(tag, packet, pool)
    bridge = build["variants"]["bridge"]
    flags = portfolio.flag_row(bridge["eligible_additions"])
    checkpoint("QUARTER_NULL_BUILD", build=build, packet=pin(packet_path), pool=pin(pool),
               restarts=restarts, flags=flags)
    result = portfolio.decode_case(tag, packet, check_pin(bridge["bank"]), flags)
    cases = [read(R / f"CASE_{case}.json") for case in frozen["cases"][:2]]
    assert not all(case["success"] for case in cases)
    checkpoint("STAGE4", status="FAIL", cases=[*cases, result], freeze_commit=freeze_commit,
               gate_credit=False)


if __name__ == "__main__":
    resume()

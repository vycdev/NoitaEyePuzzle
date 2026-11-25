"""Complete the post-grade English 0 W4 oracle with direct key input."""

from ft1578_runtime import pin, read, write
from se1731_panel import checked, confirm_pushed
from ss1686_moves import prefix_hits
from sw1791_panel import OUT, WORK, checkpoint, configure, menu_paths
from wr1784_rule import bans, row_legal


def main():
    runner, runtime = configure()
    tag = "floor-en0"
    grade = read(OUT / "FLOOR_GRADE.json")
    assert grade["grades"][tag]["status"] == "MISS" and grade["seed_digest_verified"]
    assert confirm_pushed(OUT / f"DECISION_{tag}.json") == grade["decisions"][tag]
    assert not (OUT / f"ORACLE_{tag}.json").exists()
    decision = read(OUT / f"DECISION_{tag}.json")
    reveal = read(OUT / "PANEL720_REVEAL.json")
    packet = read(checked(decision["packet"]))
    answer = read(checked(reveal["answers"][tag]))

    rows = read(WORK / "solve/proposals-720.json")
    selected = read(checked(decision["selection"]["proposal"]))
    used = {symbol for line in answer["plaintext"] for symbol in line[:-1]}
    wrong = [symbol for symbol in sorted(used) if answer["T"][symbol] != selected["T"][symbol]]
    ranks = {symbol: {} for symbol in wrong}
    for index, path in zip(runner.STARTS, menu_paths(runner, rows, tag), strict=True):
        rankings = read(path)["rankings"]
        for symbol in wrong:
            planted = answer["T"][symbol]
            if planted in rankings[symbol]:
                ranks[symbol][index] = rankings[symbol].index(planted) + 1
    n, a, sites = (packet[k] for k in ("n", "a", "sites"))
    exclusions = bans(packet["crib"], packet["ciphertext"], a)
    menu = dict(wrong_selected=wrong,
                absent_from_all_menus=[symbol for symbol in wrong if not ranks[symbol]],
                available_unselected=[symbol for symbol in wrong if ranks[symbol]], ranks=ranks,
                excluded_by_rule=[symbol for symbol, row in enumerate(answer["T"])
                                  if not row_legal(row, symbol, sites, n, exclusions[symbol])],
                used=len(used), supplied_agreement=prefix_hits(packet, selected))

    name = f"{tag}.oracle"
    inputs = WORK / "inputs"
    solve = WORK / "solve"
    frozen_first = read(solve / f"{name}.first.json")
    assert frozen_first == {"guess": {"q": list(range(n)), "T": answer["T"]}}
    # The frozen oracle worker expects q and T at the top level, while the
    # ordinary reader receives them in a guess field.
    first = solve / f"{name}.direct-first.json"
    write(first, frozen_first["guess"])
    runtime.stock.RESERVE = 90
    runner.RESERVE = runtime.RESERVE = 90
    job, output = runner.exact_job(tag + "-direct", "oracle", inputs / f"{name}.packet.json",
                                   inputs / f"{name}.root.json", first,
                                   solve / f"{name}.sources.json", 180)
    timing = runtime.wait(job)
    raw = read(output) or {}
    certificate = runner.grade(packet, raw["key"], answer) if raw.get("key") else None
    oracle = checkpoint(f"ORACLE_{tag}", status=raw.get("status", timing["status"]),
                        method=raw.get("method"), grade=certificate, menu=menu, timing=timing,
                        diagnostic_only=True, regraded_cases=0,
                        corrected_input="Pass q and T directly to the oracle worker.")
    oracle_path = OUT / f"ORACLE_{tag}.json"
    checkpoint("FLOOR_GRADE_ORACLES", status="COMPLETE", splits={tag: pin(oracle_path)},
               regraded_cases=0)
    return oracle


if __name__ == "__main__":
    main()

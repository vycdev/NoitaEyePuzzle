"""Opened-only planted comparisons and one-component checks."""
import os
from pathlib import Path
import sys

import numpy as np

from ld1719_runtime import ASSETS, at, awake, launch, output, pin, read, write


def compare(packet, answer, proposal, output_path):
    from ms1705_worker import restrict
    from ss1686_moves import prefix_hits
    import wt1694_solver as original

    original.BINARY = ASSETS / "rank.dylib"
    soft = proposal.with_suffix(".npz")
    if proposal.stem.endswith(".reranked"):
        soft = at(read(proposal.with_name(proposal.stem + "-first.json"))["soft"])
    restrict(packet, answer, proposal, soft, original.BINARY, output_path,
             output_path.with_suffix(".json.tmp"))
    data, truth, guess = read(packet), read(answer), read(proposal)
    case = original.stock.load_case(packet)
    with np.load(soft, allow_pickle=False) as bank:
        ranks, menu_counts = original.NativeRanking().rows(case, bank["moves"], mode=2, target=truth["T"])
    assert menu_counts == guess["menu_counts"]
    wrong_rows = [x for x, row in enumerate(guess["T"]) if row != truth["T"][x]]
    wrong_names = [i for i, x in enumerate(guess["q"]) if x != truth["q"][i]]
    menu_ranks = [choices.index(row) + 1 if row in choices else None
                  for choices, row in zip(guess["rankings"], truth["T"], strict=True)]
    used = {x for line in truth["plaintext"] for x in line[:-1]}
    write(output_path, dict(
        wrong_rows=wrong_rows, wrong_names=wrong_names, wrong_used_rows=sorted(used.intersection(wrong_rows)),
        planted_soft_ranks=ranks, planted_final_top128_ranks=menu_ranks,
        proposal_hits=prefix_hits(data, guess),
        only_names_hits=prefix_hits(data, dict(q=truth["q"], T=guess["T"])),
        only_rows_hits=prefix_hits(data, dict(q=guess["q"], T=truth["T"])),
    ))


def run(tag, pair, answer, case, end):
    from ld1719_pipeline import grade, repair

    selected = case["selection"]
    proposal = at(selected["proposal"])
    diagnostic = output(f"{tag}.comparison")
    timing = launch("ld1719_oracle.py", (pair[0], answer, proposal, diagnostic), f"{tag}-comparison", 60, end)
    assert timing["returncode"] == 0 and not timing["watchdog"], timing
    result = read(diagnostic) | dict(comparison_timing=timing)
    truth, packet = read(answer), read(pair[0])
    for index, field in enumerate(("rows", "names")):
        field_end = awake() + (end - awake()) / (2 - index)
        target = output(f"{tag}.oracle-{field}")
        budget = 180
        cap = min(budget, field_end - awake() - 2)
        if cap < 3:
            result[field] = dict(status="UNRUN_HARD_LIMIT")
            continue
        args = lambda now: ("oracle", *pair, proposal, answer, target, field, now, cap, os.getpid())
        timing = launch("ld1719_worker.py", args, f"{tag}-oracle-{field}", cap, field_end)
        raw = read(target) or {}
        status = raw.get("status", "ERROR")
        if timing["watchdog"] == "time" and status != "REPLAY":
            status = "TIME_CAP"
        check = result[field] = dict(status=status, timing=timing)
        key_field = "q" if field == "names" else "T"
        if status == "REPLAY":
            assert raw["certificate"]["witness"][key_field] == truth[key_field]
            check["grade"] = grade(dict(primary=dict(status=status, raw=pin(target))), packet, truth,
                                   f"{tag}.oracle-{field}-engine")
        if check.get("grade", {}).get("qualifying"):
            continue
        cap = min(budget, field_end - awake() - 2)
        if cap < 3:
            continue
        native_root = read(pair[1])
        start = len(truth["T"]) * len(truth["q"]) if field == "names" else 0
        fixed = truth["q"] if field == "names" else [(x + 1) % len(truth["q"]) for row in truth["T"] for x in row]
        for i, x in enumerate(fixed, start):
            assert native_root["root_domains"][i] & (1 << x)
            native_root["root_domains"][i] = 1 << x
        oracle_root = output(f"{tag}.oracle-{field}-root")
        write(oracle_root, native_root)
        repair_result = repair(f"{tag}.oracle-{field}", (pair[0], oracle_root), selected, cap, field_end)
        check["repair"] = repair_result
        if repair_result["status"] == "LEGAL_KEY":
            assert read(at(repair_result["raw"]))["key"][key_field] == truth[key_field]
            check["repair_grade"] = grade(dict(repair=repair_result), packet, truth,
                                          f"{tag}.oracle-{field}-repair")
    return result


if __name__ == "__main__":
    compare(*map(Path, sys.argv[1:]))

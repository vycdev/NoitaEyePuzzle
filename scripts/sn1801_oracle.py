"""Diagnose a graded miss using the frozen W4 menu and supplied-row reader."""

from ft1578_runtime import pin, read, write
from se1731_panel import checked
from ss1686_moves import prefix_hits
from wr1784_rule import bans, row_legal
from sn1801_panel import OUT, WORK, panel, require_time

ORACLE_CPU = 180


def split(tag, decision, answer, paths, runner, runtime):
    panel.checkpoint(f"ORACLE_{tag}_START", status="RUNNING", free_disk_bytes=require_time())
    packet = read(checked(decision["packet"]))
    selected = read(checked(decision["selection"]["proposal"]))
    used = {x for line in answer["plaintext"] for x in line[:-1]}
    wrong = sorted(x for x in used if selected["T"][x] != answer["T"][x])
    ranks = {x: {} for x in wrong}
    for index, path in zip(runner.STARTS, paths, strict=True):
        rankings = read(path)["rankings"]
        for x in wrong:
            if answer["T"][x] in rankings[x]:
                ranks[x][index] = rankings[x].index(answer["T"][x]) + 1
    absent = [x for x in wrong if not ranks[x]]
    unselected = [x for x in wrong if ranks[x]]
    n, a, sites = (packet[key] for key in ("n", "a", "sites"))
    blocked = bans(packet["crib"], packet["ciphertext"], a)
    excluded = [x for x, row in enumerate(answer["T"]) if not row_legal(row, x, sites, n, blocked[x])]
    name = tag + ".oracle"
    input_path = WORK / "inputs" / f"{name}.packet.json"
    write(input_path, packet | {"names": [], "moves": list(enumerate(answer["T"]))})
    root, root_timing = runtime.export_root(name, input_path)
    first = WORK / "solve" / f"{name}.first.json"
    source = WORK / "solve" / f"{name}.sources.json"
    # The supplied-row worker expects q and T directly, as in 1791's completed oracle.
    write(first, {"q": list(range(n)), "T": answer["T"]})
    write(source, {"menus": [], "reader_cpu": ORACLE_CPU})
    job, output = runner.exact_job(tag, "oracle", input_path, root, first, source, ORACLE_CPU)
    timing = runtime.wait(job)
    result = read(output) or {}
    certificate = runner.grade(packet, result["key"], answer) if result.get("key") else None
    classification = ("ROWS_ABSENT" if absent else "ROWS_AVAILABLE_UNSELECTED" if unselected
                      else "READER_CAP" if decision["full_allowance"] else "READER_MISS")
    panel.checkpoint(f"ORACLE_{tag}", status=result.get("status", timing["status"]),
                     classification=classification, wrong_selected=wrong, absent_from_all_menus=absent,
                     available_unselected=unselected, excluded_by_rule=excluded, row_ranks=ranks,
                     used=len(used), prefix_hits=prefix_hits(packet, selected),
                     original_reader_cap=decision["full_allowance"], grade=certificate,
                     reader_timing=timing, root_timing=root_timing, output=pin(output) if output.exists() else None,
                     diagnostic_only=True, regraded_cases=0)

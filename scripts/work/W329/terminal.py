"""Exhaustive late/interior swaps under each packet's proved unique prefix tuple."""

import itertools
import sys
import time
from collections import Counter

from audit import decks, pull_body, pullmaps
from protocol import (CAP, GENERATED, LENGTHS, RESULTS, ROOT, WORD, digest, initial_deck,
                      literal, naming_menu, now, read, script_pins, sha, swaps_t1, write)
from run import Engine


def freeze():
    primary = read(RESULTS / "primary_seal.json")
    data = {"utc": now(), "input_sha256": primary["input_sha256"],
            "phase_sha256": sha(RESULTS / "phase_results.json"),
            "note_sha256_at_freeze": sha(ROOT / "notes/work/WORK_W329.md"),
            "samples": [16, 16], "windows": [[16, 28], [-12, 0]], "cpu_cap_each_route": CAP,
            "script_pins": script_pins("terminal.py", "phases.py", "protocol.py", "audit.py",
                                       "run.py", "search.cpp"),
            "binary_sha256": sha(GENERATED / "search.dylib")}
    assert not (RESULTS / "terminal_protocol.json").exists()
    write(RESULTS / "terminal_protocol.json", data)


def possible_swaps(body, lo, hi, audit=False):
    for u, v in itertools.combinations(range(lo, hi), 2):
        if body[u] == body[v]:
            continue
        if audit:
            def at(i):
                if i == u:
                    return body[v]
                if i == v:
                    return body[u]
                return body[i]

            neighbor_edges = {u - 1, u, v - 1, v}
            if any(at(j) == at(j + 1) for j in neighbor_edges if 0 <= j < len(body) - 1):
                continue
        changed = body[:]
        changed[u], changed[v] = changed[v], changed[u]
        if not audit and any(a == b for a, b in zip(changed, changed[1:])):
            continue
        yield u, v, changed


def run(audit=False):
    frozen = read(RESULTS / "terminal_protocol.json")
    assert sha(GENERATED / "search.dylib") == frozen["binary_sha256"]
    input_path = GENERATED / "primary_inputs.json"
    phase_path = RESULTS / "phase_results.json"
    assert sha(input_path) == frozen["input_sha256"] and sha(phase_path) == frozen["phase_sha256"]
    phase = read(phase_path)
    threshold_row = phase["horizons"].index(16)
    outputs = {row["id"]: row for row in phase["rows"] if row["id"].split("_")[0] in ("common", "split")}
    assert len(outputs) == 32
    maps, _, _ = naming_menu()
    native = None if audit else Engine()
    moves = pullmaps(27, "T1", WORD) if audit else swaps_t1(WORD)
    path_prefix = GENERATED / ("terminal_audit" if audit else "terminal_native")
    grade_rows = []
    for trial in read(input_path):
        name, packet = trial["id"], trial["ciphertext"]
        if name not in outputs:
            continue
        started = time.process_time()
        row = outputs[name]
        prerequisite = row["audited"] and row["truth_found"] and len(row["complete"]) == 1
        assert prerequisite and row["horizon_counts"][threshold_row][-1] == 1
        witness = row["complete"][0]
        naming = maps[witness["name"]]
        base = decks([naming])[0] if audit else initial_deck(WORD, naming)

        def replay(body, origin, decode):
            if audit:
                return pull_body(body, base, origin, moves, decode=decode)
            return literal(body, base, origin, moves, decode=decode)

        baseline = [replay(c, witness["origins"][b // 3], True) for b, c in enumerate(packet)]
        assert digest(b"".join(baseline)) == witness["sha256"]
        for b, c in enumerate(packet):
            assert replay(baseline[b], witness["origins"][b // 3], False) == bytes(c)
        records = []
        capped = False
        for b, body in enumerate(packet):
            origin = witness["origins"][b // 3]
            for kind, lo, hi in (("interior", 16, 28), ("terminal", len(body) - 12, len(body))):
                region = []
                for u, v, mutant in possible_swaps(body, lo, hi, audit=audit):
                    if time.process_time() - started >= CAP:
                        capped = True
                        break
                    assert mutant[:16] == body[:16]
                    if audit:
                        result = replay(mutant, origin, True)
                    else:
                        mutated = packet[:]
                        mutated[b] = mutant
                        remaining = CAP - (time.process_time() - started)
                        table = native.scan(mutated, [naming], (origin,), remaining)
                        if table.rows != 1:
                            capped = True
                            break
                        result = table.prefix(0, b)
                    full = len(result) == LENGTHS[b]
                    changed = [i for i, (x, y) in enumerate(zip(result, baseline[b])) if x != y]
                    if full:
                        assert changed and min(changed) >= u
                        assert replay(result, origin, False) == bytes(mutant)
                    region.append({"swap": [u, v], "depth": len(result), "plaintext_diff": changed,
                                   "prefix_sha256": digest(result)})
                records.append({"body": b, "window": kind, "trials": region})
                if capped:
                    break
            if capped:
                break
        check_hash = write(path_prefix / f"{name}.json", {"capped": capped, "records": records})
        grade_rows.append({"id": name, "cpu": time.process_time() - started, "sha256": check_hash})
    rel = "terminal_audit.json" if audit else "terminal_seal.json"
    write(RESULTS / rel, {"utc": now(), "packets": grade_rows})


def grade():
    native = read(RESULTS / "terminal_seal.json")["packets"]
    audit = read(RESULTS / "terminal_audit.json")["packets"]
    assert len(native) == len(audit) == 32
    counts = {kind: {window: Counter() for window in ("interior", "terminal")}
              for kind in ("common", "split")}
    all_changes = {kind: Counter() for kind in ("interior", "terminal")}
    edits_by_remaining = {window: {} for window in all_changes}
    by_packet = []
    replay_cells = 0
    late_control = None
    for recorded, checked in zip(native, audit):
        key = recorded["id"]
        assert key == checked["id"]
        stem = f"{key}.json"
        a = GENERATED / "terminal_native" / stem
        b = GENERATED / "terminal_audit" / stem
        assert sha(a) == recorded["sha256"] and sha(b) == checked["sha256"]
        one, two = read(a), read(b)
        if one["capped"] or two["capped"]:
            by_packet.append({"id": key, "capped": True})
            continue
        assert one == two
        counts_by_packet = {window: Counter() for window in all_changes}
        for region in one["records"]:
            window = region["window"]
            length = LENGTHS[region["body"]]
            for trial in region["trials"]:
                full = trial["depth"] == length
                suffix = length - trial["swap"][0]
                counts_by_packet[window]["trials"] += 1
                counts_by_packet[window]["legal"] += full
                items = edits_by_remaining[window].setdefault(suffix, Counter())
                items["trials"] += 1
                items["legal"] += full
                if full:
                    replay_cells += length
                    all_changes[window][len(trial["plaintext_diff"])] += 1
                if key == "split_06" and region["body"] == 0 and trial["swap"] == [92, 95]:
                    assert full
                    late_control = trial
        kind = key.split("_")[0]
        for window, counts_at_window in counts_by_packet.items():
            counts[kind][window].update(counts_at_window)
        by_packet.append({"id": key, "capped": False, "counts": counts_by_packet})
    assert late_control is not None
    write(RESULTS / "terminal_results.json", {"utc": now(), "counts": counts,
                                             "by_packet": by_packet, "change_histograms": all_changes,
                                             "remaining_cells": edits_by_remaining,
                                             "late_06_replay": late_control,
                                             "complete_edited_replay_cells": replay_cells})


if __name__ == "__main__":
    {"freeze": freeze, "scan": run, "audit": lambda: run(audit=True), "grade": grade}[sys.argv[1]]()

"""Independently recount the W429 ticket and interval decisions from the receipt."""

from array import array
from collections import Counter
from pathlib import Path
import json
import platform
import subprocess
import sys

from campaign import (ACTIVE, BULK, INHERITED, PRIOR, RESULTS, THRESHOLD, WORK, Library, Native,
                      check_physical, cpu, demand_inverse, hex_digest, packet_replay, require, save, sha, utc)
from native_patch import render


def menu():
    return {(a, b, s) for a in range(36) for b in range(38) for s in range(6)
            if a + b + 10 - s == THRESHOLD}


def row_cover(row, checks):
    previous = 0
    pair_total = row["pair_total"]
    for ordinal, piece in enumerate(row["intervals"]):
        start, stop, pool, exact, nodes, seconds = piece
        require(start == previous and 0 <= start <= stop <= pair_total and pool >= 0 and exact >= 0
                and stop - start == pool + exact and nodes >= 0 and seconds >= 0,
                "Malformed pair-cover interval")
        previous = stop
        checks["pair_intervals"] += 1
        checks["strict_checkpoint_advances"] += ordinal > 0 and stop > start
        checks["pool_pairs"] += pool
        checks["exact_pairs"] += exact
    require(previous == row["closed"], "Pair cover endpoint differs")
    if row["status"] != "FEASIBLE":
        require(sum(piece[3] for piece in row["intervals"]) == row["hall_calls"] + row["duplicate_pairs"],
                "Verified Hall cuts and their duplicate credits differ from the exact cover")
    if row.get("reason") == "joint":
        require(previous == pair_total, "An excluded join is missing part of the Cartesian product")



def literal_witness(wire, witness):
    """Use positional cards directly. Infer selectors, then emit from stationary coordinates."""
    hold = 66
    cycles = witness["cycle_orders"]
    require(sorted(map(len, cycles)) == [2] * 5 + [35, 37], "Unexpected witness cycle partition")
    forward = {hold: hold}
    for cycle in cycles:
        forward.update(zip(cycle, cycle[1:] + cycle[:1], strict=True))
    require(set(forward) == set(forward.values()) == set(range(83)), "Witness is not a full deck permutation")
    inverse = {destination: source for source, destination in forward.items()}
    selected = []
    for panel in wire:
        deck = list(range(83))
        tape = []
        for row in panel:
            sites = []
            for symbol in row:
                site = deck.index(symbol)
                require(site != hold, "Independent literal inversion selected the hold")
                sites.append(site)
                deck[hold], deck[site] = deck[site], deck[hold]
                deck = [deck[inverse[position]] for position in range(83)]
            for cycle in cycles:
                cards = [deck[site] for site in cycle]
                for index, site in enumerate(cycle):
                    deck[site] = cards[(index + len(row)) % len(cycle)]
            tape.append(sites)
        selected.append(tape)
    observed = {site for panel in selected for row in panel for site in row}
    require([len(observed.intersection(cycle)) for cycle in cycles] == witness["sites_by_cycle"] and
            len(observed) == witness["total"] <= THRESHOLD and hex_digest(selected) == witness["selector_sha256"],
            "Independent literal inversion disagrees with the witnessed support")
    for sites, panel in zip(selected, wire, strict=True):
        stationary = list(range(83))
        for row_sites, row in zip(sites, panel, strict=True):
            phase_to_start = list(range(83))
            for site, symbol in zip(row_sites, row, strict=True):
                origin = phase_to_start[site]
                require(stationary[origin] == symbol, "Independent stationary emission disagrees")
                stationary[origin], stationary[hold] = stationary[hold], stationary[origin]
                phase_to_start = [phase_to_start[inverse[position]] for position in range(83)]


def verify_ticket(key, ticket, wire, archived):
    checks = Counter()
    known = menu()
    recorded = {tuple(map(int, split.split("/"))): row for split, row in ticket["splits"].items()}
    require(recorded.keys() <= known and len(known) == 123, "Unexpected split menu")
    inverse, _, bad = demand_inverse(wire, "clock", 66, 83)
    parity = Counter(tuple(sorted({t % 2 for t in values})) for values in inverse.values())
    require(not bad and len(inverse) == 82 and not parity[()], "Missing stationary origin")
    checked_catalogs = {tuple(map(int, key.split("/"))): value
                        for key, value in ticket["catalogs"].items() if value.get("checked")}
    for (period, cap), bank in checked_catalogs.items():
        require(bank["banks"] >= 0, "Negative bank count")
        if cap > 0:
            path = BULK / key / f"p{period}_{cap}.banks"
            require(path.stat().st_size == 24 * bank["banks"] and sha(path) == bank["bank_sha256"],
                    "Bank count or content differs from audited pin")
            checks["catalogs"] += 1
        if bank.get("archived_match"):
            old = archived["catalogs"][f"{period}/{cap}"]
            require(bank["proof_sha256"] == old["proof_sha256"] and bank["bank_sha256"] == old["bank_sha256"],
                    "Inherited bank proof pin differs")
            checks["archived_catalog_matches"] += 1
    for (a, b, s), row in recorded.items():
        if "intervals" in row:
            row_cover(row, checks)
            left, right = checked_catalogs[(35, a)], checked_catalogs[(37, b)]
            require(row["bank_pins"] == [left["bank_sha256"], right["bank_sha256"]] and
                    row["pair_total"] == left["banks"] * right["banks"], "Paired bank pins differ")
        reason = row.get("reason")
        if row["status"] == "EXCLUDED":
            require(reason in ("short parity", "marginal", "joint"), "Unknown exclusion reason")
            if reason == "short parity":
                require(s > min(parity[(0,)], parity[(1,)]), "Uncertified short parity")
            elif reason == "marginal":
                require(a == 0 or b == 0 or any(bank["banks"] == 0 and ((period == 35 and a <= cap) or
                        (period == 37 and b <= cap)) for (period, cap), bank in checked_catalogs.items()),
                        "Uncertified monotone marginal exclusion")
            checks[f"excluded_{reason.replace(' ', '_')}"] += 1
        if row.get("inherited_checked"):
            checks["inherited_splits"] += 1
    if "inherited_exclusions_checked" in ticket:
        archived_exclusions = {tuple(row["split"]) for row in archived["60"]["rows"] if row["status"] == "EXCLUDED"}
        require(ticket["inherited_exclusions_checked"] == checks["inherited_splits"] == len(archived_exclusions) and
                archived_exclusions == {split for split, row in recorded.items() if row.get("inherited_checked")},
                "Archived exclusion membership differs from checked splits")
    decision = ticket["status"]
    if decision == "EXCLUDED":
        require(recorded.keys() == known and all(row["status"] == "EXCLUDED" for row in recorded.values()),
                "Excluded ticket has an open split")
    elif decision == "FEASIBLE":
        witness = ticket["witness"]
        check_physical(wire, witness["cycle_orders"], witness)
        literal_witness(wire, witness)
        checks["new_witnesses"] += 1
        checks["new_witness_events"] += sum(len(row) for panel in wire for row in panel)
    else:
        require(decision == "UNKNOWN", "Unexpected ticket decision")
    return checks


def checkpoint_crosscheck():
    start, t0 = utc(), cpu()
    prior = json.loads(PRIOR.read_text())
    wires, _ = packet_replay(prior)
    ticks, _, bad = demand_inverse(wires["euler_1"], "clock", 66, 83)
    require(not bad, "Euler 1 inverse demand conflict")
    directory = BULK / "checkpoint_crosscheck"
    directory.mkdir(exist_ok=True)
    generated = render(WORK, directory)
    library_path = directory / "legacy.dylib"
    old_cpp = WORK / "W375"
    subprocess.run(["c++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror", "-dynamiclib",
                    str(generated), *(str(old_cpp / f"{name}.cpp") for name in
                                      ("banks", "complement", "cardinality")), "-o", str(library_path)], check=True)
    legacy, native = Native(library_path), Library()
    paths = BULK / "euler_1/p35_24.banks", BULK / "euler_1/p37_26.banks"
    row = prior["rows"]["euler_1"]
    pins = list(map(sha, paths))
    require(pins == [row["catalogs"][key]["bank_sha256"] for key in ("35/24", "37/26")],
            "Full-size checkpoint catalogs differ from archive")
    status, original, _ = legacy.join(ticks, 35, 37, (24, 26), paths, 0, True, 45)
    require(status == 0, "Independent W396 breadth-first replay did not exhaust the checked catalogs")
    arguments = ticks, 35, 37, (24, 26), paths, 0, 45
    status, full, _ = native.slice(*arguments)
    stopped, part, _ = native.slice(*arguments, node_limit=25_000)
    saved = directory / "frontier.json"
    save(saved, {"bank_pins": pins, "closed": part["closed"]})
    restored = json.loads(saved.read_text())
    require(restored["bank_pins"] == list(map(sha, paths)), "Full-size checkpoint bank inputs changed")
    continued, rest, _ = native.slice(*arguments, closed=restored["closed"])
    require(status == continued == 0 and stopped == -1 and 0 < part["closed"] < full["closed"] == rest["closed"]
            and full["closed"] == original["left_banks"] * original["right_banks"] and
            part["pool_pairs"] + rest["pool_pairs"] == full["pool_pairs"] == original["union_bank_pairs"] and
            part["exact_pairs"] + rest["exact_pairs"] == full["exact_pairs"] == original["full_bank_pairs"],
            "Full-size resumed cover differs from independent complete replay")

    dual = directory / "duplicate_left.banks", directory / "duplicate_right.banks"
    toy_ticks = {label: (0, 1) for label in range(10)}
    literal = lambda support: [[label for label, residues in toy_ticks.items()
                                if all((origin + tick) % 7 in support for tick in residues)]
                               for origin in range(7)]
    supports = ({0, 1, 3}, {0, 1, 4})
    graphs = [literal(support) for support in supports]
    require(graphs[0] == graphs[1] and any(not domain for domain in graphs[0]), "Duplicate fixture differs")
    with dual[0].open("wb") as handle:
        for support in supports:
            array("Q", (sum(1 << site for site in support), (1 << 10) - 1, 0)).tofile(handle)
    with dual[1].open("wb") as handle:
        array("Q", (7, (1 << 10) - 1, 0)).tofile(handle)
    negative, duplicated, _ = native.slice(toy_ticks, 7, 3, (3, 3), dual, 0, 5)
    require(negative == 0 and duplicated["exact_pairs"] == 2 and duplicated["hall_calls"] == 1
            and duplicated["duplicate_pairs"] == 1, "Identical origin graph did not reuse its checked cut")
    try:
        native.slice(toy_ticks, 7, 3, (3, 3), dual, 0, 5, closed=1)
    except ValueError as error:
        require("Invalid slice -3" in str(error), "Unexpected mid-group checkpoint failure")
    else:
        raise ValueError("An interior duplicate-group offset was accepted as a checkpoint")
    save(RESULTS / "full_checkpoint.json", {"start_utc": start, "end_utc": utc(), "audit_cpu": cpu() - t0,
         "key": "euler_1", "caps": [24, 26], "bank_pins": pins, "legacy": original, "uninterrupted": full,
         "first_slice": part, "resumed_slice": rest, "duplicate_origin_control": duplicated,
         "interior_group_offset_rejected": True})
    print(f"Full-size checkpoint reproduced {full['closed']} pairs, including {full['exact_pairs']} exact pairs",
          flush=True)


def main():
    started, start_cpu = utc(), cpu()
    current = RESULTS / "classification.json"
    receipt, archived = map(lambda path: json.loads(path.read_text()), (current, PRIOR))
    require(receipt["end_utc"], "The campaign is still running")
    require(receipt["w396_sha256"] == sha(PRIOR), "Archived receipt pin changed")
    wires, plants = packet_replay(archived)
    require(plants == receipt["plants"], "Plant witness records changed")
    checks = Counter()
    for key in plants:
        witness = archived["rows"][key]["60"]["witness"]
        literal_witness(wires[key], witness)
        checks["plant_reference_events"] += sum(len(row) for panel in wires[key] for row in panel)
    arms = {name: Counter() for name in ("euler", "row")}
    tickets = receipt["tickets"]
    require(tickets.keys() == set(ACTIVE) | set(INHERITED), "Control membership changed")
    for key, ticket in tickets.items():
        checks.update(verify_ticket(key, ticket, wires[key], archived["rows"][key]))
        arms[key.split("_")[0]][ticket["status"]] += 1
    for name, counts in arms.items():
        feasible = counts["FEASIBLE"]
        require(receipt["arms"][name] == {"feasible": feasible, "excluded": counts["EXCLUDED"],
                "open": counts["UNKNOWN"], "feasible_interval": [feasible, feasible + counts["UNKNOWN"]]},
                "Decision interval recount differs")
    expected = "DEFEATED" if any(run["FEASIBLE"] >= 2 for run in arms.values()) else (
        "UNKNOWN" if any(run["UNKNOWN"] for run in arms.values()) else "MET")
    require(expected == receipt["criterion"], "W396 original conjunction differs")
    marginal_checkpoint = json.loads((RESULTS / "marginal_checkpoint.json").read_text())
    checkpoint = json.loads((RESULTS / "full_checkpoint.json").read_text())
    full_marginal = json.loads((RESULTS / "full_marginal_checkpoint.json").read_text())
    frontier_receipt = json.loads((RESULTS / "frontiers.json").read_text())
    require(frontier_receipt["classification_sha256"] == sha(current), "Frontier receipt points to another run")
    for frontier in frontier_receipt["frontiers"]:
        if frontier["verified"]:
            path = BULK / frontier["key"] / f"p{frontier['period']}_{frontier['cap']}.proof"
            require(path.stat().st_size == frontier["proof_bytes"] and sha(path) == frontier["proof_sha256"] and
                    0 < frontier["raw_prefix_end"] <= 1 << frontier["period"] and
                    frontier["bank_count"] + frontier["hall_cuts"] == frontier["producer_records"],
                    "Verified frontier does not match the saved record stream")
            checks["reusable_marginal_frontiers"] += 1
    audit_cpu = cpu() - start_cpu
    require(receipt["cpu_seconds"]["audit"] + audit_cpu + marginal_checkpoint["cpu_seconds"] +
            checkpoint["audit_cpu"] + full_marginal["cpu_seconds"] + frontier_receipt["audit_cpu"] < 900,
            "Audit budget exceeded")
    sources = (Path(__file__), Path(__file__).with_name("campaign.py"), Path(__file__).with_name("join.cpp"),
               Path(__file__).with_name("catalog_resume.py"))
    save(RESULTS / "audit.json", {"start_utc": started, "end_utc": utc(), "verification_cpu": audit_cpu,
         "classification_sha256": sha(current), "criterion": expected, "checks": dict(checks),
         "arms": {arm: dict(counts) for arm, counts in arms.items()},
         "source_sha256": {path.name: sha(path) for path in sources},
         "native_binary_sha256": sha(BULK / "w429.dylib"), "architecture": platform.machine(),
         "python": platform.python_version()})
    print(dict(checks), flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["checkpoint"]:
        checkpoint_crosscheck()
    elif not sys.argv[1:]:
        main()
    else:
        raise SystemExit("usage: verify.py [checkpoint]")

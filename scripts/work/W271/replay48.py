"""Rebuild inherited boundary and W271 terminal certificates without solving."""

from collections import Counter
from contextlib import ExitStack
import sys
import time

from decide48 import cpu, projection
from geometry import (BULK, CELL_SECONDS, HOLD, LENGTHS, MENU, RESULTS, W251_RESULTS, confirm_archive,
                      frame, independent_premises, prior, proof_files, read_json, read_sites,
                      replay_sites, same_projection, setup, w251, write_receipt)
from membership import Premises, build_formula, replay_cnf
from qualification import TICKS, must_reject


def open_orbits(stack, literal, ticks, caps):
    return [stack.enter_context(w251.LiteralOrigins(literal, ticks, length, cap))
            for length, cap in zip(LENGTHS, caps, strict=True)]


def replay_rup(name, expected, model, keys, caps, checker, proof, deadline):
    if proof_files.file_pin(proof) != {key: expected["proof"][key] for key in ("bytes", "sha256")}:
        raise ValueError(f"{name} proof bytes changed")
    formula = build_formula(model, keys, caps)
    cnf = BULK / f"{name}_replay.cnf"
    proof_files.write_cnf(cnf, formula.clauses, formula.top)
    if proof_files.file_pin(cnf) != expected["cnf"]:
        raise ValueError(f"{name} premise digest changed")
    cpp = proof_files.run_checker(checker, cnf, proof, timeout=min(40, prior.guard(deadline)))
    lines = proof.read_text().splitlines()
    python = replay_cnf(formula.clauses, lines, formula.top, deadline)
    expected_additions = expected.get("proof_additions", expected.get("rup_additions"))
    if (cpp["additions"] != expected_additions or python["rup_additions"] != expected_additions
            or not python["empty_clause"]):
        raise ValueError(f"{name} did not replay the complete proof")
    return {"proof_additions": cpp["additions"], "base_clauses": len(formula.clauses),
            "proof_bytes": expected["proof"]["bytes"]}


def marginal_35(times, labels, libraries, deadline):
    native, literal, _, _, _, checker = libraries
    ticks = [times[label] for label in labels]
    indices = {label: row for row, label in enumerate(labels)}
    caps = (16, 21)
    with ExitStack() as stack:
        engines = open_orbits(stack, literal, ticks, caps)
        model, keys, _ = projection(ticks, caps, native, stack, deadline, {"split": "marginal_35"})
        keys = [key for key in keys if key[0] not in ("disjoint", "box") and key[1] == 0]
        archive = read_json(W251_RESULTS / "ablation.json")["retained_cuts"]
        cuts, _ = confirm_archive(engines, indices, archive)
        if len(cuts) != 2 or any(key[1] != 0 for key in cuts):
            raise ValueError("Archived length-35 cuts failed literal replay")
        keys += list(cuts)
        premises = independent_premises(times, labels, caps, engines, cuts, model, keys, deadline)
        saved, = read_json(W251_RESULTS / "attribution.json")["arms"]
        if premises != saved["premises"]:
            raise ValueError("Length-35 boundary row census changed")
        replay = replay_rup("marginal_35", saved, model, keys, caps, checker,
                            W251_RESULTS / "marginal_35.rup", deadline)
    return {"length": 35, "excluded_ceiling": 16, "minimum": 17,
            "literal_premises": premises, **replay}


def trace_rows(node, branches):
    if "cut" in node:
        yield from (key for _, key in node["cut"]["rows"])
    else:
        branches.add(node["column"])
        for child in node["children"]:
            yield from trace_rows(child, branches)


def marginal_37(times, labels, libraries, digest, deadline):
    _, literal, _, _, _, _ = libraries
    n = len(labels)
    ticks = [times[label] for label in labels]
    saved = prior.read("split_5")
    caps = (21, 16)
    if (saved["status"] != prior.EXCLUDED or saved["frame_sha256"] != digest
            or saved["ceilings"] != [10, *caps]):
        raise ValueError("Archived length-37 floor has changed scope")
    archived = saved["integer_replay"]
    proof = archived["proof"]
    branches = set()
    for kind, group, *fields in trace_rows(proof, branches):
        if kind == "disjoint":
            raise ValueError("Marginal proof couples label memberships")
        if (fields[0] < n if kind in ("box", "fix") else group != 1):
            raise ValueError("Marginal proof uses a different cycle")
    if any(column < n for column in branches) or prior.prior.digest(proof) != archived["sha256"]:
        raise ValueError("Marginal proof branch or digest changed")
    with ExitStack() as stack:
        engines = open_orbits(stack, literal, ticks, caps)
        replay = Premises(times, labels, caps, engines, {}, deadline)
        counts = Counter()
        try:
            replay.verify(proof, {}, counts)
        finally:
            replay.blocked.cache_clear()
    # Independent Python set unions anchor the literal quartet at a different
    # origin and verify every integer leaf using the original proof checker.
    second = prior.QuartetAccess(times, labels, caps, deadline)
    other = Counter()
    second.verify(proof, {}, other)
    if dict(counts) != archived["rows"] or dict(other) != dict(counts):
        raise ValueError("Length-37 archived leaf replay changed the proof census")
    return {"length": 37, "excluded_ceiling": 16, "minimum": 17,
            "branches": len(branches), "rows": dict(counts), "literal": dict(second.checked)}


def restore_cuts(receipt, labels):
    indices = {label: row for row, label in enumerate(labels)}
    return {("quint", LENGTHS.index(row["length"]), *(indices[x] for x in row["labels"])): row
            for row in [*receipt.get("archive", []), *(item["conflict"] for item in receipt["candidates"]
                                                       if item.get("added"))]
            if "covers" in row}


def replay_terminal(index, saved, times, traces, panels, digest, libraries):
    native, literal, _, _, _, checker = libraries
    begin = cpu()
    caps = MENU[index]
    if saved["ceilings"] != [10, *caps] or saved["frame_sha256"] != digest:
        raise ValueError("Terminal receipt's scope changed")
    allowance = CELL_SECONDS - saved["cpu_seconds"]
    deadline = time.process_time() + allowance - 5
    prior.guard(deadline)
    if saved["status"] == "FEASIBLE_48":
        witness = saved["simultaneous"]
        orders = witness["orders"]
        tape = read_sites(orders, traces)
        _, uses = replay_sites(orders, tape, HOLD, (*caps, *(2,) * 5), panels)
        if (uses != witness["uses"] or sum(uses) != 48 or sum(map(len, tape)) != 906
                or prior.prior.digest(tape) != witness["physical_tapes_sha256"]):
            raise ValueError("Saved full witness failed direct physical replay")
        return {"index": index, "status": "PHYSICAL_REPLAYED", "uses": uses,
                "events": 906, "cpu_seconds": cpu() - begin}
    labels = sorted(times)
    ticks = [times[label] for label in labels]
    cert = saved["certificate"]
    with ExitStack() as stack:
        engines = open_orbits(stack, literal, ticks, caps)
        menu = {"split": f"replay_{index}"}
        model, keys, _ = projection(ticks, caps, native, stack, deadline, menu)
        if not same_projection(menu, saved):
            raise ValueError("Rebuilt terminal row menu changed")
        cuts = restore_cuts(saved, labels)
        keys += list(cuts)
        premises = independent_premises(times, labels, caps, engines, cuts, model, keys, deadline)
        if premises != cert["premises"]:
            raise ValueError("Terminal premise census changed")
        if cert["method"] == "RUP":
            directory = RESULTS if cert["proof"]["compact"] else BULK
            replay = replay_rup(f"split_{index}", cert, model, keys, caps, checker,
                                directory / cert["proof"]["name"], deadline)
        else:
            location = prior.ROOT / cert["proof"]["path"]
            if proof_files.file_pin(location) != {key: cert["proof"][key] for key in ("bytes", "sha256")}:
                raise ValueError("Weighted certificate bytes changed")
            counts = Counter()
            access = Premises(times, labels, caps, engines, cuts, deadline)
            access.verify(read_json(location), {}, counts)
            if dict(counts) != cert["leaves"]:
                raise ValueError("Weighted terminal certificate census changed")
            replay = {"leaf_rows": dict(counts)}
    if cpu() - begin > allowance:
        raise TimeoutError("Split aggregate CPU ceiling")
    return {"index": index, "status": "PROOF_REPLAYED", "premises": premises,
            "cpu_seconds": cpu() - begin, **replay}


def full_size_control(times, traces, panels):
    original = prior.read("origin_width")
    member = prior.read("split_0")["witness"]
    cycles = [w251.cycle_at_origins(group, row["best_origins"])
              for group, row in zip(member, original["cycles"], strict=True)]
    left = sorted(set(times).difference(*member))
    cycles += [left[index:index + 2] for index in range(0, len(left), 2)]
    caps = (26, 29, *(2,) * 5)
    _, first = w251.physical_emit(cycles, traces, HOLD, caps, panels)
    sites = read_sites(cycles, traces)
    _, second = replay_sites(cycles, sites, HOLD, caps, panels)
    if first != second or second != list(caps) or sum(map(len, sites)) != 906:
        raise ValueError("Archived supplied-width control does not re-emit its full tape")
    for group, cycle in enumerate(cycles):
        rotated = cycles.copy()
        shift = 1 + (group % (len(cycle) - 1))
        rotated[group] = cycle[shift:] + cycle[:shift]
        if read_sites(rotated, traces) != sites:
            raise ValueError("A cyclic change of coordinate origin changed the physical tape")
        _, used = replay_sites(rotated, sites, HOLD, caps, panels)
        if used != second:
            raise ValueError("Cyclic rotation changed the used sites")
    swapped = cycles.copy()
    swapped[0] = [cycles[0][1], cycles[0][0], *cycles[0][2:]]
    return {"read_sites": second, "events": 906, "individually_rotated_cycles": len(cycles),
            "wrong_origin_rejected": must_reject(
                lambda: replay_sites(swapped, sites, HOLD, caps, panels)
            )}


def replay_boundaries(libraries, times, labels, digest, begun):
    _, literal, _, _, _, checker = libraries
    # Recheck the origin-cover checker against an actually feasible quintuplet.
    with w251.LiteralOrigins(literal, TICKS, 7, 6) as engine:
        if not engine.fits((0, 1, 2, 3, 4)):
            raise ValueError("Expected known compatible quintuplet")
        control = must_reject(lambda: engine.cover((0, 1, 2, 3, 4)))
    proof_control = proof_files.qualify_checker(checker)
    deadline = time.process_time() + 240 - (cpu() - begun)
    boundaries = [marginal_35(times, labels, libraries, deadline),
                  marginal_37(times, labels, libraries, digest, deadline)]
    result = {"frame_sha256": digest, "inherited_marginals": boundaries, "terminals": [],
              "compatible_quint_false_cover_rejected": control, "proof_control": proof_control,
              "boundary_cpu_seconds": cpu() - begun, "utc": prior.placement.stamp()}
    write_receipt("boundary_replay", result)
    return result


def main():
    if sys.argv[1:] not in ([], ["boundaries"]):
        raise SystemExit("usage: replay48.py [boundaries]")
    begin, wall = cpu(), time.monotonic()
    libraries = setup(BULK / "boundary_check")
    times, traces, panels, digest = frame()
    if sys.argv[1:] or not (RESULTS / "boundary_replay.json").is_file():
        result = replay_boundaries(libraries, times, sorted(times), digest, begin)
    else:
        result = read_json(RESULTS / "boundary_replay.json")
        if result["frame_sha256"] != digest or [x["minimum"] for x in result["inherited_marginals"]] != [17, 17]:
            raise ValueError("Independent boundary replay uses another floor")
    if sys.argv[1:]:
        return
    full_start = cpu()
    result["full_size_supplied_control"] = full_size_control(times, traces, panels)
    result["full_size_supplied_control"]["cpu_seconds"] = cpu() - full_start
    if result["full_size_supplied_control"]["cpu_seconds"] > 10:
        raise TimeoutError("Supplied physical control CPU ceiling")
    frontier = read_json(RESULTS / "frontier.json")
    for item in frontier["tested"]:
        if item["status"] not in ("EXCLUDED_SPLIT", "FEASIBLE_48"):
            continue
        index = item["index"]
        saved = read_json(RESULTS / f"split_{index}.json")
        try:
            result["terminals"].append(replay_terminal(
                index, saved, times, traces, panels, digest, libraries
            ))
        except TimeoutError as error:
            result["terminals"].append({"index": index, "status": "REPLAY_CAPPED", "reason": str(error)})
    result.update(cpu_seconds=cpu() - begin, wall_seconds=time.monotonic() - wall,
                  utc=prior.placement.stamp())
    write_receipt("replay", result)


if __name__ == "__main__":
    main()

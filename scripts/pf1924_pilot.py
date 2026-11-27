"""Replay the frozen readers and test the prefix-first gate on synthetic EN1-600."""

from collections import Counter
from pathlib import Path
import subprocess
import sys
from time import process_time

import jm1896_solver as menu_engine
from cd1917_intake import audit, support
from cd1917_run import wire
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
from pysat.solvers import Cadical195

OUT = ROOT / "results/prefixfirst_1924_20261127"
WORK = ROOT / "generated/prefixfirst_1924"
JM = ROOT / "results/jointmenu_1896_20261127"
CD = ROOT / "results/clampdfs_1917_20261127"
ENGINE = ROOT / "generated/clampdfs_1917/cd1917_search"
D_LADDER = (2, 4, 6)


def receipt(name):
    return OUT / f"pf1924_{name}.json"


def checkpoint(name, **fields):
    start = read(receipt("START"))
    value = dict(utc=utc(), awake_seconds=round(awake() - start["awake_origin"], 3), **fields)
    write(receipt(name), value)
    print(name, fields.get("status"), value["awake_seconds"], flush=True)
    return value


def begin(name, cap):
    origin = read(receipt("START"))["awake_origin"]
    end = min(awake() + cap, origin + 10800 - 120)
    if name == "STAGE0":
        end = min(end, origin + cap)
    if awake() >= end:
        raise TimeoutError(f"{name} awake limit reached")
    if name != "STAGE0":
        checkpoint(name + "_START", status="RUNNING", awake_deadline=end, cap_seconds=cap)
    return end


def archived_inputs(tag):
    record = read(JM / f"jm1896_{tag}_A_START.json")
    return record["packet"], record["menu"]


def load(spec):
    return read(ROOT / verify(spec)["path"])


def answer_spec(tag):
    return read(JM / "jm1896_INTAKE.json")["decks"][tag.split("-")[0]]["truth"]


def study_dir(label):
    folder = WORK / f"pf1924_{label}"
    folder.mkdir(exist_ok=True)
    return folder


def read_with_menu(packet_path, menu_path, folder, cap, end):
    output = folder / "pf1924_menu_result.json"
    subprocess.run([sys.executable, "-B", str(ROOT / "scripts/jm1896_solver.py"),
                    packet_path, menu_path, output, str(end), str(cap)],
                   check=True, timeout=max(1, end - awake()))
    return read(output)


def finish(packet, reset, positions, folder, cap, end):
    data, keys, result, pilot = (folder / f"pf1924_{s}" for s in
                                  ("puzzle.txt", "keys.jsonl", "search.json", "native_pilot.json"))
    policy = [(0, positions[x]) if x in positions else (-1, []) for x in range(packet["a"])]
    wire(data, packet, reset, policy)
    subprocess.run([ENGINE, "first", data, keys, result, str(cap), "0", str(end), pilot],
                   check=True, timeout=max(1, end - awake() + 2))
    evidence = read(result)
    assert evidence["status"] in {"KEY", "KEYLESS", "CAPPED"}
    witness = read(keys) if evidence["keys"] else None
    summary = dict(status=evidence["status"], cpu_seconds=evidence["solver_cpu_seconds"],
                   wire=pin(data), nodes=evidence.get("nodes"))
    if witness:
        assert evidence["keys"] == 1 and reset == witness["q"]
        assert all(support(witness["T"][x]) == cells for x, cells in positions.items())
        summary.update(witness=pin(keys), replay=audit(packet, witness))
    return summary, witness


def differences(key, truth):
    return [[m, t] for m, (left, right) in enumerate(zip(key["plaintext"], truth["plaintext"], strict=True))
            for t, (x, y) in enumerate(zip(left, right, strict=True)) if x != y]


def intake():
    end = begin("STAGE0", 1200)
    work = WORK / "intake"
    cd = read(CD / "cd1917_FREEZE.json")
    jm = read(JM / "jm1896_FREEZE.json")
    from pysat import __version__ as pysat_version
    assert cd["engine_version"] == "cd1917-v1"
    assert pysat_version == jm["solver"]["pysat_version"]
    specs = [s for s in jm["code"] if s["path"] in {
        "scripts/jm1896_solver.py", "scripts/ft1578_runtime.py", "scripts/wr1784_rule.py"}]
    assert len(specs) == 3
    packet_spec, menu_spec = archived_inputs("FA-480")
    pins = [verify(s) for s in (*specs, *cd["sources"], cd["binary"], packet_spec, menu_spec)]
    staged_pins = read(work / "pf1924_pins.json")
    assert {p["path"]: p for p in pins} == {p["path"]: p for p in staged_pins}
    packet = load(packet_spec)
    truth = load(answer_spec("FA-480"))
    existing = work / "pf1924_FA-480_P"
    old_p = ROOT / "generated/clampdfs_1917/P_FA-480"
    search_p = read(existing / "pf1924_search.json")
    key_p = read(existing / "pf1924_keys.jsonl")
    assert search_p["status"] == "KEY" and not differences(key_p, truth)
    for ours, original in (("puzzle.txt", "puzzle.txt"), ("keys.jsonl", "keys.jsonl")):
        assert (existing / f"pf1924_{ours}").read_bytes() == (old_p / original).read_bytes()
    arm_p = dict(cpu_seconds=search_p["solver_cpu_seconds"], replay=audit(packet, key_p),
                 correct_letters=1027, archived_wire_and_witness_byte_match=True,
                 witness=pin(existing / "pf1924_keys.jsonl"), wire=pin(existing / "pf1924_puzzle.txt"))
    mixed, key = finish(packet, truth["q"], {x: support(row) for x, row in enumerate(truth["T"]) if x != 1},
                        study_dir("intake_mixed"), 30, end)
    assert mixed["status"] == "KEY", mixed
    arm_a = read(work / "pf1924_FA-480_A.json")
    if arm_a is None:
        arm_a = read_with_menu(ROOT / packet_spec["path"], ROOT / menu_spec["path"],
                               study_dir("intake_a"), 300, end)
    assert arm_a["status"] == "LEGAL_KEY", arm_a
    archived_a = read(JM / "jm1896_FA-480_A.json")["witness"]
    assert arm_a["key"] == load(archived_a)
    residual = differences(arm_a["key"], truth)
    assert len(residual) == 2
    checkpoint("STAGE0", status="PASS", engine_and_input_pins=pins,
               arm_a=dict(cpu_seconds=arm_a["solver_cpu_seconds"], replay=audit(packet, arm_a["key"]),
                          correct_letters=1027-len(residual), difference_cells=residual,
                          archived_witness_match=True),
               arm_p=arm_p, mixed=mixed | dict(free_rows=[1], correct_letters=1027-len(differences(key, truth))))


def rank_rows(packet):
    counts = Counter(x for body in packet["crib"] for x in body if x is not None)
    fixed = dict(packet["moves"])
    order = sorted((x for x in range(packet["a"]) if x not in fixed), key=lambda x: (counts[x], x))
    return order, counts


def truncate(packet, domains, dropped):
    lengths = [next((t for t, x in enumerate(body) if x in dropped), len(body))
               for body in packet["crib"]]
    active = [x for x in range(packet["a"]) if x not in dropped]
    renumber = dict(zip(active, range(len(active)), strict=True))
    prefix = dict(n=packet["n"], a=len(active), sites=[packet["sites"][x] for x in active],
                  names=packet["names"], moves=[[renumber[x], row] for x, row in packet["moves"]],
                  crib=[[renumber[x] if x is not None else None for x in body[:length]]
                        for body, length in zip(packet["crib"], lengths, strict=True)],
                  ciphertext=[body[:length] for body, length in zip(packet["ciphertext"], lengths, strict=True)])
    return prefix, [domains[x] for x in active], active, lengths


def prefix_census(packet, truth, dropped, lengths):
    inside, later, hidden, prefix_rows, used_moves = set(), set(), [], set(), set()
    n = packet["n"]
    for m, (crib, text, length) in enumerate(zip(packet["crib"], truth["plaintext"], lengths, strict=True)):
        origin = list(range(n))
        for t, x in enumerate(text):
            slot = origin[packet["sites"][x]]
            if t < length:
                inside.add(slot)
                prefix_rows.add(x)
                if t + 1 < length:
                    used_moves.add(x)
                if x in dropped:
                    assert crib[t] is None
                    hidden.append([m, t, x])
            else:
                later.add(slot)
            origin = [origin[(source + 1) % n] for source in truth["T"][x]]
    return dict(lengths=lengths, known_kept=sum(x is not None for crib, length in
                                               zip(packet["crib"], lengths, strict=True) for x in crib[:length]),
                slots_read_inside=sorted(inside), slots_read_later=sorted(later),
                rows_occurring_inside=sorted(prefix_rows), rows_applied_before_last_read=sorted(used_moves),
                hidden_dropped=hidden, planted_prefix_admitted=not hidden)


def backbone(packet, domains, witness, cap, end):
    """Find full-menu invariants with disjunctive blockers over remaining components."""
    start = process_time()

    def guard():
        if process_time() - start >= cap or awake() >= end:
            raise menu_engine.Capped

    choices, reset, _ = menu_engine.propagate_prefix(
        packet, menu_engine.filtered(packet, domains), guard=guard)
    assert choices is not None
    candidate_q, candidate_t = witness["q"], witness["T"]
    surviving = {}
    fixed = set()
    alternatives = 0
    status = "COMPLETE"
    with Cadical195(use_timer=True) as solver:
        frame = menu_engine.FrameSAT(solver, packet, choices, reset)
        for slot, values in enumerate(frame.reset_selectors):
            literals = [var for glyph, var in values if glyph != candidate_q[slot]]
            if literals:
                surviving["slot", slot] = literals
            else:
                fixed.add(("slot", slot))
        for x, (rows, selectors) in enumerate(zip(choices, frame.row_selectors, strict=True)):
            for kind, differs in (
                ("row", lambda row: row != candidate_t[x]),
                ("support", lambda row: support(row) != support(candidate_t[x])),
            ):
                literals = [var for row, var in zip(rows, selectors, strict=True) if differs(row)]
                if literals:
                    surviving[kind, x] = literals
                else:
                    fixed.add((kind, x))
        try:
            for m, length in enumerate(menu_engine.initial_prefixes(packet)):
                guard()
                frame.extend(m, length)
            while surviving:
                guard()
                block = frame.fresh()
                frame.add([-block, *sorted({var for lits in surviving.values() for var in lits})])
                while True:
                    guard()
                    solver.conf_budget(menu_engine.CONFLICT_BATCH)
                    sat = solver.solve_limited(assumptions=[block])
                    if sat is None:
                        continue
                    if sat is False:
                        fixed.update(surviving)
                        surviving.clear()
                        break
                    q, rows = frame.candidate()
                    _, failed = menu_engine.inspect_candidate(packet, q, rows)
                    if all(i is None for i in failed):
                        positive = set(solver.get_model())
                        alternatives += 1
                        surviving = {field: lits for field, lits in surviving.items()
                                     if not any(var in positive for var in lits)}
                        break
                    for m, i in enumerate(failed):
                        if i is not None:
                            guard()
                            assert i >= frame.lengths[m]
                            frame.extend(m, min(len(packet["crib"][m]), i + menu_engine.EXTENSION))
                frame.add([-block])
        except menu_engine.Capped:
            status = "CAPPED"
    return dict(status=status, cpu_seconds=process_time()-start, alternative_keys=alternatives,
                slots=sorted(i for kind, i in fixed if kind == "slot"),
                rows=sorted(i for kind, i in fixed if kind == "row"),
                supports=sorted(i for kind, i in fixed if kind == "support"))


def pilot():
    end = begin("STAGE1", 3000)
    packet_spec, menu_spec = archived_inputs("EN1-600")
    packet, domains = load(packet_spec), load(menu_spec)
    order, counts = rank_rows(packet)
    checkpoint("STAGE1_RULE", status="FROZEN", inputs=[packet_spec, menu_spec],
               source=pin(Path(__file__)), d_ladder=D_LADDER,
               rank="Count all non-null effective crib occurrences, including archived copy supplies. "
                    "Rank mutable rows by increasing count, then increasing zero-based row index.",
               mutable_row_order=[[x, counts[x]] for x in order],
               dropped_by_d={d: order[:d] for d in D_LADDER},
               cutoff="Stop each message immediately before its first known dropped letter. "
                      "Exclude dropped readers and menus entirely with a reversible row renumbering.",
               menu="Archived 1896 arm A options and ranks; all surviving menu components for proof.",
               pilot_finish_cap_cpu=120, pilot_menu_cap_cpu=300, pilot_backbone_cap_cpu=300,
               later_slot_gate=6, read_floor="Exact nine-message replay and at least 1007/1027 letters.",
               oracle_scope="True key only for Stage 1(a), census, and post-search grading. "
                            "1914 and 1919 prior findings are used only in the report.")
    truth = load(answer_spec("EN1-600"))
    audit(packet, truth)
    rows = []
    for d in D_LADDER:
        if awake() >= end:
            raise TimeoutError("Stage 1 awake limit")
        dropped = set(order[:d])
        folder = study_dir(f"EN1-600_d{d}")
        oracle, key = finish(packet, truth["q"], {x: support(row) for x, row in enumerate(truth["T"])
                                                  if x not in dropped}, folder, 120, end)
        if key:
            residual = differences(key, truth)
            oracle.update(correct_letters=1027-len(residual), replay_equivalent_differences=residual)
        prefix, reduced, active, lengths = truncate(packet, domains, dropped)
        census = prefix_census(packet, truth, dropped, lengths)
        source, menu = (folder / f"pf1924_prefix_{x}.json" for x in ("packet", "menu"))
        write(source, prefix)
        write(menu, reduced)
        outcome = read_with_menu(source, menu, folder, 300, end)
        summary = dict(status=outcome["status"], reason=outcome.get("reason"),
                       cpu_seconds=outcome["solver_cpu_seconds"], terminal_rank_width=outcome["rank_width"],
                       sat_calls=outcome.get("sat_calls"), conflicts=outcome.get("conflicts"),
                       input=pin(source), menu=pin(menu), active_rows=active,
                       terminal_propagation=next(iter(outcome.get("propagation", [])[-1:]), None))
        gate = False
        if outcome["status"] == "LEGAL_KEY":
            key = outcome["key"]
            summary["replay"] = audit(prefix, key)
            summary["witness"] = pin(folder / "pf1924_menu_result.json")
            core = backbone(prefix, reduced, key, 300, end)
            for label in ("rows", "supports"):
                core[label] = [active[x] for x in core[label]]
            core["wrong_slots"] = [i for i in core["slots"] if key["q"][i] != truth["q"][i]]
            core["wrong_rows"] = [x for x in core["rows"] if key["T"][active.index(x)] != truth["T"][x]]
            core["wrong_supports"] = [x for x in core["supports"]
                                      if support(key["T"][active.index(x)]) != support(truth["T"][x])]
            core["unresolved_later_slots"] = sorted(set(census["slots_read_later"]) - set(core["slots"]))
            core["unresolved_total_slots"] = packet["n"] - len(core["slots"])
            summary["backbone"] = core
            gate = (oracle.get("correct_letters", 0) >= 1007 and core["status"] == "COMPLETE"
                    and not any(core[k] for k in ("wrong_slots", "wrong_rows", "wrong_supports"))
                    and len(core["unresolved_later_slots"]) <= 6)
        row = dict(d=d, dropped=order[:d], finish_oracle=oracle, prefix_census=census, prefix_solve=summary,
                   gate=gate)
        rows.append(row)
        checkpoint(f"STAGE1_d{d}", status="PASS" if gate else "NO_PASS", **row)
    checkpoint("STAGE1", status="PASS" if any(row["gate"] for row in rows) else "GATE_CLOSED",
               ladder=[dict(d=row["d"], gate=row["gate"], receipt=pin(receipt(f"STAGE1_d{row['d']}")))
                       for row in rows])


if __name__ == "__main__":
    environment(WORK / "tmp")
    {"intake": intake, "pilot": pilot}[sys.argv[1]]()

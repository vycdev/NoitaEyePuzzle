"""Run the frozen proposal, eight-pin portfolio, and pin-removal fallback."""

import os

from fm1577_common import legal
from nj1606_common import replay
from sc1409_replay_io import text_hash
from ss1686_moves import frequency

from mp1711_endings import JOINT_METHOD, scan
from mp1711_runtime import STOCK, TIMER, at, awake, child, pin, read, status, write
from mp1711_stock import (
    ARM_CAP, EXHAUSTED, FALLBACK_CAP, NO_KEY, ending_selection,
    fallback_order,
)

DROP_CAP = 200
DROP_RUNS = 4
P6_CAP = 300


def selected(packet, raw_path, language, run, end, name, method=JOINT_METHOD):
    data, raw = read(packet), read(raw_path)
    key = raw["certificate"]["witness"]
    fixed = raw["pins"]
    replay(data, key, "L1249")
    chosen, joint, _ = scan(data, key, fixed, run, f"{name}-joint", end, language, method)
    if chosen is not None:
        ending = joint
    else:
        ending = ending_selection(packet, raw_path, language, run, end, fixed, f"{name}-stock-ending")
        if ending["status"] == "COMPLETE":
            chosen = read(at(ending["snapshot"]))["witness"]
        else:
            chosen = key
    assert all(chosen["T"][row] == key["T"][row] for row in fixed)
    evidence = replay(data, chosen, "L1249")
    return dict(physical=evidence, joint=joint, ending=ending, text_sha256=text_hash(chosen["plaintext"]))


def attempt(name, packet, root, guess, directory, nominal_cap, end, dropped=()):
    cap = min(nominal_cap, end - awake())
    if cap < 3:
        return dict(status="NOT_RUN_HARD_LIMIT", nominal_cap=nominal_cap, dropped=list(dropped))
    output = directory / f"{name}.json"
    if output.exists():
        output = directory / f"{name}-resume.json"
    if dropped:
        def args(begun):
            return (packet, root, guess, TIMER, STOCK, output, begun, cap, os.getpid(), *dropped)
        worker = "je1707_drop.py"
    else:
        def args(begun):
            return ("finish", packet, root, guess, TIMER, STOCK, output, "P", 8, begun, cap, os.getpid())
        worker = "ss1686_worker.py"
    timing = child(worker, args, name, cap, directory)
    raw = read(output) or {}
    result = dict(status=status(raw, timing), timing=timing, nominal_cap=nominal_cap,
                  snapshot=pin(output) if raw else None, dropped=list(dropped))
    result.update({k: raw[k] for k in ("elapsed", "build_seconds", "prefix_models",
                                       "suffix_clauses", "pins", "sat") if k in raw})
    if "pins" in raw:
        expected = [row for row in frequency(read(packet))[0][:8] if row not in dropped]
        assert raw["pins"] == expected
    if result["status"] == "REPLAY":
        witness = raw["certificate"]["witness"]
        proposed = read(guess)["T"]
        assert all(witness["T"][row] == proposed[row] for row in raw["pins"])
    return result


def portfolio(packet, root, guess_path, directory, language, end, resumed=None):
    guess = read(guess_path)
    data = read(packet)
    order = fallback_order(guess)
    assert all(legal(row, x, data["sites"], "L1249", data["n"]) for x, row in enumerate(guess["T"]))
    attempts = list(resumed or ())
    plan = [("P8", guess_path, ARM_CAP, (), None)]
    for i, row in enumerate(order, 1):
        letter = row["letter"]
        moves = guess["T"].copy()
        moves[letter] = guess["ranks"][letter]["top"][1]["row"]
        name = f"P8F-{i:02d}"
        changed = directory / f"{name}-proposal.json"
        write(changed, dict(guess, T=moves))
        plan.append((name, changed, FALLBACK_CAP, (), letter))
    plan.extend((f"P7D-{i:02d}", guess_path, DROP_CAP, (row["letter"],), None)
                for i, row in enumerate(order[:DROP_RUNS], 1))
    plan.append(("P6D", guess_path, P6_CAP, tuple(row["letter"] for row in order[:2]), None))
    for row, (name, _, _, _, _) in zip(attempts, plan):
        assert row["status"] in EXHAUSTED and row["route"] == name
        at(row["snapshot"])
    for name, path, cap, dropped, replaced in plan[len(attempts):]:
        row = attempt(name, packet, root, path, directory, cap, end, dropped)
        row.update(route=name, replaced_pin=replaced)
        attempts.append(row)
        if row["status"] == "REPLAY":
            decision = row | selected(packet, at(row["snapshot"]), language, directory, end, name)
            return decision | dict(order=order, attempts=attempts)
        if row["status"] not in NO_KEY:
            return dict(status=row["status"], route=name, order=order, attempts=attempts)
    capped = [row for row in attempts if row["status"] == "TIME_CAP"]
    if any(row["timing"]["cap_awake_seconds"] < row["nominal_cap"] - 0.1 for row in capped):
        state = "NOT_RUN_HARD_LIMIT"
    elif capped:
        state = "TIME_CAP"
    else:
        state = "RESTRICTED_EXHAUSTED"
    return dict(status=state, route=None, order=order, attempts=attempts)

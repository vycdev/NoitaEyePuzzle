"""Run the frozen proposal, eight-pin portfolio, and pin-removal fallback."""

import os

from fm1577_common import legal
from nj1606_common import replay
from sc1409_replay_io import text_hash
from ss1686_moves import adapter, frequency

from je1707_endings import JOINT_METHOD, scan
from je1707_preflight import at
from je1707_runtime import RUNS, STOCK, TIMER, TMP, awake, child, pin, read, status, write
from je1707_stock import (
    ARM_CAP, EXHAUSTED, FALLBACK_CAP, NO_KEY, ending_selection,
    fallback_order, proposal,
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


def portfolio(packet, root, guess_path, directory, language, end, earlier=None):
    guess = read(guess_path)
    data = read(packet)
    order = fallback_order(guess)
    assert all(legal(row, x, data["sites"], "L1249", data["n"]) for x, row in enumerate(guess["T"]))
    attempts = [] if earlier is None else list(earlier)
    if earlier is None:
        plan = [("P8", guess_path, ARM_CAP, (), None)]
        for i, row in enumerate(order, 1):
            letter = row["letter"]
            moves = guess["T"].copy()
            moves[letter] = guess["ranks"][letter]["top"][1]["row"]
            name = f"P8F-{i:02d}"
            changed = directory / f"{name}-proposal.json"
            write(changed, dict(guess, T=moves))
            plan.append((name, changed, FALLBACK_CAP, (), letter))
    else:
        assert len(earlier) == 9 and all(row["status"] in EXHAUSTED for row in earlier)
        plan = []
    plan.extend((f"P7D-{i:02d}", guess_path, DROP_CAP, (row["letter"],), None)
                for i, row in enumerate(order[:DROP_RUNS], 1))
    plan.append(("P6D", guess_path, P6_CAP, tuple(row["letter"] for row in order[:2]), None))
    for name, path, cap, dropped, replaced in plan:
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


def run_panel(manifest, cohort, end):
    plants = [f"37-{cohort}-{label}-780" for label in ("en0", "en1", "fi0", "fi1")]
    order = plants + [f"{tag}-shuffle" for tag in plants]
    assert set(order) == set(manifest)
    assert all(set(row) <= {"packet", "root", "language", "shuffle"} for row in manifest.values())
    paths = {tag: tuple(at(manifest[tag][field]) for field in ("packet", "root")) for tag in order}
    result, proposals = {}, {}
    for tag in order:
        base = tag.removesuffix("-shuffle")
        packet, root = paths[tag]
        run = RUNS / tag
        run.mkdir(exist_ok=True)
        if tag == base:
            if end - awake() < 30:
                proposals[base] = dict(error="Hard limit before frozen proposal")
            else:
                try:
                    proposals[base] = proposal(packet, run, end)
                    if proposals[base]["smoother"]["iterations"] != 480:
                        proposals[base]["error"] = "Frozen proposal did not complete 480 iterations"
                except (RuntimeError, TimeoutError) as exc:
                    proposals[base] = dict(error=str(exc))
        else:
            assert adapter(read(packet)) == adapter(read(paths[base][0]))
            assert root.read_bytes() == paths[base][1].read_bytes()
        guess = proposals[base]
        if "error" in guess:
            decision = dict(status="NOT_RUN_PROPOSAL_FAILURE", route=None)
        else:
            decision = portfolio(packet, root, at(guess["proposal"]), run, manifest[tag]["language"], end)
        result[tag] = dict(proposal=guess if tag == base else dict(shared_with=base), decision=decision)
        write(TMP / f"{cohort}-progress.json", result)
        print(tag, decision["status"], decision.get("route"), flush=True)
    return result

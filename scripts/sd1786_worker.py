"""Single bounded worker for archived or fresh L1249 practice runs."""
from pathlib import Path
import sys
from contextlib import nullcontext
from time import process_time

from ft1578_runtime import GIB, awake, read, write
from sd1786_rule import ASSETS, WORK, certify, ranks, root_export

import sy1785_worker as prior

prior.WORK, prior.ASSETS = WORK, ASSETS


def guarded(paths):
    prior.guarded_inputs([path for p in paths for path in (p, p.with_suffix(p.suffix + ".tmp"))])


def reading(packet, root, proposal, selection, output, s, rule, cap, end, profile, oracle=None):
    from cl1466_engine import load_case
    from sd1786_symbolic import install_sound
    from sd1786_walk import adjacent_menu_forks, try_walk

    guarded([packet, root, proposal, selection, output, *([oracle] if oracle else [])])
    stop = process_time() + cap
    free = frozenset(read(selection)["order"][:s])
    assert len(free) == s and s <= 3 and 0 not in free
    data, root_data, guess = map(read, (packet, root, proposal))
    case = load_case(packet)
    menus = guess["rankings"]
    # The oracle input deliberately exports move rows only. Reset glyph names
    # and all unknown letters must still be recovered from the practice packet.
    if oracle:
        supplied = read(oracle)
        assert {int(x) for x in supplied} == set(range(case.a)) - free
        guess["T"] = [row if x in free else supplied[str(x)] for x, row in enumerate(guess["T"])]
        menus = [rows if x in free else [supplied[str(x)]] for x, rows in enumerate(menus)]
        arms = (("supplied_rows", True, stop),)
    else:
        arms = (("incumbents", True, stop - cap * .74), ("saved-menus", False, stop))
    if root_data["status"] == "UNSAT":
        write(output, dict(status="RESTRICTED_UNSAT", free=sorted(free), attempts=[],
                           reason="No legal prefix under the selected rule"))
        return
    attempts = []
    def save(key, state):
        assert all(x in free or row in menus[x] for x, row in enumerate(key["T"]))
        write(output, dict(status=state, free=sorted(free), key=key, attempts=attempts,
                           replay=certify(data, key, rule)))

    def physical_arm(label, proposal, allowance, **details):
        before = process_time()
        key, state, stats = try_walk(case, root_data, proposal, free, rule, allowance)
        attempts.append(dict(arm=label, status=state, cpu_seconds=process_time()-before,
                             **stats, **details))
        if key is not None:
            save(key, state)
        else:
            write(output, dict(status="SEARCHING", free=sorted(free), attempts=attempts))
        return key, state

    with install_sound(case) if rule == "sound" else nullcontext():
        if profile == "oracle-walk":
            key, state = physical_arm("supplied_rows_physical", guess, stop-process_time()-.35)
            if key is None:
                status = "RESTRICTED_UNSAT" if state == "UNSAT" else state
                write(output, dict(status=status, free=sorted(free), attempts=attempts))
            return
        if profile == "walk-menu":
            assert oracle is None
            if physical_arm("incumbents_physical", guess, cap * (.12 if s == 1 else .50))[0]:
                return
            deadline = stop - cap * .40
            choices = adjacent_menu_forks(case, root_data, guess, menus, free,
                                          min(deadline, process_time()+5))[:6]
            for i, (rank, letter, row) in enumerate(choices):
                allowance = min(cap * .55, (deadline - process_time()) / (len(choices) - i))
                if allowance <= .2:
                    break
                changed = guess["T"].copy()
                changed[letter] = row
                if physical_arm("one_menu_row_physical", guess | {"T": changed}, allowance,
                                letter=letter, menu_rank=rank, proposed_forks=len(choices))[0]:
                    return
            arms = (("saved-menus", False, stop),)
        for label, incumbents, end_cpu in arms:
            started = process_time()
            stat = {}

            def report(row):
                stat.update(row)
                write(output, dict(status="SEARCHING", free=sorted(free),
                                   attempts=[*attempts, stat | {"arm": label}]))

            key, state = prior.solve_arm(case, root_data, guess, menus, free, incumbents, end_cpu, end, report)
            attempts.append(stat | dict(arm=label, status=state, cpu_seconds=process_time() - started))
            if key is not None:
                save(key, state)
                return
            if awake() >= end:
                break
    final = "RESTRICTED_UNSAT" if state in {"UNSAT", "MENU_ARC_CONFLICT"} or (
        oracle and state in {"inconsistent fixed segment", "empty arc or reset domain",
                             "more than four forced move endpoints", "forced row is illegal"}
    ) else state
    write(output, dict(status=final, free=sorted(free), attempts=attempts))


def rerank(packet, original, soft, out):
    import numpy as np

    guarded([packet, original, soft, out])
    data, guess = read(packet), read(original)
    with np.load(soft, allow_pickle=False) as weights:
        menus, counts, _ = ranks(ASSETS / "sound-rank.dylib", data, weights["moves"], "sound")
    assert all(menus)
    # Keep a surviving incumbent at slot one, including promoted v4w rows.
    # Rank the remaining entries with the unchanged saved soft scores.
    from sd1786_rule import legal, observations

    pairs = observations(data["crib"], data["ciphertext"], data["a"])
    menus = [([row] + [other for other in menu if other != row])[:128]
             if legal(row, x, data["sites"], data["n"], pairs) else menu
             for x, (row, menu) in enumerate(zip(guess["T"], menus, strict=True))]
    write(out, guess | dict(rankings=menus, menu_counts=counts, T=[menu[0] for menu in menus]))


def main(limit, phase, *args):
    from sh1723_guarded_worker import check_limit, worker

    worker.ASSETS = ASSETS
    if phase == "repair":
        return prior.dispatch(limit, phase, *args)
    if phase == "sound-work":
        from sd1786_propose import work

        return work(limit, *args)
    check_limit(limit)
    if phase == "root":
        return root_export(*map(Path, args))
    if phase == "rank":
        return rerank(*map(Path, args))
    if phase == "read":
        option = args[9] if len(args) > 9 else "base"
        if option in {"base", "oracle-walk", "walk-menu"}:
            profile = option
            oracle = Path(args[10]) if len(args) > 10 else None
        else:
            assert len(args) == 10
            profile, oracle = "base", Path(option)
        return reading(*map(Path, args[:5]), int(args[5]), args[6], float(args[7]), float(args[8]), profile, oracle)
    if phase in {"checks", "walk-check"}:
        from sd1786_checks import run, walk_control

        return (run if phase == "checks" else walk_control)(Path(args[0]))
    if phase == "audit":
        from sd1786_checks import audit

        return audit(*map(Path, args))
    if phase == "select":
        from sy1785_symbolic import rank_rows

        packet, proposal, soft, out = map(Path, args)
        guarded([packet, proposal, soft, out])
        return write(out, rank_rows(read(packet), read(proposal), soft))
    raise ValueError(phase)


if __name__ == "__main__":
    limit, action, *params = sys.argv[1:]
    assert int(limit) == 5 * GIB
    main(int(limit), action, *params)

"""Opened-only checks for reset names, move rows, and the repair radius."""

from unittest.mock import patch

import he1699_engine as engine
from ft1578_runtime import read


def diagnose(packet, root, proposal, answer, output, fixed, started, cap, parent):
    import wt1694_solver as original
    from fm1577_worker import limit_reads
    from sc1409_replay_sat import FALSE, TRUE

    truth, masks = read(answer), read(root)["root_domains"]
    build = original.stock.build
    n, a = len(truth["q"]), len(truth["T"])

    def specialized(solver, case, domains, variant):
        domains = dict(domains, root_domains=masks.copy())
        if fixed == "names":
            start = a * n
            fixed_values = truth["q"]
        else:
            assert fixed == "rows"
            start = 0
            fixed_values = [(old + 1) % n for row in truth["T"] for old in row]
        for i, value in enumerate(fixed_values, start):
            chosen = 1 << value
            assert masks[i] & chosen
            domains["root_domains"][i] = chosen

        pool = build(solver, case, domains, variant)
        assert pool.names is not None
        # Check and enforce the oracle even if a builder ignores a mask.
        if fixed == "names":
            required = [pool.names.forward[i].get(x, FALSE) for i, x in enumerate(truth["q"])]
        else:
            required = [move.inverse[i].get((x + 1) % n, FALSE)
                        for move, row in zip(pool.moves, truth["T"], strict=True)
                        for i, x in enumerate(row)]
        assert FALSE not in required
        for lit in set(required) - {TRUE}:
            pool.formula.add(lit)
        return pool

    original.limit_search_reads([packet, root, proposal, output, output.with_suffix(".json.tmp"),
                                 engine.ASSETS / "deadline.dylib"])
    limit_reads([packet, root, proposal, output, output.with_suffix(".json.tmp"),
                 engine.ASSETS / "deadline.dylib"])
    with patch.object(original.stock, "build", specialized):
        engine.core(packet, root, proposal, output, started, cap, parent)

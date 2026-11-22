"""Export fresh E+P units proved by step 1580's move-domain refuter."""
from fm1577_common import awake
from sc1409_replay_sat import members
from sc1409_sat import FixedValues
from wl1585_filter import moves_filter


def add_facts(solver, pool, root, deadline):
    fixed = FixedValues(solver)
    status, layer, rounds, moves = moves_filter(pool.case, root, lambda: awake() >= deadline)
    summary = dict(refuter_status=status, layer=layer, rounds=rounds, up_units=0, new_units=0)
    if status == "UNSAT":
        with pool.formula.section("wr1580_facts"):
            pool.formula.add()
        return summary | {"new_contradiction": True}, []
    if status != "ROOT_COMPLETE":
        return summary, []
    units = []
    covered = 0
    n = pool.n
    for x, row in enumerate(moves):
        for dest, permitted in enumerate(row):
            original = root["root_domains"][x*n + dest]
            assert not (permitted & ~original)
            candidates = [(old, False) for old in members(original & ~permitted)]
            if original != permitted and permitted.bit_count() == 1:
                candidates.append((permitted.bit_length()-1, True))
            for old, positive in candidates:
                lit = pool.moves[x].inverse[dest][old]
                lit = lit if positive else -lit
                reason = fixed(lit)
                fact = dict(letter=x, dest=dest, source=old, allowed=positive)
                if reason < 0:
                    with pool.formula.section("wr1580_facts"):
                        pool.formula.add()
                    return summary | {"new_contradiction": True, "opposed_unit": fact}, []
                if reason:
                    covered += 1
                else:
                    units.append((lit, fact))
    with pool.formula.section("wr1580_facts"):
        for lit, _ in units:
            pool.formula.add(lit)
    return (summary | dict(up_units=covered, new_units=len(units),
                           added_positive=sum(row["allowed"] for _, row in units)),
            [row for _, row in units])

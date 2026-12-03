"""Exhaustive tiny oracles, hand checks and paired 83-label controls."""

from itertools import product
from time import process_time

from case_data import (
    SEEDS, check_deadline, control_pair, json_digest, load_witness,
    read_receipt, repairs, restore,
)
from explicit import OrderMenu, compare, cycle_window, replay_stream, solve as solve_explicit
from successors import check_edges, complete, join, solve as solve_successors


def hand_checks(deadline):
    pool = (0, 1, 2, 3)
    graph_tests = {
        "multiple successors": (((0, 1), (0, 2)), "successor"),
        "multiple predecessors": (((0, 2), (1, 2)), "predecessor"),
        "proper subtour": (((0, 1), (1, 0)), "proper_cycle"),
        "full cycle": (((0, 1), (1, 2), (2, 3), (3, 0)), None),
        "two paths": (((0, 1), (2, 3)), None),
        "unseen and disconnected": (((0, 1),), None),
    }
    for edges, expected in graph_tests.values():
        legal, issue = check_edges(pool, edges)
        assert issue == expected
        if legal is not None:
            order = complete(pool, legal)
            assert set(edges) <= set(zip(order, order[1:] + order[:1]))

    oracles = {
        "empty word": (((0, 1, 2),), ((),), ((1, 0),), True, True),
        "first and last gaps": (((0, 1, 2),), ((1, 2), (0, 1)), ((0, 0), (2, 2)), True, True),
        "missing partner fits": (((0, 1, 2),), ((0, 1, 0),), ((2, 2),), True, True),
        "two missing members": (((0, 1, 2, 3),), ((0, 1, 0),), (None,), False, False),
        "one budget shared by pools": (
            ((0, 1, 2), (3, 4, 5)), ((0, 1, 0, 3, 4, 3),), ((2, 2),), False, False
        ),
        "cross-body directed conflict": (
            ((0, 1, 2),), ((0, 1, 2, 0, 1, 2), (0, 2, 1, 0, 2, 1)), (None, None), False, False
        ),
        "cross-body proper subtour": (((0, 1, 2),), ((0, 1), (1, 0)), (None, None), True, False),
    }
    for pools, bodies, clamped, free, fixed in oracles.values():
        primary = solve_successors(bodies, pools, clamped, deadline)
        explicit = solve_explicit(bodies, OrderMenu(pools), clamped, deadline)
        compare(primary, explicit, bodies, OrderMenu(pools))
        assert (primary["free"]["status"] == "witness") == free
        assert (primary["clamped"]["status"] == "witness") == fixed

    assert join((pool,), [{((),): None}], process_time())["status"] == "capped"
    try:
        solve_explicit(((0,),), OrderMenu((pool,)), (None,), process_time())
    except TimeoutError:
        pass
    else:
        raise AssertionError("an exhausted deadline must cap explicit replay")
    return list(graph_tests) + list(oracles) + ["successor and explicit caps"]


def tiny_full_enumeration(deadline):
    partitions = (
        ((0,), (1,), (2,)), ((0, 1), (2,)), ((0, 2), (1,)),
        ((0,), (1, 2)), ((0, 1, 2),),
    )
    words = [word for length in range(6) for word in product(range(3), repeat=length)]
    short = [word for word in words if len(word) <= 3]
    literal_repairs = literal_order_checks = settings = 0
    for pools in partitions:
        menu = OrderMenu(pools)
        explicit_orders = [menu.full_orders(index) for index in range(len(menu.products))]
        options = {}
        for word in words:
            check_deadline(deadline)
            legal = {}
            for repair in repairs(range(3), len(word)):
                restored = restore(word, repair)
                projections = [tuple(label for label in restored if label in pool) for pool in pools]
                matching = {
                    index for index, orders in enumerate(explicit_orders)
                    if all(cycle_window(order, projected) for order, projected in zip(orders, projections))
                }
                literal_repairs += 1
                literal_order_checks += len(explicit_orders)
                if matching:
                    legal[repair] = matching
            options[word] = legal
        for bodies in (*((word,) for word in words), *product(short, repeat=2)):
            primary = solve_successors(bodies, pools, (None,) * len(bodies), deadline)
            full = set(range(len(explicit_orders)))
            fixed = full.copy()
            for body, local in zip(bodies, primary["local"]):
                choices = options[body]
                full &= set().union(*choices.values())
                fixed &= choices.get(None, set())
                assert local["legal_sha256"] == json_digest(list(choices))
            assert (primary["free"]["status"] == "witness") == bool(full)
            assert (primary["clamped"]["status"] == "witness") == bool(fixed)
            settings += 1
    return {"partition_packet_settings": settings, "literal_repairs": literal_repairs,
            "literal_circuit_checks": literal_order_checks}


def run_pairs(deadline, primary_packet=None):
    pools, _ = load_witness()
    menu = OrderMenu(pools)
    results = []
    for seed in SEEDS:
        for arm, packet in control_pair(pools, seed).items():
            bodies, true_repairs, true_orders = zip(*packet)
            emitted = sum(
                replay_stream(body, pools, repair, orders)
                for body, repair, orders in packet
            )
            if primary_packet is None:
                result = solve_successors(bodies, pools, true_repairs, deadline)
            else:
                result = solve_explicit(bodies, menu, true_repairs, deadline)
                saved = primary_packet[len(results)]
                assert saved["seed"] == seed and saved["arm"] == arm
                assert saved["packet_sha256"] == json_digest(packet)
                result["primary_witness_emissions_replayed"] = compare(saved, result, bodies, menu)
            assert all(local["clamped_legal"] for local in result["local"])
            if arm == "shared":
                assert result["free"]["status"] == result["clamped"]["status"] == "witness"
            results.append({
                "seed": seed, "arm": arm, "packet_sha256": json_digest(packet),
                "known_omissions": true_repairs, "known_emissions_replayed": emitted,
                "observed_adjacent_repeats": sum(
                    left == right for body in bodies for left, right in zip(body, body[1:])
                ),
                **result,
            })
    return results


def primary_controls(deadline):
    return {"status": "passed", "hand_checks": hand_checks(deadline), "packets": run_pairs(deadline)}


def independent_controls(deadline):
    primary = read_receipt("successors_controls.json")
    assert primary["status"] == "passed"
    return {"status": "passed", "tiny": tiny_full_enumeration(deadline),
            "packets": run_pairs(deadline, primary["packets"])}

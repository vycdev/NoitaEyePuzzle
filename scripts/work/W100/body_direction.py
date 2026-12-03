"""Check whether per-body direction can explain the guarded orientation conflicts."""

from itertools import combinations, product
from time import perf_counter, process_time

from case_data import (
    NAMES, check_deadline, csv_suffixes, load_witness, physical_suffixes, restore, write_receipt,
)
from explicit import OrderMenu
from guarded_order import and_masks, union, with_physical_pairs, with_w061
from orientation_certificate import index_bits


def reverse(order):
    return order[:1] + order[:0:-1]


def reverse_permutation(menu):
    lookup = {combination: index for index, combination in enumerate(menu.products)}
    column = [tuple(orders.index(reverse(order)) for order in orders) for orders in menu.orders]
    return [lookup[tuple(options[index] for options, index in zip(column, key))] for key in menu.products]


def replay_signed(body, menu, repair, orders, direction):
    active = set(body)
    repaired = restore(body, repair)
    rotations = [tuple(label for label in order if label in active) for order in orders]
    projected = [label for label in repaired if label in active]
    emitted = []
    phase = {}
    for label in projected:
        index = menu.owner[label]
        order = rotations[index]
        if index not in phase:
            phase[index] = order.index(label)
        emitted.append(order[phase[index]])
        phase[index] = (phase[index] + direction) % len(order)
    assert emitted == projected
    if repair is not None and repair[0] in active:
        assert emitted.pop(repair[1]) == repair[0]
    assert tuple(emitted) == body


def directions_fit(bodies, menu, options, physical, deadline):
    permutation = reverse_permutation(menu)
    assert all(permutation[backward] == forward for forward, backward in enumerate(permutation))
    forward = [union(row.values()) for row in options]
    backward = [sum(1 << permutation[i] for i in index_bits(mask)) for mask in forward]
    row_masks = list(zip(forward, backward))
    candidates = []
    for tail in product(range(2), repeat=len(bodies) - 1):
        check_deadline(deadline)
        direction = (0, *tail)
        allowed = and_masks((row[sign] for row, sign in zip(row_masks, direction)), menu.every_order)
        candidates.extend((direction, index) for index in index_bits(allowed))

    physical_support = [set(index_bits(union(row.values()))) for row in physical]
    direct = []
    for number, key in enumerate(menu.products):
        check_deadline(deadline)
        if number not in physical_support[0]:
            continue
        turned = tuple(
            order_list.index(reverse(order_list[index]))
            for order_list, index in zip(menu.orders, key)
        )
        backwards_id = menu.products.index(turned)
        local = [tuple(sign for sign, order in enumerate((number, backwards_id)) if order in supports)
                 for supports in physical_support[1:]]
        direct.extend(((0, *rest), number) for rest in product(*local))
    assert candidates == sorted(direct)
    for signs, order_id in candidates:
        check_deadline(deadline)
        orders = menu.full_orders(order_id)
        for body, sign, repairs in zip(bodies, signs, physical):
            effective = permutation[order_id] if sign else order_id
            repair = next(option for option, mask in repairs.items() if mask & (1 << effective))
            replay_signed(body, menu, repair, orders, -1 if sign else 1)

    smallest = []
    tested = 0
    if not candidates:
        for length in range(1, len(bodies) + 1):
            for subset in combinations(range(len(bodies)), length):
                check_deadline(deadline)
                tested += 1
                initial, *rest = subset
                compatible = and_masks((forward[i] | backward[i] for i in rest), forward[initial])
                if not compatible and (not smallest or len(smallest[0]) == length):
                    smallest.append(subset)
    return {
        "settings": len(menu.products) * (1 << (len(bodies) - 1)),
        "survivors": len(candidates),
        "side_consistent_survivors": sum(len(set(signs[::2])) == len(set(signs[1::2])) == 1
                                         for signs, _ in candidates),
        "first_survivor": candidates[0] if candidates else None,
        "body_subsets_tested": tested,
        "smallest_contradictions": [[NAMES[i] for i in subset] for subset in smallest],
    }


def control_checks(deadline):
    menu = OrderMenu(((0, 1, 2), (3, 4, 5)))
    forward = (0, 1, 2, 0, 1, 2, 3, 4, 5, 3, 4, 5)
    reversed_all = (0, 2, 1, 0, 2, 1, 3, 5, 4, 3, 5, 4)
    reversed_one = (0, 2, 1, 0, 2, 1, 3, 4, 5, 3, 4, 5)
    cases = []
    for other, expected in ((reversed_all, True), (reversed_one, False)):
        bodies = (forward, other)
        choices = [with_w061(body, menu, deadline) for body in bodies]
        physical = [with_physical_pairs(body, menu, deadline) for body in bodies]
        assert choices == physical and all(choices)
        result = directions_fit(bodies, menu, choices, physical, deadline)
        assert bool(result["survivors"]) == expected
        cases.append(result)
    return cases


def main():
    start, wall = process_time(), perf_counter()
    cap = 15
    deadline = start + cap
    try:
        tests = control_checks(deadline)
        pools, clamped = load_witness()
        menu = OrderMenu(pools)
        csv, _ = csv_suffixes()
        bodies, _, _ = physical_suffixes()
        assert csv == bodies
        choices = [with_w061(body, menu, deadline) for body in csv]
        physical = [with_physical_pairs(body, menu, deadline) for body in bodies]
        assert choices == physical
        result = {
            "status": "complete", "controls": tests,
            "free": directions_fit(bodies, menu, choices, physical, deadline),
            "clamped": directions_fit(
                bodies, menu,
                [{repair: row[repair]} for repair, row in zip(clamped, choices)],
                [{repair: row[repair]} for repair, row in zip(clamped, physical)],
                deadline,
            ),
        }
    except TimeoutError:
        result = {"status": "capped"}
    result.update(cpu_cap=cap, cpu_seconds=process_time() - start, wall_seconds=perf_counter() - wall)
    write_receipt("body_direction.json", result)
    print(result["status"], {key: result[key]["survivors"] for key in ("free", "clamped") if key in result})


if __name__ == "__main__":
    main()

"""Verify W100 by explicit cycle windows and a complete product of orders."""

import argparse
from itertools import permutations, product
from time import perf_counter, process_time

from case_data import (
    check_deadline, json_digest, load_witness, physical_suffixes, pool_index,
    read_receipt, restore, write_receipt,
)


class OrderMenu:
    def __init__(self, pools):
        self.pools = pools
        self.owner = pool_index(pools)
        self.orders = [tuple((min(pool), *tail) for tail in permutations(
            sorted(set(pool) - {min(pool)})
        )) for pool in pools]
        self.products = tuple(product(*(range(len(orders)) for orders in self.orders)))
        self.every_order = (1 << len(self.products)) - 1
        self.columns = [[0] * len(orders) for orders in self.orders]
        for index, combination in enumerate(self.products):
            for pool, order in enumerate(combination):
                self.columns[pool][order] |= 1 << index

    def full_orders(self, product_id):
        return tuple(self.orders[i][order] for i, order in enumerate(self.products[product_id]))

    def project(self, body):
        return [tuple(label for label in body if label in pool) for pool in self.pools]

    def mask(self, pool, projected):
        mask = 0
        for index, order in enumerate(self.orders[pool]):
            if cycle_window(order, projected):
                mask |= self.columns[pool][index]
        return mask


def cycle_window(order, observed):
    if not observed:
        return True
    phase = order.index(observed[0])
    repeated = order * (2 + len(observed) // len(order))
    return observed == repeated[phase:phase + len(observed)]


def replay_stream(body, pools, repair, orders):
    assert len(orders) == len(pools)
    assert all(len(set(order)) == len(pool) and set(order) == set(pool) for order, pool in zip(orders, pools))
    repaired = restore(body, repair)
    owner = pool_index(pools)
    cursor = [None] * len(pools)
    output = []
    for label in repaired:
        index = owner[label]
        order = orders[index]
        if cursor[index] is None:
            cursor[index] = order.index(label)
        output.append(order[cursor[index]])
        cursor[index] = (cursor[index] + 1) % len(order)
    assert tuple(output) == repaired
    if repair is not None:
        label, gap = repair
        assert output.pop(gap) == label
    assert tuple(output) == body
    return len(repaired)


def body_masks(body, menu, clamped, deadline):
    projection = menu.project(body)
    unedited = [menu.mask(i, row) for i, row in enumerate(projection)]
    # Prefix/suffix intersections remove the one pool affected by a repair.
    prefix = [menu.every_order]
    for mask in unedited:
        prefix.append(prefix[-1] & mask)
    suffix = [menu.every_order] * (len(unedited) + 1)
    for i in reversed(range(len(unedited))):
        suffix[i] = suffix[i + 1] & unedited[i]
    admissible = {None: prefix[-1]} if prefix[-1] else {}
    checked = 1
    for label in sorted(menu.owner):
        pool = menu.owner[label]
        outside = prefix[pool] & suffix[pool + 1]
        checked += len(body) + 1
        if outside == 0:
            check_deadline(deadline)
            continue
        rank = 0
        projected = projection[pool]
        per_rank = {}
        for gap in range(len(body) + 1):
            check_deadline(deadline)
            if rank not in per_rank:
                updated = (*projected[:rank], label, *projected[rank:])
                per_rank[rank] = outside & menu.mask(pool, updated)
            mask = per_rank[rank]
            if mask:
                admissible[(label, gap)] = mask
            if gap < len(body) and menu.owner[body[gap]] == pool:
                rank += 1
    covered = 0
    for mask in admissible.values():
        covered |= mask
    return admissible, covered, {
        "menu": checked,
        "legal": len(admissible),
        "legal_sha256": json_digest(list(admissible)),
        "local_full_order_count": bin(covered).count("1"),
        "clamped_legal": clamped in admissible,
    }


def all_replays(mask, body_choices, bodies, menu, deadline):
    settings = 0
    emitted = 0
    selected = None
    while mask:
        check_deadline(deadline)
        bit = mask & -mask
        mask ^= bit
        orders = menu.full_orders(bit.bit_length() - 1)
        chosen = [next(repair for repair, supported in options.items() if supported & bit) for options in body_choices]
        emitted += sum(replay_stream(body, menu.pools, repair, orders) for body, repair in zip(bodies, chosen))
        settings += 1
        if selected is None:
            selected = {"orders": orders, "repairs": chosen}
    return {"status": "witness" if settings else "exhausted", "orders_replayed": settings,
            "emissions_replayed": emitted, "first_witness": selected}


def solve(bodies, menu, clamped, deadline):
    body_results = [body_masks(body, menu, repair, deadline) for body, repair in zip(bodies, clamped)]
    admissible, local_masks, local = zip(*body_results)
    free_mask, fixed_mask = menu.every_order, menu.every_order
    for local_mask, legal, repair in zip(local_masks, admissible, clamped):
        free_mask &= local_mask
        fixed_mask &= legal.get(repair, 0)
    fixed_choices = [{repair: legal.get(repair, 0)} for legal, repair in zip(admissible, clamped)]
    return {
        "local": local,
        "full_order_menu": len(menu.products),
        "free": all_replays(free_mask, admissible, bodies, menu, deadline),
        "clamped": all_replays(fixed_mask, fixed_choices, bodies, menu, deadline),
    }


def compare(primary, replay, bodies, menu):
    assert len(primary["local"]) == len(replay["local"]) == len(bodies)
    for actual, expected in zip(primary["local"], replay["local"]):
        assert all(actual[key] == expected[key] for key in ("menu", "legal", "legal_sha256", "clamped_legal"))
    replayed = 0
    for mode in ("free", "clamped"):
        assert primary[mode]["status"] == replay[mode]["status"]
        if primary[mode]["status"] == "witness":
            orders, chosen = primary[mode]["orders"], primary[mode]["repairs"]
            replayed += sum(replay_stream(body, menu.pools, repair, orders) for body, repair in zip(bodies, chosen))
    return replayed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("controls", "eye"))
    phase = parser.parse_args().phase
    start, wall = process_time(), perf_counter()
    cap = 90 if phase == "controls" else 300
    try:
        if phase == "controls":
            from synthetics import independent_controls

            result = independent_controls(start + cap)
        else:
            primary = read_receipt("successors_eye.json")
            pools, clamped = load_witness()
            bodies, cells, source = physical_suffixes()
            menu = OrderMenu(pools)
            result = solve(bodies, menu, clamped, start + cap)
            result.update({
                "status": "complete", "messages_sha256": source, "suffix_sha256": json_digest(bodies),
                "physical_suffix_triangles": sum(map(len, cells)),
            })
            if primary["status"] == "complete":
                assert result["suffix_sha256"] == primary["suffix_sha256"]
                if all(primary[mode]["status"] != "capped" for mode in ("free", "clamped")):
                    result["primary_witness_emissions_replayed"] = compare(primary, result, bodies, menu)
    except TimeoutError:
        result = {"status": "capped"}
    result.update(cpu_cap=cap, cpu_seconds=process_time() - start, wall_seconds=perf_counter() - wall)
    write_receipt(f"explicit_{phase}.json", result)
    print(phase, result["status"], {key: result[key]["status"] for key in ("free", "clamped") if key in result})


if __name__ == "__main__":
    main()

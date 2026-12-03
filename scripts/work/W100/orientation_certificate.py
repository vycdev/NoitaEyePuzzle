"""Localize which pools must give up shared order under the observed-member guard."""

from itertools import combinations, permutations, product
from time import perf_counter, process_time

from case_data import (
    CUTOFF, NAMES, check_deadline, csv_suffixes, json_digest, load_witness,
    physical_suffixes, read_receipt, repairs, restore, write_receipt,
)
from explicit import OrderMenu, cycle_window
from guarded_order import and_masks, replay_guarded, union, with_physical_pairs, with_w061


def index_bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def projection_choice(body_choices, retained):
    common = None
    for assignments in body_choices:
        projected = {tuple(order[pool] for pool in retained) for order in assignments}
        common = projected if common is None else common & projected
        if not common:
            return None
    return min(common)


def check_small_controls():
    possibilities = tuple(product(range(2), repeat=2))
    support_sets = [tuple(possibilities[i] for i in index_bits(mask)) for mask in range(1, 16)]
    projection_checks = triple_checks = 0
    for a, b in product(support_sets, repeat=2):
        for retained in ((), (0,), (1,), (0, 1)):
            expected = any(all(first[i] == second[i] for i in retained) for first, second in product(a, b))
            assert (projection_choice((a, b), retained) is not None) == expected
            projection_checks += 1
    for window in permutations(range(3)):
        a, b, c = window
        opposite = (a, c, b)
        assert cycle_window(window, window)
        for option in repairs(range(3), len(window)):
            assert not cycle_window(opposite, restore(window, option))
            triple_checks += 1
    return {"projection": projection_checks, "opposite_direction_repair": triple_checks}


def factor_mask(mask, menu):
    factors = []
    reconstructed = menu.every_order
    for columns in menu.columns:
        allowed = tuple(i for i, column in enumerate(columns) if mask & column)
        factors.append(allowed)
        reconstructed &= union(columns[i] for i in allowed)
    assert reconstructed == mask
    return factors


def subset_minimum(local_repairs, support, menu, bodies, deadline):
    variable = tuple(i for i, options in enumerate(menu.orders) if len(options) > 1)
    factors = [factor_mask(mask, menu) for mask in support]
    required = tuple(i for i in variable if not set.intersection(*(set(body[i]) for body in factors)))
    assignments = [[menu.products[index] for index in index_bits(mask)] for mask in support]
    assert all(assignments)
    passing_by_size = {}
    minima = []
    checks = 0
    for size in range(len(variable) + 1):
        passing_by_size[size] = 0
        for released in combinations(variable, size):
            check_deadline(deadline)
            retained = tuple(i for i in variable if i not in released)
            chosen = projection_choice(assignments, retained)
            predicted = set(required) <= set(released)
            assert (chosen is not None) == predicted
            checks += 1
            if chosen is not None:
                passing_by_size[size] += 1
                if not minima or size == len(minima[0][0]):
                    minima.append((released, retained, chosen))
    released, retained, shared = minima[0]
    validated = []
    for body, mask, repairs_for_body in zip(bodies, support, local_repairs):
        index = next(
            candidate for candidate in index_bits(mask)
            if tuple(menu.products[candidate][i] for i in retained) == shared
        )
        repair = next(option for option, mask in repairs_for_body.items() if mask & (1 << index))
        order = menu.full_orders(index)
        count = replay_guarded(body, menu, repair, order)
        validated.append({"order_id": index, "repair": repair, "replayed_observed_glyphs": count})
    return {
        "checked_subsets": checks, "passing_by_size": passing_by_size,
        "minimum_releases": [item[0] for item in minima], "required_pool_indices": required,
        "selected_replay": {"released_indices": released, "shared_order_indices": dict(zip(retained, shared)),
                            "body_witnesses": validated},
    }


def allowed_orientation(orders, observed):
    mask = 0
    for index, order in enumerate(orders):
        restricted = tuple(label for label in order if label in observed)
        if cycle_window(restricted, observed):
            mask |= 1 << index
    return mask


def physical_cores(bodies, coordinates, menu, deadline):
    certificates = []
    windows_checked = 0
    for pool_index, pool in enumerate(menu.pools):
        check_deadline(deadline)
        orders = menu.orders[pool_index]
        all_orders = (1 << len(orders)) - 1
        first_by_mask = {}
        for body_index, (body, triangles) in enumerate(zip(bodies, coordinates)):
            for triple in combinations(pool, 3):
                projected = [offset for offset, label in enumerate(body) if label in triple]
                for start in range(len(projected) - 2):
                    window = projected[start:start + 3]
                    observed = tuple(body[offset] for offset in window)
                    if len(set(observed)) != 3:
                        continue
                    mask = allowed_orientation(orders, observed)
                    assert 0 < mask < all_orders
                    slots = [triangles[offset] for offset in window]
                    assert [slot["value"] for slot in slots] == list(observed)
                    assert [slot["index"] for slot in slots] == [CUTOFF + offset + 1 for offset in window]
                    # Check the two required edits directly on each rejected orientation.
                    for order_index, order in enumerate(orders):
                        if not mask & (1 << order_index):
                            reduced = tuple(label for label in order if label in triple)
                            assert not any(cycle_window(reduced, restore(observed, edit)) for edit in repairs(triple, 3))
                    windows_checked += 1
                    first_by_mask.setdefault(mask, {
                        "body": NAMES[body_index], "observed": observed,
                        "body_offsets": [CUTOFF + offset for offset in window],
                        "coordinates": [slot["coordinates"] for slot in slots],
                        "allowed_order_indices": list(index_bits(mask)),
                    })
        if and_masks(first_by_mask, all_orders):
            continue
        for size in range(2, len(first_by_mask) + 1):
            core = next((subset for subset in combinations(first_by_mask, size) if not and_masks(subset, all_orders)), None)
            if core is not None:
                break
        assert core
        certificates.append({"pool_index": pool_index, "pool": pool, "orders": orders,
                             "windows": [first_by_mask[mask] for mask in core]})
    return {"windows_checked": windows_checked, "cores": certificates}


def main():
    start, wall = process_time(), perf_counter()
    cap = 30
    deadline = start + cap
    try:
        controls = check_small_controls()
        pools, clamped = load_witness()
        bodies, _ = csv_suffixes()
        physical, positions, _ = physical_suffixes()
        assert physical == bodies
        menu = OrderMenu(pools)
        local = [with_w061(body, menu, deadline) for body in bodies]
        assert local == [with_physical_pairs(body, menu, deadline) for body in physical]
        fixed = [{option: options[option]} for option, options in zip(clamped, local)]
        prior = read_receipt("guarded_order_replay.json")
        for options, recorded in zip(local, prior["local"]):
            assert json_digest([(repair, hex(mask)) for repair, mask in options.items()]) == recorded["repair_order_sha256"]
        result = {"status": "complete", "controls": controls}
        for name, options in (("free", local), ("clamped", fixed)):
            support = [union(choices.values()) for choices in options]
            result[name] = subset_minimum(options, support, menu, physical, deadline)
        result["physical"] = physical_cores(physical, positions, menu, deadline)
        for name in ("free", "clamped"):
            required = result[name]["required_pool_indices"]
            proven = {proof["pool_index"] for proof in result["physical"]["cores"]}
            assert proven <= set(required)
            result[name]["physically_proved_required_indices"] = sorted(proven)
    except TimeoutError:
        result = {"status": "capped"}
    result.update(cpu_cap=cap, cpu_seconds=process_time() - start, wall_seconds=perf_counter() - wall)
    write_receipt("orientation_certificate.json", result)
    print(result["status"], {key: result[key]["minimum_releases"] for key in ("free", "clamped") if key in result})


if __name__ == "__main__":
    main()

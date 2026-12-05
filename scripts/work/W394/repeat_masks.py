"""Exact within-pair repeat filters using bitmaps of source differences."""

from hashlib import sha256
from itertools import combinations

ROOM_RATES = (5, 7, 9)


def bitmap_size(positions):
    return (positions + 7) // 8


def fingerprint(mask, positions):
    return {"count": bin(mask).count("1"),
            "sha256": sha256(mask.to_bytes(bitmap_size(positions), "little")).hexdigest()}


def source_differences(source, max_gap, modulus=83):
    width = bitmap_size(len(source))
    tables = {}
    for gap in range(1, max_gap + 1):
        block = [bytearray(width) for _ in range(modulus)]
        for t, (left, right) in enumerate(zip(source, source[gap:])):
            block[(right - left) % modulus][t >> 3] |= 1 << (t & 7)
        tables[gap] = tuple(int.from_bytes(row, "little") for row in block)
    return tables


def pair_constraints(wire):
    # Check shortest required equalities first to shrink the live exact set.
    return sorted(((wire[i] == wire[j], i, j - i) for i, j in combinations(range(len(wire)), 2)),
                  key=lambda cell: (not cell[0], cell[2], cell[1]))


def support(offset, constraints, rates, tables, domain, modulus=83):
    found = 0
    for rate in rates:
        live = domain ^ found
        for equal, i, gap in constraints:
            equality = tables[gap][-rate * gap % modulus] >> (offset + i)
            live = (live & equality) if equal else (live & ~equality)
            if not live:
                break
        found |= live
        if found == domain:
            break
    return found


def update_budgets(previous, mask, full):
    fails = full ^ mask
    return [previous[0] & mask] + [
        (here & mask) | (fewer & fails) for fewer, here in zip(previous, previous[1:])]


def screen(source, table, rows, orders):
    positions = len(source) - sum(map(len, rows)) + 1
    full = (1 << positions) - 1
    ascending = descending = full
    adj_up = adj_down = adj_rooms = full
    room_budgets = all_budgets = [full] * 4
    local = []
    offset = 0
    for pair, row in enumerate(rows):
        constraints = pair_constraints(row)
        allowed = {d: support(offset, constraints, (d,), table, full) for d in ROOM_RATES}
        any_room = allowed[5] | allowed[7] | allowed[9]
        any_advance = any_room | support(
            offset, constraints, (d for d in range(83) if d not in ROOM_RATES), table, full ^ any_room)
        up, down = (order[pair % 4] for order in orders)
        ascending &= allowed[up]
        descending &= allowed[down]
        adjacent = [rule for rule in constraints if rule[2] == 1]
        adjacency = {d: support(offset, adjacent, (d,), table, full) for d in ROOM_RATES}
        adj_up &= adjacency[up]
        adj_down &= adjacency[down]
        adj_rooms &= adjacency[5] | adjacency[7] | adjacency[9]
        room_budgets = update_budgets(room_budgets, any_room, full)
        all_budgets = update_budgets(all_budgets, any_advance, full)
        local.append({"room": fingerprint(any_room, positions)["count"],
                      "any": fingerprint(any_advance, positions)["count"]})
        offset += len(row)

    matches = {"asc": ascending, "desc": descending, "room": room_budgets[0], "any": all_budgets[0]}
    return {
        "positions": positions, "matches": {name: fingerprint(mask, positions) for name, mask in matches.items()},
        "adjacent_only": {name: fingerprint(mask, positions)["count"]
                          for name, mask in (("asc", adj_up), ("desc", adj_down), ("room", adj_rooms))},
        "at_most_failed_rows": {name: [fingerprint(mask, positions)["count"] for mask in budgets]
                                for name, budgets in (("room", room_budgets), ("any", all_budgets))},
        "per_native_pair_window_counts": local,
    }

"""Independent repeat census by solving a required equality and checking a bijection."""

from array import array
from collections import defaultdict
from hashlib import sha256

ROOM_RATES = (5, 7, 9)
ROOM_FLAGS = sum(1 << d for d in ROOM_RATES)
OTHER_FLAG = 1 << 83


def first_occurrences(wire):
    members = defaultdict(list)
    for i, label in enumerate(wire):
        members[label].append(i)
    anchors = tuple(locations[0] for locations in members.values())
    equalities = [(indices[0], i, i - indices[0])
                  for indices in members.values() for i in indices[1:]]
    return anchors, sorted(equalities, key=lambda rule: rule[2])


def admissible(source, wire, rates, modulus=83):
    """Reference oracle for individual windows, also used in reduced cases."""
    anchors, equalities = first_occurrences(wire)
    options = rates
    if equalities:
        i, j, span = equalities[0]
        if span % modulus:
            drive = (source[i] - source[j]) * pow(span, -1, modulus) % modulus
            options = (drive,) if drive in rates else ()
    accepted = []
    for drive in options:
        labels_by_value, values_by_label = {}, {}
        for pos, (rank, label) in enumerate(zip(source, wire)):
            rotated = (rank + drive * pos) % modulus
            if (labels_by_value.setdefault(rotated, label) != label
                    or values_by_label.setdefault(label, rotated) != rotated):
                break
        else:
            accepted.append(drive)
    return tuple(accepted)


def pair_window_flags(source, absolute, anchors, equalities, inverse, width):
    if equalities:
        first, second, span = equalities[0]
        drive = (source[absolute + first] - source[absolute + second]) * inverse[span] % 83
        for first, second, span in equalities[1:]:
            if (source[absolute + second] - source[absolute + first] + span * drive) % 83:
                return 0
        # The equality groups have now been checked. Their distinct representatives
        # ensure injectivity across different observed labels.
        distinct = {(source[absolute + i] + i * drive) % 83 for i in anchors}
        return 1 << drive if len(distinct) == len(anchors) else 0

    row = source[absolute:absolute + width]
    within_rooms = 0
    for drive in ROOM_RATES:
        if len({(rank + drive * i) % 83 for i, rank in enumerate(row)}) == width:
            within_rooms |= 1 << drive
    if within_rooms:
        return within_rooms
    for drive in range(83):
        if drive not in ROOM_RATES and len({(rank + drive * i) % 83 for i, rank in enumerate(row)}) == width:
            return OTHER_FLAG
    return 0


def adjacency_prefixes(source):
    result = {}
    for drive in ROOM_RATES:
        count = 0
        index = array("I", [0])
        for a, b in zip(source, source[1:]):
            count += (b - a + drive) % 83 == 0
            index.append(count)
        result[drive] = index
    return result


def screen(source, rows, orders):
    total = sum(map(len, rows))
    starts = len(source) - total + 1
    registered_rows = []
    offset = 0
    for pair, row in enumerate(rows):
        width = len(row)
        anchors, repeated = first_occurrences(row)
        ascending, descending = (route[pair % 4] for route in orders)
        registered_rows.append((pair, offset, width, anchors, repeated, ascending, descending))
        offset += width
    prefixes = adjacency_prefixes(source)
    inverse = [0] + [pow(x, -1, 83) for x in range(1, max(map(len, rows)))]
    masks = {kind: bytearray((starts + 7) // 8) for kind in ("asc", "desc", "room", "any")}
    counts = dict.fromkeys(masks, 0)
    adjacency = dict.fromkeys(("asc", "desc", "room"), 0)
    budgets = {"room": [0] * 4, "any": [0] * 4}
    local_room = [0] * len(rows)
    local_any = [0] * len(rows)
    for start in range(starts):
        asc = desc = adj_up = adj_down = adj_room = True
        bad_room = bad_any = 0
        for pair, offset, width, anchors, repeated, up, down in registered_rows:
            site = start + offset
            end = site + width - 1
            keep = pair_window_flags(source, site, anchors, repeated, inverse, width)
            room = bool(keep & ROOM_FLAGS)
            any_drive = bool(keep)
            bad_room += not room
            bad_any += not any_drive
            local_room[pair] += room
            local_any[pair] += any_drive
            asc = asc and bool(keep & (1 << up))
            desc = desc and bool(keep & (1 << down))
            if adj_up:
                adj_up = prefixes[up][end] == prefixes[up][site]
            if adj_down:
                adj_down = prefixes[down][end] == prefixes[down][site]
            if adj_room:
                adj_room = any(index[end] == index[site] for index in prefixes.values())
        adjacency["asc"] += adj_up
        adjacency["desc"] += adj_down
        adjacency["room"] += adj_room
        for name, status in (("asc", asc), ("desc", desc), ("room", bad_room == 0), ("any", bad_any == 0)):
            if status:
                masks[name][start >> 3] |= 1 << (start & 7)
                counts[name] += 1
        for name, bad in (("room", bad_room), ("any", bad_any)):
            for upper in range(bad, 4):
                budgets[name][upper] += 1
    return {"positions": starts, "matches": {kind: {"count": counts[kind], "sha256": sha256(mask).hexdigest()}
                                              for kind, mask in masks.items()},
            "adjacent_only": adjacency, "at_most_failed_rows": budgets,
            "per_native_pair_window_counts": [{"room": r, "any": s} for r, s in zip(local_room, local_any)]}

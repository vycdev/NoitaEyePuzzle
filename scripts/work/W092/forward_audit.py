"""Independently decide the omission menu by simulating partial deck histories."""

import json
from time import perf_counter, process_time

from hold_model import GAPS, TARGET, canonical, physical_outputs, traced_outputs
from screen import RESULTS, record

RINGS = (2, 3, 4, 5, 6, 7, 8, 11, 53, 56, 75, 82, 83, 101)
NODE_LIMIT = 5_000_000
CPU_LIMIT = 420


class Capped(Exception):
    pass


def minimum_letters(ring, pattern, deadline):
    """Keep ring coordinates fixed in the moving reference frame."""
    target = canonical(pattern)
    if any(left == right for left, right in zip(target, target[1:])):
        return None, 0
    places = (ring,) + (-1,) * max(target)
    nodes = 0

    def search(clock, readers, locations, source, limit):
        nonlocal nodes
        nodes += 1
        if nodes > NODE_LIMIT or (nodes % 1024 == 0 and process_time() >= deadline):
            raise Capped
        if clock == len(target):
            return readers, source
        label = target[clock]
        position = locations[label]
        if position >= ring:
            return None  # The required card is currently in a stationary hold.

        used = {slot for slot in locations if 0 <= slot < ring}

        def place(letter, site, next_readers):
            coordinate = (site - clock) % ring
            hold = ring + letter
            next_locations = list(locations)
            if hold in locations:
                # The card that leaves this hold joins the ring at the read site.
                next_locations[locations.index(hold)] = coordinate
            next_locations[label] = hold
            return search(clock + 1, next_readers, tuple(next_locations), source + (letter,), limit)

        for letter, site in enumerate(readers):
            coordinate = (site - clock) % ring
            if (position == coordinate) or (position == -1 and coordinate not in used):
                result = place(letter, site, readers)
                if result is not None:
                    return result
        if len(readers) < limit:
            coordinates = ((position,) if position >= 0
                           else (coordinate for coordinate in range(ring) if coordinate not in used))
            for coordinate in coordinates:
                site = (coordinate + clock) % ring
                result = place(len(readers), site, readers + (site,))
                if result is not None:
                    return result
        return None

    for limit in range(1, len(pattern) + 1):
        if process_time() >= deadline:
            raise Capped
        # At clock zero any first reader is equivalent to site zero by rotation.
        found = search(1, (0,), places, (0,), limit)
        if found is not None:
            readers, source = found
            holders = tuple(range(ring, ring + len(readers)))
            trace = physical_outputs(ring, readers, holders, source)
            assert trace == traced_outputs(ring, readers, holders, source)
            assert canonical(trace) == target
            return dict(letters=len(readers), readers=readers, source=source, output=trace), nodes
    return None, nodes


def independent_targets():
    yield None, None, TARGET
    for gap in GAPS:
        for hidden in range(4):
            full = list(TARGET)
            full.insert(gap, hidden)
            yield gap, hidden, full


def main():
    begin = perf_counter()
    deadline = process_time() + CPU_LIMIT
    finite_receipt = json.loads((RESULTS / "omission.json").read_text(encoding="utf-8"))
    modulus_receipt = json.loads((RESULTS / "modulus_and_rates.json").read_text(encoding="utf-8"))
    previous = {(row["gap"], row["hidden"]): row["rings"] for row in finite_receipt["menu"]}
    stable = {(row["gap"], row["hidden"]): row for row in modulus_receipt["arbitrary_modulus"]}
    rows = []
    for ring in RINGS:
        for gap, hidden, target in independent_targets():
            try:
                witness, nodes = minimum_letters(ring, target, deadline)
            except Capped:
                rows.append(dict(ring=ring, gap=gap, hidden=hidden, status="UNKNOWN"))
                continue
            model_minimum = witness["letters"] if witness is not None else None
            prior = previous[gap, hidden].get(str(ring))
            if prior is not None:
                assert prior["unknown_minimum"] is None
                expected = prior["witness"]["alphabet"] if prior["witness"] else None
            else:
                closed_form = stable[gap, hidden]
                assert ring > closed_form["stable_above"]
                expected = closed_form["eventual_minimum_alphabet"]
            assert model_minimum == expected, (ring, gap, hidden, model_minimum, expected)
            rows.append(dict(ring=ring, gap=gap, hidden=hidden, status="AGREE",
                             nodes=nodes, witness=witness))
    seconds = perf_counter() - begin
    agrees = [row for row in rows if row["status"] == "AGREE"]
    record("forward_audit.json", dict(
        rings=RINGS, node_limit=NODE_LIMIT, cpu_limit=CPU_LIMIT, seconds=seconds, comparisons=rows,
    ))
    print(json.dumps(dict(
        agreements=len(agrees), unknown=len(rows) - len(agrees),
        total_nodes=sum(row["nodes"] for row in agrees),
        max_nodes=max((row["nodes"] for row in agrees), default=0), seconds=seconds,
    )))


if __name__ == "__main__":
    main()

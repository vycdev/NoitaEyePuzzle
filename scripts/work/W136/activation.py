"""Compatibility with both linked bans active at all clock boundaries."""

from itertools import combinations, permutations
import json
from pathlib import Path
import random
import time

from controls import ALPHABET, LINKED, PERIOD, matched_null, pad, plant, verify_chart
from literal import Implications, intersections, physical_bodies, supports
from run import CPU_LIMIT, NOTE, OUT, digest, earlier_cpu, read, utc
from search import Capped


def mandatory(observed):
    joins = intersections(observed)
    if max(map(len, joins)) > 2:
        return "absent", None
    period = len(observed)
    choices = [(q, glyph) for q, shared in enumerate(joins) for glyph in sorted(shared)]
    graph = Implications(2 * len(choices))
    literals = []
    for i, (q, glyph) in enumerate(choices):
        for side in range(2):
            slot = (q + side) % period
            node = 2 * i + side
            if glyph in observed[(slot - 2) % period] or glyph in observed[(slot + 2) % period]:
                graph.forbid(node, node)
            literals.append((node, slot, glyph))
    for (a, left, glyph), (b, right, other) in combinations(literals, 2):
        if a // 2 == b // 2:
            continue
        if left == right:
            if glyph != other:
                graph.forbid(a, b)
        elif glyph == other and min((left - right) % period, (right - left) % period) <= 3:
            graph.forbid(a, b)
    solution = graph.solve()
    if solution is None:
        return "absent", None
    fixed = {}
    for (q, glyph), side in zip(choices, solution):
        slot = (q + side) % period
        assert fixed.setdefault(slot, glyph) == glyph
    return "passes", fixed


def occupancy_replay(observed, deadline):
    period = len(observed)
    joins = intersections(observed)
    if max(map(len, joins)) > 2:
        return "absent", 0
    edges = [i for i, shared in enumerate(joins) if shared]
    neighbors = tuple(
        {(q + step) % period for step in (-3, -2, -1, 1, 2, 3)} - {q}
        for q in range(period)
    )
    outside = [observed[(q - 2) % period] | observed[(q + 2) % period] for q in range(period)]
    attempts = 0

    def alternatives(q, occupied):
        following = (q + 1) % period
        first, *rest = sorted(joins[q])
        if rest:
            second = rest[0]
            plans = ({q: first, following: second}, {q: second, following: first})
        else:
            plans = ({q: first}, {following: first})
        for plan in plans:
            if all(occupied.get(slot, glyph) == glyph and glyph not in outside[slot]
                   and not any(occupied.get(other) == glyph for other in neighbors[slot])
                   for slot, glyph in plan.items()):
                yield plan

    def visit(remaining, occupied):
        nonlocal attempts
        attempts += 1
        if time.process_time() >= deadline:
            raise Capped
        if not remaining:
            return True
        compatible = [(q, list(alternatives(q, occupied))) for q in remaining]
        selected, plans = min(compatible, key=lambda row: len(row[1]))
        rest = [q for q in remaining if q != selected]
        return any(visit(rest, {**occupied, **plan}) for plan in plans)

    try:
        status = "passes" if visit(edges, {}) else "absent"
    except Capped:
        status = "capped"
    return status, attempts


def certificate(packet, origins, deadline):
    observed = supports(packet, PERIOD, origins)
    status, fixed = mandatory(observed)
    replay, steps = occupancy_replay(observed, min(deadline, time.process_time() + 5))
    maximum_blocked = max(
        len(set().union(*(observed[(q + k) % PERIOD] for k in (-2, -1, 0, 1, 2))))
        for q in range(PERIOD)
    )
    if replay == "capped":
        outcome = "unknown"
    else:
        assert replay == status
        if status == "absent":
            outcome = "impossible"
        elif maximum_blocked + 6 < PERIOD and max(map(len, observed)) <= ALPHABET - 3:
            outcome = "compatible"
        else:
            outcome = "unknown"
    return {
        "origins": origins, "outcome": outcome, "mandatory": status, "replay": replay,
        "search_nodes": steps, "five_phase_union_max": maximum_blocked,
        "forced_slots": len(fixed) if fixed is not None else None,
    }


def synthetic_completion(packet, origins, rng):
    observed = supports(packet, PERIOD, origins)
    status, fixed = mandatory(observed)
    assert status == "passes"
    for q in range(PERIOD):
        if q in fixed:
            continue
        used = set().union(*(observed[(q + k) % PERIOD] for k in (-2, -1, 0, 1, 2)))
        used.update(fixed.get((q + k) % PERIOD) for k in (-3, -2, -1, 1, 2, 3))
        fixed[q] = rng.choice(sorted(set(range(PERIOD)) - used))
    assert all(len({fixed[(q + d) % PERIOD] for d in range(4)}) == 4 for q in range(PERIOD))
    rows = []
    for q, channel in enumerate(observed):
        row = [fixed[(q + 1) % PERIOD], fixed[q], fixed[(q - 1) % PERIOD]]
        row.extend(sorted(channel - set(row)))
        row.extend([None] * (ALPHABET - len(row)))
        rows.append(row)
    pad(rows, PERIOD, rng)
    assert all(left[0] == right[1] and left[1] == right[2]
               for left, right in zip(rows, rows[1:] + rows[:1]))
    return verify_chart(rows, LINKED, packet, origins)


def tiny(rng, deadline):
    counts = {"tables": 0, "mandatory_pass": 0, "full_pass": 0, "mandatory_only": 0}
    for period in (4, 5, 6):
        cycles = list(permutations(range(period)))
        for planted in (False, True):
            for _ in range(24):
                if planted:
                    cycle = rng.choice(cycles)
                    observed = tuple(
                        {cycle[(q + k) % period] for k in (-1, 0, 1) if rng.getrandbits(1)}
                        for q in range(period)
                    )
                else:
                    observed = tuple(
                        set(rng.sample(range(period), rng.randrange(4))) for _ in range(period)
                    )
                joins = intersections(observed)
                full = any(
                    all(shared <= {cycle[q], cycle[(q + 1) % period]}
                        and cycle[q] not in observed[(q - 2) % period] | observed[(q + 2) % period]
                        for q, shared in enumerate(joins))
                    for cycle in cycles
                )
                status, _ = mandatory(observed)
                replay, _ = occupancy_replay(observed, deadline)
                assert status == replay
                passes = status == "passes"
                assert not full or passes
                assert not planted or full
                counts["tables"] += 1
                counts["mandatory_pass"] += passes
                counts["full_pass"] += full
                counts["mandatory_only"] += passes and not full
    return counts


def main():
    begin = time.process_time()
    start_utc = utc()
    wall = time.perf_counter()
    previous_cpu = earlier_cpu() + (read("beam")["cpu_seconds"] if (OUT / "beam.json").exists() else 0)
    deadline = begin + min(60, CPU_LIMIT - previous_cpu - 1)
    rng = random.Random("W136|activation")
    data = {"tiny": tiny(rng, deadline), "plants": [], "eyes": [], "nulls": []}
    for number in range(1, 9):
        for kind in ("linked", "disjoint"):
            packet, origins, _ = plant(kind, number)
            row = certificate(packet, origins, deadline)
            row.update(kind=kind, number=number)
            assert row["outcome"] == ("compatible" if kind == "linked" else "impossible")
            if kind == "linked":
                row["pair_encodings_checked"] = synthetic_completion(packet, origins, rng)
            data["plants"].append(row)
    eye = read("eyes")
    placements = eye["tree"]["survivors"]
    if not placements and (OUT / "beam.json").exists():
        placements = [
            row["witness"]["origins"] for row in read("beam")["rows"]
            if row["case"] == "eyes" and row["witness"] is not None
        ]
    packet = physical_bodies()
    data["eyes"] = [certificate(packet, origins, deadline) for origins in placements]
    for row in read("nulls")["rows"]:
        survivors = row.get("tree", {}).get("survivors", [])
        if survivors:
            null, attempts = matched_null(packet, row["number"])
            assert attempts == row["attempts"]
            result = certificate(null, survivors[0], deadline)
            result["number"] = row["number"]
            data["nulls"].append(result)
    protocol = NOTE.read_text().split("### Follow-up B")[1].split("\n##", 1)[0].strip()
    cpu = time.process_time() - begin
    assert cpu < 60 and previous_cpu + cpu < CPU_LIMIT
    data.update(
        protocol_sha256=digest(protocol.encode()), script_sha256=digest(Path(__file__).read_bytes()),
        cpu_seconds=cpu, previous_cpu_seconds=previous_cpu,
        start_utc=start_utc, end_utc=utc(), wall_seconds=time.perf_counter() - wall,
    )
    file = OUT / "activation.json"
    assert not file.exists()
    file.write_text(json.dumps(data, separators=(",", ":"), sort_keys=True) + "\n")
    print("activation", data["start_utc"], data["end_utc"], round(cpu, 3), flush=True)


if __name__ == "__main__":
    main()

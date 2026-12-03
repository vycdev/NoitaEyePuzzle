"""Exact size of one abstract completion class at each certified Eye placement."""

from itertools import permutations, product
import json
from math import comb, factorial, log2, prod
from pathlib import Path
import random
import time

from controls import PERIOD
from literal import physical_bodies
from run import CPU_LIMIT, NOTE, OUT, digest, earlier_cpu, read, utc


def falling(total, used):
    return prod(range(total - used + 1, total + 1)) if used <= total else 0


def by_inclusion_exclusion(slots, alphabet):
    counts = [prod(falling(j, size) for size in slots) for j in range(alphabet + 1)]
    classes = []
    for j in range(alphabet + 1):
        onto = sum((-1) ** (j - i) * comb(j, i) * counts[i] for i in range(j + 1))
        count, remainder = divmod(onto, factorial(j))
        assert remainder == 0 and count >= 0
        classes.append(count)
    return counts[-1], classes


def by_insertion(slots, alphabet):
    existing = [1] + [0] * alphabet
    for size in slots:
        updated = [0] * (alphabet + 1)
        for used, number in enumerate(existing):
            if not number:
                continue
            for attach in range(min(used, size) + 1):
                result = used + size - attach
                if result <= alphabet:
                    updated[result] += number * comb(size, attach) * falling(used, attach)
        existing = updated
    return existing


def tiny():
    rng = random.Random("W136|count-tiny")
    named_checks = 0
    for _ in range(64):
        alphabet = rng.randrange(1, 5)
        slots = []
        room = 8
        for _ in range(rng.randrange(1, 5)):
            slots.append(rng.randrange(min(alphabet, room) + 1))
            room -= slots[-1]
        labeled, classes = by_inclusion_exclusion(slots, alphabet)
        assert classes == by_insertion(slots, alphabet)
        options = [tuple(permutations(range(alphabet), size)) for size in slots]
        found = [set() for _ in range(alphabet + 1)]
        for rows in product(*options):
            tags = {}
            canonical = tuple(tags.setdefault(role, len(tags)) for row in rows for role in row)
            found[len(tags)].add(canonical)
            named_checks += 1
        assert list(map(len, found)) == classes
        assert labeled == prod(map(len, options))
    return {"cases": 64, "literal_labeled_assignments": named_checks}


def qualify_placement(packet, row):
    # Independent physical-position accumulation, indexed by glyph instead of phase.
    by_glyph = {glyph: [0] * PERIOD for glyph in range(PERIOD)}
    for body, origin in zip(packet, row["origins"]):
        for t, glyph in enumerate(body):
            by_glyph[glyph][(t + origin) % PERIOD] += 1
    slots = [0] * PERIOD
    positions = 0
    for lane in by_glyph.values():
        for q, occurrences in enumerate(lane):
            if occurrences and not (lane[q - 1] or lane[(q + 1) % PERIOD]):
                slots[q] += 1
                positions += occurrences
    expected = [
        size - len(set(row["intersections"][q - 1]) | set(row["intersections"][q]))
        for q, size in enumerate(row["support_sizes"])
    ]
    assert slots == expected
    labeled, classes = by_inclusion_exclusion(slots, 24)
    assert classes == by_insertion(slots, 24)
    assert sum(count * falling(24, j) for j, count in enumerate(classes)) == labeled
    return {
        "origins": row["origins"], "private_slots_by_phase": slots,
        "private_slots": sum(slots), "ordinary_positions": positions,
        "labeled_sources": labeled, "ordinary_name_classes": sum(classes),
        "classes_by_used_ordinary_roles": classes,
        "labeled_log2": log2(labeled), "classes_log2": log2(sum(classes)),
    }


def main():
    begin = time.process_time()
    start_utc = utc()
    wall = time.perf_counter()
    previous_cpu = earlier_cpu()
    for stage in ("beam", "activation", "residue_null", "groups", "sharing_null"):
        if (OUT / f"{stage}.json").exists():
            previous_cpu += read(stage)["cpu_seconds"]
    if (OUT / "groups_attempt.json").exists():
        previous_cpu += read("groups_attempt")["cpu_seconds_charged"]
    checks = tiny()
    packet = physical_bodies()
    eye = read("eyes")
    replay = read("replay")
    assert replay["prefix_matches"] == len(eye["survivors_detail"]) == 10
    counts = [qualify_placement(packet, row) for row in eye["survivors_detail"]]
    protocol = NOTE.read_text().split("### Follow-up F")[1].split("\n##", 1)[0].strip()
    cpu = time.process_time() - begin
    assert cpu < 20 and previous_cpu + cpu < CPU_LIMIT
    data = {
        "checks": checks, "placements": counts,
        "protocol_sha256": digest(protocol.encode()), "script_sha256": digest(Path(__file__).read_bytes()),
        "cpu_seconds": cpu, "previous_cpu_seconds": previous_cpu,
        "start_utc": start_utc, "end_utc": utc(), "wall_seconds": time.perf_counter() - wall,
    }
    output = OUT / "source_counts.json"
    assert not output.exists()
    output.write_text(json.dumps(data, separators=(",", ":"), sort_keys=True) + "\n")
    print("counts", data["start_utc"], data["end_utc"], round(cpu, 3), flush=True)


if __name__ == "__main__":
    main()

"""Certified disjoint incompatibility covers for independent 50-bit panel masks."""

import itertools
import json
from pathlib import Path
import random
import time

import envelope
import replay
import trial


def mask(sites):
    return sum(1 << site for site in sites)


def local_conflicts(panel, offsets, sign, forced, cache):
    pairs, triples = {}, {}
    pinned = mask(forced)
    for i, (rank, sites) in enumerate(zip(panel.ranks[2:], offsets), start=1):
        key = (rank, sites, sign)
        if key not in cache:
            cache[key] = envelope.acceptable(*key)
        scope, words = cache[key]
        active = envelope.set_positions(scope & ~pinned)
        if len(active) < 2:
            continue
        compatible = tuple(word for word in words if not word & pinned)
        assert compatible
        for size in (2, 3):
            conflicts = pairs if size == 2 else triples
            for group in itertools.combinations(active, size):
                positions = mask(group)
                if group not in conflicts and all(word & positions != positions for word in compatible):
                    conflicts[group] = i
    triples = {group: witness for group, witness in triples.items()
               if not any(pair in pairs for pair in itertools.combinations(group, 2))}
    return pairs, triples


def tight_cover(period, forced, pair_conflicts, triple_conflicts):
    vertices = set(range(period)) - set(forced)
    adjacent = {i: set() for i in vertices}
    for left, right in pair_conflicts:
        adjacent[left].add(right)
        adjacent[right].add(left)
    priorities = (
        sorted(vertices), sorted(vertices, reverse=True),
        sorted(vertices, key=lambda i: (len(adjacent[i]), i)),
        sorted(vertices, key=lambda i: (-len(adjacent[i]), i)),
    )
    best = None
    for priority, triples_first in itertools.product(priorities, (False, True)):
        avail, groups = vertices.copy(), []

        def take_triples():
            for triple in sorted(triple_conflicts):
                if avail.issuperset(triple):
                    avail.difference_update(triple)
                    groups.append((2, triple))

        if triples_first:
            take_triples()
        for leader in priority:
            if leader not in avail:
                continue
            group = [leader]
            candidates = avail & adjacent[leader]
            for i in priority:
                if i in candidates:
                    group.append(i)
                    candidates.intersection_update(adjacent[i])
            if len(group) > 1:
                avail.difference_update(group)
                groups.append((1, tuple(sorted(group))))
        if not triples_first:
            take_triples()
        cap = len(avail) + sum(limit for limit, _ in groups)
        if best is None or cap < best[0]:
            best = (cap, groups)
    return best


def verify_cover(panel, period, sign, reset, held, forced, cap, cover, pairs, triples):
    geometry = replay.shape_triangles(panel.widths)[2:]
    pinned = set(forced)
    used, witnesses = set(), []
    for local_cap, group in cover:
        assert len(set(group)) == len(group) and not set(group) & (used | pinned)
        used.update(group)
        if local_cap == 1:
            premises = [(pair, pairs[pair]) for pair in itertools.combinations(group, 2)]
        else:
            assert local_cap == 2 and len(group) == 3
            premises = [(group, triples[group])]
        for logical_sites, body_cell in premises:
            coords = geometry[body_cell - 1]
            indexed = tuple((replay.clock_index(panel.widths, r, c, reset, held) % period,
                             panel.rows[r][c]) for r, c in coords)
            free = {site for site, _ in indexed} - pinned
            active = set(logical_sites)
            assert active <= free
            remaining = sorted(free - active)
            for additional in itertools.product((False, True), repeat=len(remaining)):
                on = active | {i for i, bit in zip(remaining, additional) if bit}
                clear = "".join(str((digit - sign * (site in on)) % 5) for site, digit in indexed)
                assert int(clear, 5) >= 83
        witnesses.append((local_cap, group, premises))
    assert cap == period - len(pinned) - len(used) + sum(limit for limit, _ in cover)
    return witnesses


def score(panel, period, sign, restart, held, offsets, cache):
    forced, events = envelope.propagate((panel,), (offsets,), sign, cache)
    counts = envelope.unavoidable_counts((panel,), (offsets,), period, sign)
    envelope.audit_rows((panel,), period, sign, restart, held, counts, forced, events)
    pairs, triples = local_conflicts(panel, offsets, sign, forced, cache)
    cap, cover = tight_cover(period, forced, pairs, triples)
    witness = verify_cover(panel, period, sign, restart, held, forced, cap, cover, pairs, triples)
    return {"sign": sign, "reset": restart, "held_counts": held, "unit_cap": period - len(forced),
            "group_cap": cap, "pair_conflicts": len(pairs), "capped_triples": len(triples),
            "certified_groups": witness}


def qualify(plants):
    fixture = trial.fixture("disjoint-pairs", (50, 66, 77, 77, 25, 30))
    offsets = envelope.residues((fixture,), 50, "panel", False)[0]
    two = score(fixture, 50, -1, "panel", False, offsets, {})
    assert two["unit_cap"] == 48 and two["group_cap"] == 46 and two["pair_conflicts"] == 2
    rng = random.Random(trial.SEED + 4)
    masks, tight, improve = 0, 0, 0
    for _ in range(96):
        period = rng.randrange(2, 9)
        sign, restart, held = rng.choice((-1, 1)), rng.choice(("pair", "panel")), bool(rng.randrange(2))
        cipher = trial.fixture("reduced", (50, 66) + tuple(rng.randrange(83) for _ in range(rng.randint(10, 28))))
        offsets = envelope.residues((cipher,), period, restart, held)[0]
        record = score(cipher, period, sign, restart, held, offsets, {})
        maximum = 0
        for bits in itertools.product((0, 1), repeat=period):
            rows = replay.transform(cipher.rows, bits, -sign, restart, padded=held)
            if all(x < 83 for x in replay.read(rows)[2:]):
                maximum = max(maximum, sum(bits))
            masks += 1
        assert maximum <= record["group_cap"] <= record["unit_cap"]
        tight += maximum == record["group_cap"]
        improve += record["group_cap"] < record["unit_cap"]
    known = 0
    distinct = set()
    for sign, restart, held, text in itertools.product((-1, 1), ("pair", "panel"), (False, True), plants):
        active = set(rng.sample(range(50), 23))
        distinct.add(tuple(sorted(active)))
        bits = tuple(int(i in active) for i in range(50))
        clear = trial.fixture("known-23", (50, 66) + tuple(trial.ALPHABET.index(x) for x in text))
        rows = replay.transform(clear.rows, bits, sign, restart, padded=held)
        cipher = trial.Panel(clear.name, rows, clear.triangles, replay.read(rows))
        offsets = envelope.residues((cipher,), 50, restart, held)[0]
        record = score(cipher, 50, sign, restart, held, offsets, {})
        assert record["group_cap"] >= 23
        known += 1
    assert len(distinct) == known
    return {"disjoint_conflicts": 2, "reduced_cases": 96, "reduced_masks": masks, "tight_reduced": tight,
            "improved_over_unit_reduced": improve, "known_weight_23": known}


def packet(panels, layout, cache, deadline, detailed):
    cap, unit_cap, details = [], [], {}
    for i, panel in enumerate(panels):
        rows = []
        for sign, restart, held in itertools.product((-1, 1), ("pair", "panel"), (False, True)):
            if time.process_time() >= deadline:
                raise RuntimeError("Capped: 300 seconds CPU")
            rows.append(score(panel, 50, sign, restart, held, layout[(restart, held)][i], cache))
        cap.append(max(row["group_cap"] for row in rows))
        unit_cap.append(max(row["unit_cap"] for row in rows))
        if detailed:
            details[panel.name] = rows
    summary = {"unit_caps": unit_cap, "group_caps": cap,
               "panels_below_weight_23": [p.name for p, limit in zip(panels, cap) if limit < 23]}
    if detailed:
        summary["trace"] = details
    return summary


def main():
    start, wall, cpu = trial.utc(), time.perf_counter(), time.process_time()
    deadline = cpu + 300
    plants, _ = trial.edition_material()
    qualification = qualify(plants)
    panels = trial.load_eye()
    layout = {(reset, held): envelope.residues(panels, 50, reset, held)
              for reset, held in itertools.product(("panel", "pair"), (False, True))}
    cache = {}
    eye = packet(panels, layout, cache, deadline, True)
    previous = json.loads((trial.RESULTS / "local.json").read_bytes())
    assert eye["unit_caps"] == previous["eye"]["envelope"]["zero_error_caps"]
    print({k: v for k, v in eye.items() if k != "trace"}, flush=True)
    literal_path = trial.RESULTS / "literal.json"
    literal = json.loads(literal_path.read_bytes())
    master, nulls = random.Random(trial.SEED), {}
    for family in ("histogram", "euler"):
        nulls[family] = []
        for i, (control, record) in enumerate(trial.control_packets(panels, master, family)):
            stored = literal["nulls"][family][i]
            assert all(stored[key] == value for key, value in record.items())
            result = packet(control, layout, cache, deadline, False)
            assert result["unit_caps"] == previous["nulls"][family][i]["envelope"]["zero_error_caps"]
            nulls[family].append(result)
        print(f"{family}: {len(nulls[family])} independently audited conflict covers", flush=True)

    protocol = trial.NOTE.read_text(encoding="utf-8").split("### Follow-up 5 — Tighten the independent-panel mask bound\n", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n## ", 1)[0].strip()
    trial.dump(trial.RESULTS / "packing.json", {
        "start": start, "end": trial.utc(), "wall_seconds": time.perf_counter() - wall,
        "cpu_seconds": time.process_time() - cpu, "cpu_cap": 300,
        "protocol_sha256": trial.digest(protocol.encode("utf-8")), "code": trial.pin(Path(__file__).resolve()),
        "literal_receipt": trial.pin(literal_path), "regenerate": "python3 -B scripts/work/W436/packing.py",
        "qualification": qualification, "eye": eye, "nulls": nulls,
    })


if __name__ == "__main__":
    main()

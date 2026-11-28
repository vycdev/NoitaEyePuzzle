"""Independently check the saved move panel and sample the winning score."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
import csv
from itertools import combinations
import math

from ma1979_run import OUT, WORK, ROOT, METRICS, clock, read, verify, write


def unpack(row):
    move = list(range(83))
    for token in row["pull_nonidentity"].split():
        p, q = map(int, token.split("="))
        move[p] = q
    assert sorted(move) == list(range(83))
    assert sum(p != q for p, q in enumerate(move)) == 16
    return tuple(move)


def independent_returns(path, move):
    """Simulate each opening from identity and enumerate physical reader pairs."""
    lines = iter(path.read_text().splitlines())
    n, a, _, bodies = map(int, next(lines).split())
    for _ in range(3):
        assert set(next(lines).split()) == {"-1"}
    cells = {}
    for _ in range(bodies):
        deck, prefix = list(range(n)), ()
        length = int(next(lines))
        for _ in range(length):
            clue, glyph = map(int, next(lines).split())
            if clue == -1:
                continue
            prefix += (glyph,)
            event = (glyph, clue, tuple(deck))
            assert cells.setdefault(prefix, event) == event
            deck = deck[1:] + deck[:1]
            if clue == a - 1:
                deck = [deck[p] for p in move]

    space = a - 1
    same, different = [], []
    for (g, x, left), (h, y, right) in combinations(cells.values(), 2):
        if g != h:
            if x == y == space:
                different.append((left, right))
            continue
        positions = []
        for site, origin in enumerate(left):
            other_site = right.index(origin)
            if (site - other_site) % n in (1, n - 1):
                continue
            if min(x, y) >= 0 and (site == other_site) != (x == y):
                continue
            positions.append((site, other_site))
        same.append((x == space, y == space, positions))

    def allowed(site, is_space, candidate):
        return site == candidate if is_space else (site - candidate) % n not in (0, 1, n - 1)

    def agreement(candidate):
        return (sum(left[candidate] != right[candidate] for left, right in different)
                + sum(any(allowed(p, x, candidate) and allowed(q, y, candidate)
                          for p, q in positions) for x, y, positions in same))

    return max(map(agreement, range(n))), len(same) + len(different)


def rank_auc(rows, baseline, metric):
    random = sorted(int(row[metric]) for row in baseline)
    return sum((bisect_left(random, int(row[metric])) + bisect_right(random, int(row[metric]))) / 2
               for row in rows) / (len(random) * len(rows))


def audit():
    stage = read(OUT / "STAGE2.json")
    freeze = read(OUT / "FREEZE.json")
    for spec in (freeze["plan"], freeze["pilot"], freeze["binary"], stage["pilot_rows"]):
        verify(spec)
    plan = read(OUT / "PILOT_PLAN.json")
    for spec in (plan["runner"], plan["source"], plan["input_receipt"], *plan["inputs"]):
        verify(spec)
    with (OUT / "PILOT.csv").open(newline="") as stream:
        data = list(csv.DictReader(stream))
    panels = defaultdict(list)
    for row in data:
        panels[row["deck"], row["kind"], row["mode"]].append(row)
    assert len(panels) == 8 and len(data) == stage["calls"] == 1128

    unique_catalogue, witnesses, return_checks = {}, 0, 0
    for (deck, kind, mode), rows in panels.items():
        key = f"{deck}/{kind}/{mode}"
        wire = ROOT / verify(stage["panels"][key])["path"]
        groups = defaultdict(list)
        for row in rows:
            groups[row["group"]].append(row)
        assert {group: len(items) for group, items in groups.items()} == {
            "0": 1, "2": 20, "4": 20, "8": 20, "12": 20, "16": 20, "random": 40}
        anchor = unpack(groups["0"][0])
        moves = {}
        for row in rows:
            move = unpack(row)
            d = sum(p != q for p, q in zip(move, anchor, strict=True))
            assert d == int(row["actual_d"])
            assert row["group"] == "random" or d == int(row["group"])
            assert move not in moves
            moves[move] = row["group"]
            witnesses += bool(row["witness"])
        assert unique_catalogue.setdefault((deck, kind), (anchor, moves)) == (anchor, moves)

        for group in ("0", "2", "8", "random"):
            row = groups[group][0]
            actual = independent_returns(wire, unpack(row))
            assert actual == (int(row["returns"]), int(row["returns_max"])), (key, group)
            return_checks += 1
        for metric in METRICS:
            stats = stage["settings"][f"{mode}/{metric}"]["panels"][f"{deck}-{kind}"]
            for d, expected in stats["auc_by_d"].items():
                assert math.isclose(rank_auc(groups[d], groups["random"], metric), expected)
            assert math.isclose(rank_auc(groups["0"] + groups["2"] + groups["4"],
                                         groups["random"], metric), stats["near_auc"])
    for deck, other in (("EN1", "FI1"), ("FI1", "EN1")):
        assert unique_catalogue[deck, "W4"][0] == unique_catalogue[other, "plant"][0]

    assert witnesses == stage["cases_with_witness"] == 3
    intake = read(OUT / "STAGE0.json")
    toys = read(OUT / "STAGE1.json")
    retained_specs = [case["witness"] for case in intake["cases"].values()]
    retained_specs += [row["witness"] for row in stage["witnesses"]]
    retained_specs += [row["witness"] for check in toys["checks"] for row in check["candidates"]
                       if row["witness"] is not None]
    for spec in retained_specs:
        verify(spec)
    write(OUT / "AUDIT.json", dict(status="PASS", checkpoint=clock(), rows=len(data),
                                  distinct_moves_per_panel=141, independent_returns=return_checks,
                                  auc_checks=len(panels) * len(METRICS) * 7,
                                  verified_witness_pins=len(retained_specs)))


def retain():
    """Remove only this step's known transient paths after validation."""
    assert read(OUT / "AUDIT.json")["status"] == "PASS"
    stage, toys = (read(OUT / f"STAGE{i}.json") for i in (2, 1))
    wires = list(stage["panels"].values()) + [entry["wire"] for entry in toys["checks"]]
    deleted, deleted_bytes = 0, 0
    ephemeral = [ROOT / spec["path"] for spec in wires]
    ephemeral = [path.with_name("scorer.jsonl") for path in ephemeral]
    ephemeral += [WORK / f"{engine}-{part}" for engine in ("cc1976-v1", "sf1965-v1")
                  for part in ("status", "progress")]
    for path in ephemeral:
        if path.exists():
            deleted_bytes += path.stat().st_size
            path.unlink()
            deleted += 1
    retained = sorted(path for path in WORK.rglob("*") if path.is_file())
    assert all(path.name == "packet.txt" or path.name.endswith("-keys") or
               path.name == "ma1979-v1" or path.name.startswith("witness-") for path in retained)
    from ft1578_runtime import pin

    write(OUT / "RETAINED.json", dict(checkpoint=clock(), files=[pin(p) for p in retained],
                                     bytes=sum(p.stat().st_size for p in retained),
                                     transient_files_removed=deleted, transient_bytes_removed=deleted_bytes))


if __name__ == "__main__":
    audit()
    retain()

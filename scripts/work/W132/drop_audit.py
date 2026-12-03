"""Check which individual squares the sixteen-square exclusion requires."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations, product
import json
import subprocess

from projection_audit import PAIRS, group_of
from screen import (DOMAIN_SIZES, GENERATED, RESULTS, control_plant, edge_placement, eye_maps,
                    orient, packet, read_coverage, usage, utc, write_json)


def renamed_rule(mask, missing, r, s):
    selected = [edge for i, edge in enumerate(PAIRS) if mask & (1 << i)]
    images = []
    for p in permutations(range(4)):
        moved = {tuple(sorted((p[a], p[b]))) for a, b in selected}
        first, second = sorted((p[r], p[s]))
        images.append((sum((edge in moved) << i for i, edge in enumerate(PAIRS)),
                       p[missing], first, second))
    return min(images)


def expected_groups():
    return Counter(
        renamed_rule(mask, missing, r, s)
        for mask in range(64) if group_of(mask)[0] == 15
        for missing in range(4)
        for r, s in PAIRS if missing not in (r, s)
    )


def compiled_arrows(maps):
    return [dict(orient(arrows, orientation)) for arrows in maps for orientation in (0, 1)]


def square_collision(size, arrows, chart_cycle, direction_cycle):
    for rotation in range(4):
        charts = chart_cycle[rotation:] + chart_cycle[:rotation]
        steps = direction_cycle[rotation:] + direction_cycle[:rotation]
        for x in range(size):
            y = x
            route = [x]
            for step in steps:
                y = arrows[step].get(y)
                if y is None:
                    break
                route.append(y)
            if y is not None and x != y:
                vertices = list(zip(charts + charts[:1], route))
                assert all(arrows[step][u[1]] == v[1] for step, u, v in
                           zip(steps, vertices, vertices[1:]))
                return {"vertices": vertices, "oriented_choices": steps}
    return None


def verify_assignment(size, maps, record, *, eye_input):
    witness = record["witness"]
    mask, missing, r0, s0 = witness["rule"]
    assert tuple(record["group"]) == renamed_rule(mask, missing, r0, s0)
    anchor = witness["anchor"]
    columns = witness["columns"]
    pairs = edge_placement(4, len(maps), anchor, columns)
    assert sum(a >= 0 for a, _ in pairs) == 16
    assert {tuple(sorted((a, b))) for a, b in pairs if a >= 0} == {
        (a, b) for a in range(4) for b in range(4, 9) if b != a + 5
    }
    arrows = compiled_arrows(maps)
    choices = [anchor, *columns]
    found = None
    checked = 0

    def collision(a, b, r, s):
        return square_collision(
            size, arrows, [r, a + 4, s, b + 4],
            [choices[a][r], choices[a][s] ^ 1, choices[b][s], choices[b][r] ^ 1]
        )

    for col in range(4):
        for r, s in PAIRS:
            if col in (r, s):
                continue
            path = collision(0, col + 1, r, s)
            if (col, r, s) == (missing, r0, s0):
                found = path
            else:
                assert path is None
                checked += 1
    for bit, (a, b) in enumerate(PAIRS):
        if mask & (1 << bit):
            r, s = (i for i in range(4) if i not in (a, b))
            assert collision(a + 1, b + 1, r, s) is None
            checked += 1
    if eye_input:
        assert found, "a witness passed the original known-impossible sixteen squares"
    return {"required_squares_checked": checked, "dropped_square_collision": found}


def direct_supports(size, maps, anchor):
    arrows = compiled_arrows(maps)
    available = sorted(set(range(len(maps))) - {a // 2 for a in anchor})

    @lru_cache(maxsize=None)
    def works(r, s, a, b):
        return square_collision(size, arrows, [r, 4, s, 5],
                                [anchor[r], anchor[s] ^ 1, b, a ^ 1]) is None

    exact = {}
    for missing in range(4):
        rows = [i for i in range(4) if i != missing]
        for drop_r, drop_s in combinations(rows, 2):
            required = [edge for edge in combinations(rows, 2) if edge != (drop_r, drop_s)]
            accepted = []
            for ids in permutations(available, 3):
                for flips in product(range(2), repeat=3):
                    chosen = [-1] * 4
                    for row, index, bit in zip(rows, ids, flips):
                        chosen[row] = 2 * index + bit
                    if not all(works(r, s, chosen[r], chosen[s]) for r, s in required):
                        continue
                    code = 0
                    for value in chosen:
                        code = 37 * code + value + 1
                    accepted.append(code)
            exact[(missing, drop_r, drop_s)] = sorted(accepted)
    return exact


def run(label, maps, catalog, cpu, anchor=None):
    command = [str(GENERATED / "drop_square"), str(GENERATED / f"{catalog}.catalog"),
               str(GENERATED / f"{label}.jsonl")]
    started = usage()
    output = subprocess.run(command, input=packet(83, 4, maps, cpu, anchor),
                            text=True, capture_output=True, check=True, timeout=2 * cpu + 30)
    native = json.loads(output.stdout)
    native["measured_cpu_s"] = usage() - started
    expected = expected_groups()
    assert {tuple(v["group"]): v["members"] for v in native["groups"]} == expected
    assert sum(expected.values()) == 144
    for entry in native["groups"]:
        if entry["witness"]:
            entry["independent_replay"] = verify_assignment(83, maps, entry, eye_input=anchor is None)
        elif native["status"] == "EXHAUSTED":
            assert entry["tests"] + entry["empty"] == entry["members"] * native["orbits"]
    return native


def main():
    started = usage()
    trials = []
    for seed in (132001, 132002):
        maps, anchor, _ = control_plant(83, 4, DOMAIN_SIZES[:16], seed, [27, 25])
        label = f"drop_control_{seed}"
        result = run(label, maps, f"plant_{seed}", 10, anchor)
        reference = direct_supports(83, maps, anchor)
        actual = {tuple(row["drop"]): sorted(row["codes"]) for row in read_coverage(label)}
        assert result["status"] == "WITNESSES" and reference == actual
        trials.append({"seed": seed, "list_members_checked": sum(map(len, actual.values())),
                       "support_lists": len(actual), "result": result})

    base = json.loads((RESULTS / "eye.json").read_text())
    projection = json.loads((RESULTS / "projection.json").read_text())
    maps, inputs = eye_maps()
    assert inputs == base["inputs"]
    run_time = min(620, 630 - (usage() - started))
    assert run_time > 0
    eye = run("drop_eye", maps, "eye_primary", run_time)
    if eye["status"] == "EXHAUSTED":
        assert eye["orbits"] == base["orbits_expected"]
    measured = usage() - started
    assert measured < 650
    assert base["aggregate_cpu_s"] + projection["measured_cpu_s"] + measured < 2400
    write_json("drop_square", {"finished_utc": utc(), "measured_cpu_s": measured, "eye": eye,
                               "controls": trials})
    print(json.dumps(eye))


if __name__ == "__main__":
    main()

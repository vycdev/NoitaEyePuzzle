"""Independently replay novel atomic controls and the geometric witnesses."""

import hashlib
import itertools
import json
import random
import time
from collections import Counter

from plants import build_packets
from replay import ORDER, catalogue, physical_points, reconstruct, replay, utc, valid_margins
from screen import HOLD, OUT, ROOT, TRAIN, Row


def rebuild_atomic(base, points, seed):
    rng = random.Random(seed)
    result = {panel: tuple(x for row in base[panel] for x in row.cells) for panel in ORDER}
    for panel in HOLD:
        before = result[panel]
        placements = valid_margins(before, points[panel])
        finals, _ = placements[rng.randrange(len(placements))]
        buffer = list(before)
        for (_, _, tail), ending in zip(points[panel], finals):
            buffer[tail:tail + 2] = ending
        result[panel] = tuple(buffer)
        assert Counter(result[panel]) == Counter(before)
    return result


def direct_margin_histogram(flat, points, observed):
    names = {tuple(group): {tuple(x) for x in used} for group, _, used in observed["selected"]}
    panel_options = []
    for panel in HOLD:
        panel_options.append([])
        for _, observed_roles in valid_margins(flat[panel], points[panel]):
            f, r = set(), set()
            for left, right in observed_roles:
                if right in names and left not in names[right]:
                    f.add((right, left))
                if left in names and right not in names[left]:
                    r.add((left, right))
            panel_options[-1].append((f, r))
    histogram = Counter()
    for assignment in itertools.product(*panel_options):
        f, r = zip(*assignment)
        histogram[len(set.union(*f)) - len(set.union(*r))] += 1
    return histogram


def check_witnesses(flat, native, ranges, deeper):
    count = 0
    for name, mask in deeper["masks"].items():
        for goal, certificate in mask["variable"]["first_witnesses"].items():
            used = set()
            endings = set()
            for final, rows in certificate["witnesses"]:
                endings.add(tuple(final))
                heads = set()
                for (p, row), (head, (radius, offset_h, offset_t, pos_h, pos_t)) in rows:
                    assert (p, row) not in used
                    used.add((p, row))
                    sites, _ = physical_points(native, ranges, (offset_h, offset_t), atlas=(name == "both"))
                    assert (row, pos_h, pos_t) in sites[p]
                    assert flat[p][pos_h:pos_h + 2] == tuple(head)
                    assert flat[p][pos_t:pos_t + 2] == tuple(final)
                    assert radius == max(offset_h, offset_t) <= certificate["radius"]
                    heads.add(tuple(head))
                    count += 1
                assert len(heads) == 3 and sum(p in HOLD for (p, _), _ in rows) == 1
            assert len(endings) == int(goal)
    return count


def main():
    start, tick = utc(), time.perf_counter()
    eye = json.loads((OUT / "eye.json").read_text())
    for file, recorded in eye["source_sha256"].items():
        assert hashlib.sha256((ROOT / "scripts/work/W309" / file).read_bytes()).hexdigest() == recorded
    # Compare interpreting "eight cells" as physical width rather than number
    # of unmasked cells. The alternative must reproduce the registered row set.
    for panel, rows in eye["footprint"].items():
        alternative = [
            row["row"] for row in rows
            if row["row"] > 0 and row["body"][1] - row["body"][0] >= 8 and not row["masked_ends"]
        ]
        assert alternative == [row["row"] for row in rows if row["eligible"]], panel
    flat, native, _ = reconstruct()
    ranges = catalogue()
    deeper = json.loads((OUT / "deeper.json").read_text())
    n_sites = check_witnesses(flat, native, ranges, deeper)
    points, _ = physical_points(native, ranges, opening=False, atlas=False)
    shape = {}
    for p in ORDER:
        shape[p] = []
        for row, entries in itertools.groupby(native[p], key=lambda record: record[1]):
            positions = [pos for pos, _, _ in entries]
            shape[p].append(Row(p, row, positions[0], (0,) * len(positions)))
    margins = json.loads((OUT / "margins.json").read_text())
    conditions = json.loads((OUT / "controls.json").read_text())["profiles"]["wide"]["records"]
    assignments = 0
    for original, row in zip(conditions, margins["cases"]):
        _, base, _ = build_packets(shape, {p: set() for p in ORDER}, original["plant_seed"])
        atomic = row["novel_atomic"]
        built = rebuild_atomic(base, points, atomic["seed"])
        replay(built, points, atomic["primary"])
        histogram = direct_margin_histogram(built, points, atomic["primary"]["observed"])
        assert {str(d): n for d, n in histogram.items()} == atomic["fixed_margins"]["null_D"]
        assignments += sum(histogram.values())
        whole_codes = {
            (p, r.number): built[p][r.start:r.start + len(r.cells)]
            for p in ORDER for r in shape[p]
        }
        active = {p: [whole_codes[p, number] for number, _, _ in points[p]] for p in ORDER}
        trained = {word for p in TRAIN for word in active[p]}
        assert sum(word not in trained for p in HOLD for word in active[p]) == atomic["held_rows_with_unseen_types"]
        assert len(set(whole_codes.values())) == atomic["dictionary_size"]
    result = {
        "start_utc": start, "end_utc": utc(), "wall_seconds": time.perf_counter() - tick,
        "frozen_primary_source_hashes_verified": len(eye["source_sha256"]),
        "novel_atomic_draw_traces_replayed": len(margins["cases"]),
        "novel_atomic_joint_margin_assignments_replayed": assignments,
        "alternative_width_definition_same_registered_rows": True,
        "deeper_placement_witness_sites_checked": n_sites,
    }
    (OUT / "followup_replay.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()

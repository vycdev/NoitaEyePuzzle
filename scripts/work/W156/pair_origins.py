"""Screen copy compatibility with each panel's pair origin free."""

import json
import random
import time
from itertools import product

import projective
import replay
import transport
import trial


PAIR_MENU = sorted(projective.PAIR_MENU)
PAIR_INDEX = {pair: index for index, pair in enumerate(PAIR_MENU)}
BITS = {pair: 1 << index for pair, index in PAIR_INDEX.items()}
ALL = (1 << len(PAIR_MENU)) - 1
AXES = sum(BITS[pair] for pair in projective.AXIS_PAIRS)
MIXED = ALL ^ AXES
W156 = BITS[projective.inverse_directions(((1, 1), (1, 2)))]
BODY_INDEX = {name: index for index, name in enumerate(trial.NAMES)}


def all_positions(raw, origin):
    pairs = {}
    for pos in range(origin, len(raw) - 1, 2):
        pair = raw[pos:pos + 2]
        pairs[pos] = pos, 0, pair
        pairs[pos + 1] = pos, 1, pair
    return pairs


def row_cells(raw, row, left_origin, right_origin):
    _, left, a, right, b, width = row
    cells = ([], [])
    for index in range(width):
        i, j = a + index, b + index
        lane_l = (i - left_origin) % 2
        lane_r = (j - right_origin) % 2
        p, q = i - lane_l, j - lane_r
        if (p < left_origin or q < right_origin or not
                (a <= p < a + width - 1 and b <= q < b + width - 1)):
            continue
        first, second = raw[left][p:p + 2], raw[right][q:q + 2]
        if len(first) == len(second) == 2:
            cells[lane_l].append((i, j, first, second))
    return cells


def physical_cells(raw, row, left_origin, right_origin):
    _, left, a, right, b, width = row
    p = all_positions(raw[left], left_origin)
    q = all_positions(raw[right], right_origin)
    cells = ([], [])
    for i, j in zip(range(a, a + width), range(b, b + width)):
        if i not in p or j not in q:
            continue
        lp, lane, vector_l = p[i]
        rp, _, vector_r = q[j]
        if a <= lp and lp + 1 < a + width and b <= rp and rp + 1 < b + width:
            cells[lane].append((i, j, vector_l, vector_r))
    return cells


def local_masks(cells, same_lanes):
    plus, minus = [], []
    for rows in cells:
        eq = projective.primary_relation(rows)
        assert eq == projective.audit_relation(rows)
        if same_lanes:
            good = set()
            for d, e in sorted(eq):
                if d != e:
                    continue
                edges = [(projective.project(row[2], d), projective.project(row[3], d)) for row in rows]
                category, certificate = transport.graph_check(edges, 83)
                assert (category in transport.CLASS_OK) == transport.independent_ok(edges, 83)
                transport.verify_certificate(category, certificate, edges, 83)
                if category in transport.CLASS_OK:
                    good.add((d, d))
            plus.append(good)
            minus.append(good)
        else:
            lhs = [[projective.project(row[2], d) for row in rows] for d in range(84)]
            rhs = [[projective.project(row[3], d) for row in rows] for d in range(84)]
            collision_l = projective.collision_signatures(rows, 2)
            collision_r = projective.collision_signatures(rows, 3)
            distinct_pairs = set()
            for a, b in product(range(84), repeat=2):
                no_duplicate = len(set(zip(lhs[a], rhs[b]))) == len(rows)
                assert no_duplicate == (not collision_l[a] & collision_r[b])
                if no_duplicate:
                    distinct_pairs.add((a, b))
            plus.append(eq)
            minus.append(distinct_pairs)
    result = []
    for passes in (plus, minus):
        if same_lanes:
            good = [pair for pair in PAIR_MENU if (pair[0],) * 2 in passes[0] and (pair[1],) * 2 in passes[1]]
        else:
            good = [pair for pair in PAIR_MENU if pair in passes[0] and pair[::-1] in passes[1]]
        result.append(sum(BITS[pair] for pair in good))
    return result


def directly_valid(ranks, row, origins, pair, slope):
    _, left, a, right, b, _ = row
    ol, ar = origins[BODY_INDEX[left]], origins[BODY_INDEX[right]]
    cells = physical_cells(ranks, row, ol, ar)
    same = ((a - ol) - (b - ar)) % 2 == 0
    for lane, entries in enumerate(cells):
        other_lane = lane if same else 1 - lane
        values = [(projective.project(row[2], pair[lane]),
                   projective.project(row[3], pair[other_lane])) for row in entries]
        if same and not transport.independent_ok(values, 83):
            return False
        if not same and slope == 1:
            if projective.canonical_labels(a for a, _ in values) != projective.canonical_labels(b for _, b in values):
                return False
        if not same and slope == -1 and len(set(values)) < len(values):
            return False
    return True


def plant_checks(windows):
    master = random.Random(trial.MASTER_SEED)
    for _ in range(39 + 199 + 8):
        master.getrandbits(64)
    records = []
    for slope, mixed, _ in product((1, -1), (False, True), range(2)):
        seed = master.getrandbits(64)
        rng = random.Random(seed)
        mode = rng.randrange(1, 511)
        origins = tuple(mode >> i & 1 for i in range(len(trial.NAMES)))
        matrix = ((1, 1), (1, 2)) if mixed else ((1, 0), (0, 1))
        directions = projective.inverse_directions(matrix)
        source = projective.source_ranks(windows, rng)
        strips = (list(range(83)), list(range(83)))
        for strip in strips:
            rng.shuffle(strip)
        coded, physical = {}, {}
        for origin, (name, body) in zip(origins, source.items()):
            phase = rng.randrange(83)
            output = body[:origin]
            for t, i in enumerate(range(origin, len(body) - 1, 2)):
                lanes = (
                    strips[0][(body[i] + t + phase) % 83],
                    strips[1][(body[i + 1] + slope * t + phase) % 83],
                )
                output.extend(sum(a * b for a, b in zip(row, lanes)) % 83 for row in matrix)
            if len(output) < len(body):
                output.append(strips[0][(body[-1] + (len(body) - origin) // 2 + phase) % 83])
            assert len(output) == len(body)
            coded[name] = output
            physical[name] = [row["value"] for row in trial.triangles(replay.synthetic_rows(output))]
        assert coded == physical
        for row in windows:
            _, left, a, right, b, _ = row
            ol, ar = origins[BODY_INDEX[left]], origins[BODY_INDEX[right]]
            cells = row_cells(coded, row, ol, ar)
            assert cells == physical_cells(physical, row, ol, ar)
            masks = local_masks(cells, ((a - ol) - (b - ar)) % 2 == 0)
            assert masks[0 if slope == 1 else 1] & BITS[directions]
            assert directly_valid(physical, row, origins, directions, slope)
        records.append({"seed": seed, "origins": origins, "slope": slope, "matrix": matrix,
                        "verified_rows": len(windows)})
    return records


def extremes(sources, subset):
    for index in range(len(sources) - 1, -1, -1):
        maximizers = sources[index] & subset
        if maximizers:
            return index, maximizers
    raise AssertionError("Zero checked rows must remain feasible")


def bit_iter(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def best_by_origin(masks, slope, physical, windows):
    categories = {"any": ALL, "mixed": MIXED, "w156": W156}
    maximum = {category: -1 for category in categories}
    modes = {category: [] for category in categories}
    total_pass = 0
    for mode in range(512):
        origins = tuple(mode >> i & 1 for i in range(len(trial.NAMES)))
        feasible = [ALL] + [0] * len(windows)
        for index, row in enumerate(windows):
            _, left, _, right, _, _ = row
            ol, ar = origins[BODY_INDEX[left]], origins[BODY_INDEX[right]]
            pass_mask = masks[index, ol, ar][0 if slope == 1 else 1]
            for count in range(index + 1, 0, -1):
                feasible[count] |= feasible[count - 1] & pass_mask
        pass_count = bin(feasible[-1]).count("1")
        total_pass += pass_count
        if mode in (0, 511):
            assert pass_count == 0  # Follows from the already verified uniform-origin screen.
        for name, subset in categories.items():
            count, ties = extremes(feasible, subset)
            if count > maximum[name]:
                maximum[name] = count
                modes[name] = []
            if count == maximum[name]:
                modes[name].append((origins, ties))
    maxima = {}
    for name in categories:
        ties = 0
        example = None
        for origins, mask in modes[name]:
            for index in bit_iter(mask):
                directions = PAIR_MENU[index]
                compatible = [
                    row[0] for row in windows if directly_valid(physical, row, origins, directions, slope)
                ]
                assert maximum[name] == len(compatible)
                if example is None:
                    example = {"origins": origins, "directions": directions, "compatible": compatible}
                ties += 1
        maxima[name] = {"row_maximum": maximum[name], "ties_replayed": ties, "example": example}
    return {"slope": slope, "all_rows_compatible": total_pass, "maxima": maxima}


def main():
    started = trial.utc()
    timer = time.perf_counter()
    windows = trial.read_atlas()
    plants = plant_checks(windows)
    primary = json.loads((trial.RESULTS / "trial.json").read_text(encoding="utf-8"))
    csv_bytes, json_bytes = trial.CSV.read_bytes(), trial.JSON.read_bytes()
    for path, data in ((trial.CSV, csv_bytes), (trial.JSON, json_bytes),
                       (trial.ATLAS, trial.ATLAS.read_bytes())):
        assert trial.digest(data) == primary["inputs_sha256"][str(path.relative_to(trial.ROOT))]
    sequences = trial.read_eye(csv_bytes)
    physical = replay.read_physical(csv_bytes, json_bytes)
    chart = primary["chart"]
    ranks = {name: [chart.index(x) for x in values[1:]] for name, values in sequences.items()}
    physical_ranks = {
        name: [chart.index(slot["value"]) for slot in slots[1:]]
        for name, (_, slots, _) in physical.items()
    }
    masks = {}
    for (index, row), ol, ar in product(enumerate(windows), (0, 1), (0, 1)):
        _, _, a, _, b, _ = row
        cells = row_cells(ranks, row, ol, ar)
        assert cells == physical_cells(physical_ranks, row, ol, ar)
        masks[index, ol, ar] = local_masks(cells, ((a - ol) - (b - ar)) % 2 == 0)
    results = [best_by_origin(masks, slope, physical_ranks, windows) for slope in (1, -1)]
    receipt = {
        "started_utc": started, "complete_utc": trial.utc(),
        "runtime_seconds": time.perf_counter() - timer,
        "command": "python3 -B scripts/work/W156/pair_origins.py",
        "local_row_origins": len(masks), "origins": 512, "matrices_per_origin": len(PAIR_MENU),
        "plants": plants, "eye": results,
    }
    trial.save_json(trial.RESULTS / "pair_origins.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "plants"}, indent=2))


if __name__ == "__main__":
    main()

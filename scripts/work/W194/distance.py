"""Compare exact literal repair distances with both frozen control cohorts."""

from collections import Counter
from functools import lru_cache
from itertools import product
import random
import subprocess
import time

from branch_control import shuffle
from prefix_ceiling import branch_cutoffs, witness_roles
from replay import independent_menu, physical_bodies
from screen import ROOT, matched, no_doubles, plants, read, save, utc


GEN = ROOT / "generated/work_W194"
NATIVE = GEN / "distance"
INFINITY = 1000
ALPHABET = tuple(range(83))
SAMPLE_CONTROLS = (1, 2, 53, 117, 399)


def two_costs(a, b, alphabet, fixed=False):
    a_count, b_count = Counter(a), Counter(b)
    if fixed:
        if len(a_count) > 1 or len(b_count) > 1:
            return (INFINITY, None), (INFINITY, None)
        first, second = next(iter(a_count)), next(iter(b_count))
        pair = first, second
        return (0, pair), ((0, pair) if first != second else (INFINITY, None))
    seen = set(a_count) | set(b_count)
    extra = [glyph for glyph in alphabet if glyph not in seen][:2]
    symbols = sorted(seen | set(extra))
    cost = len(a) + len(b)
    same = min((cost - a_count[x] - b_count[x], (x, x)) for x in symbols)
    different = min((cost - a_count[x] - b_count[y], (x, y))
                    for x, y in product(symbols, repeat=2) if x != y)
    return min(same, different), different


def minimum_field(cells):
    raw = sum(low[0] for low, _ in cells)
    extra, best_at = min((diff[0] - low[0], i) for i, (low, diff) in enumerate(cells))
    chosen = [diff[1] if i == best_at else low[1] for i, (low, diff) in enumerate(cells)]
    return min(INFINITY, raw + extra), chosen


def small_oracle():
    rng = random.Random("W194|distance-tiny")
    alphabet = (0, 1, 2, 3)
    for trial in range(128):
        length = 2 + trial % 2
        left_count, right_count = rng.randint(1, 3), rng.randint(1, 2)
        fixed = rng.randrange(length + 1)
        values = [([rng.choice(alphabet) for _ in range(left_count)],
                   [rng.choice(alphabet) for _ in range(right_count)]) for _ in range(length)]
        actual = minimum_field([two_costs(a, b, alphabet, i < fixed)
                                for i, (a, b) in enumerate(values)])[0]
        brute = INFINITY
        for a_word, b_word in product(product(alphabet, repeat=length), repeat=2):
            if a_word == b_word:
                continue
            costs = [sum(x != a_word[i] for x in a) + sum(y != b_word[i] for y in b)
                     for i, (a, b) in enumerate(values)]
            if not any(costs[:fixed]):
                brute = min(brute, sum(costs))
        assert actual == brute
    return 128


def best_below(packet, joint, ceiling, cutoff=-1):
    menu = independent_menu()
    geometry = {}
    for a, b, c, d in menu:
        geometry.setdefault((a, b), []).append((c, d))
    windows = sorted(geometry.keys() | {w for rights in geometry.values() for w in rights})

    @lru_cache(maxsize=None)
    def flanks(ids):
        costs = [0]
        for p in range(1, 33):
            mode = Counter(packet[i][p] for i in ids).most_common(1)[0][1]
            cost = len(ids) - mode
            costs.append(INFINITY if p <= cutoff and cost else cost)
        return {window: costs[window[0] - 1] + costs[window[1]] for window in windows}

    @lru_cache(maxsize=None)
    def slot_options(left, right):
        point_costs = [None, None]
        for p in range(2, 32):
            a, b = [packet[i][p] for i in left], [packet[i][p] for i in right]
            point_costs.append(two_costs(a, b, ALPHABET, p <= cutoff))
        return {w: minimum_field(point_costs[w[0]:w[1]])[0] for w in windows}

    def costs_for_groups(assignment, bit):
        groups = [tuple(sorted(i for i, c in assignment if bool(c & bit) == value))
                  for value in (False, True)]
        return slot_options(*sorted(groups))

    best = ceiling
    for assignment in witness_roles(joint):
        flank = flanks(tuple(sorted(i for i, _ in assignment)))
        if min(flank.values()) >= best:
            continue
        left = costs_for_groups(assignment, 2)
        active = {w: left[w] + flank[w] for w in geometry if left[w] + flank[w] < best}
        if not active:
            continue
        right = costs_for_groups(assignment, 1)
        for w, lw in active.items():
            candidate = lw + min(right[r] + flank[r] for r in geometry[w])
            best = min(best, candidate)
            if best == 0:
                return 0
    return best


def native_scores(packets):
    encoded = "".join(f"{cutoff} " + " ".join(str(x) for row in packet for x in row[:33]) + "\n"
                      for _, cutoff, packet in packets)
    raw = subprocess.run([str(NATIVE)], input=encoded, text=True, capture_output=True, check=True)
    values = [list(map(int, line.split())) for line in raw.stdout.splitlines()]
    assert len(values) == 2 * len(packets) and all(len(row) == 11 for row in values)
    return dict(zip((name for name, _, _ in packets), zip(values[::2], values[1::2])))


def replay_repair(packet, cutoff, entry):
    cost, a, b, c, d, p0, p1, p2, p3, p4, duplicate = entry
    if cost == INFINITY:
        return None
    roles = {p0: 0, p1: 1, p2: 2}
    if p3 >= 0:
        roles.update({p3: 3, p4: duplicate})
    repaired = [list(row) for row in packet]
    for position in (a - 1, b, c - 1, d):
        counts = Counter(packet[i][position] for i in roles)
        chosen = min(counts, key=lambda x: (-counts[x], x))
        for i in roles:
            repaired[i][position] = chosen
    for start, end, bit in ((a, b, 2), (c, d, 1)):
        per_cell = []
        for pos in range(start, end):
            groups = [[packet[i][pos] for i, role in roles.items() if bool(role & bit) == value]
                      for value in (False, True)]
            per_cell.append(two_costs(*groups, ALPHABET, pos <= cutoff))
        _, selected = minimum_field(per_cell)
        for pos, chosen in zip(range(start, end), selected):
            for i, role in roles.items():
                repaired[i][pos] = chosen[bool(role & bit)]
    edits = [(i, j, x, y) for i, (old, new) in enumerate(zip(packet, repaired))
             for j, (x, y) in enumerate(zip(old, new)) if x != y]
    assert len(edits) == cost and all(j > cutoff for _, j, _, _ in edits)
    flanks = tuple(repaired[p0][i] for i in (a - 1, b, c - 1, d))
    for i, role in roles.items():
        assert tuple(repaired[i][j] for j in (a - 1, b, c - 1, d)) == flanks
        left_reference = p0 if role < 2 else p2
        right_reference = p0 if role % 2 == 0 else p1
        assert repaired[i][a:b] == repaired[left_reference][a:b]
        assert repaired[i][c:d] == repaired[right_reference][c:d]
    assert repaired[p0][a:b] != repaired[p2][a:b] and repaired[p0][c:d] != repaired[p1][c:d]
    doubles = [(i, j) for i in roles for j in range(len(repaired[i]) - 1)
               if repaired[i][j] == repaired[i][j + 1]]
    return {
        "cost": cost, "layout": (a, b, c, d), "roles": roles, "edits": edits, "new_doubles": doubles,
        "delimiters": flanks, "left_values": (repaired[p0][a:b], repaired[p2][a:b]),
        "right_values": (repaired[p0][c:d], repaired[p1][c:d]),
    }


def damaged(case, layout, packet):
    a, w, c, v = layout
    corners = [(row[a:a + w], row[c:c + v]) for row in packet]
    trained = set(corners[:6])
    first_glyphs = {right[0] for _, right in corners}
    altered = [list(row) for row in packet]
    rng = random.Random(f"W194|near-edit|{case}")
    changes = 0
    for i in range(6, 9):
        if corners[i] in trained:
            continue
        guard = first_glyphs | {packet[i][c - 1], packet[i][c + 1]}
        altered[i][c] = rng.choice([glyph for glyph in ALPHABET if glyph not in guard])
        assert no_doubles(altered[i])
        changes += 1
    assert changes in (1, 2)
    return tuple(tuple(row) for row in altered), changes


def main():
    started = utc()
    t = time.perf_counter()
    cpu = time.process_time()
    packet = physical_bodies()
    branch_fixed = branch_cutoffs(packet)
    common_fixed = read("primary")["fixed_through"]
    cohorts = {"matched": read("primary")["controls"], "branch": read("branch")["controls"]}
    packets = [("eye", -1, packet), ("eye_fixed", common_fixed, packet)]
    damage_count = {}
    for case in range(24):
        layout, arms = plants(case, seed_arm="near")
        for arm, plant in arms.items():
            packets.append((f"{arm}|{case}", -1, plant))
        changed, count = damaged(case, layout, arms["two_slot"])
        packets.append((f"damaged|{case}", -1, changed))
        damage_count[case] = count
    for arm, rows in cohorts.items():
        for row in rows:
            number = row["number"]
            if arm == "matched":
                control, tries = matched(packet, number, common_fixed)
            else:
                control, tries = shuffle(packet, number, branch_fixed)
            assert tries == row["tries"]
            if control is not None:
                packets.append((f"{arm}|{number}", -1, control))
    tiny = small_oracle()
    scores = native_scores(packets)
    checked = []
    eye = {}
    recorded = {}
    for name, cutoff, sample in packets:
        train_entry, joint_entry = scores[name]
        train_repair = replay_repair(sample, cutoff, train_entry)
        joint_repair = replay_repair(sample, cutoff, joint_entry)
        arm, _, index = name.partition("|")
        if name.startswith("eye"):
            eye[name] = {"train": train_repair, "joint": joint_repair}
        if name == "eye" or (arm in cohorts and int(index) in SAMPLE_CONTROLS) or (
            arm in ("two_slot", "damaged", "one_slot_alias", "locked") and int(index) < 3
        ):
            for joint, entry in ((False, train_entry), (True, joint_entry)):
                assert best_below(sample, joint, entry[0] + 1, cutoff) == entry[0]
            checked.append(name)
        recorded.setdefault(arm, []).append((train_entry[0], joint_entry[0]))
    comparison = {}
    for arm in cohorts:
        comparison[arm] = {
            mode: {"counts": dict(Counter(x[index] for x in recorded[arm])),
                   "inclusive_tail": (1 + sum(x[index] <= scores["eye"][index][0] for x in recorded[arm]))
                   / (len(recorded[arm]) + 1)}
            for index, mode in enumerate(("train", "joint"))
        }
    fixed_costs = tuple(entry[0] for entry in scores["eye_fixed"])
    result = {"eye_repair": eye, "eye_fixed_costs": [None if n == INFINITY else n for n in fixed_costs],
              "comparison": comparison, "distances": recorded, "damage_counts": damage_count,
              "tiny_oracles": tiny, "constructive_replays_per_stage": len(packets),
              "independent_minimum_replays": checked,
              "run": {"start": started, "end": utc(), "seconds": time.perf_counter() - t,
                      "python_cpu_seconds": time.process_time() - cpu}}
    save("distance", result)
    print({"eye": eye, "fixed_costs": result["eye_fixed_costs"], "comparison": comparison,
           "tiny_oracles": tiny, "minimum_replay_count": len(checked), "run": result["run"]})


if __name__ == "__main__":
    main()

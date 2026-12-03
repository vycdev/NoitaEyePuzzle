"""W157: necessary cross-length capacity and same-cycle overlap checks."""

from collections import Counter
from functools import lru_cache
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import random
import resource
import subprocess
import sys
import time

import review

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import hold_length_group_bound as grouped
from hold_normalized_screen import normalize, physical_step

OUTPUT = ROOT / "results/work/W157"
BODY_NAMES = tuple(f"{side}{i}" for i in range(1, 5) for side in ("east", "west"))
SUFFIX_LENGTHS = (98, 101, 110, 101, 137, 123, 118, 118)
GROUPS = ((2, 5, 9), (35, 1, 8), (37, 1, 8))
SEED = 15720261203
CPU_CAP = 300


def stamp():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def write(name, data):
    with (OUTPUT / f"{name}.json").open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2)
        stream.write("\n")


def match(allowed, capacities):
    """Find a unit-to-capacity matching or a Hall witness from a failed augment."""
    slots = [group for group, capacity in enumerate(capacities) for _ in range(capacity)]
    occupants = [None] * len(slots)
    edges = {
        label: [slot for slot, group in enumerate(slots) if group in choices]
        for label, choices in allowed.items()
    }

    def augment(label, seen):
        for slot in edges[label]:
            if slot in seen:
                continue
            seen.add(slot)
            previous = occupants[slot]
            if previous is None or augment(previous, seen):
                occupants[slot] = label
                return True
        return False

    for label in sorted(edges, key=lambda x: (len(edges[x]), x)):
        seen = set()
        if not augment(label, seen):
            neighbors = {slots[slot] for slot in seen}
            confined = [label for label, choices in allowed.items() if choices <= neighbors]
            return None, {"groups": sorted(neighbors), "capacity": len(seen), "labels": sorted(confined)}
    return {label: slot for label, slot in zip(occupants, slots)}, None


def matching(times, groups, fixed, audit_times):
    allowed = {
        label: {
            index for index, (length, _, budget) in enumerate(groups)
            if len({tick % length for tick in ticks}) <= budget
        }
        for label, ticks in times.items()
    }
    for label, index in fixed.items():
        allowed[label].intersection_update({index})
    witness, cut = match(allowed, [length * copies for length, copies, _ in groups])
    audit_allowed, audit_cuts = review.hall_sets(audit_times, groups, fixed)
    if allowed != audit_allowed or (cut is not None) != bool(audit_cuts):
        raise ValueError("Independent Hall check disagrees")
    if cut is not None and audit_cuts[tuple(cut["groups"])] != cut:
        raise ValueError("Independent Hall certificate differs")
    if witness is not None:
        review.check_matching(audit_allowed, groups, witness)
    masks = Counter(sum(1 << i for i in neighbors) for neighbors in allowed.values())
    return {"witness": witness, "cut": cut, "edge_masks": sorted(masks.items())}


class Offsets:
    def __init__(self, times, audit_times, length, designated):
        self.length = length
        self.designated = designated
        self.fillers = sorted(set(times) - set(designated))
        self.bits = {
            label: sum(1 << residue for residue in {tick % length for tick in ticks})
            for label, ticks in times.items()
        }
        all_bits = (1 << length) - 1
        self.rot = {
            label: [
                ((mask << shift) | (mask >> (length - shift))) & all_bits
                for shift in range(length)
            ]
            for label, mask in self.bits.items()
        }
        self.pairs = {
            tuple(sorted((a, b))): max(
                ((self.bits[a] & other).bit_count() for other in self.rot[b][1:]), default=0
            )
            for a, b in combinations(times, 2)
        }
        self.audit_times = audit_times
        self.audit = review.GroupMoments(audit_times, length)

    def pair(self, a, b):
        return self.pairs[tuple(sorted((a, b)))]

    @lru_cache(maxsize=256)
    def joint(self, members):
        a, b, c = members
        best = -1
        witness = None
        for s in range(1, self.length):
            x, y = self.bits[a], self.rot[b][s]
            for t in range(1, self.length):
                if s == t:
                    continue
                z = self.rot[c][t]
                value = (x & y).bit_count() + (x & z).bit_count() + (y & z).bit_count()
                if value > best:
                    best, witness = value, (s, t)
        independent = sum(self.pair(x, y) for x, y in combinations(members, 2))
        audit_best, audit_witness, min_union, union_witness = review.triple(
            self.length, [self.audit_times[x] for x in members]
        )
        if (best, witness) != (audit_best, audit_witness) or best > independent:
            raise ValueError("Independent joint-offset check disagrees")
        return {
            "labels": members, "pair_sum": independent, "joint_max": best, "offsets": [0, *witness],
            "shift_pairs": (self.length - 1) * (self.length - 2),
            "minimum_union": min_union, "minimum_union_offsets": [0, *union_witness],
        }

    @lru_cache(maxsize=256)
    def correction(self, members):
        triples = [self.joint(triple) for triple in combinations(members, 3)]
        gap = max(row["pair_sum"] - row["joint_max"] for row in triples)
        count = self.length - len(members)
        sizes = {label: mask.bit_count() for label, mask in self.bits.items()}
        incidence = sum(sizes[label] for label in members)
        pairs = sum(self.pair(a, b) for a, b in combinations(members, 2))
        filler_sizes = sorted(sizes[x] for x in self.fillers)[:count]
        cross = sorted(
            (sum(self.pair(a, x) for a in members) for x in self.fillers), reverse=True
        )[:count]
        filler_pairs = sorted(
            (self.pair(x, y) for x, y in combinations(self.fillers, 2)), reverse=True
        )[:count * (count - 1) // 2]
        combined_i, combined_p = incidence + sum(filler_sizes), pairs + sum(cross) + sum(filler_pairs)
        terms = incidence, pairs, combined_i, combined_p
        if self.audit.terms(members, self.fillers) != terms:
            raise ValueError("Independent moment terms differ")
        floor = max(grouped.moment(incidence, pairs - gap), grouped.moment(combined_i, combined_p - gap))
        other = max(self.audit.floor(incidence, pairs - gap), self.audit.floor(combined_i, combined_p - gap))
        if floor != other:
            raise ValueError("Independent moment floor differs")
        return {"triples": triples, "largest_gap": gap, "terms": terms, "corrected_moment": floor}


def allocation_masks(allocation, count):
    masks = [0] * count
    for bit, group in enumerate(allocation):
        masks[group] |= 1 << bit
    return masks


def offsets_for_group(times, audit_times, groups, tables, designated):
    """Precompute the exact triple correction wherever a group is one cycle."""
    certificates = {}
    floors = {}
    for index, (length, copies, _) in enumerate(groups):
        old = tables[length][copies]
        floors[index] = list(old)
        if copies != 1 or length < 3:
            continue
        model = Offsets(times, audit_times, length, designated)
        for mask, value in enumerate(old):
            if value is None or mask.bit_count() < 3:
                continue
            members = tuple(label for bit, label in enumerate(designated) if mask >> bit & 1)
            row = model.correction(members)
            floors[index][mask] = max(value, row["corrected_moment"])
            certificates[index, mask] = row
    return floors, certificates


def packet(rng, index):
    size = 83
    hold = rng.randrange(size)
    positions = [pos for pos in range(size) if pos != hold]
    rng.shuffle(positions)
    base = list(range(size))
    supports = []
    at = 0
    for length, copies, budget in GROUPS:
        segment = positions[at:at + length * copies]
        support = []
        for copy in range(copies):
            cycle = segment[copy * length:(copy + 1) * length]
            for src, dst in zip(cycle, cycle[1:] + cycle[:1]):
                base[src] = dst
            # A length-2 group at budget 9 has exactly one one-code cycle.
            count = length if copies > 1 and copy < copies - 1 else budget - len(support)
            support.extend(rng.sample(cycle, count))
        supports.append(support)
        at += len(segment)
    initial = list(range(size))
    rng.shuffle(initial)
    support = [pos for group in supports for pos in group]
    lead = rng.choice(support)
    inverse = [base.index(dest) for dest in range(size)]

    def encrypt(source):
        deck = initial.copy()
        output = []
        for selected in source:
            output.append(deck[selected])
            deck[selected], deck[hold] = deck[hold], deck[selected]
            deck = [deck[pos] for pos in inverse]
        return output

    rows, sources = [], []
    for body, length in zip(BODY_NAMES, SUFFIX_LENGTHS):
        source = [lead, *rng.choices(support, k=length)]
        sources.append(source)
        rows.append([body, encrypt(source)])

    first, post = physical_step(initial, lead, base, hold)
    actual_norm = normalize(rows, size)
    replay_hold, audit_times, replay_frames = review.frame(rows, size)
    if first != replay_hold or first != actual_norm["hold"] or actual_norm["frames"] != replay_frames:
        raise ValueError("Plant frame mismatch")
    times = {int(label): set(ticks) for label, ticks in actual_norm["time_sets"].items()}
    if times != audit_times:
        raise ValueError("Plant time sets differ")

    suffix_base = dict(zip(post, (post[base[old]] for old in range(size))))
    group_of = {}
    for i, (length, _, _) in enumerate(GROUPS):
        group_of.update(
            (label, i) for label in times
            if cycle_length(suffix_base, label) == length
        )
    for source, (_, words), (_, frame) in zip(sources, rows, replay_frames):
        deck = initial.copy()
        for selected, word in zip(source, words):
            replay_word, deck = physical_step(deck, selected, base, hold)
            if word != replay_word:
                raise ValueError("Plant independent physical replay failed")
        for t, (source_pos, frame_pos) in enumerate(zip(source[1:], frame)):
            pos = frame_pos
            for _ in range(t):
                pos = suffix_base[pos]
            if pos != post[source_pos]:
                raise ValueError("Normalized plant code-address recurrence failed")

    _, cells, meta = grouped.tables(times, 8)
    designated = meta["designated"]
    allocation = tuple(group_of[label] for label in designated)
    masks = allocation_masks(allocation, len(GROUPS))
    fixed = dict(zip(designated, allocation))
    status = matching(times, GROUPS, fixed, audit_times)
    if status["cut"] is not None:
        raise ValueError("Hall cut rejected a physical plant")

    old_floors, new_floors = [], []
    for i, (length, copies, budget) in enumerate(GROUPS):
        mask = masks[i]
        old_floor = cells[length][copies][mask]
        new_floor = old_floor
        if copies == 1 and mask.bit_count() >= 3:
            members = tuple(label for label in designated if group_of[label] == i)
            row = Offsets(times, audit_times, length, designated).correction(members)
            new_floor = max(old_floor, row["corrected_moment"])
            for triple in row["triples"]:
                if triple["minimum_union"] > budget:
                    raise ValueError("Exhaustive triple replay rejected a physical plant")
        if new_floor > budget:
            raise ValueError("Moment floor rejected a physical plant")
        old_floors.append(old_floor)
        new_floors.append(new_floor)

    return {
        "case": index, "hold_before": hold, "hold_after": first, "observed_labels": sum(map(bool, times.values())),
        "first_event_and_suffix_reencryptions": sum(map(len, sources)), "suffix_recurrences": sum(SUFFIX_LENGTHS),
        "designated": designated, "allocation": allocation, "old_floors": old_floors, "new_floors": new_floors,
    }


def cycle_length(base, label):
    size, current = 1, base[label]
    while current != label:
        size += 1
        current = base[current]
    return size


def eye_inputs():
    raw = json.loads((ROOT / "data/derived/messages.json").read_text(encoding="utf-8"))["messages"]
    rows = [[name, raw[name]["values"]] for name in BODY_NAMES]
    alt = review.csv_rows(ROOT / "data/derived/trigrams.csv", BODY_NAMES)
    if rows != alt or sum(len(words) for _, words in rows) != 922:
        raise ValueError("First-eight readings differ from each other or the declared length")
    body = [[name, words[1:]] for name, words in rows]
    alt_body = [[name, words[1:]] for name, words in alt]
    primary = normalize(body, 83)
    hold, audit_times, frames = review.frame(alt_body, 83)
    if primary["status"] != "APPLICABLE" or primary["hold"] != hold:
        raise ValueError("Unexpected first-card normalization")
    times = {int(label): set(ticks) for label, ticks in primary["time_sets"].items()}
    if times != audit_times or primary["frames"] != frames or primary["suffix_events"] != 906 or not all(times.values()):
        raise ValueError("Independent normalized Eye frames differ")
    return primary, times, audit_times


def eye():
    primary, times, audit_times = eye_inputs()
    base = grouped.evaluate(times)
    designated = base["designated"]
    cells = base["group_tables"]
    path = [(length, copies, budget) for length, copies, _, budget in base["group_path"]]
    if tuple(path) != GROUPS or base["grouped_bound"] != 25 or base["individual_bound"] != 24:
        raise ValueError("The prior minimizing trace did not reproduce")
    unrestricted = matching(times, GROUPS, {}, audit_times)
    floors, certificates = offsets_for_group(times, audit_times, GROUPS, cells, designated)
    rows = []
    for allocation in product(range(len(GROUPS)), repeat=len(designated)):
        masks = allocation_masks(allocation, len(GROUPS))
        old = [cells[length][copies][mask] for (length, copies, _), mask in zip(GROUPS, masks)]
        if any(value is None or value > budget for value, (_, _, budget) in zip(old, GROUPS)):
            continue
        fixed = dict(zip(designated, allocation))
        hall = matching(times, GROUPS, fixed, audit_times)
        new = [floors[i][mask] for i, mask in enumerate(masks)]
        offsets = [
            {"group": i, **certificates[i, mask]} for i, mask in enumerate(masks) if (i, mask) in certificates
        ]
        rows.append({
            "allocation": allocation, "masks": masks, "old_floors": old, "new_floors": new, "matching": hall,
            "offsets": offsets, "moment_cut_groups": [i for i, value in enumerate(new) if value > GROUPS[i][2]],
        })
    selected = {
        "hold": primary["hold"], "suffix_lengths": primary["suffix_lengths"], "suffix_events": primary["suffix_events"],
        "observed_frame_labels": primary["observed_frame_labels"], "time_sets_sha256": primary["time_sets_sha256"],
        "time_sets": primary["time_sets"],
    }
    return {
        "normalization": selected, "grouped_bound": base["grouped_bound"], "individual_bound": base["individual_bound"],
        "prior_minimizer_rebuilt": base["group_path"], "designated": designated, "groups": GROUPS,
        "menu": len(GROUPS) ** len(designated), "unrestricted_matching": unrestricted, "allocations": rows,
        "hall_survivors": sum(row["matching"]["cut"] is None for row in rows),
        "moment_survivors": sum(not row["moment_cut_groups"] for row in rows),
        "joint_survivors": sum(row["matching"]["cut"] is None and not row["moment_cut_groups"] for row in rows),
    }


def main():
    from tiny import controls

    resource.setrlimit(resource.RLIMIT_CPU, (CPU_CAP, CPU_CAP))
    start_cpu, start_wall = time.process_time(), time.monotonic()
    files = [Path(__file__), Path(review.__file__), Path(grouped.__file__), Path(__file__).with_name("tiny.py")]
    write("primary_started", {"utc": stamp(), "process_cpu_cap_seconds": CPU_CAP, "seed": SEED,
                              "sha256": {file.name: hashlib.sha256(file.read_bytes()).hexdigest() for file in files}})
    tiny = controls()
    rng = random.Random(SEED)
    plants = [packet(rng, i) for i in range(8)]
    write("controls", {"utc": stamp(), "tiny": tiny, "plants": plants, "cpu_seconds": time.process_time() - start_cpu})
    result = eye()
    result.update(utc=stamp(), cpu_seconds=time.process_time() - start_cpu, wall_seconds=time.monotonic() - start_wall)
    write("primary", result)
    print(json.dumps({key: value for key, value in result.items() if key not in {"normalization", "allocations"}}))
    print("compatible designated allocations", len(result["allocations"]))


if __name__ == "__main__":
    # Let the tiny controls import these functions without loading a second module instance.
    sys.modules["screen"] = sys.modules[__name__]
    main()

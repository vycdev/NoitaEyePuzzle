"""Test width-30 support under one independently allowed clock discontinuity."""

import json
import random
import resource
import sys
import time
from functools import lru_cache
from itertools import product

from screen import (
    ARMS, NOTE, PERIODS, SCALES, WIDTH, constrained_shuffle, digest, generic_gap,
    no_double, read_inputs, utc, write_receipt,
)
from replay import all_starts

SEED = 20262373180


def room_from_gaps(prime, width):
    """Return a scale-mask function using the cyclic gap formula."""
    all_scales = (1 << (prime - 1)) - 1
    pair_masks = [
        sum(1 << (scale - 1) for scale in range(1, prime)
            if min(scale * diff % prime, -scale * diff % prime) < width)
        for diff in range(prime)
    ]

    @lru_cache(maxsize=60000)
    def many(values):
        possible = all_scales
        for value in values[1:]:
            possible &= pair_masks[value]
        admitted = 0
        while possible:
            bit = possible & -possible
            possible ^= bit
            scale = bit.bit_length()
            if generic_gap(((scale * value) % prime for value in values), prime) <= width:
                admitted |= bit
        return admitted

    def mask(values):
        unique = sorted(set(values))
        if len(unique) < 2:
            return all_scales
        if len(unique) == 2:
            return pair_masks[unique[1] - unique[0]]
        return many(tuple(value - unique[0] for value in unique))

    return mask


def room_from_starts(prime, width):
    """Return a scale-mask function by intersecting sets of legal starts."""
    full = (1 << prime) - 1
    all_scales = (1 << (prime - 1)) - 1
    masks = tuple(sum(1 << start for start in range(prime)
                      if (label - start) % prime < width) for label in range(prime))
    scaled_masks = tuple(tuple(masks[(scale * label) % prime] for label in range(prime))
                         for scale in range(1, prime))

    @lru_cache(maxsize=60000)
    def check(relative):
        allowed = 0
        for index, row in enumerate(scaled_masks):
            starts = full
            for value in relative:
                starts &= row[value]
                if not starts:
                    break
            if starts:
                allowed |= 1 << index
        return allowed

    def mask(values):
        unique = sorted(set(values))
        if len(unique) < 2:
            return all_scales
        return check(tuple(value - unique[0] for value in unique))

    return mask


def rolling_masks(body, period, jump, mask):
    """Emit feasible-scale masks for all internal cuts, in increasing order."""
    groups = [set(range((phase - jump) % period, len(body), period))
              for phase in range(period)]
    size = 1 << (period - 1).bit_length()
    tree = [mask(())] * (2 * size)
    for phase, group in enumerate(groups):
        tree[size + phase] = mask(body[index] for index in group)
    for node in range(size - 1, 0, -1):
        tree[node] = tree[2 * node] & tree[2 * node + 1]

    def update(phase):
        node = size + phase
        tree[node] = mask(body[index] for index in groups[phase])
        while node > 1:
            node //= 2
            changed = tree[2 * node] & tree[2 * node + 1]
            if tree[node] == changed:
                break
            tree[node] = changed

    if jump == 0:
        yield tree[1]
        return

    for index in range(len(body) - 1):
        before, after = (index + jump) % period, index % period
        groups[before].remove(index)
        groups[after].add(index)
        update(before)
        update(after)
        yield tree[1]


def swept_masks(body, period, jump, mask):
    """Independently mark the cut intervals excluded by each phase."""
    all_scales = mask(())
    if jump == 0:
        feasible = all_scales
        for phase in range(period):
            feasible &= mask(body[phase::period])
        return [feasible]

    length = len(body)
    rejected = [0] * length
    for phase in range(period):
        prefix = range(phase, length, period)
        suffix = range((phase - jump) % period, length, period)
        active = set(suffix)
        events = sorted([(index + 1, index, True) for index in prefix]
                        + [(index + 1, index, False) for index in suffix]
                        + [(length + 1, -1, False)])
        last_cut = 1
        for cut, index, enters in events:
            if cut > last_cut:
                bad = all_scales ^ mask(body[position] for position in active)
                if bad:
                    for current in range(last_cut, min(cut, length)):
                        rejected[current] |= bad
            if cut >= length:
                break
            if enters:
                active.add(index)
            else:
                active.remove(index)
            last_cut = cut
    return [all_scales ^ bad for bad in rejected[1:]]


def direct_masks(body, period, jump, prime, width):
    cuts = (len(body),) if jump == 0 else range(1, len(body))
    for cut in cuts:
        groups = [set() for _ in range(period)]
        for position, value in enumerate(body):
            phase = (position + (jump if position >= cut else 0)) % period
            groups[phase].add(value)
        yield sum(1 << (scale - 1) for scale in range(1, prime)
                  if all(all_starts([(scale * value) % prime for value in group], width, prime)
                         for group in groups))


def tiny_controls():
    sizes = {3: 6, 5: 4, 7: 3}
    comparisons = 0
    for prime, max_length in sizes.items():
        for width in range(1, min(3, prime) + 1):
            gap_mask = room_from_gaps(prime, width)
            start_mask = room_from_starts(prime, width)
            for length in range(2, max_length + 1):
                for body in product(range(prime), repeat=length):
                    for period in range(2, min(3, length) + 1):
                        for jump in range(period):
                            direct = list(direct_masks(body, period, jump, prime, width))
                            assert list(rolling_masks(body, period, jump, gap_mask)) == direct
                            assert swept_masks(body, period, jump, start_mask) == direct
                            comparisons += len(direct) * (prime - 1)
    return comparisons


def population(mask):
    return bin(mask).count("1")


def body_menu(body, period, gaps, starts=None):
    counts, unions = [0, 0, 0], [0, 0, 0]
    for jump in range(period):
        masks = list(rolling_masks(body, period, jump, gaps))
        if starts is not None:
            reference = swept_masks(body, period, jump, starts)
            assert masks == reference, (len(body), period, jump)
        group = 0 if jump == 0 else 1 if jump in (1, period - 1) else 2
        for mask in masks:
            if mask:
                counts[group] += population(mask)
                unions[group] |= mask
    counts[1] += counts[0]
    counts[2] += counts[1]
    unions[1] |= unions[0]
    unions[2] |= unions[1]
    return counts, unions


def packet_menu(bodies, gaps, starts=None):
    rows = []
    for period in PERIODS:
        settings = [body_menu(body, period, gaps, starts) for body in bodies]
        common = [(1 << 82) - 1] * 3
        for _, masks in settings:
            common = [a & b for a, b in zip(common, masks)]
        rows.append({"period": period,
                     "settings_per_body": [counts for counts, _ in settings],
                     "scales_per_body": [[population(mask) for mask in masks]
                                         for _, masks in settings],
                     "common_scales": list(map(population, common))})
    return rows


def plant(lengths, period, jump, seed):
    rng = random.Random(seed)
    bodies, true_clocks = [], []
    for length in lengths:
        cut = rng.randrange(length // 4, 3 * length // 4)
        scale = rng.choice(SCALES)
        inverse = pow(scale, -1, 83)
        key = [66 * scale % 83] + [rng.randrange(83) for _ in range(period - 1)]
        body = [66]
        plain = [0]
        for position in range(1, length):
            phase = (position + (jump if position >= cut else 0)) % period
            values = [value for value in range(WIDTH)
                      if (inverse * (value + key[phase])) % 83 != body[-1]]
            value = rng.choice(values)
            plain.append(value)
            body.append((inverse * (value + key[phase])) % 83)
        assert no_double(body) and all(0 <= value < 30 for value in plain)
        assert plain == [(scale * value - key[(i + (jump if i >= cut else 0)) % period]) % 83
                         for i, value in enumerate(body)]
        bodies.append(body)
        true_clocks.append((cut, scale))
    return bodies, true_clocks


def plant_checks(lengths, rng, gaps, starts):
    controls = []
    for period in (65, 73, 82):
        for jump in (1, period - 1, period // 2):
            seed = rng.getrandbits(64)
            bodies, clocks = plant(lengths, period, jump, seed)
            for trim in ARMS.values():
                for body, (cut, scale) in zip(bodies, clocks):
                    direct = swept_masks(body[trim:], period, jump, starts)
                    fast = list(rolling_masks(body[trim:], period, jump, gaps))
                    assert direct == fast and direct[cut - trim - 1] & (1 << (scale - 1))
            controls.append({"period": period, "jump": jump, "seed": seed})
    return controls


def prefix_shuffle(bodies, prefix, seed):
    rng = random.Random(seed)
    for proposal in range(1, 101):
        draw = rng.getrandbits(64)
        tails, attempts = constrained_shuffle([body[prefix:] for body in bodies], draw)
        if all(body[prefix - 1] != tail[0] for body, tail in zip(bodies, tails)):
            return [body[:prefix] + tail for body, tail in zip(bodies, tails)], {
                "proposal": proposal, "draw": draw, "body_attempts": attempts,
            }
    raise RuntimeError(f"No valid shuffle for prefix {prefix}, seed {seed}")


def main():
    # Bound this process alone, including synthetic validation and the independent replay.
    _, hard = resource.getrlimit(resource.RLIMIT_CPU)
    resource.setrlimit(resource.RLIMIT_CPU, (900, hard))
    start, clock = utc(), time.perf_counter()
    note = NOTE.read_text()
    protocol = note.split("### Follow-up — one discontinuity", 1)[1]
    protocol = protocol.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0]
    rng = random.Random(SEED)
    gaps, starts = room_from_gaps(83, 30), room_from_starts(83, 30)
    checks = tiny_controls()
    print(f"Tiny comparisons: {checks}", flush=True)
    bodies, physical, _, provenance = read_inputs()
    controls = plant_checks(list(map(len, bodies)), rng, gaps, starts)
    nulls = []
    for prefix in (1, 24):
        for case in range(3):
            seed = rng.getrandbits(64)
            packet, proposal = prefix_shuffle(bodies, prefix, seed)
            nulls.append({"prefix": prefix, "case": case, "seed": seed, **proposal, "frames": {
                framing: packet_menu([body[trim:] for body in packet], gaps,
                                     starts if case == 0 else None)
                for framing, trim in ARMS.items()
            }})
            print(f"Finished prefix {prefix} matched control {case}", flush=True)
    assert bodies == physical
    frames = {}
    for framing, trim in ARMS.items():
        frames[framing] = packet_menu([body[trim:] for body in physical], gaps, starts)
        print(f"Finished clock verification for {framing}", flush=True)
    end = utc()
    receipt = {"start_utc": start, "end_utc": end, "seed": SEED, "inputs": provenance,
               "python": sys.version.split()[0], "protocol_sha256": digest(protocol.strip().encode()),
               "wall_seconds": round(time.perf_counter() - clock, 3),
               "cpu_seconds": round(time.process_time(), 3),
               "tiny_literal_comparisons": checks, "plants": controls, "nulls": nulls, "eye": frames}
    print(f"Receipt bytes: {write_receipt('clock.json', receipt)}")


if __name__ == "__main__":
    main()

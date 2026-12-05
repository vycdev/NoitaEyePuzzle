"""Exact shared-ordinal support relaxations for the last two shear coordinates."""

import json
import random
import time
from collections import defaultdict
from functools import lru_cache
from itertools import product

from scripts.work.W337.support import PALETTES
from scripts.work.W337.trial import PROSE
from scripts.work.W360 import model, oracle, trial

Q = model.SIZE
LAYOUTS = tuple(model.Setting(law, reset, 0)
                for law, reset in product(("coupled", "late"), ("body", "row-pair")))
PALETTE_RANKS = {width: tuple(i for i, char in enumerate(model.ALPHABET) if char in chars)
                 for width, chars in PALETTES.items()}
ALL = (1 << Q) - 1
SEED = model.SEED * 100 + 4
ARMS = ("p2", "p1-p2", "p2+tails", "p1-p2+tails")


def bit_indices(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


@lru_cache(maxsize=None)
def domain(base, slope, palette, q):
    """Coefficients x satisfying base - slope*x in palette modulo q."""
    if not slope:
        return (1 << q) - 1 if base in palette else 0
    inverse = pow(slope, -1, q)
    return sum(1 << ((base - rank) * inverse % q) for rank in palette)


def groups(raw, row_ids, setting, chart_index):
    panels, invariant = [], []
    for z, rows in zip(raw, row_ids):
        rank = tuple(chart_index[glyph] for glyph in z[2:])
        grouped, fixed = defaultdict(list), []
        ordinal = 0
        for indices, coeff in model.blocks(rows, setting):
            if (indices[0] == 0 or rows[indices[0]] != rows[indices[0] - 1]
                    and setting.reset == "row-pair"):
                ordinal = 0
            values = tuple(rank[i] for i in indices)
            if len(values) == 3:
                grouped[ordinal].append(values)
            else:
                fixed.append(values[-1])
            if coeff is not None:
                ordinal += 1
        panels.append(dict(grouped))
        invariant.append(tuple(fixed))
    return panels, invariant


def physical_groups(raw, atlas, setting, chart_index):
    panels, invariant = [], []
    for z, (_, geometry) in zip(raw, atlas):
        groups_from_rows, fixed = defaultdict(list), []
        for indices, _, ordinal in oracle.layout(geometry, setting):
            block = tuple(chart_index[z[i]] for i in indices)
            if len(block) == 3:
                groups_from_rows[ordinal].append(block)
            else:
                fixed.append(block[-1])
        panels.append(dict(groups_from_rows))
        invariant.append(tuple(fixed))
    return panels, invariant


def ordinal_masks(triples, palette, q):
    e_domain = (1 << q) - 1
    for z0, _, z2 in triples:
        e_domain &= domain(z2, z0, palette, q)
    both = 0
    for e in bit_indices(e_domain):
        d_domain = (1 << q) - 1
        for z0, z1, z2 in triples:
            d_domain &= domain(z1, (z2 - e * z0) % q, palette, q)
            if not d_domain:
                break
        both |= d_domain << (e * q)
    return e_domain, both


def panel_masks(panels, palette, q):
    full = ((1 << q) - 1, (1 << (q * q)) - 1)
    clocks = range(1 + max((clock for panel in panels for clock in panel), default=-1))
    by_panel = [
        tuple(ordinal_masks(panel[clock], palette, q) if clock in panel else full for clock in clocks)
        for panel in panels
    ]
    return by_panel, full


@lru_cache(maxsize=None)
def all_subsets(mask):
    """A bit at numeric subset number marks that subset as present."""
    result = 1
    sub = mask
    while sub:
        result |= 1 << sub
        sub = (sub - 1) & mask
    return result


def with_tails(first, both, invariant, palette):
    eligible = sum(1 << i for i, row in enumerate(invariant) if all(rank in palette for rank in row))
    tails = all_subsets(eligible)
    return first, both, first & tails, both & tails


def feasible_masks(panels, invariant, palette, q):
    per_panel, full = panel_masks(panels, palette, q)
    count = len(panels)
    first, both = (1 << (1 << count)) - 1, (1 << (1 << count)) - 1
    for groups_at_clock in zip(*per_panel):
        first_at_clock, both_at_clock = 1, 1
        intersections = [full]
        for subset in range(1, 1 << count):
            lsb = subset & -subset
            left, right = intersections[subset ^ lsb]
            first_panel, both_panel = groups_at_clock[lsb.bit_length() - 1]
            current = (left & first_panel, right & both_panel)
            intersections.append(current)
            if current[0]:
                first_at_clock |= 1 << subset
            if current[1]:
                both_at_clock |= 1 << subset
        first &= first_at_clock
        both &= both_at_clock
        if first == 1:
            break
    return with_tails(first, both, invariant, palette)


def exhaustive_masks(panels, invariant, palette, q):
    """Direct active-panel enumeration, with no affine inverse or saved coefficient."""
    accepted = set(palette)
    count = len(panels)
    first, both = (1 << (1 << count)) - 1, (1 << (1 << count)) - 1
    clocks = sorted(set(clock for panel in panels for clock in panel))
    for clock in clocks:
        active = [panel.get(clock, ()) for panel in panels]
        first_at_clock, both_at_clock = 1, 1
        for e in range(q):
            active_e, cands = 0, []
            for i, triples in enumerate(active):
                trailing = [(z1, (z2 - e * z0) % q) for z0, z1, z2 in triples]
                if all(p2 in accepted for _, p2 in trailing):
                    active_e |= 1 << i
                    cands.append((1 << i, trailing))
            if not active_e:
                continue
            first_at_clock |= all_subsets(active_e)
            if all_subsets(active_e) & ~both_at_clock:
                for d in range(q):
                    compatible = sum(mask for mask, trailing in cands
                                     if all((z1 - d * p2) % q in accepted
                                            for z1, p2 in trailing))
                    both_at_clock |= all_subsets(compatible)
                    if both_at_clock & all_subsets(active_e) == all_subsets(active_e):
                        break
        first &= first_at_clock
        both &= both_at_clock
        if first == 1:
            break

    # Take the tail check by traversing subsets, rather than a panel mask.
    tail_viable = 0
    for subset in range(1 << count):
        if all(all(rank in accepted for rank in invariant[i]) for i in bit_indices(subset)):
            tail_viable |= 1 << subset
    return first, both, first & tail_viable, both & tail_viable


def summary(present):
    sizes = [bin(indices).count("1") for indices in bit_indices(present)]
    return {"largest_compatible_subset": max(sizes), "pairs": sizes.count(2),
            "single_panels": sizes.count(1)}


def census(raw, atlas, row_ids, chart_index, independent=False):
    results = {}
    for layout in LAYOUTS:
        panels, invariant = groups(raw, row_ids, layout, chart_index)
        if independent:
            other = physical_groups(raw, atlas, layout, chart_index)
            assert (panels, invariant) == other
        for width, palette in PALETTE_RANKS.items():
            present = feasible_masks(panels, invariant, palette, Q)
            if independent:
                assert present == exhaustive_masks(*other, palette, Q)
            results[f"{layout.law}/{layout.reset}/{width}"] = {
                name: summary(mask) for name, mask in zip(ARMS, present)
            }
    return results


def tiny_checks(rng):
    for _ in range(128):
        q = 7
        palette = tuple(sorted(rng.sample(range(q), rng.randrange(1, q + 1))))
        n = rng.randrange(1, 6)
        panels = [{i: [tuple(rng.randrange(q) for _ in range(3)) for _ in range(rng.randrange(4))]
                   for i in range(rng.randrange(1, 5))} for _ in range(n)]
        tails = [tuple(rng.randrange(q) for _ in range(rng.randrange(3))) for _ in range(n)]
        assert feasible_masks(panels, tails, palette, q) == exhaustive_masks(panels, tails, palette, q)
    palette = (0, 1, 2)
    for excluded in (3, 5):
        # z0=0 leaves p2 stuck outside the palette.
        assert ordinal_masks([(0, 0, excluded)], palette, 7) == (0, 0)
        # p2 is always 0, so no change of d can admit the middle cell.
        assert ordinal_masks([(0, excluded, 0)], palette, 7) == (127, 0)
    panels = ({0: [(1, 0, 0)]}, {0: [(1, 0, 1)]})
    first, both, *_ = feasible_masks(panels, ((), ()), (0,), 7)
    assert first == both == 0b111  # Empty set and both singletons; no pair.


def custom_plain(body, geometry, layout, chart, schedule, frame):
    output = [frame, 66]
    for indices, _, ordinal in oracle.layout(geometry, layout):
        key = None if ordinal is None else schedule[ordinal]
        matrix, offset = oracle.forward_matrix(len(indices), key, False)
        p = tuple(body[i - 2] for i in indices)
        z = oracle.transform(p, matrix, offset)
        assert oracle.transform(z, matrix, offset, decrypt=True) == p
        output.extend(chart[i] for i in z)
    return tuple(output)


def qualification(atlas, row_ids, chart, chart_index):
    rng = random.Random(SEED)
    tiny_checks(rng)
    rank = {char: i for i, char in enumerate(model.ALPHABET)}
    banks = tuple(" ".join(PROSE[parity::2]) for parity in range(2))
    draws = []
    for setting in LAYOUTS:
        for _ in range(2):
            schedule = tuple(tuple(rng.randrange(Q) for _ in range(3)) for t in range(100))
            result, attempts = [], []
            for i, (ids, panel) in enumerate(zip(row_ids, atlas)):
                bank = banks[i % 2]
                for draw in range(1, 257):
                    start = rng.randrange(len(bank) - len(ids) + 1)
                    body = tuple(rank[c] for c in bank[start:start + len(ids)])
                    assert set(body) <= set(PALETTE_RANKS[38])
                    z = custom_plain(body, panel[1], setting, chart, schedule, 123)
                    if trial.no_doubles(z[1:]):
                        assert oracle.physical_values(oracle.draw_rows(z, panel)) == z
                        result.append(z)
                        attempts.append(draw)
                        break
                else:
                    raise RuntimeError(f"No-double plant enrollment capped: {setting.label}, {i}")
            supports = groups(result, row_ids, setting, chart_index)
            assert supports == physical_groups(result, atlas, setting, chart_index)
            for palette in PALETTE_RANKS.values():
                found = feasible_masks(*supports, palette, Q)
                assert found == exhaustive_masks(*supports, palette, Q)
                assert all(mask >> 511 & 1 for mask in found)
            draws.append(attempts)
    return draws


def main():
    before = time.monotonic()
    cpu = time.process_time()
    raw, atlas, chart, row_ids, _ = trial.eye_input()
    chart_index = {glyph: rank for rank, glyph in enumerate(chart)}
    attempts = qualification(atlas, row_ids, chart, chart_index)
    real = census(raw, atlas, row_ids, chart_index, independent=True)
    controls = {}
    for arm, filename in (("euler", "literal_outputs.json"), ("histogram", "histogram_outputs.json")):
        saved = json.loads((model.GENERATED / filename).read_text(encoding="utf-8"))
        entries = saved["controls"] if arm == "euler" else saved
        controls[arm] = []
        for i, entry in enumerate(entries):
            null = tuple(map(tuple, entry["raw"]))
            trial.verify_control(raw, null, arm)
            controls[arm].append(census(null, atlas, row_ids, chart_index, independent=i == 0))
            if time.process_time() - cpu > 900:
                raise TimeoutError("Projection CPU cap")
    receipt = {"menu": 48, "plant_seed": SEED, "plant_draws": attempts, "tiny_checks": 128,
               "forced_zero_rank_faults": 4, "pair_only_failure": 1,
               "eye": real, "nulls": controls, "seconds": time.monotonic() - before,
               "cpu_seconds": time.process_time() - cpu}
    trial.write_json(model.RESULTS / "projection.json", receipt)
    print(receipt["seconds"])


if __name__ == "__main__":
    main()

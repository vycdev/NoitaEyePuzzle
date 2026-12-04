"""Diagnose rare-control false calls by exhausting the fixed tail randomizations."""

from collections import defaultdict
from fractions import Fraction
from itertools import product
import json
import random
import time

from inputs import HERE, NOTE, OUT, digest, make_runs, read_inputs, utc, write
from rare import PAIR, inject, physical_windows, qualifying_keys
from replay import from_runs
from scan import NAMES


SHORT = (1 << 9) - 1


def profile(runs):
    return {key: sum(1 << gap for gap in {w[-1] for w in rows})
            for key, rows in physical_windows(from_runs(runs)).items()}


def linked(a, b):
    united = a | b
    return bool(a and b and united & ~SHORT and united & (united - 1))


def regenerate(case, runs):
    rng = random.Random(f"W310|rare-control|{case}")
    seeds = []
    for run in runs:
        word = [rng.randrange(79)]
        while len(word) < len(run.word):
            draw = rng.randrange(78)
            word.append(draw if draw < word[-1] else draw + 1)
        seeds.append(run._replace(word=tuple(word)))
    menu = defaultdict(list)
    for i, row in enumerate(runs):
        for left in range(len(row.word)):
            for right in range(left + 3, len(row.word) - 1):
                gap = right - left - 2
                menu[gap > 8].append((i, left, gap))
    first = i, left, _ = rng.choice(menu[True])
    second = j, right, _ = rng.choice([member for member in menu[False] if runs[member[0]].panel != runs[i].panel])
    heads = ((i, left), (j, right))
    ready = inject(seeds, [(PAIR[0], site) for site in heads])
    panels = [runs[h].panel for h, _ in heads]
    pools = []
    for (row_index, head_at), panel in zip(heads, panels):
        pool = [(idx, at) for idx, run in enumerate(runs) if run.panel == panel
                for at in range(len(run.word) - 1) if row_index != idx or abs(at - head_at) >= 2]
        pools.append(pool)
    selected = [rng.randrange(len(pool)) for pool in pools]
    sampled = inject(ready, [(PAIR[1], pool[k]) for k, pool in zip(selected, pools)])
    return ready, panels, [first[-1], second[-1]], pools, selected, sampled


def exact_fixture(ready, panels, pools):
    fixed = [profile([run for run in ready if run.panel == p]) for p in range(len(NAMES)) if p not in panels]
    constant_call = any(linked(mask, two.get(key, 0)) for i, one in enumerate(fixed) for two in fixed[i + 1:]
                        for key, mask in one.items())
    options = [[profile([run for run in inject(ready, [(PAIR[1], location)]) if run.panel == panel])
                for location in pool] for panel, pool in zip(panels, pools)]
    with_fixed = [[any(linked(mask, other.get(key, 0)) for other in fixed for key, mask in variant.items())
                   for variant in group] for group in options]
    key_groups = [set().union(*(set(variant) for variant in menu)) for menu in options]
    common = key_groups[0] & key_groups[1]
    common_keys_by_mask = [[{p: picked[p] for p in common if p in picked} for picked in variants]
                           for variants in options]
    full_calls, reserved_calls = set(), set()
    for i, j in product(range(len(options[0])), range(len(options[1]))):
        a, b = common_keys_by_mask[0][i], common_keys_by_mask[1][j]
        if linked(a.get(PAIR, 0), b.get(PAIR, 0)):
            reserved_calls.add((i, j))
        if constant_call or with_fixed[0][i] or with_fixed[1][j] or any(linked(mask, b.get(key, 0))
                                                                      for key, mask in a.items()):
            full_calls.add((i, j))
    assert reserved_calls <= full_calls
    return full_calls, reserved_calls


def poisson_binomial(probabilities):
    distribution = [Fraction(1)]
    for p in probabilities:
        distribution = [(distribution[k] * (1 - p) if k < len(distribution) else 0)
                        + (distribution[k-1] * p if k > 0 else 0) for k in range(len(distribution) + 1)]
    assert sum(distribution) == 1
    return distribution


def main():
    began, cpu = utc(), time.process_time()
    bodies, masks, _, _, _, _, pins = read_inputs()
    runs = make_runs(bodies, masks)
    baseline = json.loads((OUT / "rare.json").read_bytes())
    assert pins == baseline["inputs"]
    rows = []
    for original in baseline["controls"]["cases"]:
        index = original["case"]
        ready, panels, gaps, pools, sample, packet = regenerate(index, runs)
        assert [NAMES[p] for p in panels] == original["panels"] and gaps == original["gaps"]
        sampled_keys = qualifying_keys(physical_windows(from_runs(packet)))
        assert bool(sampled_keys) == original["false_call"]
        full, reserved = exact_fixture(ready, panels, pools)
        assert (tuple(sample) in full) == bool(sampled_keys)
        assert (tuple(sample) in reserved) == (PAIR in sampled_keys)
        rows.append(dict(case=index, all_placements=len(pools[0]) * len(pools[1]), all_false_calls=len(full),
                         reserved_pair_calls=len(reserved), both_roles_sampled=sample, sampled_pairs=sampled_keys))
    overall = [Fraction(r["all_false_calls"], r["all_placements"]) for r in rows]
    reserved = [Fraction(r["reserved_pair_calls"], r["all_placements"]) for r in rows]
    distribution = poisson_binomial(overall)
    protocol = NOTE.read_bytes().split(b"Calibration diagnosis fixed ")[1].split(b"\n## Limits\n")[0].strip()
    result = dict(started_utc=began, ended_utc=utc(), cpu_seconds=time.process_time() - cpu, inputs=pins,
                  code_sha256=digest((HERE / "rare_calibration.py").read_bytes()), protocol_sha256=digest(protocol),
                  fixtures=rows, total_assignments=sum(row["all_placements"] for row in rows),
                  mean_false_rate=float(sum(overall) / len(overall)),
                  mean_reserved_pair_rate=float(sum(reserved) / len(reserved)),
                  probability_at_least_three=float(sum(distribution[3:])),
                  observed_cases=[row["case"] for row in rows if row["sampled_pairs"]],
                  observed_reserved_cases=[row["case"] for row in rows if PAIR in row["sampled_pairs"]])
    write(OUT / "rare_calibration.json", result)
    print({k: v for k, v in result.items() if not k.endswith(("sha256", "utc")) and k not in ("fixtures", "inputs")})


if __name__ == "__main__":
    main()

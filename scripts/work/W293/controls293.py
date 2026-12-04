"""Exhaustive placements and adversarial certificate and origin controls."""

from itertools import combinations
import random
import struct
import time

from engine import Demands, U64, run_anchor
from framing import BULK
from controls import exhaustive_members, exhaustive_menu
from qualification import saturated_fixture
from tiny_gap import MENU, TICKS

SEED = "W293|exhaustive-7-3|0"
LENGTHS = (7, 3)


def exhaustive_control(engine, ticks, deadline):
    demand = dict(enumerate(ticks))
    widths = exhaustive_menu(ticks, LENGTHS)
    path = BULK / "qualification_cover.bin"
    counts = {"thresholds": 0, "positive": 0, "negative": 0, "fixed_memberships": 0}
    for length, groups, caps in zip(LENGTHS, widths, ((0, 5, 6, 7), (0, 1, 2, 3)), strict=True):
        model = Demands(demand, length)
        for cap in caps:
            for anchor in range(len(ticks) - length + 1):
                expected = any(groups[tuple(sorted((model.labels[anchor], *rest)))] <= cap
                               for rest in combinations(model.labels[anchor + 1:], length - 1))
                for mode in (0, 1):
                    result = run_anchor(engine, {"fixture": model}, mode, anchor, cap, path, deadline)
                    status = "MARGINAL_WITNESS" if expected else "EXHAUSTED"
                    if result["status"] != status:
                        raise ValueError("Anchor qualification differs from exhaustive origins")
                    counts["thresholds"] += 1
                    counts["positive" if expected else "negative"] += 1

    coupled = []
    observed = {}
    for caps in MENU:
        cases = exhaustive_members(ticks, LENGTHS, caps, widths)
        joint = 0
        for groups, conflicts in cases.items():
            results = []
            for group, cap, length, minima in zip(groups, caps, LENGTHS, widths, strict=True):
                key = (group, length, cap)
                if key not in observed:
                    model = Demands(demand, length, group)
                    expected = minima[group] <= cap
                    status = "MARGINAL_WITNESS" if expected else "EXHAUSTED"
                    for mode in (0, 1):
                        row = run_anchor(engine, {"fixture": model}, mode, 0, cap, path, deadline)
                        if row["status"] != status:
                            raise ValueError("Fixed membership differs from exhaustive origins")
                        counts["fixed_memberships"] += 1
                    observed[key] = expected
                results.append(observed[key])
            if results != [item is None for item in conflicts]:
                raise ValueError("Coupled control changes the exact 7/3 truth")
            joint += all(results)
        coupled.append({"ceilings": caps, "memberships": len(cases), "feasible": joint})
    counts["coupled"] = coupled
    counts["canonical_failures_5_2_6_2_7_2"] = [
        exhaustive_members(ticks, LENGTHS, caps, widths)[(tuple(range(7)), (7, 8, 9))]
        for caps in ((5, 2), (6, 2), (7, 2))
    ]
    return counts


def corruption_controls(engine, deadline):
    for length in LENGTHS:
        model = Demands(dict.fromkeys(range(length), {0}), length)
        for cap, status in ((length - 1, "EXHAUSTED"), (length, "MARGINAL_WITNESS")):
            for mode in (0, 1):
                path = BULK / f"singleton_{length}_{cap}_{mode}.bin"
                if run_anchor(engine, {"fixture": model}, mode, 0, cap, path, deadline)["status"] != status:
                    raise ValueError("Singleton saturation or Hall deficiency control failed")
    model = Demands(dict.fromkeys(range(7), {0}), 7)
    raw = (BULK / "singleton_7_6_0.bin").read_bytes()
    prefix, hall = struct.unpack_from("<QQ", raw)
    if (prefix, hall) != (1, 1):
        raise ValueError("Unexpected first singleton omitted origin")
    mutations = {
        "false_hall": (struct.pack("<QQ", prefix, 2) + raw[16:], -4),
        "missing_last": (raw[:-16], -3),
        "repeated_prefix": (raw[:16] + raw, -3),
        "truncated_record": (raw[:-1], -2),
    }
    for name, (payload, expected) in mutations.items():
        path = BULK / f"corrupt_{name}.bin"
        path.write_bytes(payload)
        output = (U64 * 3)()
        status = engine.check(*model.params(0, 6, 0), 0, 0,
                              deadline - time.process_time(), output, bytes(path))
        if status != expected:
            raise ValueError(f"Corrupt certificate obtained {status} for {name}")
    return {"singleton_thresholds": 8, "mutations_rejected": sorted(mutations)}


def qualify(engine):
    deadline = time.process_time() + 60
    rng = random.Random(SEED)
    fresh = [set(rng.sample(range(7), rng.randint(1, 3))) for _ in range(10)]
    canonical = exhaustive_control(engine, TICKS, deadline)
    if canonical["canonical_failures_5_2_6_2_7_2"] != [[0, None], [6, None], [None, None]]:
        raise ValueError("Canonical 7/3 control lost its projection gap")
    return {
        "canonical": canonical,
        "fresh": exhaustive_control(engine, fresh, deadline),
        "fresh_seed": SEED,
        "corruption": corruption_controls(engine, deadline),
        "physical": saturated_fixture(),
    }

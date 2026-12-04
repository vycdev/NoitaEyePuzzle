"""Mechanism audit for short equality lags under injective ranks and the +i clock."""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
import gzip
from itertools import combinations, permutations, product
import json
from math import sqrt
import random
from statistics import mean
from time import perf_counter

import clock_control as clock
import replay
import screen

MODULUS = 83
DRAWS = 1024


def scaled_joint(one, two, q):
    """Joint event numerator with denominator (q-1)(q-2)(q-3)."""
    a, b, d = one
    c, e, k = two
    if (a, b) == (c, e):
        return int(d == k) * (q - 2) * (q - 3)
    if (a, b) == (e, c):
        return int((d + k) % q == 0) * (q - 2) * (q - 3)
    shared = {a, b} & {c, e}
    if shared:
        center = next(iter(shared))
        left = d if center == b else -d
        right = k if center == e else -k
        return int((left - right) % q != 0) * (q - 3)
    forbidden = {0, d, -k % q, (d - k) % q}
    return q - len(forbidden)


def finite_check():
    q = 5
    images = list(permutations(range(q), 4))
    equations = [(a, b, d) for a, b in permutations(range(4), 2) for d in range(1, q)]
    truth = {eq: {j for j, r in enumerate(images) if (r[eq[0]] - r[eq[1]]) % q == eq[2]}
             for eq in equations}
    verified = 0
    denominator = (q - 1) * (q - 2) * (q - 3)
    for a, b in product(equations, repeat=2):
        numerator = len(truth[a] & truth[b])
        assert numerator * denominator == scaled_joint(a, b, q) * len(images)
        verified += 1
    return {"toy_modulus": q, "injective_images": len(images), "equation_pairs": verified}


@dataclass
class BodyPlan:
    slots: tuple
    protected: tuple
    length: int
    rank_count: int
    forbidden: tuple
    transitions: tuple
    lags: tuple
    weighted_arcs: tuple


def plan_for(raw, layout):
    image = {}
    locations = {}
    for i in layout.free:
        label = (raw[i] - i) % MODULUS
        locations[i] = image.setdefault(label, len(image))
    protected = dict(layout.protected)
    disallowed = [set() for _ in image]
    transitions = set()
    for i, index in locations.items():
        neighbors = (i - 1, i + 1)
        for neighbor in neighbors:
            if neighbor in protected:
                disallowed[index].add((protected[neighbor] - i) % MODULUS)
        if i + 1 in locations and index != locations[i + 1]:
            transitions.add((index, locations[i + 1]))
    lags = tuple(Counter((locations[i], locations[i + lag], lag) for i in starts
                         if locations[i] != locations[i + lag])
                 for lag, starts in zip(screen.LAGS, layout.lag_starts))
    by_arc = defaultdict(dict)
    for counts in lags:
        for (a, b, d), count in counts.items():
            by_arc[a, b][d] = count
    return BodyPlan(tuple(locations.items()), layout.protected, len(raw), len(image),
                    tuple((j, banned) for j, banned in enumerate(disallowed) if banned),
                    tuple(sorted(transitions)), lags, tuple((a, b, events) for (a, b), events in by_arc.items()))


def unconditional(plans):
    q = MODULUS
    scale = (q - 1) * (q - 2) * (q - 3)
    mean_total = [0.0] * 7
    covariance = [[0.0] * 7 for _ in range(7)]
    for body in plans:
        means = [sum(counts.values()) / (q - 1) for counts in body.lags]
        for j, one in enumerate(body.lags):
            mean_total[j] += means[j]
            for k in range(j, 7):
                two = body.lags[k]
                numerator = sum(n * m * scaled_joint(a, b, q)
                                for a, n in one.items() for b, m in two.items())
                moment = numerator / scale - means[j] * means[k]
                covariance[j][k] += moment
                if k != j:
                    covariance[k][j] += moment
    return {"mean": mean_total, "covariance": covariance,
            "sd": [sqrt(covariance[j][j]) for j in range(7)]}


def legal_image(plan, rng):
    for attempt in range(1, screen.CAP + 1):
        image = rng.sample(screen.GLYPHS, plan.rank_count)
        if any(image[rank] in forbidden for rank, forbidden in plan.forbidden):
            continue
        if any((image[a] - image[b]) % MODULUS == 1 for a, b in plan.transitions):
            continue
        return image, attempt
    return None, screen.CAP


def counts_for(plans, images):
    totals = [0] * 7
    for plan, image in zip(plans, images):
        for a, b, steps in plan.weighted_arcs:
            lag = (image[a] - image[b]) % MODULUS
            n = steps.get(lag)
            if n:
                totals[lag - 2] += n
    return totals


def conditional(plans, layouts, rng):
    support = frozenset(g for body in plans for _, g in body.protected)
    sums, squared = [0] * 7, [0] * 7
    accepted = attempted = frame_checks = 0
    for draw in range(DRAWS):
        for proposal in range(screen.CAP):
            images = []
            for plan in plans:
                image, attempt = legal_image(plan, rng)
                attempted += attempt
                if image is None:
                    return {"completed": accepted, "status": "body_cap", "attempts": attempted}
                images.append(image)
            coverage = set(support)
            for plan, image in zip(plans, images):
                coverage.update((image[rank] + i) % MODULUS for i, rank in plan.slots)
            if coverage == screen.GLYPH_SET:
                break
        else:
            return {"completed": accepted, "status": "product_cap", "attempts": attempted}
        counts = counts_for(plans, images)
        if draw in (0, 511, DRAWS - 1):
            rendered = []
            for plan, image in zip(plans, images):
                row = [0] * plan.length
                for i, value in plan.protected:
                    row[i] = value
                for i, rank in plan.slots:
                    row[i] = (image[rank] + i) % MODULUS
                rendered.append(bytes(row))
            assert screen.legal(rendered)
            independent = [
                sum(row[a] == row[b] for row, layout in zip(rendered, layouts)
                    for a, b in combinations(layout.free, 2) if b - a == lag)
                for lag in screen.LAGS
            ]
            assert counts == independent
            frame_checks += 1
        for j, value in enumerate(counts):
            sums[j] += value
            squared[j] += value ** 2
        accepted += 1
    means = [n / accepted for n in sums]
    return {"status": "ok", "completed": accepted, "attempts": attempted, "mean": means,
            "sd": [sqrt((sq - n * n / accepted) / (accepted - 1)) for n, sq in zip(sums, squared)],
            "physical_replays": frame_checks}


def literal_inheritance(packet, layouts):
    counts = {width: Counter() for width in range(3, 11)}
    for raw, rank, layout in zip(packet, clock.inverse(packet), layouts):
        free = set(layout.free)
        for width, summary in counts.items():
            groups = defaultdict(list)
            for start in layout.free:
                if all(i in free for i in range(start, start + width)):
                    groups[rank[start:start + width]].append(start)
            for group in groups.values():
                for a, b in combinations(group, 2):
                    if b - a < width:
                        continue
                    one, two = raw[a:a + width], raw[b:b + width]
                    assert [((x + b - a) % MODULUS) for x in one] == list(two)
                    assert (one == two) == ((b - a) % MODULUS == 0)
                    assert replay.shape(one) == replay.shape(two)
                    summary["source_literal_pairs"] += 1
                    summary["raw_literal_pairs"] += one == two
                    summary["raw_nonliteral_with_repeat"] += one != two and len(set(one)) < width
    return counts


def main():
    start = screen.utc()
    tick = perf_counter()
    toy = finite_check()
    clock_receipt = json.loads((screen.RESULT / "clock.json").read_text())
    spec = clock_receipt["bulk"]
    encoded = (screen.ROOT / spec["path"]).read_bytes()
    assert replay.checksum(encoded) == {key: spec[key] for key in ("bytes", "sha256")}
    cohort = json.loads(gzip.decompress(encoded))
    layouts = screen.make_layout(screen.read_canonical())
    receipt = {"started_utc": start, "finite_control": toy, "editions": {}}
    for language, data in cohort.items():
        records = []
        inherit = {width: Counter() for width in range(3, 11)}
        for index, row in enumerate(data[24:], start=24):
            assert row["status"] == "ok" and row["id"] == index
            plant = [bytes(body) for body in row["edited"]]
            for width, count in literal_inheritance(plant, layouts).items():
                inherit[width].update(count)
            readout = {"id": index}
            for arm in ("edited", "before"):
                packet = [bytes(body) for body in row[arm]]
                plans = [plan_for(body, layout) for body, layout in zip(packet, layouts)]
                rng = random.Random(f"W206:moments:{language}:{index}:{arm}")
                readout[arm] = {"unconditional": unconditional(plans), "conditional": conditional(plans, layouts, rng)}
            records.append(readout)
        summaries = {}
        for regime in ("unconditional", "conditional"):
            complete = [row for row in records if all(row[arm][regime].get("status", "ok") == "ok"
                                                     for arm in ("edited", "before"))]
            summary = {"complete_pairs": len(complete)}
            if complete:
                shift = [mean(row["edited"][regime]["mean"][j] - row["before"][regime]["mean"][j] for row in complete)
                         for j in range(7)]
                widths = [mean(row["edited"][regime]["sd"][j] for row in complete) for j in range(7)]
                summary.update(mean_edited_minus_rank_shuffle=shift, mean_edited_sd=widths)
            summaries[regime] = summary
        receipt["editions"][language] = {"paired_summaries": summaries, "source_repeats": inherit, "rows": records}
    receipt["runtime_seconds"] = perf_counter() - tick
    receipt["ended_utc"] = screen.utc()
    screen.save_json(screen.RESULT / "moments.json", receipt)
    print(json.dumps({language: {k: v for k, v in data.items() if k != "rows"}
                      for language, data in receipt["editions"].items()}, indent=2))


if __name__ == "__main__":
    main()

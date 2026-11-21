"""Seal certificate votes before grading their full synthetic move rows."""
from collections import Counter, defaultdict
from random import Random

from ds1484_packets import replay
from ra1538_inputs import EN0, MISSES, OUT, P3, WORK
from sc1409_replay_io import parse, pin, read, verify, write

SEEDS = {EN0: 153801, P3: 153802}
DRAWS = 200


def agreement(pool):
    total = len(pool)
    assert total
    counts = Counter()
    backends = defaultdict(set)
    for record in pool:
        for letter, row in enumerate(record["witness"]["T"]):
            pair = (letter, tuple(row))
            counts[pair] += 1
            backends[pair].add(record["backend"])
    variants = [
        dict(letter=letter, row=row, occurrences=counts[letter, row],
             solvers=sorted(backends[letter, row]),
             agreed=4 * counts[letter, row] >= 3 * total and len(backends[letter, row]) >= 3)
        for letter, row in sorted(counts)
    ]
    pins = [(v["letter"], v["row"]) for v in variants if v["agreed"]]
    assert len({letter for letter, _ in pins}) == len(pins)
    return dict(certificates=total, solvers=Counter(row["backend"] for row in pool),
                pins=pins, variants=variants)


def fraction(numerator, denominator):
    return dict(true=numerator, observed=denominator,
                fraction=numerator / denominator if denominator else None)


def evaluate(label, votes, spec):
    truth = read(verify(spec["answer"])["path"])
    case = parse(verify(spec["packet"])["path"])
    assert len(replay(case.packet(), truth)) == 1027
    bands = defaultdict(list)
    agreed, other = [], []
    for variant in votes["variants"]:
        true = variant["row"] == truth["T"][variant["letter"]]
        (agreed if variant["agreed"] else other).append(true)
        count = variant["occurrences"]
        total = votes["certificates"]
        band = min(3, 4 * count // total)
        bands[band, len(variant["solvers"])].append(true)

    n = len(agreed)
    rng = Random(SEEDS[label])
    draws = [sum(rng.sample(other, n)) for _ in range(DRAWS)] if n else []
    p95 = sorted(draws)[189] if draws else None
    control = dict(seed=SEEDS[label], draws=DRAWS, sample_size=n, true_count_histogram=Counter(draws),
                   mean=sum(draws) / (n * DRAWS) if draws else None,
                   p95_true=p95, p95_fraction=p95 / n if draws else None,
                   maximum_fraction=max(draws) / n if draws else None)
    return dict(certificates=votes["certificates"], solvers=votes["solvers"],
                agreed=fraction(sum(agreed), n), non_agreed=fraction(sum(other), len(other)),
                by_support=[dict(vote_band=["0–<25%", "25–<50%", "50–<75%", "75–100%"][band],
                                 solver_count=solvers, **fraction(sum(flags), len(flags)))
                            for (band, solvers), flags in sorted(bands.items())],
                control=control)


def calibrate(controller, deadline, plan):
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    specs = read(WORK / "manifest.json")
    ballots = {label: agreement(read(WORK / "archive" / f"{label}_validated.json")) for label in MISSES}
    seal = OUT / "AGREEMENT_SEAL.json"
    write(seal, dict(status="SEALED", utc=controller.utc(), plan=plan, cases=ballots))
    receipt = pin(seal)
    ballots = read(verify(receipt)["path"])["cases"]

    grades = {label: evaluate(label, ballots[label], specs[label]) for label in MISSES}
    en0 = grades[EN0]
    checks = dict(at_least_six=en0["agreed"]["observed"] >= 6,
                  at_least_90_percent=10 * en0["agreed"]["true"] >= 9 * en0["agreed"]["observed"]
                  and en0["agreed"]["observed"] > 0,
                  strictly_above_random_p95=en0["control"]["p95_true"] is not None and
                  en0["agreed"]["true"] > en0["control"]["p95_true"])
    power = all(checks.values())
    assert controller.awake() < deadline
    controller.checkpoint("STAGE1", status="POWER_GATE_PASS" if power else "POWER_GATE_FAIL",
                          agreement_seal=receipt, cases=grades, power_checks=checks, proceed=power)
    return power

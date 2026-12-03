"""Exhaust period-17/34 motif charts and verify a two-registration discriminator."""

from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

from replay import primitive
from primary import LABELS, MODULUS, OUT, PERIODS, Donors, file_hash, keys, seed, utc, word, write


ROOT_SEED = "W186|period-probes-v1"
WIDTHS = (6, 7)
PROBES = ((0, 17), (171, 188))


def chart_key(period, first, second):
    key = list(range(period))
    for i in range(7):
        key[(second + i) % period] = key[(first + i) % period]
    return key


def chart_menu(period):
    charts = []
    for first, second in combinations(range(period), 2):
        if not 8 <= second - first <= period - 8:
            continue
        key = chart_key(period, first, second)
        assert primitive(key) == period
        width_support = {}
        for width in WIDTHS:
            allowed = {(i, i) for i in range(period)}
            for offset in range(8 - width):
                a, b = (first + offset) % period, (second + offset) % period
                allowed.update({(a, b), (b, a)})
            words = [word(key, start, width) for start in range(period)]
            reference = {(a, b) for a, b in product(range(period), repeat=2) if words[a] == words[b]}
            assert allowed == reference
            width_support[width] = allowed
        charts.append(((first, second), width_support))
    assert len(charts) == {17: 17, 34: 323}[period]
    return charts


def supports(chart, period, a, b, width):
    return (a % period, b % period) in chart[1][width]


def exact_probe_census(menu):
    row_outcomes = {period: {} for period in PERIODS}
    for width in WIDTHS:
        for a, b in product(range(34), repeat=2):
            for period, charts in menu.items():
                row_outcomes[period][width, a, b] = frozenset(
                    supports(chart, period, a, b, width) for chart in charts
                )
    one_probe_separators = [query for query in row_outcomes[17]
                            if row_outcomes[17][query].isdisjoint(row_outcomes[34][query])]
    patterns = {}
    for period, charts in menu.items():
        classes = Counter()
        for chart in charts:
            key = chart_key(period, *chart[0])
            support = tuple(supports(chart, period, a, b, 7) for a, b in PROBES)
            replay = tuple(word(key, a, 7) == word(key, b, 7) for a, b in PROBES)
            assert support == replay
            assert (17 if all(support) else 34) == period
            classes["".join(str(int(bit)) for bit in support)] += 1
        patterns[period] = dict(classes)
    assert not one_probe_separators
    return {"one_probe_menu": len(row_outcomes[17]), "one_probe_separators": one_probe_separators,
            "two_probe_charts_by_pattern": patterns}


def compare_primary(menu):
    plans = json.loads((OUT / "plan.json").read_text())["cases"]
    cases = json.loads((OUT / "primary.json").read_text())["cases"]
    by_case = []
    for plan, case in zip(plans, cases):
        assert (plan["period"], plan["index"]) == (case["period"], case["index"])
        answers = {}
        for label in LABELS:
            observed = case["arms"][label]["observed"]
            delay = int(label == "receiver_plus_one")
            fits = {period: [] for period in PERIODS}
            for period, charts in menu.items():
                for chart in charts:
                    prediction = [supports(chart, period, a, b + delay, width)
                                  for a, b, width, _ in plan["sites"]]
                    if prediction == observed:
                        fits[period].append(chart[0])
            answers[label] = fits
            if label != "block_permutation":
                assert tuple(sorted(plan["block_starts"])) in fits[plan["period"]]
        by_case.append({"period": plan["period"], "index": plan["index"], "fits": answers})
    return by_case


def unused_donors():
    pool = Donors(ROOT_SEED)
    excluded = set()
    plans = json.loads((OUT / "plan.json").read_text())["cases"]
    primary = json.loads((OUT / "primary.json").read_text())["cases"]
    boundaries = json.loads((OUT / "boundaries.json").read_text())
    latent = json.loads((OUT / "latent.json").read_text())["cases"]

    def exclude(sources, widths):
        for (runo, window, start), width in zip(sources, widths):
            excluded.add((runo, window))
            pool.literals.add(pool.runes[runo][start:start + width])

    for plan, case in zip(plans, primary):
        exclude(case["sources"], [site[2] for site in plan["sites"]])
    for case in boundaries["boundary_cases"]:
        exclude(case["sources"], [9] * len(case["sources"]))
    for case in boundaries["compensation_cases"]:
        exclude(case["sources"], [case["width"]] * 2)
    for case in latent:
        exclude(case["sources"], [7] * len(case["sources"]))
    pool.unused = (item for item in pool.windows if item not in excluded)
    return pool


def fresh_probe(period, index, sources):
    if period == 17:
        _, key, _ = keys(period, index, ROOT_SEED)
    else:
        chart = chart_key(period, index % 2, 17 + index % 2)
        distinct = sorted(set(chart))
        rng = seed(ROOT_SEED, "key", period, index)
        relabel = dict(zip(distinct, rng.sample(range(MODULUS), len(distinct))))
        key = [relabel[phase] for phase in chart]
    assert primitive(key) == period
    predicted = [word(key, a, 7) == word(key, b, 7) for a, b in PROBES]
    rng = seed(ROOT_SEED, "filler", period, index)
    plaintext = [rng.randrange(MODULUS) for _ in range(340)]
    source_rng = seed(ROOT_SEED, "sources", period, index)
    donors = [sources.draw(source_rng, 7) for _ in PROBES]
    for (a, b), (_, donor) in zip(PROBES, donors):
        plaintext[a:a + 7] = plaintext[b:b + 7] = donor
    ciphertext = [(rank + key[t % period]) % MODULUS for t, rank in enumerate(plaintext)]
    observed = [ciphertext[a:a + 7] == ciphertext[b:b + 7] for a, b in PROBES]
    assert observed == predicted
    assert (17 if all(observed) else 34) == period
    deltas = []
    for a, b in PROBES:
        difference = [(ciphertext[b + i] - ciphertext[a + i]) % MODULUS for i in range(7)]
        reference = [(y - x) % MODULUS for x, y in zip(word(key, a, 7), word(key, b, 7))]
        assert difference == reference
        deltas.append(difference)
    return {"period": period, "index": index, "key": key, "sources": [at for at, _ in donors],
            "observed": observed, "deltas": deltas, "cipher_sha256": sha256(bytes(ciphertext)).hexdigest()}


def main():
    before, clock = utc(), perf_counter()
    menu = {period: chart_menu(period) for period in PERIODS}
    counts = exact_probe_census(menu)
    old_results = compare_primary(menu)
    donors = unused_donors()
    fresh = [fresh_probe(period, i, donors) for period in PERIODS for i in range(16)]
    report = {"start_utc": before, "end_utc": utc(), "seconds": perf_counter() - clock,
              "program_sha256": file_hash(Path(__file__)), "seed_root": ROOT_SEED,
              "probes": PROBES, "census": counts, "primary": old_results, "fresh_probes": fresh}
    write(OUT / "period_probes.json", report)
    print(counts)
    for period in PERIODS:
        for label in LABELS:
            distribution = Counter(tuple(p for p in PERIODS if case["fits"][label][p])
                                   for case in old_results if case["period"] == period)
            chart_counts = {p: sorted({len(case["fits"][label][p]) for case in old_results
                                      if case["period"] == period}) for p in PERIODS}
            print(period, label, dict(distribution), chart_counts)
    print("seconds", report["seconds"])


if __name__ == "__main__":
    main()

"""Synthetic 17/34 transfer benchmark, including a training-only divisor selector."""

from collections import Counter
from hashlib import sha256
from math import fsum, log, prod
from pathlib import Path
import random
from time import perf_counter

from phase import (LABELS, LENGTHS, LOG, SPLIT, TRAIN, TEST, Analysis, at_least, atlas_rows,
                   fold, mask_runs)
from replay import dictionary_predictions, null_replay, physical_mask_audit
from run import ARMS, NOTE, OUT, REFERENCE, PacketNulls, classify, save, utc


def build(true_period, mass, rng, shifted=False):
    labels = rng.sample(range(LABELS), LABELS)
    banks = {period: [tuple(labels[j // period] for j in range(p * LABELS, (p + 1) * LABELS))
                     for p in range(period)] for period in (17, 34)}
    for period, bank in banks.items():
        assert Counter(g for phase in bank for g in phase) == dict.fromkeys(labels, period)
    packet = []
    for i, size in enumerate(LENGTHS):
        body = []
        origin = int(shifted and i >= 6)
        for t in range(size):
            while True:
                preferred = rng.random() < mass
                refined = rng.random() < .60
                period = 34 if refined and true_period == 34 else 17
                selected = rng.choice(banks[period][(t + origin) % period])
                background = rng.randrange(LABELS)
                glyph = selected if preferred else background
                if not body or glyph != body[-1]:
                    body.append(glyph)
                    break
        packet.append(tuple(body))
    return tuple(packet)


def fitted_train(train, q):
    totals = [LABELS] * q
    pooled = [[1] * LABELS for _ in range(q)]
    local = []
    for body in train:
        counts = {}
        phase_counts = [0] * q
        for t, glyph in body:
            p = t % q
            k = p, glyph
            pooled[p][glyph] += 1
            totals[p] += 1
            counts[k] = counts.get(k, 0) + 1
            phase_counts[p] += 1
        local.append((counts, phase_counts))
    loo = 0.0
    for counts, phase_counts in local:
        for (p, glyph), n in counts.items():
            loo += n * (LOG[totals[p] - phase_counts[p]] - LOG[pooled[p][glyph] - n])
    return loo, pooled, totals, local


def cv_odds(fit):
    _, pooled, totals, local = fit
    numerator = denominator = 1
    for counts, phase_counts in local:
        for (p, glyph), n in counts.items():
            numerator *= (pooled[p][glyph] - n) ** n
            denominator *= (totals[p] - phase_counts[p]) ** n
    return numerator, denominator


def holdout_gain(packet, cells, q, phase_fit, blind_fit):
    regions = {"early": [], "late": [], "all": []}
    for i in TEST:
        for t in cells[i]:
            label, p = packet[i][t], t % q
            a = phase_fit[1][p][label] * blind_fit[2][0]
            b = phase_fit[2][p] * blind_fit[1][0][label]
            regions["early" if t < SPLIT else "late"].append((a, b))
            regions["all"].append((a, b))
    odds = {k: (prod(a for a, _ in vals), prod(b for _, b in vals)) for k, vals in regions.items()}
    gain = {k: fsum(log(a / b) for a, b in vals) / len(vals) for k, vals in regions.items()}
    return odds, gain


def measure(analysis, packet):
    baseline = analysis.evaluate(packet)
    p = baseline["nomination"]
    train = [[(t, packet[i][t]) for t in analysis.cells[i]] for i in TRAIN]
    candidates = [q for q in range(1, 2 * p + 1) if 2 * p % q == 0]
    fits = {q: fitted_train(train, q) for q in candidates}
    best = min(fits, key=lambda q: (fits[q][0], q))
    near = [q for q in fits if fits[q][0] <= fits[best][0] + 1e-10]
    if len(near) > 1:
        best, *other = near
        preferred = cv_odds(fits[best])
        for q in other:
            compared = cv_odds(fits[q])
            if not at_least(preferred, compared):
                best, preferred = q, compared
    ratios, gain = holdout_gain(packet, analysis.cells, best, fits[best], fits[1])
    return baseline, {"chosen": best, "candidates": candidates, "cv_loss": {q: fit[0] for q, fit in fits.items()},
                      "ratios": ratios, "gain": gain}


def replay_selector(packet, cells, result):
    independent, exact = {}, {}
    for q in result["candidates"]:
        terms, numbers = [], []
        for omit in TRAIN:
            by_phase = [Counter() for _ in range(q)]
            for i in TRAIN:
                if i != omit:
                    for t in cells[i]:
                        by_phase[t % q][packet[i][t]] += 1
            for t in cells[omit]:
                row = by_phase[t % q]
                n, d = row[packet[omit][t]] + 1, sum(row.values()) + LABELS
                numbers.append((n, d))
                terms.append(log(d / n))
        independent[q] = fsum(terms)
        exact[q] = (prod(n for n, _ in numbers), prod(d for _, d in numbers))
    assert all(abs(result["cv_loss"][q] - value) < 1e-10 for q, value in independent.items())
    q = result["chosen"]
    assert all(at_least(exact[q], exact[p]) and (exact[q][0] * exact[p][1] > exact[p][0] * exact[q][1]
                or q <= p) for p in exact)
    small, large = (dictionary_predictions(packet, cells, p) for p in (1, q))
    assert abs(small[0] - large[0] - result["gain"]["all"]) < 1e-12
    a, b = result["ratios"]["all"]
    assert a * large[1].denominator * small[1].numerator == b * large[1].numerator * small[1].denominator


def compare(packet, analysis, key, verify=False):
    base, alternate = measure(analysis, packet)
    if verify:
        replay_selector(packet, analysis.cells, alternate)
    generator = PacketNulls(packet, analysis.runs)
    references, transfer = {}, {}
    for law in ARMS:
        rng = random.Random(f"{key}|reference|{law}")
        successes, gains = 0, 0
        for _ in range(REFERENCE):
            sample, _ = generator.draw(law, rng)
            a, b = measure(analysis, sample)
            successes += at_least(a["scores"]["test"], base["scores"]["test"])
            gains += at_least(b["ratios"]["all"], alternate["ratios"]["all"])
        references[law] = {"at_least_observed": successes, "simulations": REFERENCE}
        transfer[law] = gains + 1
    positive = sum(alternate["ratios"][k][0] > alternate["ratios"][k][1] for k in ("early", "late"))
    flag = alternate["chosen"] > 1 and max(transfer.values()) <= 20 and positive == 2
    assert all((alternate["gain"][k] > 1e-12) == (a > b)
               for k, (a, b) in alternate["ratios"].items() if abs(alternate["gain"][k]) > 1e-12)
    alternate.pop("ratios")
    return {"base_nomination": base["nomination"], "base_winner": base["fold"]["winner"],
            "base_signal": classify(base, references) == "SIGNAL", "base_tails": references,
            "supplied_fold": fold(packet, analysis.cells, 17), "alternative": alternate,
            "alternative_tail_numerators": transfer, "alternative_positive_sets": positive,
            "alternative_signal": flag}


def summarize(rows):
    summary = []
    keys = sorted({(r["truth"], r["arm"]) for r in rows})
    for truth, arm in keys:
        group = [r for r in rows if r["truth"] == truth and r["arm"] == arm]
        summary.append({"truth": truth, "arm": arm, "packets": len(group),
                        "base_flags": sum(r["base_signal"] for r in group),
                        "base_exact_flag": sum(r["base_signal"] and r["base_winner"] == truth for r in group),
                        "supplied_fold_correct": sum(r["supplied_fold"]["winner"] == truth for r in group),
                        "alt_flags": sum(r["alternative_signal"] for r in group),
                        "alt_exact_flag": sum(r["alternative_signal"] and r["alternative"]["chosen"] == truth
                                              for r in group)})
    return summary


def main():
    start, clock = utc(), perf_counter()
    runs = mask_runs(atlas_rows())
    physical_mask_audit(runs)
    analysis = Analysis(runs)
    rows = []
    for index in range(24):
        for period in (17, 34):
            key = f"W129|observable17|{period}|{index}"
            seeds = key + "|packet"
            strong = build(period, .85, random.Random(seeds))
            weak = build(period, .35, random.Random(seeds))
            shifted = build(period, .85, random.Random(seeds), True)
            assert strong[:6] == shifted[:6]
            shuffled, _ = PacketNulls(strong, runs, ("shuffle",)).draw(
                "shuffle", random.Random(key + "|shuffle"))
            null_replay(strong, shuffled, runs, "shuffle")
            for arm, packet in (("strong", strong), ("weak", weak), ("shifted", shifted), ("shuffle", shuffled)):
                observed = compare(packet, analysis, key + "|" + arm, verify=index == 0)
                rows.append(dict(observed, index=index, truth=period, arm=arm))
            if len(rows) % 16 == 0:
                print(f"observable17: {len(rows)}/192 packets", flush=True)
            if perf_counter() - clock >= 1200:
                break
        else:
            continue
        break
    result = summarize(rows)
    protocol = NOTE.read_text().split("### Follow-up E")[1].split("## Results")[0]
    save(OUT / "observable17.json", {"start_utc": start, "end_utc": utc(),
                                     "elapsed_seconds": perf_counter() - clock,
                                     "protocol_sha256": sha256(protocol.encode()).hexdigest(),
                                     "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
                                     "expected": 192, "completed": len(rows),
                                     "summary": result, "rows": rows})
    print({"completed": len(rows), "summary": result}, flush=True)


if __name__ == "__main__":
    main()

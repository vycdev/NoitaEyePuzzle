"""Follow-up F. Mask the head for rotation ranking and time exact palette enumeration."""

import math
import time
from itertools import combinations

from audit import grouped, independent_census, physical
from clock_search import palette_domains, permitted, phase_masks, ranking, unclock
from protocol import (
    CALIBRATION, DOSE, HALF, MOD, OUT, PALETTES, PREFIX, REACH, SIZE,
    SUBSETS, rng_for, utc, write,
)
from reach import measure, normalized_counts
from sampling import draw_window, encode, load_books, sample_text

LAYOUTS = 24
AUDIT_OFFSETS = {1, 41}
REACH_CUTOFF = 16


def without_head(packet):
    return [[None] * PREFIX + body[PREFIX:] for body in packet]


def layout(books, language, ordinal):
    seed = ("mask-reach", language, ordinal)
    used = []
    rng = rng_for(*seed, "source")
    source = sample_text(books[language], CALIBRATION, used, rng)
    window, head = draw_window(books[language], CALIBRATION, PREFIX, used, rng)
    text = source["text"]
    shared = [list(head) + body[PREFIX:] for body in text]
    phases = tuple(sorted(rng_for(*seed, "phases").sample(range(HALF), DOSE)))
    return source["windows"], window, phases, {"independent": text, "shared_head": shared}


def direct_menu(bounds):
    if bounds is None:
        return set()
    required, permitted_by_delta = bounds
    forced = [phase for phase in range(HALF) if required >> phase & 1]
    left = DOSE - len(forced)
    if left < 0:
        return set()
    results = set()
    for delta in range(1, MOD):
        enabled = permitted_by_delta[delta]
        if required & ~enabled:
            continue
        extra = [phase for phase in range(HALF) if (enabled & ~required) >> phase & 1]
        for choice in combinations(extra, left):
            results.add((delta, tuple(sorted([*forced, *choice]))))
    return results


def audit_ranks(text, true_delta, true_sites, full_rank, clipped_rank):
    second = dict.fromkeys(true_sites, true_delta)
    packet = [encode(body, second) for body in text]
    assert physical(text, second) == packet
    start = time.process_time()
    baseline = unclock(packet)
    bounds = {
        language: phase_masks(palette_domains(baseline, palette))
        for language, palette in PALETTES.items()
    }
    direct = {language: direct_menu(result) for language, result in bounds.items()}
    fast_seconds = time.process_time() - start
    require = (true_delta, true_sites)

    start = time.process_time()
    ordered = ranking(packet)
    exact = next(i for i, (_, d, phases, _) in enumerate(ordered, 1) if (d, phases) == require)
    scanned = {
        language: {(d, phases) for _, d, phases, mask in ordered if permitted(mask, d, result)}
        for language, result in bounds.items()
    }
    ranked_seconds = time.process_time() - start
    assert exact == full_rank and scanned == direct
    del ordered
    ordered_clipped = ranking(without_head(packet))
    exact_clipped = next(i for i, (_, d, phases, _) in enumerate(ordered_clipped, 1)
                         if (d, phases) == require)
    assert exact_clipped == clipped_rank
    oracle = {language: independent_census(grouped(packet), palette)
              for language, palette in PALETTES.items()}
    assert direct == oracle and require in direct["FI"]
    return {
        "offset": true_delta, "true_ranks": [full_rank, clipped_rank],
        "palette_counts": {language: len(keys) for language, keys in direct.items()},
        "direct_seconds": fast_seconds, "ranked_seconds": ranked_seconds,
    }


def main():
    started = utc()
    cpu_start = time.process_time()
    books = load_books()
    records = []
    for language in PALETTES:
        for ordinal in range(1, LAYOUTS + 1):
            windows, head, phases, arms = layout(books, language, ordinal)
            for name, text in arms.items():
                full = normalized_counts(text)
                clipped = normalized_counts(without_head(text))
                rows, auditing = [], []
                for delta in range(1, MOD):
                    rank, correct, overlap, _, _ = measure(full, phases, delta)
                    cut_rank, cut_correct, cut_overlap, _, _ = measure(clipped, phases, delta)
                    rows.append([delta, rank, cut_rank, correct, cut_correct, overlap, cut_overlap])
                    if delta in AUDIT_OFFSETS:
                        auditing.append(audit_ranks(text, delta, phases, rank, cut_rank))
                records.append({
                    "language": language, "ordinal": ordinal, "arm": name, "phase_set": phases,
                    "source_windows": windows, "head_window": head, "values": rows, "audit": auditing,
                })
            print(language, ordinal, "completed both arms", flush=True)

    def totals(arm):
        values = [v for row in records if row["arm"] == arm for v in row["values"]]
        reach = {cap: [sum(v[i] <= cap for v in values) for i in (1, 2)] for cap in REACH}
        return {"packets": len(values), "reach": reach,
                "gain_at_16": reach[REACH_CUTOFF][1] - reach[REACH_CUTOFF][0]}

    independent, shared = totals("independent"), totals("shared_head")
    passed = shared["gain_at_16"] >= math.ceil(shared["packets"] / 10) and (
        independent["gain_at_16"] >= -math.floor(independent["packets"] / 50)
    )
    write(OUT / "masked_reach.json", {
        "started": started, "finished": utc(), "cpu_seconds": time.process_time() - cpu_start,
        "menu": SIZE, "columns": ["offset", "full_rank", "masked_rank", "full_offset_exact",
                                  "masked_offset_exact", "full_overlap", "masked_overlap"],
        "independent": independent, "shared": shared, "qualified": passed, "rows": records,
    })


if __name__ == "__main__":
    main()

"""Follow-up G. Isolate opening diversity with paired, identical-tail packets."""

import math
import signal
import time
from collections import Counter

from check import replay, verify_frame
from clock import OUT, frame, frame_audit, gear, gear_audit, rng_for, sampling, search
from geometry import schedule
from source_capacity import Capped, expire

HEAD = 47
PHASE_SUBSETS = 4
CPU_SECONDS = 900


def select_part(book, length, used, rng, encode, valid, part):
    for attempt in range(1, frame.SOURCE_DRAWS + 1):
        window, plain = sampling.draw_window(book, gear.CALIBRATION, length, used, rng)
        encrypted = encode(plain)
        if valid(encrypted):
            used.append(window)
            return list(plain), encrypted, attempt
    raise sampling.Exhausted(f"{part}: {frame.SOURCE_DRAWS} source proposals")


def sample_pair(book, key, rng):
    adjustment = schedule(max(frame.PAYLOAD), key)
    used = []

    def encrypted(plain, phase=0):
        return [(p + adjustment[t]) % gear.MOD for t, p in enumerate(plain, phase)]

    def clean_head(cipher):
        return frame_audit.no_double([66, *cipher])

    shared, shared_cipher, head_attempts = select_part(
        book, HEAD, used, rng, encrypted, clean_head, "shared head")
    independent, paired = [], []
    independent_cipher, paired_cipher = [], []
    draw_attempts = [head_attempts]
    for name, length in zip(gear.BODIES, frame.PAYLOAD):
        own, own_cipher, draws = select_part(book, HEAD, used, rng, encrypted, clean_head,
                                             f"{name} independent head")
        draw_attempts.append(draws)

        def joins(cipher):
            return (frame_audit.no_double(cipher)
                    and cipher[0] != own_cipher[-1] and cipher[0] != shared_cipher[-1])

        tail, tail_cipher, draws = select_part(book, length - HEAD, used, rng,
                                               lambda text: encrypted(text, HEAD),
                                               joins, f"{name} matched tail")
        draw_attempts.append(draws)
        independent.append(own + tail)
        paired.append(shared + tail)
        independent_cipher.append([66, *own_cipher, *tail_cipher])
        paired_cipher.append([66, *shared_cipher, *tail_cipher])
    for packet, text in ((independent_cipher, independent), (paired_cipher, paired)):
        verify_frame(packet)
        assert replay(text, key) == packet
    assert all(a[HEAD:] == b[HEAD:] for a, b in zip(independent, paired))
    assert all(a[HEAD + 1:] == b[HEAD + 1:] for a, b in zip(independent_cipher, paired_cipher))
    for i, (rune, start, end) in enumerate(used):
        assert all(rune != r or end <= lo or hi <= start for r, lo, hi in used[:i])
    return {"independent": independent_cipher, "shared": paired_cipher}, draw_attempts


def count(bounds):
    if bounds is None:
        return 0
    mandatory, possible = bounds
    required = bin(mandatory).count("1")
    if required > gear.DOSE:
        return 0
    left = gear.DOSE - required
    result = 0
    for allowed in possible[1:]:
        if mandatory & ~allowed:
            continue
        free = bin(allowed & ~mandatory).count("1")
        if free >= left:
            result += math.comb(free, left)
    return result


def census(baseline, palette, prefix):
    return count(search.phase_masks(search.palette_domains([body[:prefix] for body in baseline],
                                                           palette)))


def independent(arithmetic, prefix, key, primary):
    bins = gear_audit.grouped([body[:prefix] for body in arithmetic])
    for language, palette in gear.PALETTES.items():
        literal = gear_audit.independent_census(bins, palette)
        assert len(literal) == primary[language]
        if language == "FI":
            assert (key[0], tuple(key[1])) in literal


def inspect(packet, key, language):
    arithmetic = [body[1:] for body in packet]
    baseline = search.unclock(arithmetic)
    end = max(frame.PAYLOAD)
    cache = {}

    def at(prefix):
        if prefix not in cache:
            cache[prefix] = {language: census(baseline, palette, prefix)
                             for language, palette in gear.PALETTES.items()}
        return cache[prefix]

    head, full = at(HEAD), at(end)
    assert head[language] >= full[language] >= 1
    selected_audit = {HEAD, end}
    minimum = None
    if full["FI"] == 1:
        lo, hi = (0, HEAD) if head["FI"] == 1 else (HEAD, end)
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if at(mid)["FI"] == 1:
                hi = mid
            else:
                lo = mid
        minimum = hi
        selected_audit.update((hi - 1, hi))
    for prefix in sorted(selected_audit):
        independent(arithmetic, prefix, key, at(prefix))
    return {"head": head, "full": full, "minimum_prefix": minimum}


def summarize(rows):
    by_language = {}
    for language in gear.PALETTES:
        passed = [r for r in rows if r["language"] == language and r["status"] == "complete"]
        subset = [r for r in rows if r["language"] == language]
        comparisons = Counter()
        for row in passed:
            first, second = row["independent"], row["shared"]
            shared_unique, independent_unique = second["full"]["FI"] == 1, first["full"]["FI"] == 1
            comparisons["both_unique"] += shared_unique and independent_unique
            comparisons["independent_only_unique"] += independent_unique and not shared_unique
            comparisons["shared_only_unique"] += shared_unique and not independent_unique
            comparisons["neither_unique"] += not shared_unique and not independent_unique
            comparisons["independent_by_47"] += first["head"]["FI"] == 1
            comparisons["shared_by_47"] += second["head"]["FI"] == 1
        gaps = [r["shared"]["minimum_prefix"] - r["independent"]["minimum_prefix"]
                for r in passed if r["independent"]["minimum_prefix"] is not None
                and r["shared"]["minimum_prefix"] is not None]
        by_language[language] = {
            "assigned_in_receipt": len(subset), "complete": len(passed),
            "source_caps": len(subset) - len(passed), "paired_comparison": comparisons,
            "shared_minus_independent_minimum_prefix_range": [min(gaps), max(gaps)] if gaps else None,
            "shared_minus_independent_minimum_prefix_median": sorted(gaps)[len(gaps) // 2]
            if gaps else None,
        }
    return by_language


def main():
    began = gear.utc()
    cpu_start = time.process_time()
    books = gear_audit.independent_books()
    row_count = 2 * PHASE_SUBSETS * (gear.MOD - 1)
    previous = signal.signal(signal.SIGPROF, expire)
    receipts = []
    status = "complete"
    try:
        signal.setitimer(signal.ITIMER_PROF, CPU_SECONDS)
        for language, edition in books.items():
            for sample in range(1, PHASE_SUBSETS + 1):
                prior = rng_for("shared-head", language, sample, "subset")
                phases = sorted(prior.sample(range(gear.HALF), gear.DOSE))
                for delta in range(1, gear.MOD):
                    key = [delta, phases]
                    row = {"language": language, "ordinal": sample, "key": key}
                    try:
                        paired, draws = sample_pair(
                            edition, key, rng_for("shared-head", language, sample, delta, "pair"))
                    except sampling.Exhausted as exc:
                        receipts.append({**row, "status": "source-cap", "error": str(exc)})
                        continue
                    counts = {arm: inspect(packet, key, language)
                              for arm, packet in paired.items()}
                    receipts.append({**row, "status": "complete", "total_proposals": sum(draws),
                                     "max_component_proposals": max(draws), **counts})
                print(language, sample, len(receipts), "settings recorded", flush=True)
    except Capped:
        status = "cpu-cap"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, previous)
    owners = summarize(receipts)
    gear.write(OUT / "shared_head.json", {
        "started": began, "finished": gear.utc(), "cpu_seconds": time.process_time() - cpu_start,
        "cpu_cap": CPU_SECONDS, "status": status, "planned_settings": row_count,
        "completed_settings": len(receipts), "summary": owners, "rows": receipts,
    })


if __name__ == "__main__":
    main()

"""Census of eligible predictor coverage across all six/three panel splits."""

import itertools
import json
import time
from collections import Counter

import replay


def main():
    started = time.monotonic()
    words, _ = replay.physical_words()
    walls = replay.physical_geometry(words)
    rows = replay.observations(words, walls)
    # The successor column is deliberately unused.
    by_body = [Counter() for _ in words]
    sizes = Counter()
    for body, _, predecessor, glyph, _ in rows:
        sizes[body] += 1
        for dim, digit in enumerate(replay.base5(predecessor)):
            by_body[body][glyph, dim, int(digit >= 2)] += 1
    pooled = sum(by_body, Counter())
    counts = []
    for hold in itertools.combinations(range(9), 3):
        test = sum((by_body[body] for body in hold), Counter())
        train = pooled - test
        direct = sum((by_body[body] for body in range(9) if body not in hold), Counter())
        assert direct == train
        eligible = [(g, d) for g in range(83) for d in range(3) if min(train[g, d, 0], train[g, d, 1]) >= 3]
        feasible = sum(sum(min(by_body[b][g, d, 0], by_body[b][g, d, 1]) > 0 for b in hold) >= 2
                       for g, d in eligible)
        # A second calculation counts how many arm-presence bitsets intersect
        # the held group in at least two panels.
        hold_bits = sum(1 << body for body in hold)
        flags = replay_presence(by_body, eligible)
        alt = sum(bin(bits & hold_bits).count("1") >= 2 for bits in flags)
        assert feasible == alt
        counts.append({
            "withheld": [replay.BODY_NAMES[b] for b in hold], "eligible": len(eligible),
            "feasible": feasible, "held_sites": sum(sizes[b] for b in hold),
        })
    primary = counts[-1]
    assert primary["withheld"] == ["E4", "W4", "E5"]
    result = {
        "triples": len(counts), "choices_by_feasible_count": Counter(c["feasible"] for c in counts),
        "held_sites_less_than_primary": sum(c["held_sites"] < primary["held_sites"] for c in counts),
        "held_sites_equal_primary": sum(c["held_sites"] == primary["held_sites"] for c in counts),
        "cases": counts, "seconds": time.monotonic() - started,
    }
    (replay.OUT / "coverage_partitions.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result["choices_by_feasible_count"], result["held_sites_less_than_primary"], result["held_sites_equal_primary"])


def replay_presence(by_body, eligible):
    flags = []
    for glyph, digit in eligible:
        arm0 = sum(1 << i for i, count in enumerate(by_body) if count[glyph, digit, 0])
        arm1 = sum(1 << i for i, count in enumerate(by_body) if count[glyph, digit, 1])
        flags.append(arm0 & arm1)
    return flags


if __name__ == "__main__":
    main()

"""Allocate matched prose shapes by scarcity without examining their metre."""

from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import time

from adaptive import MatchKeys, matches_backward, matches_forward, signature
from dose import POLICIES, fits, used_supports
from metre import PARSERS, syllabify
import replay
import screen
from stretch import arm_decisions, check_whole_arm


def interval_supply(spans):
    """Count maximum disjoint supply by finish time and by a separate interval DP."""
    by_line = defaultdict(list)
    for line, lo, hi in spans:
        by_line[line].append((hi, lo))
    supply = 0
    for intervals in by_line.values():
        intervals.sort()
        ends = [hi for hi, _ in intervals]
        last = -1
        greedy = 0
        dp = [0]
        for i, (hi, lo) in enumerate(intervals):
            if last <= lo:
                greedy += 1
                last = hi
            predecessor = bisect_right(ends, lo, 0, i)
            dp.append(max(dp[-1], 1 + dp[predecessor]))
        assert dp[-1] == greedy
        supply += greedy
    return supply


def coverage_bound(prefixes, supply):
    demand = Counter(profile for shapes in prefixes for profile in shapes)
    block_deficits = []
    for profile, count in demand.items():
        deficit = count - supply[profile]
        if deficit <= 0:
            continue
        multiplicities = sorted((shapes.count(profile) for shapes in prefixes), reverse=True)
        for discarded, freed in enumerate(multiplicities, 1):
            deficit -= freed
            if deficit <= 0:
                block_deficits.append(discarded)
                break
    impossible = sum(any(supply[shape] == 0 for shape in shapes) for shapes in prefixes)
    return len(prefixes) - max([impossible, *block_deficits])


def assignments(prefixes, initial, supply, dose):
    possible = {k for k, shapes in enumerate(prefixes) if all(supply[profile] for profile in shapes)}
    demand = Counter(profile for k in possible for profile in prefixes[k])
    order = sorted((Fraction(supply[profile], demand[profile]), profile, case, slot)
                   for case in possible for slot, profile in enumerate(prefixes[case]))
    slots = defaultdict(dict)
    used = {}
    for _, profile, case, slot in order:
        options = [span for span in initial[profile] if fits(used, *span)]
        if options:
            role = f"dose_priority|{dose}|{case}|{slot}"
            line, lo, hi = screen.rng(role).choice(options)
            assert (line, lo, hi) == options[replay.rng_for(role).randrange(len(options))]
            slots[case][slot] = (line, lo, hi)
            used.setdefault(line, []).append((lo, hi))
    return slots


def main():
    clock = time.monotonic()
    prior = screen.read_json(screen.RESULTS / "dose.json")
    packets = screen.read_json(screen.GENERATED / "dose_packets.json")
    mapping = packets["mapping"]
    profiles = []
    for packet, row in zip(packets["packets"], prior["cases"]):
        verse = screen.restore(packet["verse"], mapping)
        cuts = row["cuts"]["true"]
        positions = screen.positions(verse)
        boundaries = [positions.index(cut) for cut in cuts]
        profiles.append([signature(verse[i:j], syllabify) for i, j in zip(boundaries, boundaries[1:])])
    keys = MatchKeys(profile for shapes in profiles for profile in shapes)
    paragraphs = [para for para in screen.prose_paragraphs() if para.story >= 26]
    raw = {line: words for line, (story, words) in replay.prose_source().items() if story >= 26}
    catalog = matches_forward(paragraphs, {}, keys)
    assert catalog == matches_backward(raw, {}, keys)
    _, reserved = used_supports()
    initial = {profile: [span for span in catalog.get(("prose", profile), ()) if fits(reserved, *span)]
               for profile in keys}
    supply = {profile: interval_supply(options) for profile, options in initial.items()}
    detailed = {}
    summary = {}
    for dose in range(1, 9):
        prefixes = [shapes[:dose] for shapes in profiles]
        bound = coverage_bound(prefixes, supply)
        selected = assignments(prefixes, initial, supply, dose)
        rows = []
        donor_coverage = 0
        counts = {rule: Counter() for rule in PARSERS}
        for case, shapes in enumerate(prefixes):
            match = selected[case]
            if len(match) < dose:
                rows.append(None)
                continue
            donor_coverage += 1
            origins = [match[slot] for slot in range(dose)]
            lines = [raw[line][lo:hi] for line, lo, hi in origins]
            assert [signature(words, replay.phonology) for words in lines] == shapes
            tokens = [word for line in lines for word in line]
            proposed = prior["cases"][case]["cuts"]["true"][:dose + 1]
            scored = arm_decisions(check_whole_arm(tokens, proposed, mapping))
            for rule in PARSERS:
                for policy in POLICIES:
                    counts[rule][policy] += scored[rule][policy]
            rows.append({"origins": origins, "passed": scored})
        assert donor_coverage <= bound
        decisions = {}
        for policy in POLICIES:
            decisions[policy] = donor_coverage >= 112 and all(
                prior["summary"][str(dose)]["passes"][rule][policy]["true"] >= 96
                and counts[rule][policy] <= 10
                and all(n <= 10 for arm, n in prior["summary"][str(dose)]["passes"][rule][policy].items()
                        if arm in ("prose", "shifted"))
                for rule in PARSERS
            )
        detailed[dose] = rows
        summary[dose] = {"coverage": donor_coverage, "coverage_upper_bound": bound,
                         "passes": counts, "qualified": decisions}
    file = screen.GENERATED / "dose_priority_assignments.json"
    screen.write_json(file, detailed)
    value = {"summary": summary, "tested_profiles": len(keys),
             "records": screen.fingerprint(file), "complete_utc": screen.utc(),
             "wall_s": round(time.monotonic() - clock, 6), "code": screen.fingerprint(Path(__file__))}
    screen.write_json(screen.RESULTS / "dose_priority.json", value)
    print(summary)


if __name__ == "__main__":
    main()

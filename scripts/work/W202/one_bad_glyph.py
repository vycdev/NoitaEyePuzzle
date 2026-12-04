"""Replay the strongest one-comparison near misses with a shared fixed rotor."""

from collections import Counter
import json
from random import Random
from time import perf_counter

from screen import HEAD, MOD, PANELS, RESULTS, TAILS, read_eyes
from shared_clocks import close
from shared_cycles import grade
from unknown_cycles import align, encode_panel, supplied_forward


def common_clock_ok(rows, removed_time=None):
    observed = [{time: (glyph, letter) for time, glyph, letter in row} for row in rows]
    clocks = sorted(set(observed[0]) & set(observed[1]) - {removed_time})
    texts = tuple(tuple(body[t][1] for t in clocks) for body in observed)
    glyphs = tuple(tuple(body[t][0] for t in clocks) for body in observed)
    return close(texts, glyphs) is not None


def delete(rows, panel, clock):
    return tuple(tuple(point for point in row if i != panel or point[0] != clock)
                 for i, row in enumerate(rows))


def controls():
    cases = []
    for k in range(24):
        seed = 20261204402 + k
        rng = Random(seed)
        permutation = supplied_forward((MOD,), rng)
        start, issue = k % 2, k // 2 % 2
        source = HEAD + TAILS[issue]
        clocks = range(start, start + len(source))
        first, second = (encode_panel(permutation, clocks, source, rng) for _ in range(2))
        target = HEAD.index("P")
        time, glyph, letter = second[target]
        other = first[target][1]
        flip = other if glyph != other else (other + 1) % MOD
        corrupted = second[:target] + ((time, flip, letter),) + second[target + 1:]
        packet = first, corrupted
        assert not common_clock_ok(packet) and common_clock_ok(packet, time)
        corrected = delete(packet, 1, time)
        assert grade(corrected) == ("compatible", "compatible")
        cases.append({"seed": seed, "start": start, "issue": issue, "discarded_body_cell": time})
    return cases


def main():
    begin = perf_counter()
    synthetic = controls()
    eyes, _ = read_eyes()
    distances = json.loads((RESULTS / "clock_exceptions.json").read_text())["one_or_two_exceptions"]
    cases = []
    totals = Counter()
    for issue_a in range(2):
        for issue_b in range(2):
            for start, label_a, label_b, distance in distances.get(f"issue_{issue_a}{issue_b}", []):
                if distance != 1:
                    continue
                rows = (align(eyes[PANELS.index(label_a)], start, 0, TAILS[issue_a]),
                        align(eyes[PANELS.index(label_b)], start, 0, TAILS[issue_b]))
                assert not common_clock_ok(rows)
                repairs = []
                times = sorted({point[0] for point in rows[0]} & {point[0] for point in rows[1]})
                for t in times:
                    totals["comparison_deletions"] += 1
                    if not common_clock_ok(rows, t):
                        continue
                    totals["comparison_repairs"] += 1
                    for panel in range(2):
                        result = grade(delete(rows, panel, t))
                        repairs.append({"body_cell": t, "raw_index": t + 1, "discarded_panel": panel, "status": result})
                        for label, status in zip(("single", "arbitrary"), result):
                            totals[f"{label}_{status}"] += 1
                assert repairs
                cases.append({"start": start, "issues": [issue_a, issue_b], "panels": [label_a, label_b],
                              "tested_repairs": repairs})
    assert len(cases) == 44
    result = {"synthetic": synthetic, "eye": cases, "counts": totals, "seconds": perf_counter() - begin}
    (RESULTS / "one_bad_glyph.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("counts", "seconds")}))


if __name__ == "__main__":
    main()

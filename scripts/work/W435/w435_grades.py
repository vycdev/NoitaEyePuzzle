"""W415 packet-level grades and finite calibration bounds."""

from collections import Counter

ARMS = ("hist", "euler")
PHASES = (0, 1, 2)


def stats(phases):
    answer = {}
    for arm, size in (("hist", 16), ("euler", 16), ("positive", 8)):
        packets = {}
        for index in range(size):
            ticket = f"{arm}_{index:02}"
            values = [phases[ticket, phase] for phase in PHASES]
            packets[ticket] = ("SAT" if "SAT" in values else
                               "UNSAT" if values == ["UNSAT"] * 3 else "UNKNOWN")
        counts = Counter(packets.values())
        hits, unresolved = counts["SAT"], counts["UNKNOWN"]
        answer[arm] = {"packets": packets, "hits": hits, "misses": counts["UNSAT"],
                       "unknown": unresolved, "finite_bounds": [hits, hits + unresolved],
                       "finite_denominator": size}
        if arm in ARMS:
            answer[arm]["inclusive_tail_numerators"] = [1 + hits, 1 + hits + unresolved]
            answer[arm]["inclusive_tail_denominator"] = size + 1
    return answer


def decision(summary):
    if any(summary[arm]["hits"] >= 2 for arm in ARMS):
        return "contrast defeated"
    if summary["positive"]["hits"] == 8 and all(
        summary[arm]["hits"] + summary[arm]["unknown"] <= 1 for arm in ARMS
    ):
        return "contrast supported"
    return "open"

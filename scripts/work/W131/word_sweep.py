"""Check the affine word proof menu across the complete R/W comparison."""
from collections import Counter

from joint import audit_positive_word_controls, retained_case
from screen import FAMILIES, P, PAIRS, SQUARES, arrow_menu, cpu_seconds, read_eye, save
from word_proofs import inventories, word_certificates


def affine_inventory_oracle():
    seen_types = {family: Counter() for family in FAMILIES}
    for a in range(1, P):
        for b in range(P):
            image = tuple((a * x + b) % P for x in range(P))
            unseen = set(range(P))
            lengths = Counter()
            while unseen:
                start = min(unseen)
                x = start
                length = 0
                while x in unseen:
                    unseen.remove(x)
                    x = image[x]
                    length += 1
                assert x == start
                lengths[length] += 1
            shape = tuple(sorted(lengths.items()))
            seen_types["AGL"][shape] += 1
            if a in SQUARES:
                seen_types["QR"][shape] += 1
    for family in FAMILIES:
        assert set(seen_types[family]) == {tuple(sorted(plan.items())) for plan in inventories(family)}
    return {family: [[shape, count] for shape, count in sorted(table.items())]
            for family, table in seen_types.items()}


def main():
    began = cpu_seconds()
    inventories_replayed = affine_inventory_oracle()
    chart, rows, physical, _ = read_eye()
    checks = audit_positive_word_controls(chart, rows)
    cases = {}
    for pair in PAIRS:
        _, singles = arrow_menu(rows, pair)
        cache = {}

        def test(n):
            if n not in cache:
                _, positioned = retained_case("word_sweep", rows, physical, pair, singles[:n])
                proofs, examined = word_certificates(positioned)
                cache[n] = {"proofs": proofs, "nontrivial_words": examined}
            return cache[n]

        r, w = test(0), test(len(singles))
        thresholds = {}
        for family in FAMILIES:
            if family in w["proofs"] and family not in r["proofs"]:
                lower = 0
                upper = len(singles)
                while upper - lower > 1:
                    n = (upper + lower) // 2
                    if family in test(n)["proofs"]:
                        upper = n
                    else:
                        lower = n
                thresholds[family] = {"first_certified_prefix": upper, "singleton": singles[upper - 1],
                                      "witness": test(upper)["proofs"][family]}
        cases[".".join(map(str, pair))] = {
            "R": r, "W": w, "proof_thresholds": thresholds,
        }
    save("word_sweep", {"cycle_inventories": inventories_replayed, "controls_checked": checks,
                        "cases": cases, "time_cpu_seconds": cpu_seconds() - began})
    print("Word proof families:", {k: (list(x["R"]["proofs"]), list(x["W"]["proofs"]))
                                    for k, x in cases.items()}, flush=True)


if __name__ == "__main__":
    main()

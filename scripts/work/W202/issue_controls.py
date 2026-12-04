"""Exact conditional issue orbits and adversarial continuation controls."""

from collections import Counter
from fractions import Fraction
from itertools import permutations, product
import json
from math import factorial, prod
from time import perf_counter

from screen import ALPHABET, HEAD, MENU, MOD, PANELS, RESULTS, TAILS, maximum, menu_scan, plant


def orbit(text):
    groups = {}
    for letter, count in sorted(Counter(text).items()):
        groups.setdefault((count, letter in HEAD), []).append(letter)
    variants = []
    for images in product(*(permutations(group) for group in groups.values())):
        mapping = {letter: image for group, perm in zip(groups.values(), images) for letter, image in zip(group, perm)}
        variants.append("".join(mapping[letter] for letter in text))
    assert len(variants) == len(set(variants)) == prod(factorial(len(group)) for group in groups.values())
    mask = tuple(letter in HEAD for letter in text)
    pairs = [(i, j) for j in range(len(text)) for i in range(j)]
    for variant in variants:
        assert Counter(variant) == Counter(text)
        assert tuple(letter in HEAD for letter in variant) == mask
        assert all((text[i] == text[j]) == (variant[i] == variant[j]) for i, j in pairs)
    novel_permutations = prod(factorial(len(group)) for (_, known), group in groups.items() if not known)
    return variants, novel_permutations


def negative_controls(bodies, charts, assignments, setting):
    start, step, issue = setting
    source = HEAD + TAILS[issue]
    known = next(j for j in range(len(HEAD), len(source)) if source[j] in HEAD)
    novel = next(j for j in range(len(HEAD), len(source)) if source[j] not in HEAD)
    traces = {}
    for mode in ("forecast", "full_span", "copy"):
        changed = list(bodies)
        parent = next(i for i, group in assignments.items() if group == 0)
        end = start + len(source)
        for i, branch in assignments.items():
            chart = charts[branch]
            row = list(bodies[i])
            if mode == "forecast":
                unused = min(set(ALPHABET) - {chart[letter] for letter in source})
                j = start + known
                row[j] = (unused - step * j) % MOD
            elif mode == "full_span":
                j = start + novel
                row[j] = (chart[HEAD[0]] - step * j) % MOD
            else:
                row[:end] = bodies[parent][:end]
            changed[i] = tuple(row)
        result = menu_scan(tuple(changed), ALPHABET, HEAD, TAILS)[MENU.index(setting)]
        for i in assignments:
            row = result["panels"][PANELS[i]]
            target = "compatible" if mode == "copy" else mode
            assert row["stage"] == target
            assert sum(p[2] != p[3] for p in row["forecasts"]) == (1 if mode == "forecast" else 0)
        assert result["score"] == (1 if mode == "copy" else 0)
        traces[mode] = {"score": result["score"], "stages": result["counts"]}
    return traces


def main():
    begin = perf_counter()
    orbits, novel_counts = zip(*(orbit(tail) for tail in TAILS))
    output = []
    for s, setting in enumerate(MENU):
        for k in range(3):
            seed = 20261203502 + 3 * s + k
            bodies, assignments, charts = plant(setting, k, seed)
            base = menu_scan(bodies, ALPHABET, HEAD, TAILS)
            assert maximum(base) == base[s]["score"] == 2
            counts = []
            for issue, variants in enumerate(orbits):
                exceed = declared = 0
                for variant in variants:
                    tails = list(TAILS)
                    tails[issue] = variant
                    menu = menu_scan(bodies, ALPHABET, HEAD, tails)
                    exceed += maximum([arm for arm in menu if arm["setting"][2] == issue]) >= 2
                    if setting[2] == issue:
                        declared += all(menu[s]["panels"][PANELS[i]]["stage"] == "compatible" for i in assignments)
                if setting[2] == issue:
                    assert declared == novel_counts[issue]
                counts.append(exceed)
            complement = prod(1 - Fraction(exceed, len(variants)) for exceed, variants in zip(counts, orbits))
            tail = 1 - complement
            assert tail <= Fraction(1, 20)
            output.append({"setting": setting, "seed": seed, "exceedances": counts,
                           "joint_tail": str(tail), "controls": negative_controls(bodies, charts, assignments, setting)})
    receipt = {"cases": output, "orbit_sizes": list(map(len, orbits)),
               "designated_expected_survivors": novel_counts, "seconds": perf_counter() - begin}
    (RESULTS / "issue_controls.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({key: receipt[key] for key in ("orbit_sizes", "designated_expected_survivors", "seconds")}))
    print("exact tails:", dict(Counter(case["joint_tail"] for case in output)))


if __name__ == "__main__":
    main()

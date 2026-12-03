"""Look for exact width-preserving omission witnesses in the capped shadow cases."""

import itertools
from collections import Counter
from itertools import accumulate

import prepare
import run
import shadows

GENERATED = prepare.GENERATED
RESULTS = prepare.RESULTS


class BudgetReached(Exception):
    pass


def altered_widths(widths):
    for i, j in itertools.combinations(range(len(widths)), 2):
        if widths[i] != widths[j]:
            changed = list(widths)
            changed[i], changed[j] = changed[j], changed[i]
            yield (i, j), tuple(changed)


def split(raw, widths):
    start = 0
    parts = []
    for width in widths:
        parts.append(raw[start:start + width])
        start += width
    assert start == len(raw)
    return parts


def window_domains(row, widths):
    source = "".join(row["blocks"])
    parts = split(source, widths)
    values = {}
    for glyph, block in zip(row["glyphs"], parts):
        values.setdefault(glyph, set(block)).intersection_update(block)
    return values


def intersect(windows):
    combined = {}
    for state in windows:
        for glyph, values in state.items():
            prior = combined.setdefault(glyph, set(values))
            prior.intersection_update(values)
    return combined


def replay(rows, tweaks, key, quota):
    assert set(key) == {glyph for row in rows for glyph in row["glyphs"]}
    aliases = Counter(key.values())
    assert all(aliases[ch] <= cap for ch, cap in quota.items())
    pools = {char: {g for g, value in key.items() if value == char} for char in quota}
    physical = []
    for i, row in enumerate(rows):
        before = list(map(len, row["blocks"]))
        after = tweaks.get(i, before)
        assert Counter(after) == Counter(before)
        text = "".join(row["blocks"])
        offsets = list(accumulate(after, initial=0))
        blocks = [text[lo:hi] for lo, hi in zip(offsets, offsets[1:])]
        emitted = tuple(key[glyph] for glyph in row["glyphs"])
        output = []
        offsets = []
        for glyph, letter, block in zip(row["glyphs"], emitted, blocks):
            at = next(p for p, ch in enumerate(block) if ch == letter)
            tags = pools[block[at]]
            assert glyph in tags and glyph not in output[-1:]
            output.append(glyph)
            offsets.append(at)
        assert output == row["glyphs"]
        physical.append(dict(widths=list(after), emission_offsets=offsets))
    return physical


def options_for(row):
    widths = tuple(map(len, row["blocks"]))
    by_domain = {}
    total = 0
    local_impossible = 0
    for exchange, new in altered_widths(widths):
        total += 1
        state = window_domains(row, new)
        if any(not letters for letters in state.values()):
            local_impossible += 1
            continue
        name = tuple((g, "".join(sorted(chars))) for g, chars in sorted(state.items()))
        by_domain.setdefault(name, (exchange, new, state))
    expected = len(widths) * (len(widths) - 1) // 2
    expected -= sum(n * (n - 1) // 2 for n in Counter(widths).values())
    assert expected == total
    return list(by_domain.values()), dict(unequal_exchanges=total, single_crib_conflicts=local_impossible,
                                         distinct_nonempty_domains=len(by_domain))


def search(rows, quota, seconds):
    began = run.cpu()
    base = [window_domains(row, tuple(map(len, row["blocks"]))) for row in rows]
    alternatives, inventories = zip(*(options_for(row) for row in rows))
    counts = Counter()

    def charge():
        if run.cpu() - began >= seconds:
            raise BudgetReached

    try:
        for depth in (1, 2):
            for positions in itertools.combinations(range(len(rows)), depth):
                charge()
                conserved = intersect(state for i, state in enumerate(base) if i not in positions)
                if any(not letters for letters in conserved.values()):
                    counts[f"unmoved_conflict_{depth}"] += 1
                    continue
                covers = [
                    [item for item in alternatives[p]
                     if all(letters & conserved.get(g, letters) for g, letters in item[2].items())]
                    for p in positions
                ]
                counts[f"joint_domain_menus_{depth}"] += 1
                counts[f"menus_before_pair_intersections_{depth}"] += product_size(covers)
                for combination in itertools.product(*covers):
                    counts[f"examined_{depth}"] += 1
                    if counts[f"examined_{depth}"] % 64 == 1:
                        charge()
                    chosen = intersect([conserved] + [item[2] for item in combination])
                    if any(not chars for chars in chosen.values()):
                        counts[f"empty_domain_{depth}"] += 1
                        continue
                    decision = shadows.matching(chosen, quota)
                    if decision["status"] == "UNSAT":
                        witness = decision["hall"]
                        letters = {ch for glyph in witness["glyphs"] for ch in chosen[glyph]}
                        assert len(witness["glyphs"]) > sum(quota[ch] for ch in letters)
                        counts[f"hall_conflict_{depth}"] += 1
                        continue
                    tweaks = {i: item[1] for i, item in zip(positions, combination)}
                    key = decision["key"]
                    physical = replay(rows, tweaks, key, quota)
                    return dict(status="SAT", depth=depth, key=key, slots=shadows.needed_slots(key, quota),
                                witnesses=physical, exchanges={i: item[0] for i, item in zip(positions, combination)},
                                inventory=inventories, counts=counts, cpu=run.cpu() - began)
    except BudgetReached:
        return dict(status="CAP", inventory=inventories, counts=counts, cpu=run.cpu() - began)
    return dict(status="EXHAUSTED_EXCHANGE_MENU", inventory=inventories, counts=counts, cpu=run.cpu() - began)


def product_size(menus):
    size = 1
    for menu in menus:
        size *= len(menu)
    return size


def tiny():
    fixed = dict(glyphs=[0, 1], blocks=["B", "A"])
    conflicting = dict(glyphs=[0, 1], blocks=["A", "BA"])
    quota = {"A": 1, "B": 1}
    cases = ([fixed, conflicting], [fixed, conflicting, conflicting])
    for n, rows in enumerate(cases, 1):
        fit = search(rows, quota, 1)
        assert fit["status"] == "SAT" and fit["depth"] == n
        assert fit["key"] == {0: "B", 1: "A"}
    incompatible = dict(glyphs=[0, 1], blocks=["A", "A"])
    fit = search([fixed, incompatible], quota, 1)
    assert fit["status"] == "EXHAUSTED_EXCHANGE_MENU"


def main():
    tiny()
    audit = prepare.read(RESULTS / "shadow.json")["audit"]
    results = {}
    for edition, rows in audit.items():
        private = prepare.read(GENERATED / f"primary_{edition}_answer.json")
        true = {packet["case"]: packet for packet in private["packets"] if packet["arm"] == "units"}
        cases = []
        for row in rows:
            full = row["windows"][-1]
            for label, decision in full["any_cut"].items():
                if decision["status"] != "UNKNOWN":
                    continue
                increment = int(label == "extra")
                quota = dict(zip(prepare.ALPHABET[edition], (c + increment for c in private["capacity"])))
                packet = true[row["case"]]
                result = search(packet["windows"], quota, max(0., 29.5 - row["combined_cpu"]))
                if result["status"] == "SAT":
                    began = run.cpu()
                    values = private["units"]
                    key = [values.index(result["key"][g]) if g in result["key"] else -1
                           for g in range(83)]
                    windows = [dict(glyphs=w["glyphs"], source="".join(w["blocks"]))
                               for w in packet["windows"]]
                    run.key_witness("omission", values, list(quota.values()), windows, key)
                    result["cpu"] += run.cpu() - began
                assert row["combined_cpu"] + result["cpu"] < 30
                cases.append(dict(case=row["case"], quota=label, result=result,
                                  combined_cpu=row["combined_cpu"] + result["cpu"]))
                print(edition, row["case"], label, result["status"], result.get("depth"),
                      round(result["cpu"], 4), flush=True)
        results[edition] = cases
    prepare.write(RESULTS / "repair.json", dict(time=prepare.utc(), tiny_cases=3, results=results))


if __name__ == "__main__":
    main()

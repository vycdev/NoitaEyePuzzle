"""Measure exact chart overlap with same source cribs and original or relaxed alias caps."""

from collections import Counter
from functools import lru_cache

import prepare
import run

GENERATED = prepare.GENERATED
RESULTS = prepare.RESULTS
PREFIXES = (2, 4, 6, 8)


def domains(rows):
    choices = {}
    for row in rows:
        for glyph, unit in zip(row["glyphs"], row["blocks"]):
            prior = choices.setdefault(glyph, tuple(sorted(set(unit))))
            assert prior == tuple(sorted(set(unit)))
    return choices


def matching(choices, quota):
    """Match glyphs to capacity slots or return a verified Hall deficit."""
    assignment = {}
    slots = {letter: [(letter, j) for j in range(cap)] for letter, cap in quota.items()}

    def add(glyph, visited):
        for letter in choices[glyph]:
            for slot in slots[letter]:
                if slot in visited:
                    continue
                visited.add(slot)
                before = assignment.get(slot)
                if before is None or add(before, visited):
                    assignment[slot] = glyph
                    return True
        return False

    for glyph in sorted(choices, key=lambda g: (len(choices[g]), g)):
        add(glyph, set())
    key = {glyph: letter for (letter, _), glyph in assignment.items()}
    assert len(key) == len(assignment)
    if len(key) == len(choices):
        return dict(status="SAT", key=key)

    pending = list(choices.keys() - key.keys())
    reached = set(pending)
    while pending:
        glyph = pending.pop()
        for letter in choices[glyph]:
            for slot in slots[letter]:
                owner = assignment[slot]
                if owner not in reached:
                    pending.append(owner)
                    reached.add(owner)
    letters = {letter for glyph in reached for letter in choices[glyph]}
    capacity = sum(quota[letter] for letter in letters)
    assert len(reached) > capacity
    return dict(status="UNSAT", hall=dict(glyphs=sorted(reached), letters=sorted(letters), capacity=capacity,
                                        deficit=len(reached) - capacity))


def needed_slots(key, alphabet):
    counts = Counter(key.values())
    return sum(max(2, counts[letter]) for letter in alphabet)


def replay_shadow(rows, key, quota):
    assert set(key) == {glyph for row in rows for glyph in row["glyphs"]}
    assert all(value <= quota[ch] for ch, value in Counter(key.values()).items())
    pools = {letter: sorted(glyph for glyph, ch in key.items() if ch == letter) for letter in quota}
    for row in rows:
        glyphs = row["glyphs"]
        positions = [block.index(key[glyph]) for glyph, block in zip(glyphs, row["blocks"])]
        options = [([g for g in pools[block[p]] if i == 0 or g != glyphs[i - 1]], glyph)
                   for i, (block, p, glyph) in enumerate(zip(row["blocks"], positions, glyphs))]
        assert all(glyph in allowed for allowed, glyph in options)
        assert [allowed[allowed.index(glyph)] for allowed, glyph in options] == glyphs
    return needed_slots(key, quota)


def balanced_path(row, key):
    """Check exact width counts under a fixed key without reusing native reachability."""
    widths = Counter(map(len, row["blocks"]))
    source = "".join(row["blocks"])
    pattern = [key[glyph] for glyph in row["glyphs"]]

    @lru_cache(maxsize=None)
    def walk(left):
        i = len(pattern) - sum(left)
        if i == len(pattern):
            return ()
        p = len(source) - sum(width * count for width, count in enumerate(left, 1))
        for width, count in enumerate(left, 1):
            if count == 0 or pattern[i] not in source[p:p + width]:
                continue
            next_counts = list(left)
            next_counts[width - 1] -= 1
            rest = walk(tuple(next_counts))
            if rest is not None:
                return (width,) + rest
        return None

    path = walk(tuple(widths[v] for v in (1, 2, 3)))
    if path:
        assert Counter(path) == widths
        start = 0
        for expected, width in zip(pattern, path):
            assert expected in source[start:start + width]
            start += width
        assert start == len(source)
    return path


def native_witness(rows, units, quota, windows, fit):
    key = fit["key"]
    run.key_witness("omission", units, quota, windows, key)
    decoded = {glyph: units[v] for glyph, v in enumerate(key) if v >= 0}
    balanced = sum(balanced_path(row, decoded) is not None for row in rows)
    return dict(status="SAT", fixed_histograms=balanced, chart_slots=needed_slots(decoded, units[:len(quota)]),
                key=key)


def general(rows, alphabet, units, quota, previous, prior_status, same_cut, remaining):
    if same_cut["status"] == "SAT":
        return dict(status="SAT", method="matching", fixed_histograms=len(rows),
                    chart_slots=same_cut["chart_slots"], key=same_cut["key"])
    if previous.get("status") == "UNSAT":
        return dict(status="UNSAT", method="shorter prefix")
    if prior_status and prior_status["status"] == "UNSAT":
        return dict(status="UNSAT", method="primary proof")
    windows = [dict(glyphs=row["glyphs"], source="".join(row["blocks"])) for row in rows]
    if prior_status and prior_status["status"] == "SAT":
        return dict(native_witness(rows, units, quota, windows, prior_status), method="primary witness")
    seconds = min(1.0, remaining() / 4)
    fit = run.invoke("primary", "feasible", "omission", units, quota, windows, seconds)
    result = fit["results"][0]
    if result["status"] == "SAT":
        return dict(native_witness(rows, units, quota, windows, result), method="new witness",
                    fit_cpu=fit["charged"])
    if result["status"] == "UNSAT":
        independent = run.audit(fit, units, quota, windows, "omission", min(1.0, remaining() / 3))
        status = run.certified(fit, independent, units)["status"]
        return dict(status=status, method="new exact checks", fit_cpu=fit["charged"],
                    audit_cpu=independent["charged"])
    return dict(status="UNKNOWN", method="primary cap", fit_cpu=fit["charged"])


def prior_for(prefix, sealed, graded):
    if prefix == 6:
        decision = sealed["inferred"]["omission"]["status"]
        if decision == "SAT":
            return sealed["primary"]["omission"]["results"][0]
        if decision == "UNSAT":
            return dict(status=decision)
    if prefix == 8:
        decision = graded["detail"]["omission"]
        if decision["status"] == "SAT":
            return decision["primary"]["results"][0]
        if decision["status"] == "UNSAT":
            return dict(status="UNSAT")
    return None


def audit_case(book, target, sealed, graded):
    edition, units, cap = book["edition"], book["units"], book["capacity"]
    alphabet = prepare.ALPHABET[edition]
    began = run.cpu()

    def remaining():
        return max(0., 29.5 - (graded["charged"] + run.cpu() - began))

    conditions = {"base": cap, "extra": [c + 1 for c in cap]}
    if edition == "FI":
        conditions["uniform3"] = [3] * len(cap)
    previous = {label: {} for label in conditions}
    audit = []
    for prefix in PREFIXES:
        rows = target["windows"][:prefix]
        choices = domains(rows)
        same = {}
        flex = {}
        for label, limit in conditions.items():
            quota = dict(zip(alphabet, limit))
            fixed = matching(choices, quota)
            if fixed["status"] == "SAT":
                fixed["chart_slots"] = replay_shadow(rows, fixed["key"], quota)
            same[label] = fixed
            if label == "uniform3":
                continue
            prior = prior_for(prefix, sealed, graded) if label == "base" else None
            flex[label] = general(rows, alphabet, units, limit, previous[label], prior, fixed, remaining)
            previous[label] = flex[label]
        increment = 0
        minimum = same["base"]
        obstruction = None
        while minimum["status"] != "SAT":
            increment += 1
            obstruction = minimum["hall"]
            minimum = matching(choices, dict(zip(alphabet, (c + increment for c in cap))))
        if increment > 0:
            limit = dict(zip(alphabet, (c + increment for c in cap)))
            minimum["chart_slots"] = replay_shadow(rows, minimum["key"], limit)
        audit.append(dict(prefix=prefix, distinct=len(choices), same_cut=same, any_cut=flex,
                          minimal_increment=increment, minimum_witness=minimum, preceding_hall=obstruction))
    charged = run.cpu() - began
    assert graded["charged"] + charged < 30
    return dict(case=target["case"], windows=audit, added_cpu=charged,
                combined_cpu=graded["charged"] + charged)


def main():
    audit = {}
    for edition in prepare.ALPHABET:
        frozen = prepare.read(RESULTS / "seal.json")["sha256"]
        stem = f"primary_{edition}"
        path = GENERATED / f"{stem}_sealed.json"
        assert prepare.sha(path.read_bytes()) == frozen[path.name]
        sealed = prepare.read(path)
        book = prepare.read(GENERATED / f"{stem}_answer.json")
        graded = prepare.read(GENERATED / f"{stem}_graded.json")
        entries = []
        for target, predicted, scored in zip(book["packets"], sealed["records"], graded["records"]):
            if target["arm"] == "units":
                assert (target["case"], target["arm"]) == (predicted["case"], predicted["arm"])
                assert (target["case"], target["arm"]) == (scored["case"], scored["arm"])
                result = audit_case(book, target, predicted, scored)
                entries.append(result)
                print(edition, result["case"], round(result["added_cpu"], 3), flush=True)
        assert len(entries) == prepare.CASES
        audit[edition] = entries
    prepare.write(RESULTS / "shadow.json", dict(time=prepare.utc(), audit=audit))


if __name__ == "__main__":
    main()

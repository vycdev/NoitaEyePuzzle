"""Screen all complete moon-excerpt placements with fixed tags and disjoint pools."""

from collections import Counter, defaultdict
from itertools import combinations
from random import Random
from time import perf_counter

import crib
from scripts.work.W235 import replay
from scripts.work.W221 import audit as physical_audit


def report_cost(groups, clause, restrict):
    edits = []
    for glyph, members in groups.items():
        counts = Counter(letter for _, letter in members)
        fixed = {letter for r, letter in members if r not in clause} if restrict else set()
        if len(fixed) > 1:
            return None
        chosen = next(iter(fixed)) if fixed else min(counts, key=lambda letter: (-counts[letter], letter))
        edits.extend((relative, letter, chosen, glyph) for relative, letter in members if letter != chosen)
    return tuple(sorted(edits))


def subset_minimum(members, immutable):
    required = {i for i, (position, _) in enumerate(members) if position in immutable}
    for size in range(len(members), 0, -1):
        for indices in combinations(range(len(members)), size):
            if required <= set(indices) and len({members[index][1] for index in indices}) == 1:
                return len(members) - size
    return None


def replay_cost(groups, clause, certificate, restrict):
    immutable = ({relative for members in groups.values() for relative, _ in members if relative not in clause}
                 if restrict else set())
    audited = [subset_minimum(members, immutable) for members in groups.values()]
    if certificate is None:
        assert any(cost is None for cost in audited)
        return
    assert len(certificate) == sum(audited)
    edits = {relative: (before, after, glyph) for relative, before, after, glyph in certificate}
    for glyph, members in groups.items():
        replaced = set()
        for relative, letter in members:
            before, after, label = edits.get(relative, (letter, letter, glyph))
            assert before == letter and label == glyph
            assert before == after or relative not in immutable
            replaced.add(after)
        assert len(replaced) == 1


def pools(source, anchor, observed):
    seq = source.full[2:]
    first = anchor + source.start + 2
    aligned = tuple(enumerate(zip(seq, observed[first:first + len(seq)]), source.start + 2))
    assert len(aligned) == len(seq)
    groups = defaultdict(list)
    seen_by_letter = defaultdict(set)
    for relative, (letter, glyph) in aligned:
        groups[glyph].append((relative, letter))
        seen_by_letter[letter].add(glyph)
    clause = range(len(source.clause))
    repair = report_cost(groups, clause, False)
    clause_repair = report_cost(groups, clause, True)
    replay_cost(groups, clause, repair, False)
    replay_cost(groups, clause, clause_repair, True)
    capped = not repair and max(map(len, seen_by_letter.values())) <= 3
    independent = all(a != b or left == right for (_, (left, a)), (_, (right, b)) in combinations(aligned, 2))
    assert independent == (not repair)
    if independent:
        cap = max(sum(any(letter == token for _, token in positions) for positions in groups.values())
                  for letter in set(seq))
        assert capped == (cap <= 3)
    return capped, repair, clause_repair


def mutant(source, glyphs):
    for i, j in ((i, j) for i in range(2, len(glyphs)) for j in range(2, len(glyphs))):
        if source.full[i] == source.full[j]:
            continue
        edited = list(glyphs)
        edited[i] = glyphs[j]
        if crib.no_doubles(edited):
            return edited, i, j
    raise AssertionError("no one-cell no-double cross-letter corruption")


def controls(sources):
    rng = Random(2350551)
    examples = []
    for version, source in sources.items():
        alphabet = sorted(set(source.full))
        for _ in range(12):
            names = rng.sample(range(83), 3 * len(alphabet))
            chart = {letter: names[i * 3:i * 3 + 3] for i, letter in enumerate(alphabet)}
            glyphs = []
            for letter in source.full:
                glyphs.append(rng.choice([name for name in chart[letter] if name not in glyphs[-1:]]))
            assert all(glyph in chart[letter] for letter, glyph in zip(source.full, glyphs))
            assert crib.no_doubles(glyphs)
            capped, repair, clause = pools(source, -source.start, glyphs)
            assert capped and repair == clause == ()
            corrupted, i, j = mutant(source, glyphs)
            assert crib.no_doubles(corrupted)
            capped, repair, _ = pools(source, -source.start, corrupted)
            assert not capped and len(repair) == 1
            examples.append(dict(version=version, glyphs=glyphs, chart=chart, mutation=[i, j], repaired=repair))
    return examples


def enrollment(rows):
    levels = {"original": set(), "within_core": set()}
    for row in rows:
        for panel, start in row.legs:
            levels["original"].update((panel, start + offset) for offset in crib.prior.OFFSETS)
            levels["within_core"].update((panel, start + offset) for offset in range(row.width - 15 + 1))
    assert levels["original"] <= levels["within_core"]
    return levels


def physical_replay(physical, panel, anchor, source, check):
    for relative in range(source.start + 2, source.stop):
        xyz, digits, raw = physical[panel][anchor + relative + 1]
        assert len(set(xyz)) == 3 and digits == physical_audit.base5(raw)
    if check.conflict is not None:
        i, j, kind = check.conflict
        a = physical[panel][anchor + i + 1]
        b = physical[panel][anchor + j + 1]
        assert set(a[0]).isdisjoint(b[0])
        assert (a[1] != b[1]) if kind == "letter" else (a[1] == b[1])


def main():
    started = perf_counter()
    hashes = {}
    sources, _ = crib.prior.load_sources(hashes)
    rows = crib.framing.passages(hashes)
    primary = replay.load("primary.json")
    words = physical_audit.source_words(primary)
    _, bodies, physical = physical_audit.load_frames()
    tagged = crib.types(sources)
    levels = enrollment(rows)
    totals = {version: {scope: Counter() for scope in ("all", *levels)} for version in sources}
    repair_hist = {version: Counter() for version in sources}
    clause_hist = {version: Counter() for version in sources}
    records = {version: [] for version in sources}
    for v, source in sources.items():
        for panel, body in bodies.items():
            for anchor in range(-source.start, len(body) - source.stop + 1):
                check = crib.at_leg(source, tagged[v], anchor, body)
                assert check.bounds
                direct = replay.alignment(words[v], anchor, body, full_audit=True)
                assert (check.bounds, check.clause, check.exact) == direct[:3]
                physical_replay(physical, panel, anchor, source, check)
                capped, repair, clause = pools(source, anchor, body)
                grade = dict(bounded=1, fixed_clause=int(check.clause), fixed_exact=int(check.exact),
                             pools_3=int(capped), pools_any=int(not repair), at_most_2_edits=int(len(repair) <= 2),
                             at_most_2_clause_edits=int(clause is not None and len(clause) <= 2))
                totals[v]["all"].update(grade)
                for scope, eligible in levels.items():
                    if (panel, anchor) in eligible:
                        totals[v][scope].update(grade)
                repair_hist[v][len(repair)] += 1
                clause_hist[v]["impossible" if clause is None else str(len(clause))] += 1
                records[v].append(dict(panel=panel, anchor=anchor, check=vars(check),
                                       repair=repair, clause_repair=clause))

    smallest = {v: [r for r in ledger if len(r["repair"]) == min(repair_hist[v])]
                for v, ledger in records.items()}
    repairs = {v: dict(
        tip=len(ledger[0]["repair"]),
        cases=[dict(panel=r["panel"], anchor=r["anchor"], edits=r["repair"]) for r in ledger],
    ) for v, ledger in smallest.items()}
    plants = controls(sources)
    output = dict(input_sha256=primary["input_sha256"], totals=totals, repair_hist=repair_hist,
                  clause_hist=clause_hist, minimum_repairs=repairs, records=records, plants=plants,
                  wall_seconds=perf_counter() - started)
    crib.save("all_anchors.json", output)
    print(totals)
    print("minimum repairs", repairs, "runtime", output["wall_seconds"])


if __name__ == "__main__":
    main()

"""Regenerate already-opened synthetic references without running a solver."""
from collections import defaultdict
from functools import cache
from itertools import accumulate, groupby, product
from operator import itemgetter

from fg1389_run import model_source
from sg1470_packets import normalized_hash

import sf1526_archive as arc


def withheld_opened():
    result = arc.withheld.archived_answers()
    return {label: arc.replay(row["packet"], row["key"]) for label, row in result.items()}


def thirty_opened():
    plan = arc.receipt(arc.THIRTY, "FRESH_PLAN")
    reveal = arc.receipt(arc.THIRTY, "FRESH_REVEAL")
    arc.thirty_generator.SEEDS = arc.ROOT / "generated/ps3025_1514/answers/fresh_seeds.json"
    assert arc.read(arc.thirty_generator.SEEDS) == reveal["seeds"]
    packets, keys, _, _ = arc.thirty_generator.generate(plan)
    seal = arc.receipt(arc.THIRTY, "FRESH_PACKETS")
    assert {label: packets[tag] for label, tag in reveal["labels"].items()} == seal["packets"]
    return {tag.removeprefix("fresh_"): arc.replay(packets[tag], key) for tag, key in keys.items()}


def floor_opened(directory):
    from fg1389_run import match_null

    rung = arc.SEVEN if directory == arc.SEVEN else "known25_1493"
    plan = arc.receipt(rung, "FRESH_PLAN")
    seal = arc.receipt(rung, "FRESH_PACKETS")
    seeds = arc.receipt(directory, "FRESH_GRADE")["revealed_seeds"]
    assert normalized_hash(seeds) == plan["seeds_sha256"]
    model = model_source(plan["framing"])
    context = arc.make_context(plan["readers"])
    result = {}
    for label, book in plan["cases"].items():
        body = arc.checked(book["body"]).read_text()
        text, _ = model["source"](body, seeds[label]["source_seed"])
        key, _ = context["keygen"](seeds[label]["key_seed"], 29)
        answer = dict(key, plaintext=text)
        assert normalized_hash(answer) == seal["answer_sha256"][label]
        result[label.removeprefix("fresh_")] = arc.replay(seal["cases"][label], answer)
    name = plan["null_parent"]
    null, attempts = match_null(seal["cases"][name], seeds["fresh_null_en"])
    assert null == seal["cases"]["fresh_null_en"] and attempts == seal["null_attempts"]
    return result


@cache
def source_coordinates():
    """Trace the public synthetic source generator's copied positions."""
    geometry = arc.read(arc.ROOT / "results/eyegeom_1279_20261110/EYE_GEOMETRY.json")
    s3 = geometry["S3"]
    sizes = arc.LENGTHS
    starts = [0, *accumulate(sizes)]
    rows = [[(0, i) for i in range(max(sizes))] for _ in sizes]
    origin = 0
    for depth, children in geometry["opening_tree"]:
        parent = rows[children[0][0]]
        for child in children:
            origin += 1
            # The boundary may be changed by the generator and is known.
            row = parent[:depth] + [(origin, i) for i in range(depth, max(sizes))]
            row[depth] = (-origin, depth)
            for message in child:
                rows[message] = row
    groups = model_source({"lengths": geometry["lengths"]})["Union"](sum(sizes))
    edges = list(s3["fixed_background"])
    edges.extend(
        [[w["i"], w["s"] + k], [w["j"], w["t"] + k]]
        for w in s3["windows"] for k in range(w["n"])
    )
    for (a, i), (b, j) in edges:
        groups.join(starts[a] + i, starts[b] + j)
    representatives = {}
    for position in range(sum(sizes)):
        representatives.setdefault(groups.find(position), position)
    source_positions = [rows[m][i] for m, size in enumerate(sizes) for i in range(size)]
    coordinates = [source_positions[representatives[groups.find(p)]] for p in range(sum(sizes))]
    edits = tuple(starts[m] + i for m, i in s3["edit_cells"])
    return coordinates, edits


def matching_offsets(prose, known):
    """Find every contributing source window from its independently published crib."""
    start, chars = max(
        ((part[0][0], bytes(v for _, v in part))
         for _, group in groupby(enumerate(sorted(known.items())), lambda pair: pair[1][0] - pair[0])
         if (part := [entry for _, entry in group])),
        key=lambda part: len(part[1]),
    )
    position = prose.find(chars)
    while position >= 0:
        offset = position - start
        if 0 <= offset < len(prose) - max(arc.LENGTHS) and all(
                prose[offset + i] == x for i, x in known.items()):
            yield offset
        position = prose.find(chars, position + 1)


def source_candidates(packet, book, correct_pins):
    coordinates, edit_cells = source_coordinates()
    prose = arc.normalize(arc.checked(book["body"]).read_text()).translate(arc.ENCODE).encode()
    crib = [value for row in packet["crib"] for value in row]
    for pos, symbol in correct_pins.items():
        if pos not in edit_cells:
            assert crib[pos] is None or crib[pos] == symbol
            crib[pos] = symbol
    positions = defaultdict(list)
    for p, (origin, i) in enumerate(coordinates):
        positions[origin].append((p, i))
    sections = []
    for origin, locations in positions.items():
        needed = [(p, i) for p, i in locations if crib[p] is None or p in edit_cells]
        if not needed:
            continue
        assert origin >= 0, (book["id"], origin, "hidden branch-boundary character")
        known = {i: crib[p] for p, i in locations if crib[p] is not None and p not in edit_cells}
        assert known, (book["id"], origin, "source window has no crib anchor")
        options = sorted({
            bytes(prose[offset + i] for _, i in needed)
            for offset in matching_offsets(prose, known)
        })
        assert options, (book["id"], origin, "no source window fits the crib")
        sections.append((tuple(p for p, _ in needed), options))
    return crib, sections, edit_cells


def compatible_windows(crib, sections, edits, rows, best):
    """Retain every source window combination within the published best distance."""
    fixed = {p: v for p, v in enumerate(crib) if v is not None}
    variable = []
    for positions, options in sections:
        if len(options) == 1:
            fixed.update(zip(positions, options[0], strict=True))
        else:
            variable.append((positions, options))
    fixed_score = [(p, v) for p, v in fixed.items() if p not in edits]
    limit = sum(arc.LENGTHS) - best
    choices_by_pattern = {}
    candidates = set()
    for row in rows:
        observed = row["flat"]
        remaining = limit - sum(observed[p] != v for p, v in fixed_score)
        if remaining < 0:
            continue
        keys = tuple(bytes(observed[p] for p in positions if p not in edits) for positions, _ in variable)
        previous = choices_by_pattern.get(keys)
        if previous is not None and previous >= remaining:
            continue
        choices_by_pattern[keys] = remaining
        options_by_section = []
        for (positions, options), target in zip(variable, keys, strict=True):
            indices = [i for i, p in enumerate(positions) if p not in edits]
            options_by_section.append([
                (delta, option) for option in options
                if (delta := sum(option[i] != x for i, x in zip(indices, target, strict=True))) <= remaining
            ])
        if not all(options_by_section):
            continue
        for combination in product(*options_by_section):
            if sum(map(itemgetter(0), combination)) > remaining:
                continue
            text = bytearray(sum(arc.LENGTHS))
            for p, val in fixed.items():
                text[p] = val
            for (positions, _), (_, option) in zip(variable, combination, strict=True):
                for p, val in zip(positions, option, strict=True):
                    text[p] = val
            candidates.add(bytes(text))
    assert candidates, "No public-source reconstruction reaches the archived best grade"
    return sorted(candidates)


def archived_groups(case, grade):
    groups = [(case.united(), grade["combined_best"])]
    for layout, stats in grade["layouts"].items():
        for pinned, kind in ((False, "pre_best"), (True, "pinned_best")):
            rows = [r for arm in case.streams for r in arm if r["layout"] == layout
                    and (r["arm"] == "pinned") == pinned]
            assert bool(rows) == (stats[kind] is not None)
            if rows:
                groups.append((rows, stats[kind]))
    return groups


def compatible_edits(base, edits, groups, correct_pins, incorrect_pins):
    # Use only published maxima as constraints. A certificate is never
    # presumed to reveal the planted letters at either edited position.
    summaries = []
    for rows, published in groups:
        if not rows:
            assert published is None
            continue
        summaries.append((published, [
            (arc.correct(row, base) - sum(row["flat"][i] == base[i] for i in edits),
             tuple(row["flat"][i] for i in edits))
            for row in rows
        ]))
    variants = []
    allowed = [
        [x for x in range(27) if x != base[i] and x not in incorrect_pins[i]
         and (i not in correct_pins or x == correct_pins[i])]
        for i in edits
    ]
    for letters in product(*allowed):
        if all(max(score + sum(a == b for a, b in zip(candidate, letters, strict=True))
                   for score, candidate in rows) == best for best, rows in summaries):
            text = bytearray(base)
            for i, letter in zip(edits, letters, strict=True):
                text[i] = letter
            variants.append(bytes(text))
    return tuple(variants)


def fresh_withheld(cases):
    packets = arc.receipt(arc.PINS, "FRESH_PACKETS")
    grades = arc.receipt(arc.PINS, "FRESH_GRADE")["cases"]
    books = {book["case"]: book for book in arc.receipt(arc.PINS, "FRESH_SOURCES")["books"]}
    seals = arc.receipt(arc.PINS, "FRESH_POOLS")["cases"]
    offsets = [0, *accumulate(arc.LENGTHS)]
    for case in cases:
        if case.null or not case.united():
            continue
        correct_pins, incorrect_pins = {}, defaultdict(set)
        for layout, receipt in grades[case.label]["layouts"].items():
            pins = arc.read(arc.checked(seals[case.label][layout]["pins"]))
            incorrect = set(receipt["wrong_positions"])
            assert len(pins) == receipt["pins"]
            assert len(pins) - len(incorrect) == receipt["correct_pins"]
            for message, i, symbol in pins:
                pos = offsets[message] + i
                if pos in incorrect:
                    incorrect_pins[pos].add(symbol)
                else:
                    assert correct_pins.setdefault(pos, symbol) == symbol
        crib, sections, edits = source_candidates(packets[case.label], books[case.label], correct_pins)
        groups = archived_groups(case, grades[case.label])
        rows, best = groups[0]
        candidates = compatible_windows(crib, sections, edits, rows, best)
        case.variants = tuple(sorted(set(
            text for base in candidates
            for text in compatible_edits(base, edits, groups, correct_pins, incorrect_pins)
        )))
        assert case.variants, (case.id, "published maxima and source layout disagree")
        if len(case.variants) == 1:
            case.reference, = case.variants
            case.variants = ()

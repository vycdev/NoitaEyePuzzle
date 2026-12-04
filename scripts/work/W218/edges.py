"""Replay the short-row and mandatory-X W218 follow-ups."""

import hashlib
import itertools
import json
import random
import string
import sys
import time
from collections import Counter
from pathlib import Path

from seriated import (
    PRIMARY, QUOTES, TRACTS, NOTE, anchor, equality_replay, file_hash, fill_to_anchor,
    layout, read_eye_bodies, replay_layout, score, setting_name,
)

PLANT_SEED = 218120403
NULL_SEED = 218120404
NULL_COUNT = 399
PAD_MENU_SIZE = sum(2 * w for w, _ in PRIMARY)


def short_rows_replay(quote, width, reverse, suffix):
    complete = replay_layout(quote, width, reverse, suffix)
    remainder = len(quote) - 2 * len(complete)
    assert remainder % 2 == 0
    edge = []
    start = 0 if suffix else len(quote) - remainder
    for column in range(remainder // 2):
        indices = (start + column, start + column + remainder // 2)
        if reverse:
            indices = indices[::-1]
        edge.append(("".join(quote[i] for i in indices), indices, False))
    return edge + complete if suffix else complete + edge


def padded_blocks(quote, width, start):
    """Greedily read complete blocks, returning the first untouched tail index."""
    cursor = start
    blocks = []
    while cursor + width <= len(quote):
        upper = range(cursor, cursor + width)
        bottom = []
        next_source = cursor + width
        for top in upper:
            if next_source == len(quote):
                break
            if quote[top] == quote[next_source]:
                if quote[top] == "X":
                    return None
                bottom.append(None)
            else:
                bottom.append(next_source)
                next_source += 1
        if len(bottom) != width:
            break
        blocks.append(list(zip(upper, bottom)))
        cursor = next_source
    return blocks, cursor


def padded_blocks_by_masks(quote, width, start):
    """Independently enumerate each block's inserted-cell mask."""
    blocks = []
    while start + width <= len(quote):
        solutions = []
        first_bottom = start + width
        invalid_double_null = False
        for mask in range(1 << width):
            cursor = first_bottom
            indices = []
            for col in range(width):
                if cursor == len(quote):
                    break
                top = start + col
                insert = bool(mask & (1 << col))
                equal = quote[top] == quote[cursor]
                if insert != equal:
                    break
                if equal and quote[top] == "X":
                    invalid_double_null = True
                    break
                indices.append((top, None if insert else cursor))
                cursor += not insert
            if len(indices) == width:
                solutions.append((indices, cursor))
        if invalid_double_null:
            assert not solutions
            return None
        assert len(solutions) <= 1
        if not solutions:
            break
        indices, start = solutions[0]
        blocks.append(indices)
    return blocks, start


def paired_plan(quote, blocks, reverse):
    cells = []
    for n, block in enumerate(blocks):
        for indices in block:
            if reverse:
                indices = indices[::-1]
            pair = "".join("X" if i is None else quote[i] for i in indices)
            cells.append((pair, indices, n == 0))
    return cells


def verify_padding(quote, width, start, preparation):
    assert padded_blocks_by_masks(quote, width, start) == preparation
    if preparation is None:
        return
    blocks, cursor = preparation
    natural = []
    for block in blocks:
        # Walk the rows in source order. Nulls must consume no source positions.
        upper, lower = zip(*block)
        natural.extend(upper)
        natural.extend(i for i in lower if i is not None)
    assert natural == list(range(start, cursor))


def vectors(left, right):
    a, b = Counter(left), Counter(right)
    return Counter((a[k], b[k]) for k in a.keys() | b.keys())


def grouped_vectors(left, right):
    occurrences = sorted([(value, 0) for value in left] + [(value, 1) for value in right])
    profiles = []
    for _, group in itertools.groupby(occurrences, key=lambda x: x[0]):
        tags = [tract for _, tract in group]
        profiles.append((len(tags) - sum(tags), sum(tags)))
    return Counter(profiles)


def histogram_check(tracts):
    source = [[c.pair for c in tract] for tract in tracts]
    target = [[c.glyph for c in tract] for tract in tracts]
    pair_vectors = vectors(*source)
    glyph_vectors = vectors(*target)
    assert pair_vectors == grouped_vectors(*source)
    assert glyph_vectors == grouped_vectors(*target)
    source_multiplicities = [sorted(Counter(x).values(), reverse=True) for x in source]
    glyph_multiplicities = [sorted(Counter(x).values(), reverse=True) for x in target]
    return {
        "pair_multiplicities": source_multiplicities,
        "glyph_multiplicities": glyph_multiplicities,
        "individual_reordering_compatible": [a == b for a, b in
                                             zip(source_multiplicities, glyph_multiplicities)],
        "joint_reordering_compatible": pair_vectors == glyph_vectors,
        "pair_vectors": sorted([list(k) + [n] for k, n in pair_vectors.items()]),
        "glyph_vectors": sorted([list(k) + [n] for k, n in glyph_vectors.items()]),
    }


def check_histogram_theorem():
    toys = 0
    packets = [(l, r) for l in itertools.product(range(3), repeat=2)
               for r in itertools.product(range(3), repeat=2)]
    for a, b in packets:
        source = a + b
        source_signature = [source.index(x) for x in source]
        for c, d in packets:
            found = False
            for u, v in itertools.product(itertools.permutations(c), itertools.permutations(d)):
                ordered = u + v
                found |= source_signature == [ordered.index(x) for x in ordered]
            assert found == (vectors(a, b) == vectors(c, d))
            toys += 1
    return toys


def check_aca_example():
    quote = "COMEQUICKLYWENEEDHELPIMMEDIATELYTOM"
    preparation = padded_blocks(quote, 6, 0)
    verify_padding(quote, 6, 0, preparation)
    blocks, consumed = preparation
    assert consumed == len(quote) and len(blocks) == 3
    chart = ["LOGAR", "ITHMB", "CDEFK", "NPQSU", "VWXYZ"]
    coords = {letter: (r, c) for r, row in enumerate(chart) for c, letter in enumerate(row)}
    full_rows = []
    wire = []
    for block in blocks:
        pairs = [p for p, _, _ in paired_plan(quote, [block], False)]
        encoded = []
        for a, b in pairs:
            r, c = coords[a]
            s, d = coords[b]
            if r == s:
                c, d = (c + 1) % 5, (d + 1) % 5
            elif c == d:
                r, s = (r + 1) % 5, (s + 1) % 5
            else:
                c, d = d, c
            encoded.append(chart[r][c] + chart[s][d])
        full_rows.append(["".join(p[i] for p in pairs) for i in range(2)])
        wire.extend(encoded[j][i] for i in range(2) for j in range(len(encoded)))
    assert full_rows == [["COMEQU", "ICKLYW"], ["ENEEDH", "XELPIM"], ["MEDIAT", "ELYTOM"]]
    assert "".join(wire) == "NLBCSPCDFGXZQQCDCMGCGQTBHCFTRHFGWHGB"
    return {"prepared_rows": full_rows, "replayed_wire_letters": len(wire)}


def exhaustive_padding_checks():
    checks = 0
    for length in range(11):
        for quote in itertools.product("AB", repeat=length):
            for width in range(1, 4):
                verify_padding(quote, width, 0, padded_blocks(quote, width, 0))
                checks += 1
    for quote, width in (("XX", 1), ("AXAX", 2), ("XAX", 2), ("XXXA", 2)):
        verify_padding(quote, width, 0, padded_blocks(quote, width, 0))
        checks += 1
    return checks


def evaluate(plans, bodies, physical=None):
    tracts = [anchor(plan, body, i == 1) for i, (plan, body) in enumerate(zip(plans, bodies))]
    result = score(tracts)
    conflicts = equality_replay(tracts, result, witnesses=(physical is not None))
    if physical is not None:
        result["histograms"] = histogram_check(tracts)
        result["conflicts"] = conflicts["counts"]
        result["body_windows"] = [[t[0].body_index, t[-1].body_index + 1] for t in tracts]
        result["source_coverage"] = []
        result["physical_cells"] = 0
        for plan, tract, ledger in zip(plans, tracts, physical):
            used = set()
            nulls = []
            for (_, indices, _), cell in zip(plan, tract):
                tri = ledger[cell.body_index]
                assert tri["value"] == cell.glyph
                result["physical_cells"] += 1
                for order, i in enumerate(indices):
                    if i is None:
                        nulls.append([cell.body_index, order])
                    else:
                        assert i not in used
                        used.add(i)
            result["source_coverage"].append({
                "indices": sorted(used),
                "null_body_cells_and_pair_offsets": nulls,
            })
    return result


def menus(quotes, bodies, physical=None, check_layout=False):
    short_results, null_results = {}, {}
    for width, reverse in PRIMARY:
        name = setting_name((width, reverse))
        if all(len(q) % 2 == 0 for q in quotes):
            short = [layout(q, width, reverse, i == 1, ragged=True) for i, q in enumerate(quotes)]
            if check_layout:
                assert short == [short_rows_replay(q, width, reverse, i == 1)
                                 for i, q in enumerate(quotes)]
            short_results[name] = evaluate(short, bodies, physical)

        opening = padded_blocks(quotes[0], width, 0)
        if check_layout:
            verify_padding(quotes[0], width, 0, opening)
        if opening is None or not opening[0]:
            continue
        first = paired_plan(quotes[0], opening[0], reverse)
        for omission in range(2 * width):
            ending = padded_blocks(quotes[1], width, omission)
            if check_layout:
                verify_padding(quotes[1], width, omission, ending)
            if ending is None or not ending[0] or ending[1] != len(quotes[1]):
                continue
            last = paired_plan(quotes[1], ending[0], reverse)
            k = f"{name}-omit{omission}"
            null_results[k] = evaluate([first, last], bodies, physical)

    for results in (short_results, null_results):
        for name, result in results.items():
            other = name.replace("-bottom", "-top")
            for key in ("compatible", "training_compatible", "eligible", "errors", "enough", "qualifies"):
                assert results[other][key] == result[key]
    return {"short": short_results, "required_x": null_results}


def render_block(pairs, with_nulls):
    upper = "".join(p[0] for p in pairs)
    bottom = "".join(p[1] for p in pairs)
    return upper + (bottom.replace("X", "") if with_nulls else bottom)


def extended_plant(rng, index, width, reverse, required_x):
    alphabet = string.ascii_uppercase.replace("X", "")
    possible = ["".join(p) for p in itertools.permutations(alphabet, 2)
                if "".join(p) not in {"CA", "DB"}]
    pool = rng.sample(possible, 50)
    special = (["AX", "CA"], ["BX", "DB"]) if required_x else ([], [])
    assigned = pool + special[0] + special[1]
    chart = dict(zip(assigned, rng.sample(range(83), len(assigned))))
    clean_train = (pool[:width - len(special[0])],
                   pool[width:2 * width - len(special[1])])
    quotes, bodies = [], []
    omission = index % (2 * width)
    for i, num_blocks in enumerate((3, 4)):
        blocks = [special[i] + clean_train[i]]
        for _ in range(num_blocks - 1):
            blocks.append(rng.sample(clean_train[1 - i], 2) + rng.sample(pool[2 * width:], width - 2))
        if not required_x:
            edge = rng.sample([p for p in pool[2 * width:] if p != blocks[-1][-1]],
                              1 + index % (width - 1))
            if i == 1:
                blocks = [edge] + blocks
            else:
                blocks = blocks + [edge]
        source = "".join(render_block(block, required_x) for block in blocks)
        if required_x:
            if i == 0:
                source += "".join(rng.choices(alphabet, k=1 + index % (width - 1)))
            else:
                source = "".join(rng.choices(alphabet, k=omission)) + source
        observed = [chart[p] for block in blocks for p in block]
        body = fill_to_anchor(observed, rng, i == 1)
        assert all(a != b for a, b in zip(body, body[1:]))
        quotes.append(source)
        bodies.append(body)
    results = menus(quotes, bodies, check_layout=True)
    name = setting_name((width, reverse))
    if required_x:
        name = f"{name}-omit{omission}"
        arm = "required_x"
        for i, q in enumerate(quotes):
            prep = padded_blocks(q, width, omission if i == 1 else 0)
            assert any(j is None for block in prep[0] for _, j in block)
    else:
        arm = "short"
    result = results[arm][name]
    assert result["qualifies"] and min(result["other_tract_only"]) >= 2
    overlap = [k for k, v in results[arm].items() if v["qualifies"]]
    return {"arm": arm, "setting": name, "eligible": result["eligible"], "qualifying_own_arm": overlap}


def tally(results):
    return {arm: {"legal": len(settings), **{
        field: sum(r[field] for r in settings.values())
        for field in ("enough", "compatible", "qualifies")
    }} for arm, settings in results.items()}


def shuffle_results(bodies):
    rng = random.Random(NULL_SEED)
    histograms = [Counter(q) for q in QUOTES]
    rep_tallies = []
    for _ in range(NULL_COUNT):
        quotes = [list(q) for q in QUOTES]
        for q, h in zip(quotes, histograms):
            rng.shuffle(q)
            assert Counter(q) == h
        rep_tallies.append(tally(menus(quotes, bodies)))
    any_qualified = sum(any(arm["qualifies"] for arm in packet.values()) for packet in rep_tallies)
    return {
        "replicates": NULL_COUNT,
        "any_qualified": any_qualified,
        "inclusive_tail_if_observed_qualifies": (1 + any_qualified) / (1 + NULL_COUNT),
        "replicate_tallies": rep_tallies,
    }


def main(started_utc):
    start = time.perf_counter()
    rng = random.Random(PLANT_SEED)
    aca = check_aca_example()
    padding_audit = exhaustive_padding_checks()
    histogram_audit = check_histogram_theorem()
    plants = [extended_plant(rng, i, w, rev, required_x)
              for required_x in (False, True) for i, (w, rev) in enumerate(PRIMARY)]
    bodies, physical = read_eye_bodies()
    eyes = menus(QUOTES, bodies, physical, check_layout=True)
    original_histograms = {}
    for width in range(4, 11):
        original = [replay_layout(q, width, False, i == 1) for i, q in enumerate(QUOTES)]
        original_histograms[width] = histogram_check([
            anchor(plan, body, i == 1) for i, (plan, body) in enumerate(zip(original, bodies))
        ])
    nul = shuffle_results(bodies)
    protocol = NOTE.read_text(encoding="utf-8").split(
        "### Follow-up — Short edge rows and required double-letter nulls\n", 1
    )[1].split("\n## Results\n", 1)[0]
    print(json.dumps({
        "started_utc": started_utc,
        "elapsed_seconds": time.perf_counter() - start,
        "protocol_sha256": hashlib.sha256(protocol.encode("utf-8")).hexdigest(),
        "program_sha256": file_hash(Path(__file__)),
        "seeds": {"plants": PLANT_SEED, "nulls": NULL_SEED},
        "nominal_menu_sizes": {"short": len(PRIMARY), "required_x": PAD_MENU_SIZE},
        "aca_worked_example": aca,
        "exhaustive_padding_checks": padding_audit,
        "exhaustive_histogram_checks": histogram_audit,
        "plants": plants,
        "eyes": eyes,
        "eye_tally": tally(eyes),
        "primary_histogram_check": original_histograms,
        "null": nul,
    }, separators=(",", ":"), sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[1])

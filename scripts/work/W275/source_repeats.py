"""Census the fixed rules' repeat behavior on two finite public source editions."""

import hashlib
import random
import re
import time
from collections import Counter
from itertools import product

import hole_bounds as holes
import model
import recheck as trial
import torus_oracle as oracle


SEED = 2026120327506
DRAWS = 256
PALETTE = 30
SPACE = model.ALPHABET.index(" ")
MARKER = 66
BOOKS = (
    ("EN", "kalevala_english_pg5186.txt", r"RUNE [IVXLCDM]+\.", 2),
    ("FI", "kalevala_finnish_pg7000.txt", r"[A-Za-zÅÄÖåäö-]+ runo", 1),
)


def source_runes(filename, heading, leading_lines):
    raw = (trial.ROOT / "data/reference_texts" / filename).read_bytes()
    lines = raw.decode("utf-8-sig").splitlines()
    starts = [i for i, line in enumerate(lines) if re.fullmatch(heading, line.strip())][:17]
    assert len(starts) == 17
    runes = []
    for left, right in zip(starts, starts[1:]):
        words = re.sub(r"[^A-ZÅÄÖ]+", " ", " ".join(lines[left + leading_lines:right]).upper()).strip()
        runes.append(tuple(model.ALPHABET.index(letter) for letter in words))
    assert len(runes) == 16 and min(map(len, runes)) >= max(trial.LENGTHS)
    return runes, {"sha256": hashlib.sha256(raw).hexdigest(),
                   "heading_lines": [i + 1 for i in starts], "normalized_lengths": list(map(len, runes))}


def adjacent_rows(orbit_table, walked_table):
    rows = []
    period = len(orbit_table)
    for t, forward in enumerate(orbit_table):
        following = orbit_table[(t + 1) % period]
        found = {q: p for p, q in enumerate(following) if q is not None}
        assert len(found) == sum(q is not None for q in following)
        codes = bytearray(PALETTE * PALETTE)
        for p, image in enumerate(forward[:PALETTE]):
            q = found.get(image, PALETTE)
            if q < PALETTE:
                codes[p * PALETTE + q] = 1
        walk_now, walk_after = walked_table[t], walked_table[(t + 1) % period]
        expected = bytes(
            old is not None and old == next_
            for old in walk_now[:PALETTE]
            for next_ in walk_after[:PALETTE]
        )
        assert codes == expected
        rows.append(expected)
    return tuple(rows)


def forced_tables(setting, west, maps):
    by_orbit, direct = [], []
    for t in range(20):
        dr, dc = setting.shift(west, t)
        forward = maps[setting.order, dr % 9, dc % 10][0]
        by_orbit.append(tuple(forward.get(rank) for rank in range(83)))
        inverse = [holes.inverse_forced(q, setting.order, dr, dc) for q in range(83)]
        alternate = {p: q for q, p in enumerate(inverse) if p is not None}
        direct.append(tuple(alternate.get(rank) for rank in range(83)))
    return by_orbit, direct


def analyze_tables():
    known_maps = holes.qualify_maps()
    tables, summaries = {}, {}
    for setting in trial.MENU:
        for west in (False, True):
            name = setting.label + ("/W" if west else "/E")
            forward = oracle.schedule(setting, west)
            walks = tuple(
                tuple(model.walk(rank, setting.order, *setting.shift(west, t))[0] for rank in range(83))
                for t in range(20)
            )
            assert forward == walks
            pairs = adjacent_rows(forward, walks)
            tables[setting, west] = (forward, pairs)
            summaries[name] = {"literal_counts_by_phase": list(map(sum, pairs))}
            if setting.axes == "both":
                forced, direct = forced_tables(setting, west, known_maps)
                required = adjacent_rows(forced, direct)
                summaries[name]["forced_counts_by_phase"] = list(map(sum, required))
                collisions = (
                    (t, index // PALETTE, index % PALETTE, forced[t][index // PALETTE])
                    for t, row in enumerate(required)
                    for index, value in enumerate(row) if value
                )
                summaries[name]["first_forced_collision"] = next(collisions, None)
    return tables, summaries


def starts_at_word(rune, start):
    return rune[start] != SPACE and (start == 0 or rune[start - 1] == SPACE)


def qualifies(codes, collision_rows, start, length):
    return not any(collision_rows[t % len(collision_rows)][codes[start + t]] for t in range(length - 1))


def counts_one_rune(rune, collision_rows, lengths, first_phase, rune_id):
    period = len(collision_rows)
    pair_codes = tuple(PALETTE * a + b for a, b in zip(rune, rune[1:]))
    word_start = tuple(starts_at_word(rune, s) for s in range(len(rune)))
    marker = tuple(first_phase[source] == MARKER for source in rune)
    # Entries are total, clean, word total, word clean, marker total, marker
    # clean, marked word total and marked word clean.
    counts = [[0] * 8 for _ in lengths]
    first = [[None, None] for _ in lengths]
    for residue in range(period):
        rotated = collision_rows[-residue:] + collision_rows[:-residue] if residue else collision_rows
        prefix = [0]
        for i, code in enumerate(pair_codes):
            prefix.append(prefix[-1] + rotated[i % period][code])
        next_bad = [len(pair_codes)] * len(rune)
        for i in range(len(pair_codes) - 1, -1, -1):
            next_bad[i] = i if rotated[i % period][pair_codes[i]] else next_bad[i + 1]
        for index, length in enumerate(lengths):
            tally = counts[index]
            for start in range(residue, len(rune) - length + 1, period):
                last = start + length - 1
                clean = prefix[last] == prefix[start]
                assert clean == (next_bad[start] >= last)
                is_word = word_start[start]
                is_marker = marker[start]
                tally[0] += 1
                tally[1] += clean
                tally[2] += is_word
                tally[3] += clean and is_word
                tally[4] += is_marker
                tally[5] += clean and is_marker
                tally[6] += is_word and is_marker
                tally[7] += clean and is_word and is_marker
                if clean and is_word:
                    coord = (rune_id, start)
                    for arm in range(1 + is_marker):
                        if first[index][arm] is None or coord < first[index][arm]:
                            first[index][arm] = coord
    return counts, first


def tiny_controls():
    fixed = ((0, 1), (1, 0), (1, 0))
    padded = tuple(row + tuple(range(2, 83)) for row in fixed)
    rows = adjacent_rows(padded, padded)
    checked = 0
    for size in range(2, 9):
        for source in product(range(2), repeat=size):
            lengths = tuple(range(2, size + 1))
            counts, _ = counts_one_rune(source, rows, lengths, fixed[0], 1)
            for length, values in zip(lengths, counts):
                expected = 0
                for start in range(size - length + 1):
                    ciphertext = [fixed[t % len(fixed)][source[start + t]] for t in range(length)]
                    expected += trial.no_double(ciphertext)
                assert expected == values[1] and size - length + 1 == values[0]
                checked += 1
    return checked


def census(runes, tables, rows):
    results = [[0] * 8 for _ in trial.LENGTHS]
    witnesses = [[None, None] for _ in trial.LENGTHS]
    for rune_id, rank_text in enumerate(runes, 1):
        counts, examples = counts_one_rune(rank_text, rows, trial.LENGTHS, tables[0], rune_id)
        for i, (previous, current) in enumerate(zip(results, counts)):
            results[i] = [a + b for a, b in zip(previous, current)]
            for arm, coord in enumerate(examples[i]):
                if witnesses[i][arm] is None and coord is not None:
                    witnesses[i][arm] = coord
    return results, witnesses


def replay_witness(coord, rune_list, length, setting, west, check_marker, forward):
    if coord is None:
        return
    rune, start = coord
    plaintext = rune_list[rune - 1][start:start + length]
    direct = [model.walk(rank, setting.order, *setting.shift(west, t))[0] for t, rank in enumerate(plaintext)]
    text = "".join(model.ALPHABET[rank] for rank in plaintext)
    encoded = oracle.forward(text, forward, range(83))
    assert encoded == direct and trial.no_double(encoded)
    assert not check_marker or encoded[0] == MARKER
    framed = [91] + encoded
    packed = trial.synthetic_rows(framed)
    assert [slot["value"] for slot in trial.triangles(packed)] == framed


def sample_packets(runes, rng):
    eligible = [
        [(rune, start) for rune, text in enumerate(runes)
         for start in range(len(text) - length + 1) if starts_at_word(text, start)]
        for length in trial.LENGTHS
    ]
    for _ in range(DRAWS):
        actual, shuffles = [], []
        for length, starts in zip(trial.LENGTHS, eligible):
            rune, start = starts[rng.randrange(len(starts))]
            text = runes[rune][start:start + length]
            suffix = list(text[1:])
            rng.shuffle(suffix)
            actual.append(text)
            shuffled = (text[0], *suffix)
            assert shuffled[0] == text[0] and Counter(shuffled) == Counter(text)
            shuffles.append(shuffled)
        yield actual, shuffles


def paired_results(draws, schedules, setting):
    stats = [[0] * 5 for _ in range(2)]
    for source_pair in draws:
        for source, tally in zip(source_pair, stats):
            clean_bodies = clean_and_marked = marked_bodies = 0
            for name, body in zip(trial.NAMES, source):
                maps, pairs = schedules[setting, name.startswith("west")]
                codes = tuple(a * PALETTE + b for a, b in zip(body, body[1:]))
                clean = qualifies(codes, pairs, 0, len(body))
                reencoded = [maps[t % 20][rank] for t, rank in enumerate(body)]
                assert clean == trial.no_double(reencoded)
                marked = reencoded[0] == MARKER
                clean_bodies += clean
                clean_and_marked += clean and marked
                marked_bodies += marked
            for idx, value in enumerate((
                clean_bodies, clean_bodies == len(trial.NAMES),
                clean_and_marked, clean_and_marked == len(trial.NAMES), marked_bodies,
            )):
                tally[idx] += value
    assert stats[0][4] == stats[1][4]
    return {"natural": stats[0][:4], "shuffled": stats[1][:4], "markers_in_each_arm": stats[0][4]}


def run():
    started = trial.utc_now()
    begin = time.monotonic()
    tiny = tiny_controls()
    tables, phase_counts = analyze_tables()
    language_outputs = {}
    rng = random.Random(SEED)
    for language, filename, heading, prelude in BOOKS:
        runes, source = source_runes(filename, heading, prelude)
        exact = {}
        draws = tuple(sample_packets(runes, rng))
        for setting in trial.MENU:
            for west in (False, True):
                schedule, rows = tables[setting, west]
                if schedule not in exact:
                    exact[schedule] = census(runes, schedule, rows)
        outcomes = {}
        for setting in trial.MENU:
            bodies = {}
            for i, (name, length) in enumerate(zip(trial.NAMES, trial.LENGTHS)):
                west = name.startswith("west")
                schedule = tables[setting, west][0]
                counts, first = exact[schedule]
                for arm, coordinate in enumerate(first[i]):
                    replay_witness(coordinate, runes, length, setting, west, arm, schedule)
                bodies[name] = {"counts": counts[i], "witnesses": first[i]}
            outcomes[setting.label] = {"census": bodies, "paired": paired_results(draws, tables, setting)}
        language_outputs[language] = {"source": source, "distinct_phase_tables": len(exact), "settings": outcomes}
    trial.finish_json(trial.RESULTS / "source_repeats.json", {
        "started_utc": started,
        "finished_utc": trial.utc_now(),
        "elapsed_seconds": time.monotonic() - begin,
        "source_seed": SEED,
        "draws_per_language": DRAWS,
        "tiny_windows": tiny,
        "phase_checks": phase_counts,
        "source_census_column_order": [
            "all_starts", "clean_starts", "word_starts", "clean_word_starts",
            "marker_starts", "clean_marker_starts", "marked_word_starts", "clean_marked_word_starts"
        ],
        "paired_column_order": ["clean_bodies", "clean_packets", "clean_marked_bodies", "clean_marked_packets"],
        "sources": language_outputs,
    })


if __name__ == "__main__":
    run()

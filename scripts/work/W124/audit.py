"""Rebuild the W124 passages and comparisons through direct physical line walks."""

import random
import unicodedata
from collections import Counter


ALPHABET = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ")
ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50}


def english_heading(text, expected):
    head, _, rest = text.partition(" ")
    if head != "RUNE" or not rest.endswith(".") or not rest[:-1]:
        return False
    digits = rest[:-1]
    if any(char not in ROMAN for char in digits):
        return False
    values = [ROMAN[char] for char in digits]
    total = sum(-value if value < following else value for value, following in zip(values, values[1:] + [0]))
    assert total == expected, (digits, expected)
    return True


def finnish_heading(text):
    bare = text.lstrip(" ")
    if len(text) - len(bare) not in (2, 4):
        return False
    word, _, kind = bare.partition(" ")
    return bool(word) and set(word) <= ALPHABET and kind == "RUNO"


def verse_lines(path, language):
    active = False
    rune = 0
    skip_title = False
    result = {}
    with path.open(encoding="utf-8-sig") as file:
        for line_number, raw in enumerate(file, 1):
            line = unicodedata.normalize("NFC", unicodedata.normalize("NFC", raw).upper()).rstrip()
            if line.startswith("*** START OF THE PROJECT GUTENBERG EBOOK "):
                active = True
                continue
            if not active:
                continue
            if line.startswith("*** END OF THE PROJECT GUTENBERG EBOOK ") or (
                language == "EN" and line == "EPILOGUE"
            ):
                break
            is_heading = (
                english_heading(line, rune + 1) if language == "EN" else finnish_heading(line)
            )
            if is_heading:
                rune += 1
                result[rune] = []
                skip_title = language == "EN"
            elif rune:
                letters = [char for char in line if char in ALPHABET]
                if skip_title:
                    skip_title = not letters
                    continue
                stream = iter(letters)
                pairs = tuple(a + b for a, b in zip(stream, stream))
                result[rune].append((line_number, bool(letters), pairs))
    assert rune == 50
    return result


def candidate_passages(verses, minimum=96):
    candidates = []
    for rune in range(26, 51):
        lines = verses[rune]
        for start, (first, has_letters, _) in enumerate(lines):
            if has_letters:
                body = []
                for last, _, pairs in lines[start:]:
                    body.extend(pairs)
                    if len(body) >= minimum:
                        candidates.append(((rune, first, last), body))
                        break
    return candidates


def book_inventory(verses, size=83):
    counts = Counter()
    for rune in range(1, 26):
        for _, _, row in verses[rune]:
            counts.update(row)
    ordered = []
    for count in sorted(set(counts.values()), reverse=True):
        ordered.extend(sorted(pair for pair in counts if counts[pair] == count))
    return ordered[:size], counts


def sample_passages(rng, candidates, used, body_count=9):
    selected = []
    for _ in range(body_count):
        eligible = [
            (loc, text) for loc, text in candidates
            if all(loc[2] < old[1] or old[2] < loc[1] for old in used)
        ]
        location, pairs = eligible[rng.randrange(len(eligible))]
        used.append(location)
        selected.append((location, pairs))
    return selected


def inverse_chart(rng, pairs, chart_size=83):
    labels = list(range(chart_size))
    for i in reversed(range(1, chart_size)):
        j = rng.randrange(i + 1)
        labels[i], labels[j] = labels[j], labels[i]
    return labels, {label: pair for pair, label in zip(pairs, labels)}


def count_by_position(cipher, truth, rows, position, rival, invert):
    """Audit the scorer by materializing context sets and intersecting their indices."""
    starts = set(rows)
    reference = {i: "".join(truth[i:i + 3]) for i in range(len(truth) - 2)}
    decoded = {i: rows[i][0] for i in starts}
    position = {i: position[i] for i in starts}
    wrong = {i: "".join(rival[label] for label in cipher[i:i + 3]) for i in starts}
    oracle = {i: "".join(invert[label] for label in cipher[i:i + 3]) for i in starts}
    return {
        "starts": len(reference),
        "codebook_complete": sum(None not in cipher[i:i + 3] for i in reference),
        "covered": len(starts),
        "learned_exact": len(reference.items() & decoded.items()),
        "position_exact": len(reference.items() & position.items()),
        "wrong_chart_exact": len(reference.items() & wrong.items()),
        "oracle_exact": len(reference.items() & oracle.items()),
    }


def packet_compare(given, secret, sealed, pair_list, invert, rivals, prefix=32):
    labelled_count = len(given["labelled"])
    streams = secret["pairs"]
    encoded = [[next((g for g in invert if invert[g] == pair), None) for pair in line] for line in streams]
    known_pairs = set(pair_list)
    agrees = sum(
        pair == invert[label] if pair in known_pairs else label is None
        for truth, cipher in zip(streams, encoded) for pair, label in zip(truth, cipher)
    )
    assert agrees == sum(map(len, streams))
    for observations, glyphs, truth in zip(given["labelled"], encoded, streams):
        for i in range(prefix):
            expected = None if glyphs[i] is None else [glyphs[i], truth[i]]
            assert observations[i] == expected

    chart = {}
    for label in invert:
        sightings = [
            cell[1] for span in given["labelled"] for cell in span
            if cell is not None and cell[0] == label
        ]
        n_spans = sum(any(cell is not None and cell[0] == label for cell in span) for span in given["labelled"])
        if n_spans >= 2 and len(set(sightings)) == 1:
            chart[label] = sightings[0]
    tails = [cell[1][-1] for span in given["labelled"] for cell in span if cell is not None]
    mode = sorted(set(tails), key=lambda letter: (tails.count(letter), -ord(letter)))[-1]
    assert sorted([label, pair] for label, pair in chart.items()) == sealed["bindings"]
    assert sealed["trailing_mode"] == mode

    rows = []
    for j, (truth, cipher, guesses) in enumerate(
        zip(streams[labelled_count:], given["holdouts"], sealed["holdouts"])
    ):
        assert encoded[labelled_count + j] == cipher
        full = {}
        position = {}
        for start in range(len(cipher) - 2):
            a, b, c = cipher[start:start + 3]
            if a in chart and b in chart and c in chart:
                pair_a, pair_b, pair_c = chart[a], chart[b], chart[c]
                full[start] = (pair_a + pair_b + pair_c,)
                position[start] = pair_a[0] + mode + pair_b[0] + mode + pair_c[0] + mode
        assert guesses == [[i, text[0], position[i]] for i, text in full.items()]
        rows.append(count_by_position(cipher, truth, full, position, rivals[j], invert))
    return rows, agrees


def replay(root, inputs, metadata, answers, predictions):
    source_rng, chart_rng, rival_rng = [random.Random(metadata["seeds"][key])
                                       for key in ("source", "chart", "wrong_chart")]
    output = {}
    for language, path in zip(("EN", "FI"), metadata["input_files"]):
        # Metadata is sorted by path when serialized, which places English first.
        verses = verse_lines(root / path, language)
        pairs, counts = book_inventory(verses)
        info = answers["books"][language]
        assert info["inventory"] == [[pair, counts[pair]] for pair in pairs]
        assert info["training_pair_units"] == sum(counts.values())
        assert info["training_pair_types"] == len(counts)
        candidates = candidate_passages(verses)
        assert info["candidate_starts"] == len(candidates)
        used = []
        replayed = []
        encoded_units = 0
        for given, secret, sealed in zip(inputs[language], answers["packets"][language], predictions[language]):
            selected = sample_passages(source_rng, candidates, used)
            assert secret["locations"] == [list(loc) for loc, _ in selected]
            assert secret["pairs"] == [text for _, text in selected]
            labels, invert = inverse_chart(chart_rng, pairs)
            alternatives = [inverse_chart(rival_rng, pairs) for _ in given["holdouts"]]
            assert secret["chart"] == labels
            assert secret["wrong_charts"] == [labels for labels, _ in alternatives]
            rows, compared = packet_compare(given, secret, sealed, pairs, invert, [inv for _, inv in alternatives])
            encoded_units += compared
            replayed.append(rows)
        output[language] = {
            "bodies": replayed,
            "primary_lines_reserved": sum(last - first + 1 for _, first, last in used),
            "encoded_units": encoded_units,
            "context_starts": sum(body["starts"] for rows in replayed for body in rows),
        }
    return output

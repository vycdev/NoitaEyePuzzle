"""Build the disclosed W109 packets; only the evaluator reconstructs the answers."""

from hashlib import sha256
from random import Random
import re
import sys
import unicodedata

from common import DISCLOSED, GENERATED, ORDER, ROOT, TOTAL, digest, write_json

sys.path.insert(0, str(ROOT / "scripts"))
from work.W076.qualify import make_tables, multiplier_pool


BOOKS = {
    "en": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
    "fi": ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
}
LATIN = "abcdefghijklmnopqrstuvwxyz"
SOURCE_ALPHABETS = {"en": LATIN, "fi": LATIN + "äöå"}
ROMANS = (
    "XXVI XXVII XXVIII XXIX XXX XXXI XXXII XXXIII XXXIV XXXV XXXVI XXXVII XXXVIII "
    "XXXIX XL XLI XLII XLIII XLIV XLV XLVI XLVII XLVIII XLIX L"
).split()


def rng_for(cohort, language, case, role):
    tag = f"W109/{cohort}/{language}/{case}/{role}".encode()
    return Random(int.from_bytes(sha256(tag).digest()[:16], "big"))


def read_runes(language):
    data = BOOKS[language].read_bytes()
    lines = data.decode("utf-8-sig").splitlines()
    if language == "en":
        headings = [lines.index(f"RUNE {name}.") for name in ROMANS]
        end = lines.index("EPILOGUE", headings[-1])
    else:
        start = lines.index("    Kuudeskolmatta runo")
        end = next(i for i, line in enumerate(lines) if line.startswith("*** END OF"))
        headings = [i for i in range(start, end) if re.fullmatch(r"    \S+ runo", lines[i])]
        assert lines[headings[-1]] == "    Viideskymmenes runo"
    assert len(headings) == 25 and headings == sorted(headings)

    alphabet = set(SOURCE_ALPHABETS[language])
    runes = {}
    for rune, (first, last) in enumerate(zip(headings, headings[1:] + [end]), 26):
        if language == "en":
            blank = next(i for i in range(first + 1, last) if not lines[i].strip())
            assert all(line.isupper() for line in lines[first + 1:blank])
            first = blank
        verse = unicodedata.normalize("NFC", "\n".join(lines[first + 1:last]).lower())
        runes[rune] = "".join(char for char in verse if char in alphabet)
    return runes, sha256(data).hexdigest()


def eligible_intervals(runes, occupied, size):
    for rune, source in runes.items():
        next_start = 0
        last_start = len(source) - size
        for first, last in sorted(occupied.get(rune, ())):
            end = min(first - size, last_start)
            if next_start <= end:
                yield rune, next_start, end
            next_start = max(next_start, last)
        if next_start <= last_start:
            yield rune, next_start, last_start


def draw_source(runes, occupied, size, rng):
    eligible = list(eligible_intervals(runes, occupied, size))
    index = rng.randrange(sum(end - first + 1 for _, first, end in eligible))
    for rune, first, end in eligible:
        count = end - first + 1
        if index < count:
            start = first + index
            occupied.setdefault(rune, []).append((start, start + size))
            return rune, start, runes[rune][start:start + size]
        index -= count
    raise AssertionError("exhausted eligible starts")


def inverse(permutation):
    result = [None] * len(permutation)
    for position, value in enumerate(permutation):
        result[value] = position
    return result


def make_attributions(sequence):
    attributions = {"clean": sequence, "shift": sequence[1:] + sequence[:1]}
    alphabet = sorted(set(sequence))
    seen = {char: 0 for char in alphabet}
    for i, char in enumerate(sequence):
        if 0 < i < len(sequence) - 1 and seen[char] >= 3 and len(alphabet) > 1:
            successor = alphabet[(alphabet.index(char) + 1) % len(alphabet)]
            attributions["edit"] = sequence[:i] + [successor] + sequence[i + 1:]
            return attributions, i
        seen[char] += 1
    return attributions, None


def glyph_trace(table, reset, letters):
    states = [reset]
    for letter in letters:
        states.append(table[states[-1]][letter])
    return states


def opaque_id(cohort, language, case, role):
    return f"{rng_for(cohort, language, case, role).getrandbits(128):032x}"


def build_main():
    public = {}
    answers = {}
    books = {}
    squares, _, eligible = multiplier_pool()
    used_pairs = set()
    for language in BOOKS:
        runes, books[language] = read_runes(language)
        occupied = {}
        for case in range(1, 9):
            cohort = "main"
            rune, offset, source = draw_source(
                runes, occupied, TOTAL, rng_for(cohort, language, case, "source")
            )
            pairs = [pair for pair in eligible if pair not in used_pairs]
            q, n = rng_for(cohort, language, case, "multiplier").choice(pairs)
            used_pairs.add((q, n))
            chart_rng = rng_for(cohort, language, case, "chart")
            alphabet = sorted(set(source))
            mapping = dict(zip(alphabet, chart_rng.sample(range(ORDER), len(alphabet))))
            shift = chart_rng.randrange(ORDER)
            glyphs = chart_rng.sample(range(ORDER), ORDER)
            reset = glyphs[chart_rng.randrange(ORDER)]
            axes = {"row": inverse(glyphs), "letter": list(range(ORDER)), "symbol": glyphs}
            tables = make_tables(q, n, shift, axes, ORDER, squares)
            letters = [mapping[char] for char in source]
            attributions, edit = make_attributions(list(source[:DISCLOSED]))

            for arm in ("parker", "cyclic"):
                states = glyph_trace(tables[arm], reset, letters)
                packet_id = opaque_id(cohort, language, case, f"{arm}/packet-id")
                candidate_ids = {
                    kind: opaque_id(cohort, language, case, f"{arm}/candidate-id/{kind}")
                    for kind in sorted(attributions)
                }
                assert packet_id not in public and len(set(candidate_ids.values())) == len(candidate_ids)
                public[packet_id] = {
                    "chart": axes["row"], "glyphs": states[:DISCLOSED + 1],
                    "candidates": {
                        candidate_ids[kind]: [mapping[char] for char in chars]
                        for kind, chars in attributions.items()
                    },
                }
                assert len(source) == TOTAL
                answers[packet_id] = {
                    "language": language, "case": case, "rune": rune, "offset": offset,
                    "source_sha256": sha256(source.encode()).hexdigest(),
                    "case_parameters": {"slopes": (q, n), "shift": shift, "reset": reset},
                    "arm": arm, "candidate_ids": candidate_ids, "edit_index": edit,
                    "alphabet": alphabet, "rank_map": mapping,
                    "glyphs": states, "letters": letters,
                }

    omitted = {"books": books, "cases": answers}
    return {"packets": public, "commitment": digest(omitted)}, omitted


if __name__ == "__main__":
    packet, _ = build_main()
    write_json(GENERATED / "main_packets.json", packet)
    print(f"{len(packet['packets'])} packets, {sum(len(p['candidates']) for p in packet['packets'].values())} candidates")
    print(f"packet canonical SHA-256 {digest(packet)}")
    print(f"omitted-data commitment {packet['commitment']}")

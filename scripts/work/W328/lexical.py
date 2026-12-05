"""Retract the word-boundary sidecar and search a fixed attested vocabulary exactly."""

from collections import Counter, defaultdict
from functools import lru_cache
from math import prod
from pathlib import Path
import time

from metre import PARSERS, scan, syllabify
import replay
import screen


ARMS = ("true", "prose", "shifted")


class Vocabulary:
    """Store surface spellings under the letter sequence emitted by the chart."""

    def __init__(self, tokens):
        buckets = defaultdict(list)
        for word in sorted(set(tokens)):
            buckets[screen.letters(word)].append(word)
        self.buckets = dict(buckets)
        self.trie = {}
        for spelling, forms in self.buckets.items():
            node = self.trie
            for letter in spelling:
                node = node.setdefault(letter, {})
            node[""] = forms

    def edges(self, text):
        result = []
        for lo in range(len(text)):
            node = self.trie
            row = []
            for hi in range(lo, len(text)):
                if text[hi] not in node:
                    break
                node = node[text[hi]]
                row.extend((hi + 1, form) for form in node.get("", ()))
            result.append(row)
        return result


def decode_slices(glyphs, cuts, inverse):
    return ["".join(inverse[glyph] for glyph in glyphs[lo:hi])
            for lo, hi in zip(cuts, cuts[1:])]


def degrees(spellings):
    """Count all paths including forms that later fail the phonological study."""
    ways = [1] + [0] * len(spellings)
    for start, row in enumerate(spellings):
        for end, _ in row:
            ways[end] += ways[start]
    return ways[-1] if spellings else 0


def trie_candidates(edges, length, rule):
    selected = set()

    def extend(start, syllables, tokens):
        if start == length:
            if not scan(tokens, rule)["failed"]:
                selected.add(tokens)
            return
        for stop, word in edges[start]:
            count = len(syllabify(word, rule))
            if 0 < count <= 10 - syllables:
                extend(stop, syllables + count, (*tokens, word))

    if length:
        extend(0, 0, ())
    return selected


@lru_cache(maxsize=16384)
def replay_nuclei(word, rule):
    return len(replay.phonology(word, rule))


def reverse_candidates(text, rule, base, extra):
    """Index by literal substrings and enumerate low-syllable suffixes backward."""
    if not text:
        return 0, set(), []
    n = len(text)
    counts = [0] * n + [1]
    suffixes = [{} for _ in text] + [{0: [()]}]
    observed_edges = [[] for _ in text]
    for lo in reversed(range(n)):
        for hi in range(lo + 1, n + 1):
            segment = text[lo:hi]
            variants = [*base.get(segment, ()), *extra.get(segment, ())]
            observed_edges[lo].extend((hi, word) for word in variants)
            counts[lo] += len(variants) * counts[hi]
            for word in variants:
                k = replay_nuclei(word, rule)
                if not k:
                    continue
                for length, seqs in suffixes[hi].items():
                    if length + k <= 10:
                        target = suffixes[lo].setdefault(length + k, [])
                        target.extend((word, *tail) for tail in seqs)
    passed = {words for n in (8, 9, 10) for words in suffixes[0].get(n, ())
              if not replay.check_feet(words, rule)["failed"]}
    return counts[0], passed, observed_edges


def true_word_lines(words, cuts):
    endpoints = screen.positions(words)
    assert all(cut in endpoints for cut in cuts)
    count = [endpoints.index(cut) for cut in cuts]
    return [tuple(words[a:b]) for a, b in zip(count, count[1:])]


def solve_block(encoded, source_words, cuts, mapping, base, extra):
    inverse = {label: letter for letter, label in mapping.items()}
    text = decode_slices(encoded["glyphs"], cuts, inverse)
    original_lines = true_word_lines(source_words, cuts)
    cases = []
    for line, gold, (left, right) in zip(text, original_lines, zip(cuts, cuts[1:])):
        assert [mapping[letter] for letter in line] == encoded["glyphs"][left:right]
        assert "".join(map(screen.letters, gold)) == line
        edges = [sorted((*row, *additional)) for row, additional in zip(base.edges(line), extra.edges(line))]
        all_paths = degrees(edges)
        supplied = all(word in base.buckets.get(screen.letters(word), ())
                       or word in extra.buckets.get(screen.letters(word), ()) for word in gold)
        observed = {"all_paths": all_paths, "supplied_in_vocab": bool(gold) and supplied}
        gold_positions = screen.positions(gold)
        for rule in PARSERS:
            hits = trie_candidates(edges, len(line), rule)
            audit_count, audit_hits, audit_edges = reverse_candidates(line, rule, base.buckets, extra.buckets)
            assert all_paths == audit_count and hits == audit_hits
            assert edges == list(map(sorted, audit_edges))
            displaced = 0
            punctuation_only = 0
            for candidate in hits:
                assert replay.literal_encode(candidate, mapping)["glyphs"] == encoded["glyphs"][left:right]
                if screen.positions(candidate) != gold_positions:
                    displaced += 1
                elif candidate != gold:
                    punctuation_only += 1
            first_wrong = next((candidate for candidate in sorted(hits)
                                if screen.positions(candidate) != gold_positions), None)
            observed[rule] = {
                "accepted": len(hits), "registered_pass": gold in hits,
                "displaced": displaced, "punctuation_only": punctuation_only,
                "one_wrong": first_wrong,
            }
        cases.append(observed)
    result = {
        "lexical_layouts": prod(row["all_paths"] for row in cases),
        "registered_available": all(row["supplied_in_vocab"] for row in cases),
        "lines": cases,
    }
    for rule in PARSERS:
        selected = prod(row[rule]["accepted"] for row in cases)
        result[rule] = {
            "strict_layouts": selected,
            "original_strict": all(row[rule]["registered_pass"] for row in cases),
            "has_displaced": bool(selected) and any(row[rule]["displaced"] for row in cases),
            "has_punctuation_only": bool(selected)
            and all(row[rule]["registered_pass"] or row[rule]["punctuation_only"] for row in cases)
            and any(row[rule]["punctuation_only"] for row in cases),
        }
    return result


def summarize(results):
    summary = {}
    for rung in ("fixed", "supplied_vocabulary"):
        by_arm = {}
        for arm in ARMS:
            records = [row[rung][arm] for row in results]
            by_arm[arm] = {
                "registered_available": sum(row["registered_available"] for row in records),
                "has_lexical_layout": sum(row["lexical_layouts"] > 0 for row in records),
                "lexical_layouts": sum(row["lexical_layouts"] for row in records),
                "lexical_lines": sum(line["all_paths"] > 0 for row in records for line in row["lines"]),
                "any_displaced_either": sum(any(row[rule]["has_displaced"] for rule in PARSERS)
                                            for row in records),
                "parsers": {
                    rule: {
                        "accepted_blocks": sum(row[rule]["strict_layouts"] > 0 for row in records),
                        "accepted_layouts": sum(row[rule]["strict_layouts"] for row in records),
                        "original_accepted": sum(row[rule]["original_strict"] for row in records),
                        "displaced_blocks": sum(row[rule]["has_displaced"] for row in records),
                        "punctuation_only": sum(row[rule]["has_punctuation_only"] for row in records),
                    }
                    for rule in PARSERS
                },
            }
        summary[rung] = by_arm
    fixed = summary["fixed"]
    qualifies = all(
        fixed["true"]["parsers"][rule]["accepted_blocks"] >= 192
        and max(fixed[arm]["parsers"][rule]["accepted_blocks"] for arm in ARMS[1:]) <= 21
        for rule in PARSERS
    ) and fixed["true"]["any_displaced_either"] <= 21
    return summary, qualifies


def verify_gold(arms, metadata):
    for arm, result in arms.items():
        scores = metadata["verse" if arm != "prose" else "prose"]
        if arm != "shifted":
            for rule in PARSERS:
                assert result[rule]["original_strict"] == (scores[rule]["reference_score"] == 0)


def main():
    clock = time.monotonic()
    runes = screen.verse_runes()
    lexicon = {word for rune, lines in runes.items() if rune <= 16 for _, words in lines for word in words}
    lexicon.update(word for para in screen.prose_paragraphs() if para.story <= 25 for word in para.words)
    base = Vocabulary(lexicon)
    empty = Vocabulary(())
    packet_file = screen.GENERATED / "adaptive_packets.json"
    data = screen.read_json(packet_file)
    result = screen.read_json(screen.RESULTS / "adaptive.json")
    assert result["packet_file"] == screen.fingerprint(packet_file)
    mapping = data["mapping"]
    records = []
    for metadata, packet in zip(result["cases"], data["packets"]):
        verse = screen.restore(packet["verse"], mapping)
        prose = screen.restore(packet["prose"], mapping)
        ends = screen.positions(verse)
        cuts = metadata["cuts"]
        shifted = [0, *(ends[ends.index(cut) + 1] for cut in cuts["true"][1:-1]), ends[-1]]
        bounds = {"true": cuts["true"], "prose": cuts["prose"], "shifted": shifted}
        row = {"verse_origin": metadata["verse_origin"], "prose_origin": metadata["prose_origin"]}
        for rung in ("fixed", "supplied_vocabulary"):
            extras = {"verse": empty, "prose": empty}
            if rung == "supplied_vocabulary":
                extras = {"verse": Vocabulary(set(verse) - lexicon), "prose": Vocabulary(set(prose) - lexicon)}
            row[rung] = {}
            for arm, cut in bounds.items():
                source = "prose" if arm == "prose" else "verse"
                tokens = prose if source == "prose" else verse
                row[rung][arm] = solve_block(packet[source], tokens, cut, mapping, base, extras[source])
            if rung == "supplied_vocabulary":
                verify_gold(row[rung], metadata)
        records.append(row)
    assert len(records) == 256
    summary, qualified = summarize(records)
    details = screen.GENERATED / "lexical_details.json"
    screen.write_json(details, records)
    value = {"summary": summary, "qualified": qualified, "lexicon_size": len(lexicon),
             "lexical_spellings": len(base.buckets), "details": screen.fingerprint(details),
             "complete_utc": screen.utc(), "wall_s": round(time.monotonic() - clock, 6),
             "code": screen.fingerprint(Path(__file__))}
    screen.write_json(screen.RESULTS / "lexical.json", value)
    print({key: value for key, value in value.items() if key != "summary"})


if __name__ == "__main__":
    main()

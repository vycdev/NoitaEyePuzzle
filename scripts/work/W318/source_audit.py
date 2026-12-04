"""Cross-check only the frozen Finnish lines with two vowel-nucleus parsers."""
import re

from scripts.work.W318 import context, replay, screen, variants

VOWELS = set("aeiouyäö")
INITIAL_PAIRS = set("ai ei oi ui yi äi öi au eu iu ou äy öy ie uo yö".split())
LATER_I = {pair for pair in INITIAL_PAIRS if pair.endswith("i")}
LATER_OPEN = set("au eu iu ou äy ey iy öy".split())


def open_after_pair(word, at):
    if at == len(word) or word[at] in VOWELS:
        return True
    return at + 1 < len(word) and word[at + 1] in VOWELS


def parse_word(word, allow_later_open):
    if "'" in word:
        return tuple(syllable for piece in word.split("'")
                     for syllable in parse_word(piece, allow_later_open))
    nuclei = []
    position = 0
    while position < len(word):
        letter = word[position]
        if letter not in VOWELS:
            position += 1
            continue
        nucleus_end = position + 1
        pair = word[position:position + 2]
        if len(pair) == 2 and pair[1] in VOWELS:
            permitted = INITIAL_PAIRS if not nuclei else LATER_I
            if (pair[0] == pair[1] or pair in permitted or
                (nuclei and allow_later_open and pair in LATER_OPEN and open_after_pair(word, position + 2))):
                nucleus_end += 1
        nuclei.append((position, nucleus_end))
        position = nucleus_end
    assert nuclei, word
    separators = [0]
    for (_, before), (after, _) in zip(nuclei, nuclei[1:]):
        separators.append(max(before, after - 1))
    separators.append(len(word))
    return tuple(word[a:b] for a, b in zip(separators, separators[1:]))


def declared_lines():
    for line, syllables in (
        (6433, replay.SOURCES[0][:8]), (6434, replay.SOURCES[0][8:]),
        (6439, replay.SOURCES[1][:8]), (6440, replay.SOURCES[1][8:]),
        (6713, variants.A.question[:8]), (6714, variants.A.question[8:]),
        (6717, variants.A.reply[:8]), (6718, variants.A.reply[8:]),
        (6741, variants.B.question[:8]), (6742, variants.B.question[8:]),
        (6745, variants.B.reply[:8]), (6746, variants.B.reply[8:]),
    ):
        yield line, tuple(syllables)
    for line, source, _ in context.QUESTION_BEFORE + context.REPLY_BEFORE + context.REPLY_AFTER:
        yield line, tuple(source.split())


def main():
    start = screen.utc()
    hashes = {}
    text = screen.load_text(screen.SOURCE, hashes).splitlines()
    comparisons = []
    for line, expected in sorted(declared_lines()):
        words = re.findall("[a-zäö']+", text[line - 1].lower())
        tested = [tuple(syllable for word in words for syllable in parse_word(word, allowed))
                  for allowed in (False, True)]
        comparisons.append({"line": line, "fixed": expected, "early": tested[0], "later": tested[1],
                            "agree": all(actual == expected for actual in tested)})
    assert len(comparisons) == len({row["line"] for row in comparisons}) == 23
    disagree = [row["line"] for row in comparisons if not row["agree"]]
    screen.write_receipt("source_audit.json", {
        "start": start, "end": screen.utc(), "input": hashes, "lines": comparisons,
        "syllables": sum(len(row["fixed"]) for row in comparisons), "disagree": disagree,
    })
    print("Source lines", len(comparisons), "disagreements", disagree)


if __name__ == "__main__":
    main()

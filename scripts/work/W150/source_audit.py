"""Reconstruct the physical source menu and independently replay all synthetic draws."""

import hashlib
import random
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path

import prepare

GENERATED = prepare.GENERATED
RESULTS = prepare.RESULTS


def seeded(cohort, edition, case, role):
    parts = ("W150", cohort, edition, str(case), role)
    digest = hashlib.sha256("|".join(parts).encode("utf-8")).digest()
    return random.Random(int.from_bytes(digest, "big"))


def permutation(items, random):
    result = list(items)
    for position in range(len(result) - 1, 0, -1):
        donor = random.randrange(position + 1)
        result[position], result[donor] = result[donor], result[position]
    return result


def independent_inventory(runes, alphabet):
    earlier = [word for rune in range(1, 26) for _, verse in runes[rune] for word in verse]
    doubles = Counter(a + b for word in earlier for a, b in zip(word, word[1:]))
    triples = Counter(a + b + c for word in earlier for a, b, c in zip(word, word[1:], word[2:]))
    menus = [sorted(counts, key=lambda x: (-counts[x], x)) for counts in (doubles, triples)]
    alternating = [x for pair in zip(*menus) for x in pair]
    return list(alphabet) + alternating[:83 - len(alphabet)]


def independent_menu(runes, units):
    prefix_index = defaultdict(list)
    for piece in sorted(units, key=lambda text: (-len(text), text)):
        prefix_index[piece[0]].append(piece)
    candidates = []
    laws = {}
    for rune in range(26, 51):
        text = []
        starts = []
        char_start = 0
        parts = []
        ends = []
        for line, words in runes[rune]:
            if words:
                starts.append((line, char_start, len(parts)))
            for word in words:
                text.append(word)
                left = 0
                while left < len(word):
                    piece = next(p for p in prefix_index[word[left]] if word.startswith(p, left))
                    left += len(piece)
                    char_start += len(piece)
                    parts.append(piece)
                    ends.append((line, char_start))
        laws[rune] = ("".join(text), starts)
        for line, p, index in starts:
            stop = index + 20
            if stop > len(parts):
                break
            block = parts[index:stop]
            if any(block[j] == block[j - 1] for j in range(1, 20)):
                continue
            end_line, q = ends[stop - 1]
            candidates.append(([rune, p, q, line, end_line], block))
    return laws, candidates


def disjoint(rune, start, stop, occupied):
    return not any(max(start, a) < min(stop, b) for a, b in occupied[rune])


def replay_source_menu(candidates, target, occupied, random):
    for row in target:
        eligible = [(loc, blocks) for loc, blocks in candidates if disjoint(*loc[:3], occupied)]
        loc, blocks = eligible[random.randrange(len(eligible))]
        assert (loc, blocks) == (row["location"], row["blocks"])
        rune, start, stop, _, _ = loc
        occupied[rune].append((start, stop))


def replay_case(cohort, edition, index, book, packets, candidates, laws, occupied):
    alphabet = prepare.ALPHABET[edition]
    positives = packets["units"]
    omission = packets["omissions"]
    v_rows, h_rows = positives["windows"], omission["windows"]
    units = book["units"]
    cap = book["capacity"]
    replay_source_menu(candidates, v_rows, occupied, seeded(cohort, edition, index, "source"))
    bijection = dict(zip(units, permutation(range(83), seeded(cohort, edition, index, "unit-chart"))))
    alias_perm = permutation(range(83), seeded(cohort, edition, index, "omission-chart"))
    slots = list(accumulate(cap, initial=0))
    alias_chart = {letter: alias_perm[slots[i]:slots[i + 1]] for i, letter in enumerate(alphabet)}
    assert bijection == positives["key"] and alias_chart == omission["key"]

    wrong_taken = defaultdict(list)
    for v in v_rows:
        rune, start, stop, _, _ = v["location"]
        wrong_taken[rune].append((start, stop))

    for i, (variable, hidden) in enumerate(zip(v_rows, h_rows)):
        values = variable["blocks"]
        labels = variable["glyphs"]
        raw = "".join(values)
        assert [bijection[value] for value in values] == labels
        rune, start, stop, _, _ = variable["location"]
        assert laws[rune][0][start:stop] == raw

        random_source = seeded(cohort, edition, index, f"omission-window-{i}")
        new_sizes = permutation(map(len, values), random_source)
        pieces = []
        emissions = []
        output = []
        at = 0
        for width in new_sizes:
            part = raw[at:at + width]
            at += width
            pick = random_source.randrange(width)
            allowed = list(alias_chart[part[pick]])
            if output and output[-1] in allowed:
                allowed.remove(output[-1])
            tag = allowed[random_source.randrange(len(allowed))]
            pieces.append(part)
            emissions.append(pick)
            output.append(tag)
        assert (pieces, emissions, output) == (hidden["blocks"], hidden["emission"], hidden["glyphs"])
        assert hidden["location"] == variable["location"]
        assert at == len(raw) and all(a != b for a, b in zip(output, output[1:]))

        if cohort != "primary":
            continue
        renamed = packets["renamed"]["windows"][i]
        renaming = permutation(range(83), seeded(cohort, edition, index, f"rename-window-{i}"))
        assert renaming == renamed["rename"]
        assert [renaming[tag] for tag in labels] == renamed["glyphs"]
        assert renamed["blocks"] == values and renamed["location"] == variable["location"]
        wrong = packets["wrong"]["windows"][i]
        text, starts = laws[rune]
        width = len(raw)
        alternatives = [(line, start) for line, start, _ in starts
                        if start + width <= len(text) and disjoint(rune, start, start + width, wrong_taken)
                        and text[start:start + width] != raw]
        control_rng = seeded(cohort, edition, index, f"wrong-window-{i}")
        line, offset = alternatives[control_rng.randrange(len(alternatives))]
        end = offset + width
        last = max(n for n, s, _ in starts if s < end)
        assert wrong["location"] == [rune, offset, end, line, last]
        assert "".join(wrong["blocks"]) == text[offset:end]
        assert wrong["glyphs"] == labels and list(map(len, wrong["blocks"])) == list(map(len, values))
        wrong_taken[rune].append((offset, end))


def main():
    report = {}
    for edition, location in prepare.CORPUS.items():
        text = (prepare.ROOT / location).read_text(encoding="utf-8-sig")
        verse = prepare.independent_verse(edition, text)
        units = independent_inventory(verse, prepare.ALPHABET[edition])
        laws, candidates = independent_menu(verse, units)
        lines = text.splitlines()
        dropped = Counter(ch for verses in verse.values() for line, _ in verses
                          for ch in lines[line - 1].upper()
                          if ch.isalpha() and ch not in prepare.ALPHABET[edition])
        occupied = defaultdict(list)
        counts = {}
        for cohort, seal_name in (("primary", "seal.json"), ("open", "open_seal.json")):
            sealed = GENERATED / f"{cohort}_{edition}_sealed.json"
            expected = prepare.read(RESULTS / seal_name)["sha256"][sealed.name]
            assert prepare.sha(sealed.read_bytes()) == expected
            book = prepare.read(GENERATED / f"{cohort}_{edition}_answer.json")
            public = prepare.read(GENERATED / f"{cohort}_{edition}_input.json")
            assert book["units"] == public["units"] == units
            packets = defaultdict(dict)
            histograms = Counter()
            glyphs = 0
            for visible, answer in zip(public["packets"], book["packets"]):
                assert (visible["case"], visible["arm"]) == (answer["case"], answer["arm"])
                packets[answer["case"]][answer["arm"]] = answer
                for i, (window, true) in enumerate(zip(visible["windows"], answer["windows"])):
                    source = "".join(true["blocks"])
                    assert window["glyphs"] == true["glyphs"]
                    assert len(window["glyphs"]) == 20 and len(source) == window["length"]
                    assert window["source"] == (source if i < 6 else None)
                    histograms[len(source)] += 1
                    glyphs += len(window["glyphs"])
            for index in range(prepare.CASES):
                replay_case(cohort, edition, index, book, packets[index], candidates, laws, occupied)
            counts[cohort] = dict(packets=len(public["packets"]), glyphs=glyphs,
                                  source_lengths=dict(sorted(histograms.items())))
        report[edition] = dict(candidates=len(candidates), excluded_alpha=dropped, cohorts=counts)
    prepare.write(RESULTS / "source_replay.json", dict(time=prepare.utc(), editions=report))


if __name__ == "__main__":
    main()

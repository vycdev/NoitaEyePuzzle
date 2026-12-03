"""Independently replay placement, controls and random choices in W150 follow-ups."""

import re
import unicodedata
from collections import Counter, defaultdict

import prepare
import source_audit as independent

GENERATED = prepare.GENERATED
RESULTS = prepare.RESULTS


def checked(cohort, edition, seal):
    stem = f"{cohort}_{edition}"
    path = GENERATED / f"{stem}_sealed.json"
    hashes = prepare.read(RESULTS / seal)["sha256"]
    expected = hashes if isinstance(hashes, str) else hashes[path.name]
    assert prepare.sha(path.read_bytes()) == expected
    return prepare.read(GENERATED / f"{stem}_input.json"), prepare.read(GENERATED / f"{stem}_answer.json")


def width_signature(blocks):
    return tuple(sorted(map(len, blocks)))


def replay_candidates(packet, source, true_packet, candidates):
    counts = Counter()

    def distance(item, expected):
        inventory = Counter("".join(item))
        return sum((inventory - expected).values()) + sum((expected - inventory).values())

    forbids = defaultdict(list)
    for row in true_packet["windows"]:
        rune, start, stop, _, _ = row["location"]
        forbids[rune].append((start, stop))
    for options, mask, target in zip(packet["menus"], true_packet["masks"], true_packet["windows"][6:]):
        rune = target["location"][0]
        blocks = target["blocks"]
        expected = "".join(blocks)
        expected_histogram = width_signature(blocks)
        expected_counts = Counter(expected)
        same_width = []
        for location, parts in candidates[expected_histogram]:
            r, p, q = location[:3]
            if independent.disjoint(r, p, q, forbids) and "".join(parts) != expected:
                same_width.append((r != rune, distance(parts, expected_counts), r, p, q))
        ranked = sorted(same_width)
        decoys = []
        for _, _, r, p, q in ranked:
            distinct = source[r][0][p:q]
            if distinct not in decoys:
                decoys.append(distinct)
            if len(decoys) == 8:
                break
        if len(decoys) < 8:
            assert not options and mask is None
            counts["unavailable"] += 1
            continue
        assert options == sorted(decoys + [expected])
        assert options[mask["truth"]] == expected and options[mask["replacement"]] == decoys[-1]
        assert set(mask["wrong"]) == set(decoys)
        counts["cases"] += 1
        counts["wording_options"] += len(options)
    return counts


def replay_random_alias(edition, packet):
    counts = Counter()
    if not packet["available"]:
        return counts
    true = packet["windows"][6:]
    for law in ("random_cuts", "aligned_emission", "deterministic_shadow"):
        for i, (variable, trial) in enumerate(zip(true, packet["arms"][law])):
            generator = independent.seeded("primary", edition, packet["case"], f"{law}-{i}")
            if law == "random_cuts":
                widths = independent.permutation(map(len, variable["blocks"]), generator)
                assert widths == list(map(len, trial["blocks"]))
                offsets = [generator.randrange(width) for width in widths]
            else:
                assert variable["blocks"] == trial["blocks"]
                offsets = [block.index(packet["assigned_letters"][str(glyph)]) for block, glyph
                           in zip(variable["blocks"], variable["glyphs"])]
            assert offsets == trial["positions"]
            glyphs = []
            for j, (block, offset) in enumerate(zip(trial["blocks"], offsets)):
                legal = list(packet["pools"][block[offset]])
                if glyphs and glyphs[-1] in legal:
                    legal.remove(glyphs[-1])
                glyph = variable["glyphs"][j] if law == "deterministic_shadow" else legal[generator.randrange(len(legal))]
                assert glyph in legal
                glyphs.append(glyph)
            assert glyphs == trial["glyphs"]
            counts[law] += len(glyphs)
    return counts


def full_alphabet_verse(text, runes):
    lines = text.splitlines()
    result = {}
    letters = set()
    for rune, rows in runes.items():
        updated = []
        for line, _ in rows:
            normalized = unicodedata.normalize("NFC", unicodedata.normalize("NFC", lines[line - 1]).upper())
            words = tuple(re.findall(r"[^\W\d_]+", normalized))
            assert all(word.isalpha() for word in words)
            letters.update("".join(words))
            updated.append((line, words))
        result[rune] = updated
    return result, "".join(sorted(letters))


def independent_full_inventory(runes, alphabet):
    earlier = [word for rune in range(1, 26) for _, verse in runes[rune] for word in verse]
    ranked = {}
    for size in (2, 3):
        counts = defaultdict(int)
        for word in earlier:
            for start in range(0, len(word) + 1 - size):
                counts[word[start:start + size]] += 1
        ranked[size] = iter(sorted(counts, key=lambda x: (-counts[x], x)))
    values = list(alphabet)
    while len(values) < 83:
        values.append(next(ranked[2 + (len(values) - len(alphabet)) % 2]))
    return values


def main():
    report = {}
    for edition, path in prepare.CORPUS.items():
        text = (prepare.ROOT / path).read_text(encoding="utf-8-sig")
        verse = prepare.independent_verse(edition, text)
        known = independent.independent_inventory(verse, prepare.ALPHABET[edition])
        source, candidates = independent.independent_menu(verse, known)
        by_width = defaultdict(list)
        for location, blocks in candidates:
            by_width[width_signature(blocks)].append((location, blocks))
        occupied = defaultdict(list)
        counts = Counter()
        for cohort, seal in (("primary", "seal.json"), ("open", "open_seal.json")):
            _, answer = checked(cohort, edition, seal)
            for packet in answer["packets"]:
                if packet["arm"] != "units":
                    continue
                for target in packet["windows"]:
                    rune, start, stop, _, _ = target["location"]
                    assert independent.disjoint(rune, start, stop, occupied)
                    occupied[rune].append((start, stop))

        public, secret = checked("menu", edition, "menu_seal.json")
        for allowed, hidden in zip(public["packets"], secret["packets"]):
            if hidden["arm"] == "units":
                independent.replay_source_menu(candidates, hidden["windows"], occupied,
                                               independent.seeded("primary", edition, hidden["case"], "source"))
                counts.update(replay_candidates(allowed, source, hidden, by_width))
                counts["menu_sources"] += len(hidden["windows"])

        public, secret = checked("prediction", edition, "prediction_seal.json")
        for allowed, hidden in zip(public["packets"], secret["packets"]):
            independent.replay_source_menu(candidates, hidden["windows"], occupied,
                                           independent.seeded("primary", edition, hidden["case"], "source"))
            for words, window in zip(allowed["target_words"], hidden["windows"][6:]):
                assert "".join(words) == "".join(window["blocks"])
            counts.update(replay_random_alias(edition, hidden))
            counts["prediction_sources"] += len(hidden["windows"])

        if edition == "EN":
            public, secret = checked("alphabet", edition, "alphabet_seal.json")
            full, letters = full_alphabet_verse(text, verse)
            new_inventory = independent_full_inventory(full, letters)
            assert public["units"] == secret["units"] == new_inventory
            _, updated = independent.independent_menu(full, new_inventory)
            for hidden in secret["packets"]:
                if hidden["arm"] == "units":
                    independent.replay_source_menu(updated, hidden["windows"], occupied,
                                                   independent.seeded("primary", edition, hidden["case"], "source"))
                    counts["alphabet_sources"] += len(hidden["windows"])
        report[edition] = counts
    prepare.write(RESULTS / "followup_replay.json", dict(time=prepare.utc(), editions=report))


if __name__ == "__main__":
    main()

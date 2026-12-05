"""Independently recover source rows and replay every W328 packet and scan."""

import argparse
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
import re
import subprocess
import time
import unicodedata


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RESULTS = ROOT / "results/work/W328"
GENERATED = ROOT / "generated/work_W328"
A = "abcdefghijklmnopqrstuvwxyzåäö"
V = "aeiouyäö"
I = "ai ei oi ui yi äi öi".split()
U = "au eu ou iu ey iy äy öy".split()
POLICIES = ("older", "open")


def read(path):
    return json.loads(path.read_bytes())


def rng_for(stage):
    return random.Random(int(hashlib.sha256(("W328|" + stage).encode()).hexdigest(), 16))


def words(text):
    text = " " + unicodedata.normalize("NFC", text.lower()).replace("’", "'") + " "
    token = ""
    for i, char in enumerate(text[1:-1], 1):
        if char in A or (char in "-'" and text[i - 1] in A and text[i + 1] in A):
            token += char
        elif token:
            yield token
            token = ""
    if token:
        yield token


def rune_source():
    result = {}
    in_body = False
    rune = 0
    source_path = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
    for line, raw in enumerate(source_path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if raw.startswith("*** START"):
            in_body = True
        if raw.startswith("*** END"):
            break
        if not in_body:
            continue
        fields = raw.split()
        n_spaces = len(raw) - len(raw.lstrip())
        if (n_spaces in (2, 4) and len(fields) == 2 and fields[-1].lower() == "runo"
                and set(fields[0].lower()) <= set(A)):
            rune += 1
            result[rune] = []
        elif rune and (line_words := list(words(raw))):
            result[rune].append((line, line_words))
    assert rune == 50
    return result


def prose_source():
    source_path = ROOT / "data/raw/gutenberg_45046_finnish.txt"
    result = {}
    story = 0
    paragraph_index = 0
    first = None
    content = []
    prose = True
    raw_lines = source_path.read_text(encoding="utf-8-sig").splitlines()
    for line, raw in enumerate(raw_lines, 1):
        tag = raw.rstrip().removesuffix(".")
        heading = raw.rstrip() == f"{story + 1}." and tag.isdecimal()
        footer = raw.startswith("End of Project Gutenberg")
        if heading or footer or not raw.strip():
            if content:
                if paragraph_index > 0 and prose and len(content) >= 4:
                    result[first] = (story, content)
                paragraph_index += 1
                content = []
            first = None
            prose = True
            if heading:
                story += 1
                paragraph_index = 0
            if footer:
                break
        elif story:
            if first is None:
                first = line
            prose = prose and not raw[0].isspace()
            content.extend(words(raw))
    assert story == 50
    return result


def phonology(word, rule):
    """Build syllables from a vowel index list and an independent boundary map."""
    all_syllables = []
    for part in re.split("[-']", word):
        vpos = [i for i, char in enumerate(part) if char in V]
        if not vpos:
            return []
        nuclei = []
        cursor = 0
        while cursor < len(vpos):
            position = vpos[cursor]
            width = 1
            if cursor + 1 < len(vpos) and vpos[cursor + 1] == position + 1:
                pair = part[position:position + 2]
                if not nuclei:
                    allowed = pair in I + U + ["ie", "uo", "yö"]
                    if pair == "iy" or (pair == "ey" and not part.startswith("leyh")):
                        allowed = False
                else:
                    if cursor + 2 < len(vpos):
                        is_open = vpos[cursor + 2] - position <= 3
                    else:
                        is_open = position + 2 == len(part)
                    allowed = pair in I or (rule == "open" and is_open and pair in U)
                if allowed or pair[0] == pair[1]:
                    width = 2
            nuclei.append((position, position + width))
            cursor += width
        breaks = [0]
        breaks.extend(max(previous[1], following[0] - 1)
                      for previous, following in zip(nuclei, nuclei[1:]))
        breaks.append(len(part))
        all_syllables.extend((part[lo:hi], end - start == 2 or hi > end)
                             for (lo, hi), (start, end) in zip(zip(breaks, breaks[1:]), nuclei))
    return all_syllables


def check_feet(line_words, rule, crosses=False):
    parsed = [phonology(word, rule) for word in line_words]
    strip = [(long, i == 0) for word in parsed for i, (_, long) in enumerate(word)]
    n = len(strip)
    last_feet = [None] * max(0, 6 - n) + strip[-6:]
    bad_stress = []
    for foot in range(3):
        for slot, expected_long in enumerate((True, False)):
            i = 2 * foot + slot
            unit = last_feet[i]
            if unit is not None and unit[1] and unit[0] != expected_long:
                bad_stress.append(n - 5 + i)
    flags = []
    if n not in (8, 9, 10) or [] in parsed:
        flags.append("syllable_count")
    if bad_stress:
        flags.append("stress_quantity")
    if parsed and len(parsed[-1]) == 1:
        flags.append("final_monosyllable")
    if crosses:
        flags.append("partial_word")
    return {"syllables": n, "failed": flags, "stress_slots": bad_stress}


def literal_encode(tokens, glyph_map):
    glyphs = []
    sidecar = []
    for token in tokens:
        lo = len(glyphs)
        marks = []
        for char in token:
            if char in A:
                glyphs.append(glyph_map[char])
            else:
                assert char in "'-"
                marks.append([len(glyphs) - lo, char])
        sidecar.append([lo, len(glyphs), marks])
    return {"glyphs": glyphs, "sidecar": sidecar}


def coordinates(tokens):
    result = [0]
    for token in tokens:
        result.append(result[-1] + sum(char in A for char in token))
    return result


def physical_scan(tokens, cuts):
    starts = coordinates(tokens)
    assert cuts[0] == starts[0] and cuts[-1] == starts[-1]
    result = []
    covered = []
    for lo, hi in zip(cuts, cuts[1:]):
        whole = []
        partial = False
        sensitive = []
        for i, (start, end) in enumerate(zip(starts, starts[1:])):
            if start >= hi or end <= lo:
                continue
            covered.extend(range(max(start, lo), min(end, hi)))
            if start < lo or end > hi:
                partial = True
                continue
            word = tokens[i]
            whole.append(word)
            old, new = ([part for part, _ in phonology(word, rule)] for rule in POLICIES)
            if old != new:
                sensitive.append([i, word, old, new])
        result.append({
            "range": [lo, hi], "partial": partial, "sensitive": sensitive,
            "scores": {rule: check_feet(whole, rule, partial) for rule in POLICIES},
        })
    assert covered == list(range(starts[-1]))
    return result


def replay_verse_draw(runes, numbers, stage):
    chronological = [(rune, i) for rune in numbers for i in range(len(runes[rune]) - 3)]
    rng_for(stage + "|verse").shuffle(chronological)
    taken = set()
    for rune, start in chronological:
        lines = runes[rune][start:start + 4]
        locations = {(rune, i) for i in range(start, start + 4)}
        if not (taken & locations):
            taken |= locations
            yield rune, lines


def prose_matches(prose, stories, widths):
    """Find each fixed-length support by a two-pointer sweep in each paragraph."""
    by_width = {width: [] for width in widths}
    for line, (story, tokens) in prose.items():
        if story not in stories:
            continue
        ends = coordinates(tokens)
        for width, matches in by_width.items():
            stop = 0
            for start, offset in enumerate(ends):
                while stop < len(ends) and ends[stop] - offset < width:
                    stop += 1
                if stop == len(ends):
                    break
                if ends[stop] - offset == width and stop - start >= 4:
                    matches.append([story, line, start, stop])
    return by_width


def verify_draw_and_scores(runes, prose):
    labels = list(range(29))
    rng_for("chart").shuffle(labels)
    mapping = dict(zip(A, labels))
    checked = {}
    for stage, rune_ids, stories in (
        ("calibration", range(1, 17), range(1, 26)),
        ("holdout", range(26, 51), range(26, 51)),
    ):
        result = read(RESULTS / f"{stage}.json")
        packet_file = GENERATED / f"{stage}_packets.json"
        packets = read(packet_file)
        assert packets["mapping"] == mapping
        assert result["packet_file"]["sha256"] == hashlib.sha256(packet_file.read_bytes()).hexdigest()
        assert len(result["cases"]) == len(packets["packets"]) == 48
        possible = prose_matches(prose, stories, {case["true_cuts"][-1] for case in result["cases"]})
        used = {}
        prose_rng = rng_for(stage + "|prose")
        source_draw = replay_verse_draw(runes, rune_ids, stage)
        scored = Counter()
        decisions = {rule: Counter() for rule in POLICIES}
        eight_rate = Counter()
        histograms = {rule: {} for rule in POLICIES}
        for (rune, block), case, packet in zip(source_draw, result["cases"], packets["packets"]):
            assert [rune, [line for line, _ in block]] == case["verse_origin"] == packet["verse_origin"]
            verse_words = [token for _, tokens in block for token in tokens]
            offsets = coordinates(verse_words)
            ends = [0]
            for _, tokens in block:
                ends.append(ends[-1] + len(tokens))
            true = [offsets[ending] for ending in ends]
            assert true == case["true_cuts"] == packet["true_cuts"]
            width = true[-1]
            matches = [
                candidate for candidate in possible[width]
                if all(candidate[3] <= lo or candidate[2] >= hi
                       for lo, hi in used.get(candidate[1], ()))
            ]
            origin = matches[prose_rng.randrange(len(matches))]
            assert origin == case["prose_origin"] == packet["prose_origin"]
            assert len(matches) == case["eligible_prose_supports"] == packet["eligible_prose_supports"]
            _, line, start, stop = origin
            used.setdefault(line, []).append((start, stop))
            prose_words = prose[line][1][start:stop]
            prose_error, middle = min(
                (sum(abs(actual - target) for actual, target in zip(cuts, true[1:-1])), cuts)
                for cuts in combinations(coordinates(prose_words)[1:-1], 3)
            )
            assert prose_error == case["prose_cut_error"] == packet["prose_cut_error"]
            layouts = {"true": true, "prose": [0, *middle, width]}
            if stage == "holdout":
                layouts["shifted"] = [0, *(offsets[n + 1] for n in ends[1:-1]), width]
                layouts["eight"] = [*range(0, width, 8), width]
            assert layouts == case["cuts"] == packet["cuts"]
            for key, tokens in (("verse", verse_words), ("prose", prose_words)):
                physical = literal_encode(tokens, mapping)
                assert physical == packet[key]
                scored["reencoded_glyphs"] += len(physical["glyphs"])
                scored["word_spans"] += len(physical["sidecar"])
            for arm, cuts in layouts.items():
                rows = physical_scan(prose_words if arm == "prose" else verse_words, cuts)
                assert rows == case["scans"][arm]
                scored["line_frames"] += len(rows)
                for rule in POLICIES:
                    failures = sum(len(row["scores"][rule]["failed"]) for row in rows)
                    assert failures == case["totals"][rule][arm]
                    histograms[rule].setdefault(arm, Counter())[failures] += 1
                    decisions[rule][arm] += failures <= result["thresholds"][rule]
                    if arm == "eight":
                        eight_rate[rule] += 4 * failures <= result["thresholds"][rule] * len(rows)
        if stage == "calibration":
            thresholds = {
                rule: max(t for t in range(-1, 17)
                          if sum(count for failures, count in histograms[rule]["prose"].items()
                                 if failures <= t) <= 2)
                for rule in POLICIES
            }
        else:
            assert dict(eight_rate) == result["eight_rate_matched_passes"]
            qualified = all(
                decisions[rule]["true"] >= 36
                and all(decisions[rule][arm] <= 4 for arm in ("prose", "shifted", "eight"))
                and (decisions[rule]["true"] - decisions[rule]["shifted"]) / 48 >= .1
                for rule in POLICIES
            )
            assert qualified == result["qualified"]
        assert thresholds == result["thresholds"] and decisions == result["passes"]
        assert {rule: {arm: {str(k): v for k, v in counts.items()} for arm, counts in arms.items()}
                for rule, arms in histograms.items()} == result["histograms"]
        checked[stage] = dict(scored)
    return checked


FIXTURES = {
    "hajautua": ("ha-ja-u-tu-a", "ha-jau-tu-a"),
    "hajauttaa": ("ha-ja-ut-taa", "ha-ja-ut-taa"),
    "rakkauden": ("rak-ka-u-den", "rak-kau-den"),
    "rakkaus": ("rak-ka-us", "rak-ka-us"),
    "talous": ("ta-lo-us", "ta-lo-us"),
    "pienien": ("pie-ni-en", "pie-ni-en"),
    "vetäytyä": ("ve-tä-y-ty-ä", "ve-täy-ty-ä"),
    "vihkiytyä": ("vih-ki-y-ty-ä", "vih-kiy-ty-ä"),
    "hauista": ("hau-is-ta", "hau-is-ta"),
    "saa'ani": ("saa-a-ni", "saa-a-ni"),
    "ko'oissa": ("ko-ois-sa", "ko-ois-sa"),
    "kulta-pallo": ("kul-ta-pal-lo", "kul-ta-pal-lo"),
    "leyhkeä": ("leyh-ke-ä", "leyh-ke-ä"),
    "portti": ("port-ti", "port-ti"),
    "vaaka": ("vaa-ka", "vaa-ka"),
    "aivoni": ("ai-vo-ni", "ai-vo-ni"),
}


def audit(runes):
    from metre import scan, syllabify

    for term, examples in FIXTURES.items():
        for rule, expected in zip(POLICIES, examples):
            independent = "-".join(syllable for syllable, _ in phonology(term, rule))
            primary = "-".join(syllable.text for syllable in syllabify(term, rule))
            assert independent == primary == expected, (term, rule, expected, primary, independent)
    line_fixtures = {
        "mieleni minun tekevi": [],
        "aivoni ajattelevi": [],
        "vaka vanha väinämöinen": [],
        "vanha vaka väinämöinen": ["stress_quantity"],
        "vaka vanha väinämö on": ["stress_quantity", "final_monosyllable"],
        "vaka vanha": ["syllable_count", "stress_quantity"],
        "": ["syllable_count"],
    }
    for line, expected in line_fixtures.items():
        for rule in POLICIES:
            assert scan(line.split(), rule) == check_feet(line.split(), rule)
            assert scan(line.split(), rule)["failed"] == expected, (line, rule, expected)
    audited = []
    for rune in range(17, 25):
        for physical, line_words in runes[rune][:4]:
            by_rule = {}
            for rule in POLICIES:
                for word in line_words:
                    ours = [(item.text, item.long) for item in syllabify(word, rule)]
                    assert ours == phonology(word, rule)
                result = check_feet(line_words, rule)
                assert result == scan(line_words, rule)
                by_rule[rule] = {
                    "scan": result,
                    "syllabification": [[part for part, _ in phonology(word, rule)]
                                        for word in line_words],
                }
            audited.append({
                "rune": rune, "physical": physical, "words": line_words, "parsers": by_rule,
                "convention_sensitive": by_rule["older"] != by_rule["open"],
            })
    assert len(audited) == 32
    return {
        "word_fixtures": FIXTURES, "line_fixtures": line_fixtures, "sample": audited,
        "hauista_lexical_alternate": ["ha", "uis", "ta"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("fixtures", "verify"))
    args = parser.parse_args()
    clock = time.monotonic()
    runes = rune_source()
    info = audit(runes)
    print("Fixed audit:", len(info["sample"]), "lines,",
          sum(row["convention_sensitive"] for row in info["sample"]), "convention-sensitive")
    if args.stage == "verify":
        info["physical_replay"] = verify_draw_and_scores(runes, prose_source())
        info["complete_utc"] = subprocess.check_output(
            ["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True
        ).strip()
        info["wall_s"] = round(time.monotonic() - clock, 6)
        with (RESULTS / "replay.json").open("x", encoding="utf-8") as handle:
            json.dump(info, handle, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            handle.write("\n")
        print(info["physical_replay"])


if __name__ == "__main__":
    main()

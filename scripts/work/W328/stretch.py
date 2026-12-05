"""Audit outer anchors and transfer the metrical rules to fresh layouts."""

import argparse
from collections import Counter
from itertools import combinations, islice, product
from pathlib import Path
import re
import time
import unicodedata
import xml.etree.ElementTree as ET
import xml.sax as sax

from adaptive import adaptive_prose_used, adaptive_verse, edge_tables, main_physical
from followups import histogram_dp, json_compatible, split_score, true_support
from metre import ALPHABET, PARSERS, scan
import replay
import screen


DATA = (
    ("skvr01100540", "I1 54"),
    ("skvr01103620", "I1 362"),
    ("skvr07234090", "VII5 3409"),
    ("skvr07233070", "VII5 3307"),
)
RULES = ("strict", "soft", "hard_count")


def all_known_prose(*, include_archive=False, include_donors=False):
    used = adaptive_prose_used()
    result = screen.read_json(screen.RESULTS / "adaptive.json")
    for row in result["cases"]:
        _, line, lo, hi = row["prose_origin"]
        used.setdefault(line, []).append((lo, hi))
    if include_archive:
        result = screen.read_json(screen.RESULTS / "archive.json")
        for row in result["cases"]:
            _, line, lo, hi = row["prose_origin"]
            used.setdefault(line, []).append((lo, hi))
    if include_donors:
        result = screen.read_json(screen.RESULTS / "matched_lines.json")
        for row in result["cases"]:
            for line, lo, hi in row["donors"]["prose"]["origins"]:
                used.setdefault(line, []).append((lo, hi))
    return used


def check_whole_arm(words, cuts, mapping):
    packet = screen.encode(words, mapping)
    assert json_compatible(packet) == replay.literal_encode(words, mapping)
    rows = screen.score_layout(packet, cuts, mapping)
    assert rows == replay.physical_scan(words, cuts)
    return rows


def zero_layouts(words, a, b, scores, oracle):
    histogram = Counter()
    count = 0
    canonical = None
    for cuts in combinations(range(a + 1, b), 3):
        value = sum(scores[i, j] for i, j in zip((a, *cuts), (*cuts, b)))
        histogram[value] += 1
        if value == 0:
            count += 1
            if canonical is None:
                canonical = cuts
    remap = {(i - a, j - a): loss for (i, j), loss in oracle.items() if a <= i < j <= b}
    assert histogram == histogram_dp(remap, b - a, ())
    return sum(histogram.values()), count, canonical


def endpoint_family(words, registered):
    positions = screen.positions(words)
    assert list(positions) == replay.coordinates(words)
    lo, *mid, hi = registered
    menus = ((a, b) for a, b in product(range(lo - 1, lo + 2), range(hi - 1, hi + 2))
             if b - a >= 4)
    menus = list(menus)
    known_width = positions[hi] - positions[lo]
    changes = {rule: {} for rule in PARSERS}
    for rule in PARSERS:
        scores, oracle, _ = edge_tables(words, rule)
        loss = sum(scores[i, j] for i, j in zip(registered, registered[1:]))
        totals = {"known_width": Counter(), "free_width": Counter()}
        witnesses = {"known_width": None, "free_width": None}
        for a, b in menus:
            size, passed, best = zero_layouts(words, a, b, scores, oracle)
            flags = ["free_width"]
            if positions[b] - positions[a] == known_width:
                flags.append("known_width")
            for flag in flags:
                totals[flag]["menu"] += size
                totals[flag]["accepted"] += passed
                if best is not None and (a != lo or b != hi or list(best) != mid):
                    witnesses[flag] = [positions[i] for i in (a, *best, b)]
                if a != lo or b != hi:
                    totals[flag]["wrong_ends"] += passed
                    if a < mid[0] and mid[-1] < b:
                        unchanged = sum(scores[i, j] for i, j in zip((a, *mid), (*mid, b)))
                        totals[flag]["same_inner_cuts"] += unchanged == 0
        changes[rule] = {
            "registered_pass": loss == 0, "registered_glyphs": [positions[i] for i in registered],
            "menus": totals, "witnesses": witnesses, "edge_checks": len(scores),
        }
    return changes


def endpoint_support(case, source, verses, paragraphs):
    if source == "verse":
        rune, physical = case["verse_origin"]
        i = next(i for i, (line, _) in enumerate(verses[rune]) if line == physical[0])
        source_lines = [words for _, words in verses[rune]]
        if not i or i + 4 == len(source_lines):
            return None
        support = [word for line in source_lines[i:i + 4] for word in line]
        words = [source_lines[i - 1][-1], *support, source_lines[i + 4][0]]
        cuts = case["cuts"]["true"]
    else:
        _, line, a, b = case["prose_origin"]
        paragraph = paragraphs[line][1]
        if a == 0 or b == len(paragraph):
            return None
        words = paragraph[a - 1:b + 1]
        cuts = case["cuts"]["prose"]
    offsets = screen.positions(words)
    applied = [offsets.index(cut + offsets[1]) for cut in cuts]
    assert applied[0] == 1 and applied[-1] == len(words) - 1
    return words, applied


def endpoints():
    cases = screen.read_json(screen.RESULTS / "adaptive.json")["cases"]
    packets = screen.read_json(screen.GENERATED / "adaptive_packets.json")
    mapping = packets["mapping"]
    verses = screen.verse_runes()
    paragraphs = replay.prose_source()
    second_verse = replay.rune_source()
    assert json_compatible(verses) == json_compatible(second_verse)
    primary_prose = {para.source_line: (para.story, list(para.words))
                     for para in screen.prose_paragraphs()}
    assert primary_prose == paragraphs
    records = []
    checked = Counter()
    for case, packet in zip(cases, packets["packets"]):
        entry = {"origins": [case["verse_origin"], case["prose_origin"]], "arms": {}}
        for source in ("verse", "prose"):
            support = endpoint_support(case, source, verses, paragraphs)
            if support is None:
                continue
            words, applied = support
            assert replay.literal_encode(words[1:-1], mapping) == packet[source]
            assert replay.literal_encode(words, mapping) == json_compatible(screen.encode(words, mapping))
            entry["arms"][source] = endpoint_family(words, applied)
            checked["glyphs"] += screen.positions(words)[-1]
        records.append(entry)
    stats = {}
    for source in ("verse", "prose"):
        cases = [row["arms"][source] for row in records if source in row["arms"]]
        stats[source] = {
            "eligible": len(cases),
            "registered_pass": {rule: sum(row[rule]["registered_pass"] for row in cases)
                                for rule in PARSERS},
            "menus": {},
        }
        for menu in ("known_width", "free_width"):
            metrics = {rule: Counter() for rule in PARSERS}
            any_wrong = 0
            unchanged = 0
            for row in cases:
                wrong = []
                same = []
                for rule in PARSERS:
                    result = row[rule]["menus"][menu]
                    metrics[rule].update(result)
                    wrong.append(result["accepted"] > row[rule]["registered_pass"])
                    same.append(result["same_inner_cuts"] > 0)
                    metrics[rule]["blocks_with_wrong"] += wrong[-1]
                    metrics[rule]["blocks_with_any_pass"] += result["accepted"] > 0
                any_wrong += any(wrong)
                unchanged += any(same)
            stats[source]["menus"][menu] = {"rules": metrics, "union_wrong": any_wrong,
                                            "union_same_inner_cuts": unchanged}
    verse = stats["verse"]
    qualified = {
        menu: verse["eligible"] >= 224 and min(verse["registered_pass"].values()) >= 192
        and info["union_wrong"] <= 21 for menu, info in verse["menus"].items()
    }
    return {"summary": stats, "qualified": qualified, "verification": checked, "cases": records}


def archive_text(element):
    pieces = [element.text or ""]
    for child in element:
        if child.tag != "{http://www.tei-c.org/ns/1.0}note" and child.get("rend") != "VNSUP":
            pieces.append(archive_text(child))
        pieces.append(child.tail or "")
    return "".join(pieces)


class DiplomaticReader(sax.ContentHandler):
    def __init__(self):
        self.depth = 0
        self.diplomatic = None
        self.in_line = False
        self.skip = None
        self.lines = []
        self.line = []
        self.flags = []

    def startElement(self, name, attrs):
        self.depth += 1
        local = name.rsplit(":", 1)[-1]
        if local == "div" and attrs.get("type") == "text":
            self.diplomatic = self.depth
        if self.diplomatic is None:
            return
        if local == "l":
            self.in_line = True
            self.line = []
            self.flags = [attrs.get("rend") == "V", False]
        if self.in_line and local == "gap":
            self.flags[1] = True
        if self.in_line and self.skip is None and (local == "note" or attrs.get("rend") == "VNSUP"):
            self.skip = self.depth

    def characters(self, content):
        if self.in_line and self.skip is None:
            self.line.append(content)

    def endElement(self, name):
        local = name.rsplit(":", 1)[-1]
        if self.skip == self.depth:
            self.skip = None
        if local == "l" and self.in_line:
            self.lines.append((*self.flags, "".join(self.line)))
            self.in_line = False
        if self.diplomatic == self.depth:
            self.diplomatic = None
        self.depth -= 1


def diplomatic(raw):
    ns = "{http://www.tei-c.org/ns/1.0}"
    div = ET.fromstring(raw).find(f".//{ns}div[@type='text']")
    rows = [(line.get("rend") == "V", any(child.tag == ns + "gap" for child in line.iter()),
             archive_text(line)) for line in div.findall(ns + "l")]
    second = DiplomaticReader()
    sax.parseString(raw, second)
    assert rows == second.lines
    return rows


def normalize_archive(raw):
    cleaned = []
    changed = []
    unsupported = []
    for char in unicodedata.normalize("NFC", raw.lower()):
        if char in "’ʼ′‘":
            cleaned.append("'")
        elif char in "[]⌈⌉⟦⟧":
            continue
        elif char.isalpha() and char not in ALPHABET:
            base = "".join(letter for letter in unicodedata.normalize("NFD", char)
                           if not unicodedata.combining(letter))
            if len(base) == 1 and base in ALPHABET:
                changed.append([char, base])
                cleaned.append(base)
            else:
                unsupported.append(char)
        else:
            cleaned.append(char)
    text = "".join(cleaned)
    parts = screen.tokenize(text)
    assert list(parts) == list(replay.words(text))
    return parts, changed, unsupported


def archived_blocks(key, title):
    path = screen.GENERATED / f"{key}.xml"
    source = diplomatic(path.read_bytes())
    finished = []
    running = []
    exclusions = Counter()
    orthography = []
    for ordinal, (verse, has_gap, raw) in enumerate(source, 1):
        words, changes, unsupported = normalize_archive(raw)
        if changes or unsupported or any(mark in raw for mark in "[]⌈⌉⟦⟧"):
            orthography.append({"line": ordinal, "projected": changes, "unsupported": unsupported,
                                "editorial_brackets": sum(char in "[]⌈⌉⟦⟧" for char in raw)})
        excluded = None
        if not verse:
            excluded = "nonverse"
        elif has_gap or re.search(r"\.{3,}|…|[-–—]\s*[-–—]", raw):
            excluded = "gap"
        elif unsupported or not words:
            excluded = "unencodable"
        if excluded:
            running = []
            exclusions[excluded] += 1
        else:
            running.append((ordinal, words))
            if len(running) == 4:
                finished.append(running)
                running = []
    selected = list(finished)
    screen.rng(f"archive|{title}|verse").shuffle(selected)
    return selected[:12], {
        "source": f"https://aineistot.finlit.fi/exist/apps/skvr/api/document/main/{key}.xml",
        "sha": screen.fingerprint(path), "diplomatic_lines": len(source),
        "eligible_disjoint_blocks": len(finished), "omissions": exclusions,
        "orthography": orthography,
    }


def simple_totals(grade):
    return {rule: {arm: screen.total(rows, rule) for arm, rows in grade.items()}
            for rule in PARSERS}


def cuts_forward(wc, ends):
    return [0, *(ends[i + 1] for i in wc[1:-1]), ends[-1]]


def archive():
    paragraphs = [para for para in screen.prose_paragraphs() if para.story >= 26]
    used = all_known_prose(include_donors=True)
    rng = screen.rng("archive|prose")
    chart = screen.chart()
    cases, packets, catalogue = [], [], {}
    for key, title in DATA:
        blocks, metadata = archived_blocks(key, title)
        catalogue[title] = metadata
        for block in blocks:
            tokens, wc = true_support(block)
            ends = screen.positions(tokens)
            true = [ends[index] for index in wc]
            prose, control_cuts, origin, penalty, count = screen.sample_prose(paragraphs, true, used, rng)
            cuts = {"true": true, "prose": control_cuts, "shifted": cuts_forward(wc, ends),
                    "eight": [*range(0, ends[-1], 8), ends[-1]]}
            scans = {arm: check_whole_arm(prose if arm == "prose" else tokens, bound, chart)
                     for arm, bound in cuts.items()}
            zero = {}
            for name, words in (("verse", tokens), ("prose", prose)):
                zero[name] = {}
                for rule in PARSERS:
                    scores, oracle, _ = edge_tables(words, rule)
                    menu, accepted, _ = zero_layouts(words, 0, len(words), scores, oracle)
                    zero[name][rule] = {"menu": menu, "admitted": accepted}
            cases.append({
                "record": title, "verse_positions": [line for line, _ in block], "prose_origin": origin,
                "prose_cut_error": penalty, "eligible_prose_supports": count, "cuts": cuts,
                "totals": simple_totals(scans), "adaptive_zero": zero,
            })
            packets.append({"verse": screen.encode(tokens, chart), "prose": screen.encode(prose, chart),
                            "scans": scans})
    overall = {}
    strata = {"all": cases, **{title: [row for row in cases if row["record"] == title]
                               for _, title in DATA}}
    for name, sections in strata.items():
        overall[name] = {
            threshold: {rule: {arm: sum(row["totals"][rule][arm] <= threshold for row in sections)
                               for arm in screen.ARMS} for rule in PARSERS}
            for threshold in (0, 2)
        }
    decision = {
        t: len(cases) == 48 and all(
            passed["true"] >= 36 and max(passed[a] for a in screen.ARMS[1:]) <= 4
            and 10 * (passed["true"] - passed["shifted"]) >= 48
            for passed in overall["all"][t].values()
        ) for t in (0, 2)
    }
    adaptive_counts = {}
    for name in ("verse", "prose"):
        adaptive_counts[name] = {}
        for rule in PARSERS:
            counts = [row["adaptive_zero"][name][rule] for row in cases]
            adaptive_counts[name][rule] = {
                "menu": sum(row["menu"] for row in counts),
                "any_match": sum(row["admitted"] > 0 for row in counts),
                "any_wrong": sum(row["admitted"] > (case["totals"][rule]["true" if name == "verse"
                                                                          else "prose"] == 0)
                                 for row, case in zip(counts, cases)),
            }
    output = screen.GENERATED / "archive_packets.json"
    screen.write_json(output, {"chart": chart, "packets": packets})
    return {"qualified": decision, "counts": overall, "adaptive": adaptive_counts,
            "sources": catalogue, "packet_file": screen.fingerprint(output), "cases": cases}


def decide(total, count_failures, partial, policy):
    if policy == "strict":
        return total == 0
    if policy == "soft":
        return total <= 2
    return count_failures == partial == 0 and total <= 2


def arm_decisions(rows):
    by_rule = {}
    for rule in PARSERS:
        summaries = [row["scores"][rule]["failed"] for row in rows]
        total = sum(map(len, summaries))
        count_bad = sum("syllable_count" in failures for failures in summaries)
        partial = sum("partial_word" in failures for failures in summaries)
        by_rule[rule] = {policy: decide(total, count_bad, partial, policy) for policy in RULES}
    return by_rule


def hybrid_menus(words, reference):
    offsets = screen.positions(words)
    original = tuple(offsets.index(cut) for cut in reference[1:-1])
    n = len(words)
    result = {}
    for rule in PARSERS:
        losses, oracle, count = edge_tables(words, rule)
        observed = {policy: 0 for policy in RULES}
        trials = 0
        for cuts in combinations(range(1, n), 3):
            total = split_score(losses, n, cuts)
            bad = split_score(count, n, cuts)
            trials += 1
            for policy in RULES:
                observed[policy] += decide(total, bad, 0, policy)
        reference_total, reference_bad = split_score(losses, n, original), split_score(count, n, original)
        plain = histogram_dp(oracle, n, ())
        assert sum(plain.values()) == trials
        assert plain[0] == observed["strict"] and sum(plain[k] for k in (0, 1, 2)) == observed["soft"]
        allowed_edges = {edge: cost if not count[edge] else 20 for edge, cost in oracle.items()}
        hard_hist = histogram_dp(allowed_edges, n, ())
        assert sum(hard_hist[k] for k in (0, 1, 2)) == observed["hard_count"]
        result[rule] = {
            "menu": trials, "admits": observed,
            "wrong": {policy: observed[policy] - decide(reference_total, reference_bad, 0, policy)
                      for policy in RULES},
        }
    return result


def hard_count_source_replay(cases, packets, prior, mapping):
    assistant_source = replay.rune_source()
    candidate_starts = [(rune, i) for rune, lines in assistant_source.items() if rune >= 26
                        for i in range(len(lines) - 3)]
    replay.rng_for("hard_count|verse").shuffle(candidate_starts)
    taken = set(prior)
    drawn = []
    for rune, i in candidate_starts:
        lines = assistant_source[rune][i:i + 4]
        ids = [line for line, _ in lines]
        if not taken.intersection(ids):
            taken.update(ids)
            drawn.append((rune, ids, lines))
        if len(drawn) == len(cases):
            break
    assert len(drawn) == len(cases) == len(packets) == 256
    prose = replay.prose_source()
    widths = {case["cuts"]["true"][-1] for case in cases}
    choices = replay.prose_matches(prose, range(26, 51), widths)
    used = all_known_prose(include_archive=True, include_donors=True)
    randomizer = replay.rng_for("hard_count|prose")
    verified = Counter()
    for (rune, ids, lines), row, packet in zip(drawn, cases, packets):
        verse, wc = true_support(lines)
        assert [rune, ids] == row["verse_origin"]
        assert row["cuts"]["true"] == [replay.coordinates(verse)[i] for i in wc]
        viable = [opt for opt in choices[row["cuts"]["true"][-1]]
                  if all(opt[3] <= lo or opt[2] >= hi for lo, hi in used.get(opt[1], ()))]
        origin = viable[randomizer.randrange(len(viable))]
        assert origin == row["prose_origin"] and len(viable) == row["eligible_prose_supports"]
        _, line, lo, hi = origin
        used.setdefault(line, []).append((lo, hi))
        control = prose[line][1][lo:hi]
        penalty, middle = min(
            (sum(abs(actual - target) for actual, target in zip(cuts, row["cuts"]["true"][1:-1])),
             cuts)
            for cuts in combinations(replay.coordinates(control)[1:-1], 3)
        )
        assert row["cuts"]["prose"] == [0, *middle, row["cuts"]["true"][-1]]
        assert row["prose_cut_error"] == penalty
        for name, words in (("verse", verse), ("prose", control)):
            obs = replay.literal_encode(words, mapping)
            assert obs == json_compatible(packet[name])
            verified["glyphs"] += len(obs["glyphs"])
        verified["cases"] += 1
    return dict(verified)


def hard_count():
    runes = screen.verse_runes()
    late = screen.read_json(screen.RESULTS / "adaptive.json")["cases"]
    prior = main_physical() | {line for row in late for line in row["verse_origin"][1]}
    verse_draw = adaptive_verse(runes, screen.rng("hard_count|verse"), prior)
    paragraphs = [para for para in screen.prose_paragraphs() if para.story >= 26]
    used = all_known_prose(include_archive=True, include_donors=True)
    rng = screen.rng("hard_count|prose")
    mapping = screen.chart()
    cases, packets = [], []
    for rune, block in islice(verse_draw, 256):
        verse, wc = true_support(block)
        ends = screen.positions(verse)
        true = [ends[i] for i in wc]
        prose, control, origin, penalty, n = screen.sample_prose(paragraphs, true, used, rng)
        cuts = {"true": true, "prose": list(control), "forward": cuts_forward(wc, ends),
                "backward": [0, *(ends[i - 1] for i in wc[1:-1]), ends[-1]]}
        arms = {arm: arm_decisions(check_whole_arm(prose if arm == "prose" else verse, bound, mapping))
                for arm, bound in cuts.items()}
        combined = {"verse": hybrid_menus(verse, true), "prose": hybrid_menus(prose, control)}
        cases.append({
            "verse_origin": [rune, [physical for physical, _ in block]],
            "prose_origin": origin, "eligible_prose_supports": n, "prose_cut_error": penalty,
            "cuts": cuts, "fixed_arms": arms, "adaptive": combined,
        })
        packets.append({"verse": screen.encode(verse, mapping), "prose": screen.encode(prose, mapping)})
    verified = hard_count_source_replay(cases, packets, prior, mapping)
    summary = {}
    for rule in PARSERS:
        summary[rule] = {}
        for policy in RULES:
            menu_pass = {
                source: sum(row["adaptive"][source][rule]["admits"][policy] > 0 for row in cases)
                for source in ("verse", "prose")
            }
            menu_wrong = {
                source: sum(row["adaptive"][source][rule]["wrong"][policy] > 0 for row in cases)
                for source in ("verse", "prose")
            }
            fixed = {arm: sum(row["fixed_arms"][arm][rule][policy] for row in cases) for arm in cuts}
            summary[rule][policy] = {"fixed": fixed, "adaptive_any": menu_pass,
                                     "adaptive_wrong": menu_wrong}
    decisions = {}
    for policy in RULES:
        decisions[policy] = all(
            rates["fixed"]["true"] >= 192
            and max(rates["fixed"][arm] for arm in ("forward", "backward", "prose")) <= 21
            and rates["adaptive_wrong"]["verse"] <= 21 and rates["adaptive_any"]["prose"] <= 21
            for rates in (summary[rule][policy] for rule in PARSERS)
        )
    output = screen.GENERATED / "hard_count_packets.json"
    screen.write_json(output, {"chart": mapping, "packets": packets})
    return {"qualified": decisions, "summary": summary, "verified": verified,
            "packet_file": screen.fingerprint(output), "cases": cases}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    tasks = {"endpoints": endpoints, "archive": archive, "hard_count": hard_count}
    parser.add_argument("task", choices=tasks)
    args = parser.parse_args()
    clock = time.monotonic()
    value = tasks[args.task]()
    value["complete_utc"] = screen.utc()
    value["wall_s"] = round(time.monotonic() - clock, 6)
    value["code"] = screen.fingerprint(Path(__file__))
    screen.write_json(screen.RESULTS / f"{args.task}.json", value)
    print({key: value for key, value in value.items() if key not in ("cases", "sources")})


if __name__ == "__main__":
    main()

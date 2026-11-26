"""Run the frozen Noita closing-field practice and conditional Eye stages."""

import argparse
from collections import Counter
from itertools import combinations
import json
from random import Random

from ef1844_setup import (OUT, REL, check, clock, confirm, deadline_for, digest,
                         framing, pin, q90, read, write)
from ef1844_stat import ANCHORS, DRAW_COUNT, PAIRS, patterns, shifts, summarize

NAMES = ("last", "penultimate")


def inspect_round_trip(text, cipher, reset, moves, readers, frame, overwritten):
    from cz1759_model import physical_windows, prefix_lengths
    from fm1577_common import decrypt

    assert decrypt(cipher, reset, moves, readers) == text
    assert prefix_lengths(cipher) == [tuple(row) for row in frame["opening_pairs"]]
    windows = []
    for i, s, j, t, width in frame["planted_windows"]:
        kept = min(width, overwritten[i] - s, overwritten[j] - t)
        if kept > 0:
            windows.append((i, s, j, t, kept))
    assert not physical_windows(dict(n=len(reset), ciphertext=cipher),
                                dict(q=reset, T=moves, plaintext=text), windows)
    return sum(window[-1] for window in windows)


def render_trailer(cipher, seed, size, tick):
    rng = Random(seed)
    while True:
        tick()
        labels = rng.sample(range(size), len(cipher))
        if all(label != row[-1] for row, label in zip(cipher, labels, strict=True)):
            return [row + [label] for row, label in zip(cipher, labels, strict=True)]


def make_packet(source, key, frame, trailer, donor, closing, members, offsets, tick, audit):
    from fm1577_common import encrypt

    tick()
    reset, moves, readers = key
    text = [row.copy() for row in source]
    starts = [len(row) for row in text]
    if closing:
        for i in members:
            starts[i] -= closing
            text[i][-closing:] = donor[-closing:]
    cipher = encrypt(text, reset, moves, readers)
    copy_cells = inspect_round_trip(text, cipher, reset, moves, readers, frame, starts)
    encoded_repeat_pairs = 0
    if closing:
        canonical = [patterns(cipher[i][-closing:]) for i in members]
        assert all(row == canonical[0] for row in canonical)
        encoded_repeat_pairs = sum(a == b for a, b in combinations(canonical[0], 2))
    packet = render_trailer(cipher, trailer, len(reset), tick) if trailer is not None else cipher
    assert list(map(len, packet)) == frame["lengths"]
    assert all(x != y for body in packet for x, y in zip(body, body[1:]))
    result = summarize(packet, offsets, audit=audit)
    return dict(result, glyph_sha256=digest(packet), round_trip_chars=sum(map(len, text)),
                survived_copy_cells=copy_cells, planted_encoded_e=encoded_repeat_pairs)


def build_deck(tag, spec, practice, books, offsets, tick):
    from el1774_model import Practice, paired_moves, verify_archive_predicates
    from ls1748_data import alphabet, encode
    from nj1775_model import bank

    tick()
    lang, index_string = tag.split("/")
    index = int(index_string)
    law = "L1249" if index % 2 == 0 else "W4"
    frame = practice["frame"]
    book = practice["books"][f"{lang}{index // 2 % 2}"]
    builder = Practice(frame, books)
    source, source_offsets = builder.source(book, spec["text"])
    readers = bank("no-adjacent", spec["readers"])
    reset, _, moves, _, rejected = paired_moves(law, readers, readers, spec["key"], tick)
    verify_archive_predicates(law, reset, moves, readers)
    trailer = spec["trailer"] if index % 4 in (2, 3) or index == 9 else None
    if trailer is not None:
        source = [row[:-1] for row in source]
    corpus = encode(books[book["id"]], alphabet(len(reset)))
    start, stop = len(corpus) // 4, 3 * len(corpus) // 4
    size = max(practice["doses"])
    # The archive alphabet places the space last for a 27-symbol stream.
    space, = encode(" ", alphabet(len(reset)))
    rng = Random(spec["donor"])
    while True:
        tick()
        first = rng.randrange(start, stop - size + 1)
        donor = list(corpus[first:first + size])
        if donor[-1] != space:
            break
    subset = sorted(Random(spec["subset"]).sample(range(len(source)), 4))
    arms = {}
    for coverage, size in [(0, 0), *((c, k) for c in practice["coverages"]
                                      for k in practice["doses"])]:
        members = subset if coverage == 4 else list(range(len(source))) if coverage else []
        arms[f"{coverage}/{size}"] = make_packet(
            source, (reset, moves, readers), frame, trailer, donor, size, members, offsets, tick,
            audit=tag in ("en/0", "en/2", "fi/0", "fi/2") and size in (0, 6, 10, 15),
        )
    return dict(tag=tag, law=law, book=book["id"], source_offsets=source_offsets,
                key_sha256=digest([reset, moves, readers]), row_rejections=rejected,
                trailer=trailer is not None, donor_offset=first, subset=subset, arms=arms)


def thresholds(records, excluding=None):
    eligible = [deck for deck in records if deck["tag"] != excluding]
    cutoffs = {lang: q90([deck["arms"]["0/0"]["score"] for deck in eligible
                         if deck["tag"].startswith(lang + "/")]) for lang in ("en", "fi")}
    shifted = max(deck["arms"]["0/0"]["shifted_q90"] for deck in eligible)
    return dict(unshifted_90th_by_language=cutoffs, max_shifted_90th=shifted,
                strict_lower_limit=max(shifted, *cutoffs.values()))


def flagged(result, reference, spec):
    return result["tail"] <= spec["max_shifted_tail"] and result["score"] > reference["strict_lower_limit"]


def mark_pilot(records, protocol):
    decision = protocol["decision"]
    for deck in records:
        reference = thresholds(records, excluding=deck["tag"])
        for arm in deck["arms"].values():
            arm["flag"] = flagged(arm, reference, decision)
        deck["reference"] = reference
    all_arms = records[0]["arms"].keys()
    cohorts = {lang: [deck for deck in records if deck["tag"].startswith(lang + "/")]
               for lang in ("en", "fi")}
    flags = {lang: {arm: sum(deck["arms"][arm]["flag"] for deck in decks) for arm in all_arms}
             for lang, decks in cohorts.items()}
    sizes = protocol["practice"]["doses"]
    minimum = decision["minimum_flags_10_each_language"]
    smallest = {}
    for c in protocol["practice"]["coverages"]:
        smallest[str(c)] = {
            group: next((k for k in sizes if all(flags[lang][f"{c}/{k}"] >= minimum
                                                for lang in languages)), None)
            for group, languages in (("en", ["en"]), ("fi", ["fi"]), ("both", ["en", "fi"]))
        }
    passes = all(flags[lang]["9/10"] >= minimum and
                 flags[lang]["0/0"] <= decision["maximum_flags_0_each_language"] for lang in cohorts)
    return flags, smallest, passes


def pilot(revision):
    from en1840_pilot import books

    assert not (OUT / "PILOT.json").exists()
    protocol = confirm(revision, practice_only=True)
    events = [json.loads(line) for line in (OUT / "CLOCK.jsonl").read_text().splitlines()]
    assert any(row["event"] == "stage1_pushed" and row.get("revision") == revision
               for row in events)
    if any(row["event"] == "stage2_start" for row in events):
        deadline = deadline_for(2)
        clock("stage2_retry_pre_score", deadline, freeze_revision=revision)
    else:
        deadline = deadline_for(2, start=True)
    practice = protocol["practice"]
    sources = books({"pilot": practice})
    offsets = shifts(protocol["null"]["seed"])
    records = []
    for tag, spec in sorted(practice["seeds"].items()):
        records.append(build_deck(tag, spec, practice, sources, offsets, lambda: check(deadline)))
        print(f"Checked practice deck {tag} ({len(records)}/20)", flush=True)
    flags, smallest, passes = mark_pilot(records, protocol)
    arms = [arm for record in records for arm in record["arms"].values()]
    write("PILOT.json", dict(
        freeze_revision=revision, practice_decks=len(records), practice_packets=len(arms),
        round_trip_chars=sum(arm["round_trip_chars"] for arm in arms),
        shift_bank_sha256=digest(offsets.tolist()), flags=flags, smallest_8_of_10=smallest,
        zero_reference=thresholds(records), records=records, pass_power=passes,
        next_stage="AUTHORIZED" if passes else "SKIPPED_BY_POWER_RULE", eye_score_opened=False))
    clock("stage2_complete", deadline, practice_packets=len(arms), pass_power=passes, eye_score_opened=False)
    if not passes:
        clock("stage3_skipped", deadline, reason="Frozen bilingual ten-letter pilot failed.",
              eye_score_opened=False)


def crib_templates(packet, names, details):
    """Report all maximal message groups with matching repeat-bearing suffixes."""
    candidates = []
    for anchor in ANCHORS:
        maximum = max(value[0] for value in details[anchor])
        for length in range(maximum, 1, -1):
            groups = {}
            suffixes = [body[-(anchor+length):len(body)-anchor] for body in packet]
            for i, glyphs in enumerate(suffixes):
                if len(glyphs) == length and len(set(glyphs)) < length:
                    groups.setdefault(tuple(patterns(glyphs)), []).append(i)
            for pattern, members in groups.items():
                if len(members) < 2 or any(
                    item["anchor"] == NAMES[anchor] and set(members) <= set(item["ids"])
                    for item in candidates
                ):
                    continue
                candidates.append(dict(anchor=NAMES[anchor], length=length, pattern=pattern, ids=members,
                                       messages=[names[i] for i in members],
                                       bijections=[dict(pair=[names[i], names[j]],
                                                        arrows=sorted(set(zip(suffixes[i], suffixes[j],
                                                                              strict=True))))
                                                   for i, j in combinations(members, 2)]))
    return candidates


def eye(revision):
    protocol = confirm(revision)
    power = read(OUT / "PILOT.json")
    assert revision == power["freeze_revision"] and power["pass_power"]
    assert not (OUT / "EYE.json").exists()
    deadline = deadline_for(3, start=True)
    packet, names, _ = framing()
    assert digest(packet) == read(OUT / "STAGE0.json")["framing"]["body_sha256"]
    offsets = shifts(protocol["null"]["seed"])
    assert digest(offsets.tolist()) == power["shift_bank_sha256"]
    result = summarize(packet, offsets, pair_details=True, audit=True)
    details = result.pop("pairs")
    result["pairs"] = {NAMES[a]: [dict(pair=[names[i], names[j]], length=length, e=e)
                                for (i, j), (length, e, _) in zip(PAIRS, details[a], strict=True)]
                       for a in ANCHORS}
    result["anchor_tails"] = [(1 + count) / (1 + DRAW_COUNT) for count in result["anchor_exceedances"]]
    result["anchor_max_adjusted_tails"] = [(1 + count) / (1 + DRAW_COUNT)
                                           for count in result["anchor_max_adjusted_exceedances"]]
    reference = thresholds(power["records"])
    result["practice_reference"] = reference
    unshifted = [deck["arms"]["0/0"]["score"] for deck in power["records"]]
    result["practice_unshifted_score_histogram"] = dict(sorted(Counter(unshifted).items()))
    result["practice_at_or_below_fraction"] = sum(v <= result["score"] for v in unshifted) / len(unshifted)
    result["pass"] = flagged(result, reference, protocol["decision"])
    result["templates"] = crib_templates(packet, names, details) if result["pass"] else []
    write("EYE.json", dict(result, freeze_revision=revision, eye_score_opened=True,
                           pilot_pin=pin(REL / "PILOT.json")))
    clock("stage3_complete", deadline, score=result["score"], tail=result["tail"],
          passed=result["pass"], eye_score_opened=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("pilot", "eye"))
    parser.add_argument("revision")
    args = parser.parse_args()
    (pilot if args.stage == "pilot" else eye)(args.revision)

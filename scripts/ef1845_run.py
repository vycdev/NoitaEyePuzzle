"""Replay development, run fresh practice and conditionally score the Eye ends."""

import argparse
from collections import Counter
from itertools import combinations
from statistics import median
from unittest.mock import patch

import ef1844_run as parent
import ef1845_stat as stronger
from ef1844_stat import ANCHORS, DRAW_COUNT, PAIRS, nominal, patterns, shifts, summarize
from ef1845_setup import (BASE, OUT, PARENT, REL, check, checkpoint, confirm, digest, events,
                          framing, fresh_sources, pin, read, stage, write)
from en1840_pilot import books as archived_books


DECISION = {"max_shifted_tail": 0.01}
DEVELOPMENT_DOSES = tuple(range(5, 16))
A_FIELDS = ("score", "exceedances", "tail", "shifted_q90", "anchor_scores",
            "anchor_exceedances", "anchor_max_adjusted_exceedances")
META_FIELDS = ("glyph_sha256", "round_trip_chars", "survived_copy_cells", "planted_encoded_e")


def locate(summary, pair_details, planted, depth, trailer, lengths, arm):
    anchor = max(ANCHORS, key=lambda a: summary["anchor_scores"][a])
    rows = pair_details[anchor]
    weights = ([e > 0 for _, e, _ in rows] if arm == "A" else summary["pair_weights"][anchor])
    best = max(range(len(PAIRS)), key=lambda p: (weights[p], *rows[p][:2]))
    i, j = PAIRS[best]
    length, e, _ = rows[best]
    members = i in planted and j in planted
    overlaps = []
    for m in (i, j):
        end = lengths[m] - anchor
        plant_end = lengths[m] - trailer
        overlaps.append(max(0, min(end, plant_end) - max(end - length, plant_end - depth))
                        if m in planted else 0)
    return dict(anchor=parent.NAMES[anchor], pair=[i, j], length=length, e=e,
                length_error=length - depth, both_planted=members, overlap=overlaps,
                covers_80_percent=members and 5 * min(overlaps) >= 4 * depth)


def build(tag, seed, practice, sources, offsets, deadline, candidates, *, locations=False):
    """Use the unmodified 1844 builder and inject a scorer at its existing boundary."""
    make = parent.make_packet
    tested = set(practice["doses"])
    # Its donor width is max(doses). Keep the historical 20-token draw, and
    # don't make packets for the extra width marker.
    assert practice["donor_width"] == 20 and max(tested) <= 20
    build_spec = dict(practice, doses=sorted(tested | {practice["donor_width"]}))

    def selected_packet(source, key, frame, trailer, donor, closing, members, bank, tick, audit):
        if closing and closing not in tested:
            return None

        def combined(packet, bank, *, audit=False):
            result = summarize(packet, bank, audit=audit)
            if candidates:
                result["stronger"] = stronger.summarize(
                    packet, bank, candidates, audit=audit, retain_pairs=bool(closing and locations))
            if closing and locations:
                details = nominal(packet)
                result["location"] = locate(result, details, members, closing, trailer is not None,
                                            frame["lengths"], "A")
                for score in result.get("stronger", {}).values():
                    score["location"] = locate(score, details, members, closing, trailer is not None,
                                               frame["lengths"], "B")
                    score.pop("pair_weights")
                    score.pop("pair_joint_exceedances")
            return result

        with patch.object(parent, "summarize", combined):
            return make(source, key, frame, trailer, donor, closing, members, bank, tick, audit)

    with patch.object(parent, "make_packet", selected_packet):
        record = parent.build_deck(tag, seed, build_spec, sources, offsets, lambda: check(deadline))
    record["arms"] = {label: row for label, row in record["arms"].items() if row is not None}
    return record


def score_records(records, candidate):
    """Reuse the unchanged step 1844 leave-one-deck-out and flag decisions."""
    if candidate is None:
        return [dict(tag=record["tag"], arms=record["arms"]) for record in records]
    return [dict(tag=record["tag"], arms={label: row["stronger"][candidate]
                                          for label, row in record["arms"].items()})
            for record in records]


def count_flags(records, labels):
    counts = {lang: Counter() for lang in ("en", "fi")}
    for deck in records:
        refs = parent.thresholds(records, excluding=deck["tag"])
        lang, _ = deck["tag"].split("/")
        for label in labels:
            score = deck["arms"][label]
            score["flag"] = parent.flagged(score, refs, DECISION)
            counts[lang][label] += score["flag"]
        deck["reference"] = refs
    return {lang: dict(count) for lang, count in counts.items()}


def development():
    deadline = stage(1)
    assert not (OUT / "DEVELOPMENT.json").exists()
    archived = read(PARENT / "PROTOCOL.json")
    pilot = read(PARENT / "PILOT.json")
    practice = dict(archived["practice"], doses=list(DEVELOPMENT_DOSES), donor_width=20)
    offsets = shifts(archived["null"]["seed"])
    assert digest(offsets.tolist()) == pilot["shift_bank_sha256"]
    sources = archived_books(dict(pilot=practice))
    old_decks = {deck["tag"]: deck for deck in pilot["records"]}
    records = []
    for tag, seeds in sorted(practice["seeds"].items()):
        row = build(tag, seeds, practice, sources, offsets, deadline, stronger.CANDIDATES)
        old = old_decks[tag]
        for key in ("tag", "book", "law", "source_offsets", "donor_offset",
                    "key_sha256", "row_rejections", "trailer", "subset"):
            assert row[key] == old[key], (tag, key)
        for label, score in row["arms"].items():
            for key in (*A_FIELDS, *META_FIELDS):
                assert score[key] == old["arms"][label][key], (tag, label, key)
        records.append(row)
        print(f"Replayed development deck {tag} ({len(records)}/20)", flush=True)
    labels = list(records[0]["arms"])
    counts = {name: count_flags(score_records(records, name), labels) for name in stronger.CANDIDATES}
    selected = next((dict(score=name, target=dose) for dose in DEVELOPMENT_DOSES
                     for name in stronger.CANDIDATES
                     if all(counts[name][lang][f"9/{dose}"] >= 9
                            and counts[name][lang]["0/0"] <= 1 for lang in ("en", "fi"))), None)
    write("DEVELOPMENT.json", dict(
        parent=BASE, selection=stronger.CANDIDATES, doses=list(DEVELOPMENT_DOSES),
        cutoffs=dict(all_nine=9, zeros=1), selected=selected, counts=counts,
        decks=len(records), parent_packets_replayed=sum(len(row["arms"]) for row in records),
        parent_summary_fields_verified=[*A_FIELDS, *META_FIELDS],
        replayed_deck_hashes={row["tag"]: row["key_sha256"] for row in records},
        fresh_packets_generated=False, eye_score_opened=False,
    ))
    checkpoint("stage1_development_complete", deadline, selected=selected)


def localization(records, label):
    groups = {}
    for lang in ("en", "fi"):
        selected = [deck["arms"][label]["location"] for deck in records
                    if deck["tag"].startswith(lang + "/") and deck["arms"][label]["flag"]]
        errors = [v["length_error"] for v in selected]
        groups[lang] = dict(flags=len(selected), covers_80_percent=sum(v["covers_80_percent"] for v in selected),
                            both_planted=sum(v["both_planted"] for v in selected),
                            error_median=median(errors) if errors else None,
                            error_min=min(errors, default=None), error_max=max(errors, default=None))
    return groups


def practice(revision):
    deadline = stage(2, start=True, revision=revision)
    assert not (OUT / "PILOT.json").exists()
    assert any(row["event"] == "stage1_pushed" and row["revision"] == revision for row in events())
    protocol = confirm(revision, practice_only=True)
    pins = read(REL / "STAGE0.json")
    stage0_plan = pins["source_plan"]
    spec = protocol["practice"]
    candidates = tuple(protocol["arms"][name]["score"] for name in protocol["arms"] if name != "A")
    sources = fresh_sources(spec["books"])
    offsets = shifts(protocol["null"]["seed"])
    old = read(PARENT / "PILOT.json")
    historical_keys = {row["key_sha256"] for row in old["records"]}
    historical_glyphs = {score["glyph_sha256"] for row in old["records"] for score in row["arms"].values()}
    records = []
    for tag, seeds in sorted(spec["seeds"].items()):
        deck = build(tag, seeds, spec, sources, offsets, deadline, candidates, locations=True)
        for key in ("book", "source_offsets", "donor_offset"):
            assert deck[key] == stage0_plan[tag][key]
        assert deck["key_sha256"] not in historical_keys
        assert not historical_glyphs.intersection(score["glyph_sha256"] for score in deck["arms"].values())
        records.append(deck)
        historical_keys.add(deck["key_sha256"])
        print(f"Checked fresh deck {tag} ({len(records)}/20)", flush=True)

    results = {}
    for arm, setup in protocol["arms"].items():
        target = setup["target"]
        all_nine, four = f"9/{target}", f"4/{target}"
        view = score_records(records, None if arm == "A" else setup["score"])
        counts = count_flags(view, ("0/0", all_nine, four))
        passes = all(counts[lang][all_nine] >= protocol["power"]["minimum_all_nine"]
                     and counts[lang]["0/0"] <= protocol["power"]["maximum_zero"]
                     for lang in ("en", "fi"))
        results[arm] = dict(target=target, flags=counts, pass_power=passes,
                            zero_reference=parent.thresholds(view),
                            location={label: localization(view, label) for label in (all_nine, four)})
    checks = [row for deck in records for row in deck["arms"].values()]
    write("PILOT.json", dict(
        freeze_revision=revision, shift_bank_sha256=digest(offsets.tolist()), results=results,
        fresh_decks=len(records), round_trip_packets=len(checks),
        round_trip_chars=sum(row["round_trip_chars"] for row in checks), records=records,
        matches_1844_keys_or_packets=0, eye_score_opened=False,
    ))
    passing = [arm for arm, result in results.items() if result["pass_power"]]
    checkpoint("stage2_complete", deadline, passing=passing, packets=len(checks), eye_score_opened=False)


def body_span(lengths, member, anchor, width):
    end = lengths[member] - anchor
    return end - width, end


def overlaps(pair, width, anchor, lengths, windows):
    """Report side containment separately from alignment with the same window."""
    i, j = pair
    s, end_i = body_span(lengths, i, anchor, width)
    t, end_j = body_span(lengths, j, anchor, width)
    aligned, inside = [], []
    left, right = [], []
    for window in windows:
        wi, wj, a, b, n = (window[key] for key in ("i", "j", "s", "t", "n"))
        for m, x, y, found in ((i, s, end_i, left), (j, t, end_j, right)):
            for w, start in ((wi, a), (wj, b)):
                if w == m and (common := min(y, start + n) - max(x, start)) > 0:
                    found.append(dict(id=window["id"], overlap=common, contains=common == width))
        if (wi, wj) == (j, i):
            wi, wj, a, b = wj, wi, b, a
        if (wi, wj) == (i, j) and b - a == t - s:
            common = min(end_i, a + n) - max(s, a)
            if common > 0:
                aligned.append(dict(id=window["id"], overlap=common))
                if common == width:
                    inside.append(window["id"])
    return dict(spans=[[s, end_i], [t, end_j]], aligned_windows=aligned,
                inside_aligned_windows=inside, side_windows=[left, right])


def windows():
    original = read("results/overlap_1251_20261110/WINDOWS.json")
    retained = [original["windows"][index] for index in original["selections"]["S3"]]
    repaired = read("results/editcells_1267_20261110/REPAIRED_CONTRACT.json")
    union = repaired["selections"]["U"]["original_windows"]
    assert [row for row in union if row["id"] < 18] == retained
    return union


def templates(packet, names, details, raw, arm, archived):
    """Build maximal compatible groups with score-contributing pair support."""
    found = []
    lengths = list(map(len, packet))
    for a in ANCHORS:
        nominated = {pair for p, pair in enumerate(PAIRS)
                     if (details[a][p][1] > 0 if arm == "A"
                         else raw["pair_joint_exceedances"][a][p] <= 8)}
        if arm == "B":
            best = max(range(len(PAIRS)),
                       key=lambda p: (raw["pair_weights"][a][p], *details[a][p][:2]))
            nominated.add(PAIRS[best])
        for width in range(max(v[0] for v in details[a]), 1, -1):
            groups = {}
            slices = [body[s:t] for body, (s, t) in
                      zip(packet, (body_span(lengths, i, a, width) for i in range(9)), strict=True)]
            for i, glyphs in enumerate(slices):
                if len(glyphs) == width:
                    groups.setdefault(tuple(patterns(glyphs)), []).append(i)
            for pattern, members in groups.items():
                pairs = list(combinations(members, 2))
                support = [pair for pair in pairs if pair in nominated]
                if (not support or (arm == "A" and len(set(pattern)) == width)
                        or any(group["anchor"] == parent.NAMES[a] and set(members) <= set(group["ids"])
                               for group in found)):
                    continue
                found.append(dict(anchor=parent.NAMES[a], length=width, pattern=pattern,
                                  ids=members, messages=[names[i] for i in members],
                                  support_pairs=[[names[i], names[j]] for i, j in support],
                                  bijections=[dict(pair=[names[i], names[j]], arrows=sorted(
                                      set(zip(slices[i], slices[j], strict=True))),
                                      windows=overlaps((i, j), width, a, lengths, archived))
                                      for i, j in pairs]))
    return found


def eye(revision):
    pilot = read(REL / "PILOT.json")
    passing = [arm for arm, result in pilot["results"].items() if result["pass_power"]]
    assert pilot["freeze_revision"] == revision
    if not passing:
        deadline = stage(3, start=True)
        checkpoint("stage3_skipped", deadline, reason="Neither arm passed fresh practice",
                   eye_score_opened=False)
        return
    assert not any(row["event"] == "eye_score_started" for row in events())
    assert not (OUT / "EYE.json").exists()
    deadline = stage(3, start=True, revision=revision)
    protocol = confirm(revision)
    shifts_bank = shifts(protocol["null"]["seed"])
    assert digest(shifts_bank.tolist()) == pilot["shift_bank_sha256"]
    packet, names, _ = framing()
    assert digest(packet) == read(REL / "STAGE0.json")["framing"]["body_sha256"]
    lengths = list(map(len, packet))
    known = windows()
    checkpoint("eye_score_started", deadline, arms=passing)
    details = nominal(packet)
    rows = {}
    for a in ANCHORS:
        rows[parent.NAMES[a]] = [dict(pair=[names[i], names[j]], length=length, e=e,
                                     windows=overlaps((i, j), length, a, lengths, known))
                                for (i, j), (length, e, _) in zip(PAIRS, details[a], strict=True)]
    output = {}
    bar = (protocol["eye"]["max_tail_if_two_pass"] if len(passing) == 2
           else protocol["eye"]["max_tail_if_one_pass"])
    for arm in passing:
        check(deadline)
        code = protocol["arms"][arm]["score"]
        if arm == "A":
            result = summarize(packet, shifts_bank, pair_details=True, audit=True)
            assert result.pop("pairs") == details
        else:
            result = stronger.summarize(packet, shifts_bank, (code,), audit=True, retain_pairs=True)[code]
        view = score_records(pilot["records"], None if arm == "A" else code)
        reference = parent.thresholds(view)
        assert reference == pilot["results"][arm]["zero_reference"]
        zero = [deck["arms"]["0/0"] for deck in view]
        zeros = [item["score"] for item in zero]
        passed = parent.flagged(result, reference, {"max_shifted_tail": bar})
        output[arm] = dict(result, practice_reference=reference, pass_eye=passed,
                           practice_unshifted_score_histogram=dict(sorted(Counter(zeros).items())),
                           practice_at_or_below_fraction=sum(v <= result["score"] for v in zeros) / len(zeros),
                           anchor_zero_percentiles=[sum(v["anchor_scores"][a] <= result["anchor_scores"][a]
                                                        for v in zero) / len(zero) for a in ANCHORS],
                           anchor_tails=[(1 + n) / (1 + DRAW_COUNT) for n in result["anchor_exceedances"]],
                           anchor_max_adjusted_tails=[(1 + n) / (1 + DRAW_COUNT)
                                                     for n in result["anchor_max_adjusted_exceedances"]],
                           templates=templates(packet, names, details, result, arm, known) if passed else [])
    write("EYE.json", dict(freeze_revision=revision, pilot_pin=pin(REL / "PILOT.json"),
                          eye_score_opened=True, opened=passing, multiplicity_tail_bar=bar,
                          arms=output, pairs=rows, pair_order="1844 engine-order combinations"))
    checkpoint("stage3_complete", deadline, opened=passing,
               eye_pass={arm: value["pass_eye"] for arm, value in output.items()}, eye_score_opened=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("development", "practice", "eye"))
    parser.add_argument("revision", nargs="?")
    args = parser.parse_args()
    if args.action == "development":
        development()
    else:
        (practice if args.action == "practice" else eye)(args.revision)

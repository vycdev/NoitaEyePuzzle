"""Measure wrong crib spread on local known-key 83-card practice decks."""

from collections import defaultdict
from itertools import combinations
import csv

from cr1768_geometry import closure, opening_edges, partition, seed_indices, window_edges
from fm1577_common import decrypt, encrypt, legal
from ft1578_runtime import ROOT, pin, read, verify

WIDTH = "results/oraclewidth2_1766_20261125"
FRAMING = "results/commtrim_1761_20261125/PROTOCOL.json"
LANGUAGES = ("en", "fi")
LAWS = ("L1249", "W4", "W8", "free")
TRIM = (9, 9)
ARMS = ("openings", "maximal", "trimmed", "true")


def known_packets(seal, detect, tick):
    """Read the sealed local archive, or draw the same 1766 holdout ordinals."""
    path = ROOT / seal["path"]
    wanted = [f"holdout/{lang}/{i}/{law}"
              for lang in LANGUAGES for i in range(10) for law in LAWS]
    if path.is_file():
        verify(seal)
        selected = {case["tag"]: case for case in read(path) if case["tag"] in wanted}
        assert set(selected) == set(wanted)
        return [selected[tag] for tag in wanted], "sealed 1766 holdout packet archive"

    # Match 1766 source labels, books, and key seeds. No old workflow stage or
    # solver is needed and nothing is written under the 1766 directory.
    from unittest.mock import patch
    import sq1764_run as previous
    from ow1766_run import seed

    maker = previous.Plants()
    cases = []
    for lang in LANGUAGES:
        for i in range(10):
            label = f"holdout/{lang}/{i}"
            with patch.object(previous, "seed", seed):
                text, _ = maker.source(label, f"{lang}{i % 2}")
            for law in LAWS:
                tick()
                tag = f"{label}/{law}"
                packet, key, _ = maker.plant(law, text, seed(tag + "/key"))
                cases.append(dict(tag=tag, packet=packet, key=key, oracle=maker.copies,
                                  maximal=detect(packet["ciphertext"])))
    return cases, "regenerated in memory from the 1766 holdout labels and seeds"


def check_packet(case, geo, oracle, prefix_lengths, detect):
    from hashlib import sha256

    packet, key = case["packet"], case["key"]
    cipher, n, readers = (packet[k] for k in ("ciphertext", "n", "sites"))
    q, rows, text = (key[k] for k in ("q", "T", "plaintext"))
    assert n == 83 and sorted(q) == list(range(n))
    assert readers == [a * n // len(rows) for a in range(len(rows))]
    assert all(sorted(row) == list(range(n)) for row in rows)
    assert all((row[dest] + 1) % n != readers[letter]
               for letter, row in enumerate(rows) for dest in readers)
    law = case["tag"].rsplit("/", 1)[1]
    if law != "free":
        assert all(legal(row, letter, readers, law, n) for letter, row in enumerate(rows))
    if law.startswith("W"):
        width = int(law[1:])
        assert [sum(i != old for i, old in enumerate(row)) for row in rows] == (
            [0] + [width] * (len(rows) - 1))
    assert list(map(len, cipher)) == list(map(len, text)) == geo["lengths"]
    assert encrypt(text, q, rows, readers) == cipher
    assert decrypt(cipher, q, rows, readers) == text
    assert prefix_lengths(cipher) == prefix_lengths(text) == list(map(tuple, geo["opening_pairs"]))
    assert all(x != y for body in cipher for x, y in zip(body, body[1:]))
    assert list(map(tuple, case["oracle"])) == oracle and len(oracle) == 18
    for a, u, b, v, width in oracle:
        assert text[a][u:u + width] == text[b][v:v + width]
    maximal = list(map(tuple, case["maximal"]))
    assert maximal == detect(cipher)
    flat = [letter for body in text for letter in body]
    return flat, maximal, dict(
        tag=case["tag"], cards=n, cells=len(flat), messages=len(text),
        cipher_sha256=sha256(bytes(g for body in cipher for g in body)).hexdigest(),
        plaintext_sha256=sha256(bytes(flat)).hexdigest(),
        known_key_round_trip=True, detector_signature_replay=True, verified_true_windows=len(oracle),
    )


def spread(labels, p0_known, supplied, text):
    """Preserve guaranteed opening values and audit conflicting copy classes."""
    anchors = defaultdict(list)
    for i in sorted(p0_known):
        anchors[labels[i]].append(text[i])
    known = closure(labels, supplied)
    inferred = known - p0_known
    if not inferred:
        assert known == p0_known

    wrong, strict_wrong, contradicted = set(), set(), set()
    conflict_classes = {group for group, values in anchors.items() if len(set(values)) > 1}
    for i in inferred:
        group = labels[i]
        if group in conflict_classes:
            contradicted.add(i)
        if anchors[group][0] != text[i]:
            wrong.add(i)
            if group not in conflict_classes:
                strict_wrong.add(i)
    propagated = len(known) - len(supplied)
    strict_propagated = propagated - len(contradicted)
    return dict(
        supplied=len(supplied), opening_fixed=len(p0_known), fixed=len(known),
        propagated=propagated, copy_propagated=len(inferred), wrong=len(wrong),
        wrong_fraction=len(wrong) / propagated if propagated else 0,
        copy_wrong_fraction=len(wrong) / len(inferred) if inferred else 0,
        distinct_true_letters_wrong=len({text[i] for i in wrong}),
        conflict_classes=len(conflict_classes), contradicted_new_positions=len(contradicted),
        conflict_abstained_fixed=len(known) - len(contradicted),
        conflict_abstained_propagated=strict_propagated,
        conflict_abstained_wrong=len(strict_wrong),
        conflict_abstained_wrong_fraction=len(strict_wrong) / strict_propagated if strict_propagated else 0,
        within_one_percent=bool(propagated) and 100 * len(wrong) <= propagated,
    )


def summarize(rows, targets):
    def span(field):
        values = [row[field] for row in rows]
        return [min(values), max(values)]

    propagated = sum(row["propagated"] for row in rows)
    wrong = sum(row["wrong"] for row in rows)
    copy = sum(row["copy_propagated"] for row in rows)
    return dict(
        plants=len(rows), fixed_range=span("fixed"), propagated_range=span("propagated"),
        copy_propagated_range=span("copy_propagated"), wrong_range=span("wrong"),
        distinct_true_letters_wrong_range=span("distinct_true_letters_wrong"),
        wrong_fraction_range=span("wrong_fraction"), total_propagated=propagated,
        total_copy_propagated=copy, total_wrong=wrong,
        pooled_wrong_fraction=wrong / propagated if propagated else 0,
        pooled_copy_wrong_fraction=wrong / copy if copy else 0,
        conflict_plants=sum(row["conflict_classes"] > 0 for row in rows),
        conflict_abstained_fixed_range=span("conflict_abstained_fixed"),
        total_conflict_abstained_wrong=sum(row["conflict_abstained_wrong"] for row in rows),
        at_most_one_percent=sum(row["within_one_percent"] for row in rows),
        fixed_at_target={goal: sum(row["fixed"] >= goal for row in rows) for goal in targets},
        within_one_percent_and_at_target={
            goal: sum(row["fixed"] >= goal and row["within_one_percent"] for row in rows)
            for goal in targets
        },
    )


def practice(geo, cells, labels, reach, out, record, tick):
    from cr1413_common import definitions

    scanner = dict(defaultdict=defaultdict, combinations=combinations)
    scanner_path = ROOT / "scripts/cz1759_model.py"
    definitions(scanner_path, {"prefix_lengths", "signature_hits"}, scanner)
    env = read(ROOT / FRAMING)["framing"]
    assert geo["lengths"] == env["lengths"] and geo["opening_pairs"] == env["opening_pairs"]
    oracle = list(map(tuple, env["planted_windows"]))
    assert oracle == [tuple(row[k] for k in ("i", "s", "j", "t", "n")) for row in geo["S3"]["windows"]]

    scenarios, plans = {}, defaultdict(list)
    for plan in reach["targets"]:
        if plan["goal"] not in (720, 840):
            continue
        seeds = frozenset(seed_indices(plan, cells, labels["P0"]))
        scenario = scenarios.setdefault(seeds, f"S{len(scenarios) + 1:02d}")
        plans[scenario].append(plan)
    primary = {scenario for scenario, cases in plans.items()
               if any(plan["profile"] == "none" and plan["mode"] == "whole_plus_prefix" for plan in cases)}
    seal_path = ROOT / WIDTH / "STAGE2_SEAL.json"
    generated = read(seal_path)["generated"]
    seal = generated["holdout_packets"]
    record("PRACTICE_PLAN", status="SPECIFIED", framed_source=pin(ROOT / FRAMING),
           archive_seal=pin(seal_path), archive_packets=seal, detector_replay=pin(scanner_path),
           selected_ordinals=list(range(10)), laws=LAWS, languages=LANGUAGES,
           primary_law="L1249", trim_each_end=TRIM, arms=ARMS, primary_scenarios=sorted(primary),
           primary_rule="Trimmed wrong share at most 1% of all newly inferred positions on at least 8/10 plants per language for each primary shape. Also count the plants passing all primary shapes together, and the plants meeting the recall target.",
           conflict_rule="Fill openings first. Preserve every correctly supplied or opening-implied letter. For newly reached cells choose the first opening-fixed anchor of the component in message order. Count contradictions, and also audit the result of abstaining on each conflicting component.",
           comparator="Always supply the true synthetic letters at the coordinates chosen from the Eye structure. Use solely the proved openings and the indicated detector/true copy spans, with no Eye background mask imposed on a practice deck.",
           scenarios=plans)
    cases, source = known_packets(seal, scanner["signature_hits"], tick)
    assert len(cases) == 80
    if source.startswith("sealed"):
        history = generated["holdout"]
        verify(history)
        peer_hashes = {item["tag"]: (item["ciphertext_sha256"], item["text_sha256"])
                       for item in read(ROOT / history["path"])}
    else:
        peer_hashes = {}

    opening = opening_edges(geo["opening_pairs"])
    p0 = labels["P0"]
    verified, rows = [], defaultdict(list)
    for case in cases:
        tick()
        text, maximal, audit = check_packet(
            case, geo, oracle, scanner["prefix_lengths"], scanner["signature_hits"])
        if peer_hashes:
            assert (audit["cipher_sha256"], audit["plaintext_sha256"]) == peer_hashes[case["tag"]]
        verified.append(audit)
        left, right = TRIM
        trimmed = [(a, u + left, b, v + left, width - left - right)
                   for a, u, b, v, width in maximal if width > left + right]
        partitions = {
            arm: partition(cells, opening + window_edges(windows))
            for arm, windows in zip(ARMS, ([], maximal, trimmed, oracle), strict=True)
        }
        assert partitions["openings"] == p0
        _, lang, ordinal, law = case["tag"].split("/")
        for seeds, scenario in scenarios.items():
            p0_known = closure(p0, seeds)
            for arm, part in partitions.items():
                result = spread(part, p0_known, seeds, text)
                if arm in ("openings", "true"):
                    assert result["wrong"] == result["conflict_classes"] == 0
                rows[law].append(dict(language=lang, ordinal=int(ordinal),
                                      scenario=scenario, arm=arm, **result))
    groups = defaultdict(list)
    for law, data in rows.items():
        with (out / f"PRACTICE_{law}.csv").open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(data[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(data)
        for row in data:
            groups[law, row["language"], row["arm"], row["scenario"]].append(row)
    summary = {law: {lang: {} for lang in LANGUAGES} for law in LAWS}
    joint = {}
    for (law, lang, arm, scenario), group in groups.items():
        assert len(group) == 10
        targets = sorted({plan["goal"] for plan in plans[scenario]})
        summary[law][lang].setdefault(scenario, {})[arm] = summarize(group, targets)
    for law in LAWS:
        joint[law] = {}
        for lang in LANGUAGES:
            passed = [
                all(groups[law, lang, "trimmed", scenario][ordinal]["within_one_percent"]
                    for scenario in primary)
                for ordinal in range(10)
            ]
            joint[law][lang] = sum(passed)
    record("STAGE2", status="PASS", packet_source=source, packets=len(verified),
           round_trip_cells=len(verified) * len(cells), verified=verified,
           distinct_shapes=len(scenarios), primary_scenarios=sorted(primary),
           rows=sum(map(len, rows.values())), summary=summary,
           joint_trim_pass_count=joint,
           trimmed_quality_gate_pass=all(joint["L1249"][lang] >= 8 for lang in LANGUAGES))

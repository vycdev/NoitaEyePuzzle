"""Verify every inferred pair and compute independent exact held-out swap ranks."""

from collections import Counter
import json
import random
import time

from exposure_replay import compact_source, independent_fit
from replay import BULK, MARKS, RESULTS, exact_signed_tail, load, replay_sources, sha


SEED = "20261209:W445:ordinal"


def reservations():
    used = {}
    cohorts = (
        load(BULK / "main_truth.json")["editions"],
        load(BULK / "exposure_truth.json")["wide"]["editions"],
        load(BULK / "omission_truth.json")["base"]["editions"],
    )
    for source in cohorts:
        for edition, packets in source.items():
            spans = used.setdefault(edition, [])
            for packet in packets:
                for index, (rune, start, _) in enumerate(packet["roots"]):
                    spans.append([rune, start, start + packet["bodies"][index]["used_words"]])
    return used


def clustered_reference(tapes, source, edition, packet):
    altered = []
    signs = []
    for index, (tape, body) in enumerate(zip(tapes, source)):
        flip = random.Random(f"{SEED}:cluster:{edition}:{packet}:{index}").randrange(2)
        signs.append(flip)
        moved = {}
        if flip:
            for x, y, _ in body["arms"]["plant"]["partner"]:
                moved[x], moved[y] = tape[y], tape[x]
        altered.append([moved.get(pos, label) for pos, label in enumerate(tape)])
    return altered, signs


def reconstruct_sites(tape, a, b):
    membership = {label: 1 for label in a} | {label: -1 for label in b}
    pending = None
    kept, deferred = [], []
    f = r = 0
    for pos in range(24, len(tape)):
        tag = tape[pos]
        if tag not in membership:
            continue
        if pending is None:
            pending = [pos, tag]
            continue
        old_pos, old_tag = pending
        site = [old_pos, pos, old_tag, tag]
        if 1 < pos - old_pos < 5 and membership[old_tag] != membership[tag]:
            kept.append(site)
            f += membership[old_tag] > 0
            r += membership[old_tag] < 0
        else:
            deferred.append(site)
        pending = None
    return [kept, deferred, pending], [f, r]


def count_tail(n, forward):
    if n <= 18:
        numerator = sum(bin(state).count("1") >= forward for state in range(1 << n))
        return [numerator, 1 << n], "enumeration"
    coefficients = [1]
    for _ in range(n):
        coefficients = [a + b for a, b in zip([0] + coefficients, coefficients + [0])]
    return [sum(coefficients[forward:]), sum(coefficients)], "integer recurrence"


def main():
    start = time.monotonic()
    path = BULK / "ordinal_tapes.json"
    score_path = BULK / "ordinal_balanced.json"
    seal = (BULK / "ordinal_balanced.sha256").read_text().strip()
    assert seal == sha(score_path)
    score = load(score_path)
    assert sha(path) == score["input_sha256"]
    tapes = load(path)
    truth = load(BULK / "ordinal_truth.json")
    original = {base: tapes[ticket] for ticket, (base, arm, _) in truth["lookup"].items() if arm != "cluster"}
    audited = replay_sources(original, truth["base"], extra=reservations())

    rows = {}
    checks = Counter()
    for ticket, (base, arm, signs) in truth["lookup"].items():
        edition, packet, role = truth["base"]["lookup"][base]
        if arm == "cluster":
            altered, reconstructed = clustered_reference(original[base], audited[edition][packet], edition, packet)
            assert altered == tapes[ticket] and reconstructed == signs
        else:
            assert role == arm
        naming = truth["base"]["editions"][edition][packet]["naming"]
        a0, b0 = ([naming[tag] for tag in MARKS[:3]], [naming[tag] for tag in MARKS[3:]])
        fit, train_d, menu = independent_fit([tape[24:] for tape in tapes[ticket][:6]])
        a1, b1 = fit
        inferred = score["records"][ticket]
        assert [list(a1), list(b1)] == inferred["fit"]
        assert (train_d, menu) == (inferred["training_d"], inferred["menu"])

        actual = []
        oracle = []
        for body_index, tape in enumerate(tapes[ticket][6:], 6):
            sites, count = reconstruct_sites(tape, a1, b1)
            assert sites == inferred["sites"][body_index - 6]
            assert count == inferred["counts"][body_index - 6]
            actual.append(count)
            truth_sites, truth_count = reconstruct_sites(tape, a0, b0)
            oracle.append(truth_count)
            if arm != "phase":
                arm_for_sites = "plant" if arm == "cluster" else arm
                expected = audited[edition][packet][body_index]["arms"][arm_for_sites]["partner"]
                assert [hit[:2] for hit in truth_sites[0]] == [mark[:2] for mark in expected]
                assert not truth_sites[1] and truth_sites[2] is None
                checks["recovered_all_planted_sites"] += 1
        n = sum(f + r for f, r in actual)
        forward = sum(f for f, _ in actual)
        tail, method = count_tail(n, forward)
        assert tail == inferred["tail"] and n == inferred["n"]
        call = n >= 5 and 20 * tail[0] <= tail[1]
        assert call == inferred["call"]
        checks[method] += 1
        oracle_n = sum(f + r for f, r in oracle)
        oracle_tail, _ = count_tail(oracle_n, sum(f for f, _ in oracle))
        rows[ticket] = {
            "edition": edition, "packet": packet, "arm": arm, "roles": fit, "menu": menu,
            "call": call, "call12": call and n >= 12, "truth": set(a0) == set(a1) and set(b0) == set(b1),
            "union": set(a0 + b0) == set(a1 + b1), "tail": tail, "n": n, "actual": actual,
            "oracle_n": oracle_n, "oracle_tail": oracle_tail, "oracle": oracle,
            "body_tail": exact_signed_tail([f - r for f, r in actual]),
            "sites": inferred["sites"], "cluster_signs": signs,
        }
    with (RESULTS / "ordinal_replay.json").open("x", encoding="utf-8") as file:
        json.dump({"seal": seal, "checks": checks, "sources": compact_source(audited), "rows": rows}, file,
                  separators=(",", ":"), sort_keys=True)
        file.write("\n")
    print(f"{len(rows)} exact ordinal traces, {dict(checks)}, {time.monotonic() - start:.3f} s")


if __name__ == "__main__":
    main()

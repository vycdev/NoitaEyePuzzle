"""Check nested samples and residue matching, then independently refit selected cases."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path
import json
import time

from replay import (
    BULK, MENUS, RESULTS, ROOT, audit_anchors, audit_encryption, context_vectors, corpus,
    max_score, read, replay_accuracy, replay_period, role_weights, sha, utc,
)

DOSES = ("1", "4", "16")
END_IN = 48
END_OUT = 96


def occupied(bodies):
    return [Counter(zip((index % 8 for index in range(len(body))), body)) for body in bodies]


def fit_counts(packet, period, fit):
    incoming_end, outgoing_end = packet["split"]
    bodies = packet["bodies"]
    views = [
        context_vectors(bodies[:incoming_end], period, False),
        context_vectors(bodies[incoming_end:outgoing_end], period, True),
    ]
    tested = occupied(bodies[outgoing_end:])
    summed = Counter()
    for phase, stored in enumerate(fit["phases"]):
        trained = [view[phase] for view in views]
        expect = [
            label for label in sorted(trained[0].keys() & trained[1].keys())
            if min(sum(view[label]) for view in trained) >= 3
            and any((residue, label) in counts
                    for residue in range(phase, 8, period) for counts in tested)
        ]
        assert expect == stored["eligible"]
        assigned = [dict(stored[view]) for view in ("incoming", "outgoing")]
        chosen = [[view[glyph] for glyph in expect] for view in assigned]
        summed["eligible"] += len(expect)
        summed["agreements"] += sum(a == b for a, b in zip(*chosen))
        summed["majority"] += max(roles.count(value) for roles in chosen for value in (0, 1))
    count, hit, majority = [summed[key] for key in ("eligible", "agreements", "majority")]
    score = str(Fraction(hit - majority, count)) if count else None
    assert (count, hit, majority, score) == tuple(fit[col] for col in ("eligible", "agreements", "majority", "score"))


def audit_residue(phase_packet, residue_packet, phase, residue, history):
    assert phase["charts"] == residue["charts"]
    plen = phase["period"]
    for original, altered, row, phase_row in zip(
            phase["source"], residue["source"], residue["bodies"], phase["bodies"]):
        assert row["window"] == phase_row["window"]
        assert [original[0], original[-1]] == [altered[0], altered[-1]]
        assert occupied([original]) == occupied([altered])
        long = row["history"][:]
        for position, letter in enumerate(altered):
            long.append(history["charts"][long[position]][letter])
        assert all(long[i] != long[i - 1] for i in range(plen + 1, len(long)))
    assert phase_packet.keys() == residue_packet.keys()
    for dose in phase_packet:
        before, after = phase_packet[dose]["bodies"], residue_packet[dose]["bodies"]
        assert [b[0] for b in before] == [b[0] for b in after]
        assert [b[-1] for b in before] == [b[-1] for b in after]
        assert occupied(before) == occupied(after)


def independent_oracle(packet, truth, fit):
    weights = role_weights(packet, truth, fit)
    totals = [sum(pair[role] for pair in weights.values()) for role in (0, 1)]
    if not all(totals):
        return None
    loss = Fraction()
    for field in ("incoming", "outgoing"):
        options = []
        for phase, row in enumerate(fit["phases"]):
            yes = no = Fraction()
            for glyph, predicted in row[field]:
                pair = weights.get((phase, glyph))
                if pair:
                    yes += pair[1 - predicted] / totals[1 - predicted]
                    no += pair[predicted] / totals[predicted]
            options.append((yes, no))
        loss += min(map(sum, product(*options)))
    return str(1 - loss / 4)


def run():
    began, clock = utc(), time.perf_counter()
    cutoff = read(RESULTS / "DOSE_CUTOFF.json")["cutoffs"]
    final = read(RESULTS / "DOSE_BLIND.json")
    grouped = {dose: defaultdict(list) for dose in DOSES}
    sign = defaultdict(dict)
    counts = defaultdict(int)
    names = []
    for split in ("development", "blind"):
        seal = read(RESULTS / f"DOSE_{split.upper()}_SEAL.json")
        names.extend(seal["generation"]["runes"])
    poems = {
        locale: corpus(ROOT / f"data/reference_texts/kalevala_{language}_pg{number}.txt", locale, names)
        for locale, language, number in (("EN", "english", 5186), ("FI", "finnish", 7000))
    }
    for split in ("development", "blind"):
        seal = read(RESULTS / f"DOSE_{split.upper()}_SEAL.json")
        expected = {**seal["generation"], "predictions": seal["predictions"]}
        contents = {}
        for part in ("inputs", "answers", "predictions"):
            path = BULK / f"dose_{split}_{part}.json"
            assert sha(path) == expected[part]
            contents[part] = read(path)
        matches = defaultdict(dict)
        for key, settings in contents["inputs"].items():
            truth = contents["answers"][key]
            predictions = contents["predictions"][key]
            lang, arm, base, number = (truth[item] for item in ("language", "arm", "period", "trio"))
            if settings is None:
                assert predictions is None and "issue" in truth
                counts[f"{split}_capped_packets"] += 1
                for dose in DOSES:
                    if split == "development" and arm != "phase":
                        grouped[dose][f"{lang}_{arm}"].append("-1")
                    elif split == "blind":
                        assert final["cases"][dose][key]["issue"] == truth["issue"]
                continue
            matches[lang, base, number][arm] = (settings, truth)
            counts[f"{split}_packets"] += 1
            full_in = settings["16"]["bodies"]
            src = truth["source"]
            # The 16-dose fit includes 96 training and only the first three held-out bodies.
            chopped = {**truth, "source": src[:END_OUT + 3], "bodies": truth["bodies"][:END_OUT + 3]}
            counts[f"{split}_replayed_letters"] += audit_encryption(
                {"bodies": full_in}, chopped, poems[lang],
            )
            for dose, packet in settings.items():
                a, b = packet["split"]
                assert packet["bodies"] == full_in[:a] + full_in[END_IN:END_IN + a] + full_in[END_OUT:]
                retained_truth = {**truth, "source": src[:a] + src[END_IN:END_IN + a] + src[END_OUT:END_OUT + 3]}
                audit_anchors(packet, retained_truth)
                fitted = predictions[dose]
                for period in MENUS:
                    fit_counts(packet, int(period), fitted[period])
                    counts[f"{split}_score_replays"] += 1
                    if split == "blind" and dose == "16" and arm == "phase" and number <= 2:
                        assert replay_period(packet, int(period)) == fitted[period]
                        counts["dense_medoid_replays"] += 1
                score, winners = max_score(fitted)
                if split == "development" and arm != "phase":
                    grouped[dose][f"{lang}_{arm}"].append(str(score) if score is not None else "-1")
                if split == "blind":
                    test = final["cases"][dose][key]
                    assert test["winners"] == winners
                    fit = fitted[str(base)]
                    accuracy = replay_accuracy(packet, retained_truth, fit)
                    ba = accuracy["mean"] if accuracy else None
                    assert test["ba"] == ba
                    threshold = Fraction(cutoff[dose]["strict_cutoff"])
                    flag = len(winners) == 1 and fitted[str(winners[0])]["eligible"] >= 12 and score > threshold
                    credit = arm == "phase" and winners == [base] and fit["eligible"] >= 12 and ba is not None and Fraction(ba) >= Fraction(7, 10)
                    assert flag == test["flag"] and credit == test["credit"]
                    if arm == "phase":
                        assert independent_oracle(packet, retained_truth, fit) == test["oracle_ba"]
                    if arm in ("phase", "residue") and fit["score"] is not None:
                        sign[dose, lang, base, number][arm] = Fraction(fit["score"])
        for arms in matches.values():
            phase_settings, phase = arms["phase"]
            residue_settings, residue = arms["residue"]
            _, history = arms["history"]
            audit_residue(phase_settings, residue_settings, phase, residue, history)
            counts[f"{split}_matched_residue_quartets"] += 1
    for dose in DOSES:
        assert dict(grouped[dose]) == cutoff[dose]["group_maxima"]
        assert max(sorted(map(Fraction, values))[-2] for values in grouped[dose].values()) == Fraction(cutoff[dose]["strict_cutoff"])
    tails = {}
    for group, row in final["matched_residue_signs"].items():
        dose, lang = group.split("_")
        differences = [
            pair["phase"] - pair["residue"] for split, language, period, number in sign
            if (split, language) == (dose, lang)
            for pair in [sign[split, language, period, number]] if len(pair) == 2
        ]
        ct = [sum(d > 0 for d in differences), sum(d < 0 for d in differences), differences.count(0)]
        assert ct == [row["positive"], row["negative"], row["equal"]]
        n = ct[0] + ct[1]
        tails[group] = sum((Fraction(comb(n, k), 2 ** n) for k in range(ct[0], n + 1)), Fraction())
        assert tails[group] == Fraction(row["tail"])
    running = Fraction()
    for i, group in enumerate(sorted(tails, key=tails.get)):
        running = max(running, min(Fraction(1), (len(tails) - i) * tails[group]))
        assert running == Fraction(final["matched_residue_signs"][group]["holm"])
    outcome = {"start_utc": began, "end_utc": utc(), "seconds": time.perf_counter() - clock,
               "audit_sha256": sha(Path(__file__)), "counts": dict(counts)}
    with (RESULTS / "DOSE_REPLAY.json").open("x") as stream:
        json.dump(outcome, stream, indent=2)
        stream.write("\n")
    print(outcome, flush=True)


if __name__ == "__main__":
    run()

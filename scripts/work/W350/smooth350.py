"""Train-only smoothing rescue test for the fixed homophonic tickets."""

from collections import Counter
import json
from math import fsum, log
from pathlib import Path
from statistics import mean
import sys
from time import perf_counter

from dose350 import Fold, combine, count_panel, partners
from replay350 import BULK, RESULTS, ROOT, GLYPHS, PERIOD, SOURCES
from replay350 import digest, difference, load, log_score, sign_tail
from replay_dose350 import CounterFold
from replay_homophones350 import redo_chart
from score350 import cells

PRIORS = [1, 2, 4, 8, 16, 32, 64, 128, 256, 512]
MENU = [(weight, prior) for weight in (0, 2, 4, 6, 8) for prior in PRIORS]
KINDS = ("literal", "equal", "frequency")


def store(path, value):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, separators=(",", ":"), allow_nan=False)
        handle.write("\n")


def train_and_score():
    begin = perf_counter()
    packet_path = BULK / "homophone_packets.json"
    assert digest(packet_path) == load(RESULTS / "homophone_seal.json")["packets_sha256"]
    output = []
    for packet in load(packet_path):
        counts = [count_panel(packet["panels"], body) for body in range(9)]
        pairing = partners(packet["matchings"][0])
        folds = [Fold(combine([counts[i] for i in range(6) if i != held]), counts[held]) for held in range(6)]
        cv = [fsum(fold.evaluate(pairing, weight, prior) for fold in folds) for weight, prior in MENU]
        choice = max(range(len(MENU)), key=cv.__getitem__)
        separate = max(range(len(PRIORS)), key=cv.__getitem__)
        heldout = Fold(combine(counts[:6]), combine(counts[6:]))
        row = {"id": packet["id"], "menu": cv, "chosen": MENU[choice], "separate": MENU[separate],
               "paired_score": heldout.evaluate(pairing, *MENU[choice]),
               "separate_score": heldout.evaluate(pairing, *MENU[separate])}
        output.append(row)
    path = RESULTS / "smooth_scores.json"
    store(path, output)
    store(RESULTS / "smooth_seal.json", {"packets_sha256": digest(packet_path), "scores_sha256": digest(path),
          "scoring_seconds": perf_counter() - begin, "tickets": len(output),
          "code_sha256": digest(Path(__file__))})
    print(f"Sealed {len(output)} smoothing score rows")


def likelihoods(panel_set, pairs, ticket):
    folds = [CounterFold(panel_set, [n for n in range(6) if n != k], [k]) for k in range(6)]
    menu = [fsum(fold.log_total(pairs, weight, prior) for fold in folds) for weight, prior in MENU]
    best = min(range(len(menu)), key=lambda index: (-menu[index], MENU[index]))
    separate = min(range(len(PRIORS)), key=lambda index: (-menu[index], MENU[index]))
    assert tuple(ticket["chosen"]) == MENU[best] and tuple(ticket["separate"]) == MENU[separate]
    assert len(menu) == len(ticket["menu"]) and max(abs(a - b) for a, b in zip(menu, ticket["menu"])) < 1e-10
    heldout = CounterFold(panel_set, range(6), range(6, 9))
    paired = heldout.factors(pairs, *MENU[best])
    own = heldout.factors(pairs, *MENU[separate])
    assert abs(log_score(paired) - ticket["paired_score"]) < 1e-10
    assert abs(log_score(own) - ticket["separate_score"]) < 1e-10
    return difference(paired, own)


def oracle(panel_set, case, counts, slots):
    prior = [count + 1 for count in counts]
    total = sum(prior)
    ranks = iter(case["homophone_rank_order"])
    probabilities = {}
    for mass, size in zip(prior, slots):
        for _ in range(size):
            probabilities[next(ranks)] = mass / (total * size)
    chart = redo_chart(case["shifts"], case["glyph_order"])
    assert len(probabilities) == GLYPHS
    holdout = cells(panel_set, range(6, 9))
    assert len(holdout) == 278
    return fsum(log(GLYPHS * probabilities[chart[phase].index(glyph)]) for phase, glyph in holdout) / len(holdout)


def audit():
    begin = perf_counter()
    for path, pin in load(RESULTS / "smooth_freeze.json")["sha256"].items():
        assert digest(ROOT / path) == pin, path
    packets_path, answers_path = BULK / "homophone_packets.json", BULK / "homophone_answers.json"
    scores_path = RESULTS / "smooth_scores.json"
    seal = load(RESULTS / "smooth_seal.json")
    assert digest(packets_path) == seal["packets_sha256"]
    assert digest(scores_path) == seal["scores_sha256"]
    assert digest(Path(__file__)) == seal["code_sha256"]
    scores = {row["id"]: row for row in load(scores_path)}
    packets = {row["id"]: row for row in load(packets_path)}
    assert scores.keys() == packets.keys() and len(scores) == seal["tickets"]
    answers = load(answers_path)
    cases, used = [], set()
    for case in answers["cases"]:
        if case["status"] != "complete":
            continue
        language = case["language"]
        allocations = answers["allocations"][language]
        record = {"language": language, "index": case["index"], "arms": {}}
        cases.append(record)
        for arm, token in case["tickets"].items():
            packet = packets[token]
            row = scores[token]
            used.add(token)
            assert packet["matchings"][0] == case["pairing"]
            delta = likelihoods(packet["panels"], case["pairing"], row)
            result = {"gain": log_score(delta) / 278, "symbolic": delta, "chosen": row["chosen"],
                      "separate": row["separate"], "absolute_separate": row["separate_score"] / 278}
            if arm in ("equal_plant", "frequency_plant"):
                result["oracle_minus_uniform"] = oracle(packet["panels"], case, allocations["letter_counts"],
                                                        allocations["slots"][arm.split("_")[0]])
            record["arms"][arm] = result
    assert used == scores.keys()

    grades = {}
    for language in SOURCES:
        cohort = [case for case in cases if case["language"] == language]
        arm_grades = {}
        for kind in KINDS:
            for arm in ("plant", "euler"):
                label = f"{kind}_{arm}"
                rows = [case["arms"][label] for case in cohort]
                if not rows:
                    continue
                arm_grades[label] = {"gain": mean(row["gain"] for row in rows),
                                     "sign_tail": sign_tail([row["symbolic"] for row in rows]),
                                     "choices": sorted(Counter(tuple(row["chosen"]) for row in rows).items()),
                                     "separate_choices": sorted(Counter(tuple(row["separate"]) for row in rows).items())}
                if "oracle_minus_uniform" in rows[0]:
                    arm_grades[label]["oracle_minus_uniform"] = mean(row["oracle_minus_uniform"] for row in rows)
        grades[language] = {"arms": arm_grades, "complete": len(cohort),
                           "rescue": (len(cohort) == 16 and arm_grades["frequency_plant"]["gain"] >= .02
                                      and arm_grades["frequency_plant"]["sign_tail"]["p"] <= .05
                                      and arm_grades["frequency_euler"]["gain"] < .02)}
    for case in cases:
        for row in case["arms"].values():
            del row["symbolic"]
    output = {"grades": grades, "cases": cases, "audited_training_values": len(used) * len(MENU),
              "audited_heldout_values": len(used) * 2, "audit_seconds": perf_counter() - begin}
    store(RESULTS / "smooth_audit.json", output)
    print(json.dumps({key: value for key, value in output.items() if key != "cases"}, indent=2))


if __name__ == "__main__":
    {"score": train_and_score, "audit": audit}[sys.argv[1]]()

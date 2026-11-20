"""Answer-free pinning and the frozen combined puzzle selector."""
from itertools import accumulate

from ag1502_common import correct, selected_record
from ag1502_select import TOP, choose, first_choice, merge
from hy1497_grade import eligible
from hy1497_io import read, text_hash, verify
from hy1497_packets import replay
from lb1394_common import FLOOR
from lr1434_score import Model
import pf1474_select as c1

RULES = ("top20", "whole", "whole-minus-six")
TAIL = 6


def agreed(case, arms, rule):
    assert rule in RULES and len(arms) == 2
    if not all(arms):
        return []
    if rule == "top20":
        arms = tuple(c1.ranked(c1.Pool(None, case, rows, {}))[:TOP] for rows in arms)
    texts = [row["flat"] for arm in arms for row in arm]
    pins = []
    for message, (end, crib) in enumerate(zip(accumulate(map(len, case.crib)), case.crib, strict=True)):
        start = end - len(crib)
        stop = len(crib) - TAIL if rule == "whole-minus-six" else len(crib)
        for i, given in enumerate(crib[:max(0, stop)]):
            letter = texts[0][start + i]
            if given is None and all(text[start + i] == letter for text in texts[1:]):
                pins.append([message, i, letter])
    return pins


def pin_grade(case, pins, reference):
    offsets = [0, *accumulate(map(len, case.crib))]
    wrong = [offsets[m] + i for m, i, x in pins if reference[offsets[m] + i] != x]
    return dict(pins=len(pins), correct_pins=len(pins) - len(wrong), wrong_positions=wrong,
                precision=(len(pins) - len(wrong)) / len(pins) if pins else None)


def enumerate_pool(template, seal):
    if not seal or not seal["output"]:
        return []
    case = template.case
    raw = read(verify(seal["output"])["path"])
    pins = read(verify(seal["pins"])["path"])
    scorer = Model(case)
    rows = []
    for record in eligible(raw, seal["timing"]["budget_seconds"]):
        key = record["witness"]
        flat = replay(case.packet(), key)
        assert c1.verify_key(case, key) == flat and text_hash(key["plaintext"]) == record["text_sha256"]
        assert all(key["plaintext"][m][i] == letter for m, i, letter in pins)
        rows.append(dict(rank=len(rows) + 1, flat=flat, witness=key, old4=scorer.score(key["plaintext"], 4),
                         S=scorer.score(key["plaintext"], 5), text_sha256=record["text_sha256"], arm="pinned"))
    assert len(rows) == len({row["flat"] for row in rows}) <= 2000
    return rows


def decide(template, arms, more, folder):
    pick, rule = choose("shared", arms, first_choice(template, (*arms, more)))
    return selected_record(template, pick, rule, folder)


def grade(template, arms, more, decision, pins, reference):
    case = template.case
    rows = merge(template, (*arms, more)).entries
    record = decision["selected"]
    if record:
        key = read(verify(record["witness"])["path"])
        flat = replay(case.packet(), key)
        assert flat == c1.verify_key(case, key) and text_hash(key["plaintext"]) == record["text_sha256"]
        assert any(row["flat"] == flat for row in rows)
        residuals = [i for i, (x, y) in enumerate(zip(flat, reference, strict=True)) if x != y] if reference else None
        record = dict(record, correct=len(reference) - len(residuals) if reference else None,
                      residual_positions=residuals, residuals_certified=len(residuals) if reference else None)
    unknown = sum(x is None for line in case.crib for x in line)
    result = dict(pins=len(pins), freed=unknown - len(pins), ressolve_texts=len(more),
                  original_counts=list(map(len, arms)),
                  readable=sum(row["old4"] >= FLOOR for row in rows),
                  rule=decision["rule"], pick=record)
    if reference:
        result.update(pin_grade(case, pins, reference),
                      best=max((correct(row, reference) for row in rows), default=None),
                      pinned_best=max((correct(row, reference) for row in more), default=None),
                      pinned_qualifying=sum(correct(row, reference) >= 1007 for row in more))
    return result

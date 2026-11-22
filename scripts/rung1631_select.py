"""Score the hidden endings of verified width-four practice candidates."""

from pathlib import Path

from cl1466_engine import load_case
from cs1590_worker import K, text_id
from fm1577_common import read, replay
from lr1434_score import Model
import pf1474_select as c1
from sc1409_replay_io import text_hash

MIN_BODY = 18
MIN_TOTAL = 160
POOLED_FLOOR = -2.46
MARGIN = 0.10


def evidence(model, text):
    """Use the known prefix for context and count only hidden positions."""
    counts = list(map(len, model.hidden))
    assert len(counts) == 9 and min(counts) > 0
    sums = []
    for line, hidden in zip(text, model.hidden, strict=True):
        terms = model.terms(line, 4)
        sums.append(sum(terms[i] for i in hidden))
    means = [total / count for total, count in zip(sums, counts, strict=True)]
    weak = min(range(9), key=means.__getitem__)
    other = [i for i in range(9) if i != weak]
    hidden = sum(counts[i] for i in other)
    return dict(weakest=weak + 1, counts=counts, means=means,
                pooled=sum(sums[i] for i in other) / hidden, hidden=hidden,
                minimum_count=min(counts[i] for i in other),
                minimum_mean=min(means[i] for i in other))


def fallback(scored, body_floor):
    if not scored:
        return None, dict(reason="empty")
    ordered = sorted(scored, key=lambda row: -row["pooled"])
    best = ordered[0]
    gap = best["pooled"] - ordered[1]["pooled"] if len(ordered) > 1 else None
    if best["minimum_count"] < MIN_BODY or best["hidden"] < MIN_TOTAL:
        reason = "evidence_count"
    elif best["pooled"] < POOLED_FLOOR or best["minimum_mean"] < body_floor:
        reason = "retained_floor"
    elif best["means"][best["weakest"] - 1] >= body_floor:
        reason = "no_weak_ending"
    elif gap is not None and gap < MARGIN:
        reason = "competing_text"
    else:
        reason = "selected"
    return (best["index"] if reason == "selected" else None,
            dict(reason=reason, gap=gap, body_floor=body_floor, leader=best["index"]))


def compare(packet_path, candidates, language):
    """Compare C1 and its fallback on the same ordered, distinct legal texts."""
    packet_path = Path(packet_path)
    packet, case = read(packet_path), load_case(packet_path)
    case.lm, case.source_model = c1.paths(language)
    model = Model(case)
    entries = []
    for index, key in enumerate(candidates):
        assert replay(packet, key, "W4") == 9
        answer = key["plaintext"]
        entries.append(dict(rank=index + 1, flat=text_id(answer), witness=key,
                            old4=model.score(answer, 4), S=model.score(answer),
                            text_sha256=text_hash(answer)))
    assert len({row["flat"] for row in entries}) == len(entries)
    entries.sort(key=lambda row: (-row["S"], row["flat"]))
    entries = entries[:K]
    for rank, row in enumerate(entries, 1):
        row["index"], row["rank"] = row["rank"] - 1, rank
    pool = c1.Pool(packet_path, case, entries, {})
    stock, rule = c1.choose_c1(pool, c1.ranked(pool))
    scored = [evidence(model, row["witness"]["plaintext"]) | {
        key: row[key] for key in ("index", "text_sha256", "old4", "S")} for row in entries]
    if stock is not None:
        index = stock["index"]
        return dict(stock=index, stock_rule=rule, robust=index, robust_rule=rule, scores=scored)
    floor = read(c1.GUARDS)["cutoffs"]["worst_message"][language]
    robust, details = fallback(scored, floor)
    return dict(stock=None, stock_rule=rule, robust=robust,
                robust_rule="eight-endings" if robust is not None else "abstain",
                scores=scored, fallback=details)

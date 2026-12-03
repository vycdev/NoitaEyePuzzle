"""Known-copy source controls and a prescribed mask for the synthetic lag test."""

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import time

from phase_lag import (
    BODY_CAP, BODY_COUNT, LAGS, LENGTHS, MODULUS, N, NOTE, PERIODS, RESULTS, RUNES,
    SOURCE, SPLIT, Unavailable, audited_menu, autokey_encode, chart_book, count_menu,
    count_stratum, dot, excess, new_window, no_doubles, read_runes, rng_for, sha,
    utc, verify_body,
)
from source_null import REFERENCE as VERSE_REFERENCE
from source_null import REFERENCE_COUNT, TEST_COUNT

WIDTHS = (8, 24, 32)
ARMS = ("feedback", "aligned", "shifted")
STARTS = (24, None, 40, None, 56, None, 32, 48, 64)
REFERENCE = RESULTS / "COPY_REFERENCE.json"
EVALUATION = RESULTS / "COPY_EVALUATION.json"


def copy_sites(width, shifted):
    return tuple(
        (start + shift, start + shift + width) if start is not None else (0, 0)
        for start, shift in zip(STARTS, [0] * SPLIT + [int(shifted)] * (BODY_COUNT - SPLIT))
    )


def phase_encode(source, charts, period, offset=0):
    return bytes(charts[(offset + pos) % period][letter] for pos, letter in enumerate(source))


def template(poems, names, width, charts, period, rng):
    used = set()
    for _ in range(BODY_CAP):
        window = new_window(poems, names, width, (), used, rng)
        used.add(window)
        rune, lo, hi = window
        source = poems[rune][lo:hi]
        if all(no_doubles(phase_encode(source, charts, period, offset)) for offset in (0, 1)):
            return source, window
    raise Unavailable("Donor proposal cap")


def make_group(poems, period, width, number, namespace):
    names = RUNES[period]
    phase = chart_book("phase", period, number, namespace)
    feedback = chart_book("feedback", period, number, namespace)
    ciphertext = {arm: [] for arm in ARMS}
    plaintext = {arm: [] for arm in ARMS}
    caps = []
    try:
        donor, donor_site = template(
            poems, names, width, phase, period, rng_for("donor", period, number, namespace)
        )
    except Unavailable as issue:
        return ciphertext, plaintext, [{"reason": str(issue)}]
    cuts = {arm: copy_sites(width, arm == "shifted") for arm in ARMS}
    backgrounds = rng_for("background", period, number, namespace)
    histories = rng_for("history", period, number, namespace)
    forbidden = [donor_site]
    for index, length in enumerate(LENGTHS):
        used, accepted = set(), []
        pending = list(ARMS)
        for _ in range(BODY_CAP):
            try:
                window = new_window(poems, names, length, forbidden, used, backgrounds)
            except Unavailable:
                break
            used.add(window)
            rune, lo, hi = window
            source = poems[rune][lo:hi]
            for arm in pending.copy():
                first, stop = cuts[arm][index]
                text = source[:first] + donor + source[stop:] if stop > first else source
                assert len(text) == length and (stop == first or text[first:stop] == donor)
                if arm == "feedback":
                    history = tuple(histories.randrange(N) for _ in range(period))
                    glyphs = bytes(autokey_encode(text, feedback, history))
                else:
                    history = ()
                    glyphs = phase_encode(text, phase, period)
                if no_doubles(glyphs):
                    is_feedback = arm == "feedback"
                    verify_body("feedback" if is_feedback else "phase", text, glyphs,
                                feedback if is_feedback else phase, period, history)
                    ciphertext[arm].append(glyphs)
                    plaintext[arm].append(text)
                    accepted.append(window)
                    pending.remove(arm)
            if not pending:
                break
        caps.extend({"body": index + 1, "arm": arm, "reason": "Background proposal cap"}
                    for arm in pending)
        forbidden.extend(accepted)
    return ciphertext, plaintext, caps


def by_phase(packet, cuts, lag):
    events = [[] for _ in range(MODULUS)]
    for body, (start, stop) in zip(packet, cuts):
        omitted = set(range(start, stop))
        for t in range(lag, len(body)):
            if t not in omitted and t - lag not in omitted:
                events[t % MODULUS].append((body[t - lag], body[t]))
    return events


def masked_events(packet, cuts, lag):
    result = []
    for body, (lo, hi) in zip(packet, cuts):
        current = range(lag, len(body))
        omit_current = range(lo, hi)
        omit_prior = range(lo + lag, hi + lag)
        result.extend((t % MODULUS, body[t - lag], body[t])
                      for t in current if t not in omit_current and t not in omit_prior)
    return result


def masked_menu(packet, cuts):
    checked = {}
    for lag in LAGS:
        left = by_phase(packet[:SPLIT], cuts[:SPLIT], lag)
        right = by_phase(packet[SPLIT:], cuts[SPLIT:], lag)
        counts = tuple(map(sum, zip(*(count_stratum(x, y) for x, y in zip(left, right)))))
        left_all = masked_events(packet[:SPLIT], cuts[:SPLIT], lag)
        right_all = masked_events(packet[SPLIT:], cuts[SPLIT:], lag)
        actual = []
        for columns in ((0, 1, 2), (0, 1), (0, 2), (0,)):
            a = Counter(tuple(row[k] for k in columns) for row in left_all)
            b = Counter(tuple(row[k] for k in columns) for row in right_all)
            actual.append(dot(a, b))
        assert counts == tuple(actual)
        checked[lag] = counts
    return checked, {lag: excess(component) for lag, component in checked.items()}


def literal_copy_pairs(packet, cuts, width, shifted):
    verified = {}
    for lag in LAGS:
        observed = 0
        for left, (a, end_a) in zip(packet[:SPLIT], cuts[:SPLIT]):
            for right, (b, end_b) in zip(packet[SPLIT:], cuts[SPLIT:]):
                for offset in range(lag, min(end_a - a, end_b - b)):
                    if (a + offset) % MODULUS == (b + offset) % MODULUS:
                        assert left[a + offset] == right[b + offset]
                        assert left[a + offset - lag] == right[b + offset - lag]
                        observed += 1
        assert observed == (0 if shifted else 9 * max(width - lag, 0))
        verified[lag] = observed
    return verified


def group_scores(ciphertext, plaintext, width):
    scores = {}
    errors = []
    for arm, packet in ciphertext.items():
        if len(packet) != BODY_COUNT:
            continue
        try:
            cuts = copy_sites(width, arm == "shifted")
            full_counts, full = audited_menu(packet, MODULUS)
            masked_counts, masked = masked_menu(packet, cuts)
            if arm != "feedback":
                assert full_counts == count_menu(plaintext[arm], MODULUS)
                assert masked_counts == masked_menu(plaintext[arm], cuts)[0]
                copy_pairs = literal_copy_pairs(packet, cuts, width, arm == "shifted")
            else:
                copy_pairs = None
        except Unavailable as issue:
            errors.append({"arm": arm, "reason": str(issue)})
            continue
        scores[arm] = {
            "full": (full_counts, full), "masked": (masked_counts, masked),
            "copy_pairs": copy_pairs,
        }
    return scores, errors


def cell_name(period, width):
    return f"{period}/{width}"


def protocol_sha():
    text = NOTE.read_text().split("### Follow-up C — Shared-verse stress and known-copy masking\n", 1)[1]
    return sha(text.split("\n## Results\n", 1)[0].split("\n### Follow-up", 1)[0].encode())


def write_receipt(path, result, start, clock, source):
    receipt = {
        "start_utc": start, "end_utc": utc(),
        "elapsed_seconds": time.perf_counter() - clock,
        "protocol_sha256": protocol_sha(), "source_sha256": sha(source),
        "script_sha256": sha(Path(__file__).read_bytes()),
        "primary_script_sha256": sha(Path(__file__).with_name("phase_lag.py").read_bytes()),
        **result,
    }
    path.write_text(json.dumps(receipt, separators=(",", ":")) + "\n")


def reference():
    start = utc()
    clock = time.perf_counter()
    source = SOURCE.read_bytes()
    poems = read_runes(source)
    cells = {}
    for width in WIDTHS:
        for period in PERIODS:
            maxima = {"full": [], "masked": []}
            digest = hashlib.sha256()
            caps = []
            namespace = f"W062-copy-reference-width-{width}"
            for number in range(1, REFERENCE_COUNT + 1):
                ciphertext, plaintext, missing = make_group(poems, period, width, number, namespace)
                scores, errors = group_scores(ciphertext, plaintext, width)
                if any(arm not in scores for arm in ("aligned", "shifted")):
                    caps.append({"number": number, "issues": missing + errors})
                    continue
                for variant in maxima:
                    maxima[variant].append(str(max(
                        value
                        for arm in ("aligned", "shifted")
                        for value in scores[arm][variant][1].values()
                    )))
                for arm in ("aligned", "shifted"):
                    digest.update(b"".join(ciphertext[arm]))
            cell = cell_name(period, width)
            cells[cell] = {"maxima": maxima, "caps": caps, "phase_stream_sha256": digest.hexdigest()}
            print("copy reference", cell, len(maxima["full"]), flush=True)
    write_receipt(REFERENCE, {"reference_per_cell": REFERENCE_COUNT, "cells": cells},
                  start, clock, source)


def tail_bounds(threshold, pools):
    best = worst = 0
    for pool in pools:
        below = sum(x < threshold for x in pool)
        best = max(best, len(pool) - below)
        worst = max(worst, REFERENCE_COUNT - below)
    return best, worst


def assess(threshold, pools, correct):
    lower, upper = tail_bounds(threshold, pools)
    return {
        "tail_exceedances": [lower, upper],
        "definite": correct and upper <= 9,
        "possible": correct and lower <= 9,
    }


def decision(cells, variant):
    fields = [cell["outcomes"][variant] for cell in cells.values()]
    totals = {
        arm: {bound: sum(row[arm][bound] for row in fields) for bound in ("definite", "possible")}
        for arm in ARMS
    }
    qualifiers = totals["aligned"]["possible"] <= 5 and totals["shifted"]["possible"] <= 5 and all(
        row["feedback"]["definite"] >= 9 and row["aligned"]["possible"] <= 1
        and row["shifted"]["possible"] <= 1 for row in fields
    )
    defeated = totals["aligned"]["definite"] > 5 or totals["shifted"]["definite"] > 5 or any(
        row["feedback"]["possible"] < 9 or row["aligned"]["definite"] > 1
        or row["shifted"]["definite"] > 1 for row in fields
    )
    status = "incomplete" if any(cell["missing"] for cell in cells.values()) else (
        "passed" if qualifiers else ("failed" if defeated else "incomplete")
    )
    return {"decision": status, "totals": totals}


def evaluate():
    start = utc()
    clock = time.perf_counter()
    source = SOURCE.read_bytes()
    poems = read_runes(source)
    ref_bytes, verse_bytes = REFERENCE.read_bytes(), VERSE_REFERENCE.read_bytes()
    ref = json.loads(ref_bytes)
    verse = json.loads(verse_bytes)
    assert ref["protocol_sha256"] == protocol_sha() and ref["source_sha256"] == sha(source)
    assert ref["script_sha256"] == sha(Path(__file__).read_bytes())
    assert verse["source_sha256"] == sha(source)
    verse_pools = [list(map(Fraction, entry["maxima"])) for entry in verse["cells"].values()]
    cells = {}
    for width in WIDTHS:
        pools = {
            variant: [
                list(map(Fraction, ref["cells"][cell_name(period, width)]["maxima"][variant]))
                for period in PERIODS
            ] for variant in ("full", "masked")
        }
        for period in PERIODS:
            namespace = f"W062-copy-evaluation-width-{width}"
            rows = []
            outcomes = {variant: {arm: {"definite": 0, "possible": 0} for arm in ARMS}
                        for variant in ("verse", "full", "masked")}
            missing = 0
            for number in range(1, TEST_COUNT + 1):
                ciphertext, plaintext, caps = make_group(poems, period, width, number, namespace)
                scores, errors = group_scores(ciphertext, plaintext, width)
                row = {"number": number, "issues": caps + errors}
                missing += len(ARMS) - len(scores)
                for arm, score in scores.items():
                    row[arm] = {"copy_pairs": score["copy_pairs"],
                                "cipher_sha256": sha(b"".join(ciphertext[arm]))}
                    for variant in outcomes:
                        counts, values = score["full" if variant == "verse" else variant]
                        top = [lag for lag, value in values.items() if value == max(values.values())]
                        threshold = values[period] if arm == "feedback" else max(values.values())
                        bounds = assess(threshold, verse_pools if variant == "verse" else pools[variant],
                                        arm != "feedback" or top == [period])
                        row[arm][variant] = {"top": top, "threshold": str(threshold), **bounds}
                        if variant != "verse":
                            row[arm][variant]["counts"] = counts
                        for bound in ("definite", "possible"):
                            outcomes[variant][arm][bound] += bounds[bound]
                rows.append(row)
            cell = cell_name(period, width)
            cells[cell] = {"outcomes": outcomes, "missing": missing, "rows": rows}
            print("copy evaluation", cell, outcomes, missing, flush=True)
    vulnerable = any(cell["outcomes"]["verse"][arm]["definite"] >= 3
                     for cell in cells.values() for arm in ("aligned", "shifted"))
    verdict = {variant: decision(cells, variant) for variant in ("full", "masked")}
    write_receipt(EVALUATION, {
        "reference_sha256": sha(ref_bytes), "verse_reference_sha256": sha(verse_bytes),
        "test_groups_per_cell": TEST_COUNT, "verse_null_vulnerable": vulnerable,
        "verdict": verdict, "cells": cells,
    }, start, clock, source)
    print(json.dumps(verdict), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("reference", "evaluate"))
    args = parser.parse_args()
    {"reference": reference, "evaluate": evaluate}[args.stage]()

"""Exact phase eligibility at W228's two nominal source-generation caps."""

from collections import Counter
from itertools import product
from math import prod
from pathlib import Path
import time

import experiment as base


def protocol_hash():
    section = base.NOTE.read_text().split("### Follow-up D", 1)[1]
    return base.sha(section.split("\n## Results\n", 1)[0].encode())


def encode_history(plain, charts, virtual):
    history = list(virtual)
    for position, letter in enumerate(plain):
        history.append(charts[history[position]][letter])
    return history[len(virtual):]


def first_acceptances(verses, names, truth, phase_charts, history_charts):
    rng = {
        tag: base.rng_for("blind", truth["language"], truth["period"], truth["trio"], tag)
        for tag in ("windows", "history", "order")
    }
    known = []
    for index, length in enumerate(base.LENGTHS):
        used, records = set(), Counter()
        for attempt in range(1, base.BODY_CAP + 1):
            window = base.new_window(verses, names, length, known, used, rng["windows"])
            used.add(window)
            name, lo, hi = window
            text = verses[name][lo:hi]
            prior = [rng["history"].randrange(83) for _ in range(truth["period"])]
            p_ok = base.no_doubles(base.phase_encode(text, phase_charts))
            h_ok = base.no_doubles(encode_history(text, history_charts, prior))
            records[f"{int(p_ok)}{int(h_ok)}"] += 1
            if p_ok and h_ok:
                known.append(window)
                for _ in range(base.BODY_CAP):
                    shuffled = rng["order"].sample(text, len(text))
                    if base.no_doubles(base.phase_encode(shuffled, phase_charts)):
                        break
                else:
                    raise AssertionError("Unexpected order cap during capped-prefix replay")
                break
        else:
            return index, known, dict(sorted(records.items()))
    raise AssertionError("The frozen source cap was not reproduced")


def eligible_phase_windows(verses, names, length, known, phase_charts):
    compatible, available, all_starts = [], 0, 0
    period = len(phase_charts)
    for name in names:
        text = verses[name]
        legal_prefix, legal_next = [], []
        for residue in range(period):
            conflicts = [
                phase_charts[(i - residue) % period][a] == phase_charts[(i + 1 - residue) % period][b]
                for i, (a, b) in enumerate(zip(text, text[1:]))
            ]
            sums = [0]
            for collision in conflicts:
                sums.append(sums[-1] + collision)
            next_hit = [len(text)] * len(text)
            most_recent = len(text)
            for i in range(len(conflicts) - 1, -1, -1):
                if conflicts[i]:
                    most_recent = i
                next_hit[i] = most_recent
            legal_prefix.append(sums)
            legal_next.append(next_hit)
        reserved = [(lo, hi) for rune, lo, hi in known if rune == name]
        for lo in range(len(text) - length + 1):
            hi = lo + length
            all_starts += 1
            if any(lo < stop and start < hi for start, stop in reserved):
                continue
            available += 1
            residue = lo % period
            exact = legal_prefix[residue][hi - 1] == legal_prefix[residue][lo]
            assert exact == (legal_next[residue][lo] >= hi - 1)
            if exact:
                compatible.append((name, lo, hi))
    return compatible, available, all_starts


def find_joint_witness(verses, compatible, phase, history):
    tested = 0
    for name, lo, hi in compatible[:8]:
        plain = verses[name][lo:hi]
        phase_cipher = base.phase_encode(plain, phase)
        assert base.no_doubles(phase_cipher)
        for virtual in product(range(83), repeat=len(phase)):
            tested += 1
            out = encode_history(plain, history, virtual)
            if base.no_doubles(out):
                return {"window": [name, lo, hi], "virtual_history": virtual, "history_trials": tested,
                        "phase_cipher_sha256": base.sha(phase_cipher), "history_cipher_sha256": base.sha(bytes(out))}
    return {"history_trials": tested, "status": "bounded joint-witness miss"}


def run():
    began, clock = base.utc(), time.perf_counter()
    answers, _, _ = base.reveal("blind")
    runs = []
    names = base.NAMES[16:]
    for row in answers.values():
        if row["arm"] != "phase" or "issue" not in row:
            continue
        lang, period, number = (row[key] for key in ("language", "period", "trio"))
        assert row["issue"] == "joint no-double proposal cap"
        path = base.LANGUAGES[lang][0]
        poems = base.parse_source(lang, path.read_bytes())
        phase = base.book(base.rng_for("blind", lang, period, number, "phase-chart"), period)
        history = base.book(base.rng_for("blind", lang, period, number, "history-chart"), 83)
        index, accepted, counts = first_acceptances(poems, names, row, phase, history)
        assert row["where"] == {"block": 0, "body": index}
        length = base.LENGTHS[index]
        possible, available, all_starts = eligible_phase_windows(poems, names, length, accepted, phase)
        missed_phase_probability = prod(
            max(0, available - len(possible) - i) / (available - i) for i in range(base.BODY_CAP)
        )
        result = {
            "language": lang, "period": period, "trio": number, "body_one_based": index + 1,
            "length": length, "frozen_prefix": accepted,
            "frozen_proposals_by_phase_ok_then_history_ok": counts,
            "all_starts": all_starts, "available_starts": available, "phase_compatible_starts": len(possible),
            "probability_to_draw_no_phase_compatible_start": missed_phase_probability,
            "joint_witness": find_joint_witness(poems, possible, phase, history),
        }
        runs.append(result)
    receipt = {"start_utc": began, "end_utc": base.utc(), "seconds": time.perf_counter() - clock,
               "protocol_sha256": protocol_hash(), "script_sha256": base.sha(Path(__file__).read_bytes()),
               "cases": runs}
    assert len(runs) == 2
    base.write(base.RESULTS / "CAP_REPLAY.json", receipt)
    print(receipt, flush=True)


if __name__ == "__main__":
    run()

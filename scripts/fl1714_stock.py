"""Run stock P8 and its bounded, answer-free one-pin fallback."""

from fm1577_common import legal
from nj1606_common import grade
from sc1409_replay_io import text_hash
from ss1686_moves import frequency, load_native, load_ranks, prefix_hits, used_rows, write_native

from fl1714_stock_ending import ENDING_CAP, scan
from fl1714_runtime import NATIVE, ROOT, awake, child, external, pin, read, success, verify, write

PROPOSAL_CAP = 600
ARM_CAP = 900
FALLBACK_CAP = 150
MIN_CORRECT = 1007
NO_KEY = {"RESTRICTED_EXHAUSTED", "BASE_ROOT_UNSAT", "TIME_CAP"}
EXHAUSTED = NO_KEY - {"TIME_CAP"}


def verify_path(row, field):
    return ROOT / verify(row[field])["path"]


def proposal(packet, directory, end):
    started = awake()
    end = min(end, started + PROPOSAL_CAP)
    soft, warm, ranks_path = (directory / name for name in ("soft.txt", "warm.txt", "rank8.txt"))
    seconds = min(PROPOSAL_CAP, end - awake() - 12)
    timings = {}
    timings["smooth"] = child("ss1686_worker.py", ("smooth", packet, soft, seconds), "smooth",
                              min(seconds + 8, end - awake()), directory)
    success(timings["smooth"])
    for mode, target in (("round", warm), ("rank", ranks_path)):
        timings[mode] = external((NATIVE, f"--{mode}", soft, target), mode,
                                 min(25, end - awake()), directory)
        success(timings[mode])
    data = read(packet)
    key = load_native(warm, data["n"], data["a"])
    ranks = load_ranks(ranks_path)
    assert sorted(key["q"]) == list(range(data["n"]))
    assert [row["top"][0]["row"] for row in ranks] == key["T"]
    assert all(legal(row, letter, data["sites"], "L1249", data["n"])
               for letter, row in enumerate(key["T"]))
    row = key | dict(frequent=frequency(data)[0], ranks=ranks, prefix_hits=prefix_hits(data, key),
                     stats=read(soft.with_suffix(".json")))
    ordinary = directory / "proposal.json"
    write(ordinary, row)
    result = dict(proposal=pin(ordinary), prefix_hits=row["prefix_hits"], smoother=row["stats"],
                  pins=row["frequent"][:8], timings=timings, awake_seconds=awake()-started)
    return result


def planted_ranks(packet, directory, truth, guess_path, end):
    data = read(packet)
    guess = read(guess_path)
    soft = directory / "soft.txt"
    known, comparison = (directory / name for name in ("opened-key.txt", "opened-ranks.txt"))
    write_native(truth, known)
    try:
        timing = external((NATIVE, "--rank", soft, comparison, known),
                          "opened-ranks", min(25, end - awake()), directory)
        success(timing)
    finally:
        known.unlink()
    exact = load_ranks(comparison)
    used = used_rows(data)
    assert all((r["true_rank"] == 1) == (guess["T"][j] == truth["T"][j])
               for j, r in enumerate(exact))
    return dict(all_true_ranks=[row["true_rank"] for row in exact],
                used_rows=sorted(used),
                pin_ranks={letter: exact[letter]["true_rank"] for letter in guess["frequent"][:8]},
                reset_names_correct=sum(x == y for x, y in zip(guess["q"], truth["q"], strict=True)),
                receipt=pin(comparison), timing=timing)


def ending_selection(packet, raw, language, directory, end, fixed, arm_name="P8"):
    if end - awake() < 6:
        return dict(status="ARM_CAP_FIRST_KEY_RETAINED")
    data = read(packet)
    key = read(raw)["certificate"]["witness"]
    try:
        _, scan_receipt = scan(data, key, directory, end - 3, f"{arm_name}-equivalent", fixed)
    except (RuntimeError, TimeoutError):
        timings = sorted(directory.glob(f"{arm_name}-equivalent-*.timing.json"))
        if not timings or read(timings[-1])["watchdog"] != "time":
            raise
        return dict(status="ARM_CAP_FIRST_KEY_RETAINED", scan_timing=read(timings[-1]))
    if end - awake() < 3:
        return dict(status="ARM_CAP_FIRST_KEY_RETAINED", scan=scan_receipt)
    spec = directory / f"{arm_name}-score-input.json"
    result = directory / f"{arm_name}-selected.json"
    write(spec, dict(language=language, readings=str(ROOT / scan_receipt["readings"]["path"])))
    cutoff = min(ENDING_CAP, end - awake())
    timing = child("fl1714_worker.py", ("ending", packet, raw, result, spec, awake() + cutoff),
                   f"{arm_name}-score", cutoff, directory)
    if timing["watchdog"] == "time":
        return dict(status="ARM_CAP_FIRST_KEY_RETAINED", scan=scan_receipt, score_timing=timing)
    success(timing)
    chosen = read(result)
    return {field: value for field, value in chosen.items() if field != "witness"} | dict(
        status="COMPLETE", snapshot=pin(result), scan=scan_receipt, score_timing=timing)


def fallback_order(guess):
    """Rank the same eight pins by confidence, with ties by row index."""
    margins = []
    for letter in guess["frequent"][:8]:
        first, second = guess["ranks"][letter]["top"][:2]
        assert guess["T"][letter] == first["row"] and first["row"] != second["row"]
        margin = first["score"] - second["score"]
        assert margin >= 0
        margins.append(dict(letter=letter, margin=margin))
    assert len(margins) == 8
    return sorted(margins, key=lambda row: (row["margin"], row["letter"]))


def open_grade(attempt, packet, truth):
    if attempt["status"] != "REPLAY":
        return None
    ending = attempt.get("ending", {})
    if ending.get("status") == "COMPLETE":
        key = read(verify_path(ending, "snapshot"))["witness"]
    else:
        key = read(verify_path(attempt, "snapshot"))["certificate"]["witness"]
    if "text_sha256" in attempt:
        assert text_hash(key["plaintext"]) == attempt["text_sha256"]
    result = grade(read(packet), truth, key, "L1249")
    return {k: v for k, v in result.items() if k not in ("reset_edits", "move_edits")}


def qualifies(score):
    return bool(score and score["correct"] >= MIN_CORRECT and score["ciphertext_equivalent"]
                and score["messages"] == 9 and score["letters"] == 1027
                and all(score[key] for key in ("forward", "decoded", "reverse")))

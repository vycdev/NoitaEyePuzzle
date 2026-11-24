"""Use the shared opening to vary a physical reset during the ending search."""

from fl1714_endings import parse
from fl1714_stock_ending import encode
from nj1606_common import replay
from rf1717_runtime import ASSETS, ROOT, WORK, at, awake, external, pin, read, success, write

FALLBACK_CAP = 300
MEAN_FLOOR = -5.5
BINARY = WORK / "assets/rf1717_joint"
BASE_SOURCE = ROOT / "scripts/je1707_joint.cpp"
PATCH = ROOT / "scripts/rf1717_opening.patch"
COMPLETE = {"COMPLETE", "TIME_CAP", "SIZE_CAP"}


def build(end):
    source = BINARY.with_suffix(".cpp")
    source.parent.mkdir(exist_ok=True)
    # Rebuild from the tracked parent and patch, with the job's child limits.
    timing = external(("/usr/bin/patch", "-o", source, BASE_SOURCE, PATCH),
                      "patch", min(30, end - awake()))
    success(timing)
    compile_timing = external(("/usr/bin/clang++", "-std=c++20", "-O3", "-DNDEBUG", source, "-o", BINARY),
                              "build", min(90, end - awake()))
    success(compile_timing)
    return dict(base=pin(BASE_SOURCE), patch=pin(PATCH), source=pin(source), binary=pin(BINARY),
                timings=[timing, compile_timing])


def score(data, key, lang):
    import numpy as np

    table = np.memmap(ASSETS / f"joint-{lang}.bin", dtype="<f8", mode="r")
    total = 0.0
    windows = 0
    for text, crib in zip(key["plaintext"], data["crib"], strict=True):
        for i in range(4, len(crib)):
            if crib[i] is not None:
                continue
            code = 0
            for letter in text[i-4:i+1]:
                code = 27 * code + letter
            total += float(table[code])
            windows += 1
    assert windows
    return total, windows


def active_key(decision):
    ending = decision["ending"]
    if ending["status"] == "COMPLETE":
        return read(at(ending["snapshot"]))["witness"]
    return read(at(decision["snapshot"]))["certificate"]["witness"]


def shared_opening(data, pins):
    first = data["crib"][0][0], data["ciphertext"][0][0]
    if first[0] in (0, None) or first[0] in pins or data["names"]:
        return None
    if any((crib[0], cipher[0]) != first
           for crib, cipher in zip(data["crib"], data["ciphertext"], strict=True)):
        return None
    return first[0]


def advanced(q, row):
    return [q[(old + 1) % len(q)] for old in row]


def lift(effective, row):
    q = [None] * len(effective)
    for target, old in enumerate(row):
        q[(old + 1) % len(q)] = effective[target]
    return q


def fallback(data, key, pins, directory, lang, end):
    """Search the legal sparse-row domains with a transported shared opening."""
    total, windows = score(data, key, lang)
    info = dict(base_sum_log2=total, windows=windows, base_mean_log2=total/windows,
                floor=MEAN_FLOOR)
    if total / windows >= MEAN_FLOOR:
        return None, info | dict(status="BASE_SCORE_QUALIFIED")
    fixed = set(pins) | dict(data["moves"]).keys()
    opening = shared_opening(data, fixed)
    if opening is None:
        return None, info | dict(status="INELIGIBLE_OPENING")
    cap = min(FALLBACK_CAP, end - awake())
    if cap < 3:
        return None, info | dict(status="NOT_RUN_HARD_LIMIT")
    input_path = directory / "rf1717_reset.input.txt"
    output = directory / "rf1717_reset.out.txt"
    effective = advanced(key["q"], key["T"][opening])
    encode(input_path, data, key, fixed)
    try:
        timing = external((BINARY, input_path, output, ASSETS / f"joint-{lang}.bin",
                           awake() + cap - 1, "reset"), "reset", cap, directory)
    finally:
        input_path.unlink()
    info.update(opening=opening, timing=timing, nominal_cap=FALLBACK_CAP)
    if timing["watchdog"] == "time":
        return None, info | dict(status="TIME_CAP")
    success(timing)
    candidate, details, _ = parse(output, data, key["q"])
    assert details["status"] in COMPLETE
    state = details.pop("status")
    info.update(details)
    candidate["q"] = lift(effective, candidate["T"][opening])
    assert all(candidate["T"][x] == key["T"][x] for x in fixed)
    physical = replay(data, candidate, "L1249")
    assert score(data, candidate, lang) == (details["selected_sum_log2"], windows)
    assert total == details["stock_sum_log2"]
    info.update(physical=physical, output=pin(output), reset_changes=sum(
        x != y for x, y in zip(key["q"], candidate["q"], strict=True)))
    if candidate["q"] == key["q"] or details["selected_sum_log2"]/windows < MEAN_FLOOR:
        return None, info | dict(status=state if state != "COMPLETE" else "NO_QUALIFYING_RESET")
    selected = directory / "rf1717_reset.selected.json"
    write(selected, dict(witness=candidate, **details))
    return candidate, info | dict(status="ADOPTED", snapshot=pin(selected))


def refine(decision, packet, directory, lang, end):
    if decision["status"] != "REPLAY":
        return decision
    data = read(packet)
    key = active_key(decision)
    candidate, info = fallback(data, key, decision["pins"], directory, lang, end)
    if candidate is None:
        return decision | dict(reset_fallback=info)
    from sc1409_replay_io import text_hash

    return decision | dict(route=decision["route"] + "/reset", base_ending=decision["ending"],
                           ending=dict(status="COMPLETE", snapshot=info["snapshot"]),
                           text_sha256=text_hash(candidate["plaintext"]), reset_fallback=info)

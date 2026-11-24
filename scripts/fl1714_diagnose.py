"""Measure where a qualifying opened ending was lost in the frozen selection."""

import shutil

from fl1714_endings import encode, parse
from fl1714_runtime import ASSETS, ROOT, at, awake, external, read, success
from fl1714_stock_ending import candidates


def joint_diagnosis(data, truth, first, decision, directory, language, end):
    binary = ASSETS / "fl1714_ending_diagnostic"
    timings = []
    if not binary.exists():
        source = ASSETS / "fl1714_ending_diagnostic.cpp"
        shutil.copyfile(ROOT / "scripts/je1707_joint.cpp", source)
        timing = external(("patch", "-s", source, ROOT / "scripts/fl1714_ending_diagnostic.patch"),
                          "fl1714_diagnostic_patch", min(20, end - awake()), directory)
        success(timing)
        timings.append(timing)
        timing = external(("clang++", "-O3", "-std=c++20", source, "-o", binary),
                          "fl1714_diagnostic_build", min(45, end - awake()), directory)
        success(timing)
        timings.append(timing)
    source, output, answer = (directory / f"fl1714_diagnostic_{name}.txt" for name in ("in", "out", "text"))
    fixed = set(decision["pins"]) | dict(data["moves"]).keys()
    encode(source, data, first, fixed)
    answer.write_text("".join(chr(65 + x) for body in truth["plaintext"] for x in body) + "\n")
    answer.chmod(0o600)
    cutoff = min(300, end - awake())
    try:
        timing = external((binary, source, output, ASSETS / f"joint-{language}.bin",
                           awake() + cutoff - 1, answer),
                          "fl1714_ending_diagnostic", cutoff, directory)
    finally:
        source.unlink()
        answer.unlink()
    timings.append(timing)
    if timing["watchdog"] in {"time", "memory"}:
        return dict(cause="ending diagnostic cap", timings=timings)
    success(timing)
    _, check, _ = parse(output, data, first["q"])
    chosen = decision["ending"]
    if check["status"] != "COMPLETE":
        return dict(cause="ending diagnostic cap", diagnostic_status=check["status"], timings=timings)
    for field in ("legal_keys", "distinct_readings", "key_index", "selected_sum_log2"):
        assert check[field] == chosen[field], field
    count, correct, score = (at(timing["log"])).read_text().split()
    result = dict(timings=timings, qualifying_endings=int(count))
    if int(count):
        return result | dict(cause="equivalent ending lost on score",
                             margin=chosen["selected_sum_log2"] - float(score),
                             margin_unit="summed log2 score", best_qualifying_correct=int(correct))
    return result | dict(cause="no qualifying ending in the enumerated neighborhood")


def stock_diagnosis(data, truth, first, ending, language):
    import numpy as np
    from fl1714_stock_ending import MODEL_DIR
    from ps1648_selector import load_model
    from tk1693_search import flags_for_order

    scan = ending["scan"]
    rows, _ = candidates(at(scan["readings"]), first, list(map(len, data["crib"])))
    matrix = np.frombuffer(b"".join(b"".join(row[3]) for row in rows), dtype=np.uint8).reshape(len(rows), -1)
    planted = np.frombuffer(b"".join(map(bytes, truth["plaintext"])), dtype=np.uint8)
    correct = (matrix == planted).sum(axis=1)
    qualifying = np.flatnonzero(correct >= 1007)
    if qualifying.size == 0:
        return dict(cause="no qualifying ending in the enumerated neighborhood", qualifying_endings=0)
    ends = np.flatnonzero(flags_for_order(data, (matrix != matrix[0]).any(axis=0)))
    assert ends.size
    model = load_model(MODEL_DIR / f"model_{language}.ngram.gz")[5]
    scores = np.zeros(len(rows), dtype=np.float64)
    for end in ends:
        codes = np.zeros(len(rows), dtype=np.int32)
        for i in range(end - 4, end + 1):
            codes = 27 * codes + matrix[:, i]
        scores += model[codes]
    scores /= ends.size
    winner = int(scores.argmax())
    challenger = int(qualifying[scores[qualifying].argmax()])
    assert rows[winner][0] == ending["key_index"] and scores[winner] == ending["score"]["mean_log2"]
    return dict(cause="equivalent ending lost on score", qualifying_endings=int(qualifying.size),
                margin=float(scores[winner] - scores[challenger]), margin_unit="mean log2 score",
                best_qualifying_correct=int(correct[challenger]))


def ending_miss(row, case, directory, end):
    data, truth = (read(at(case[name])) for name in ("packet", "answer"))
    decision = row["decision"]
    first = read(at(decision["snapshot"]))["certificate"]["witness"]
    ending = decision["ending"]
    if ending["status"] != "COMPLETE":
        return dict(cause="ending engine cap", joint_status=decision["joint"]["status"],
                    fallback_status=ending["status"])
    if ending == decision["joint"]:
        return joint_diagnosis(data, truth, first, decision, directory, case["language"], end)
    return stock_diagnosis(data, truth, first, ending, case["language"])

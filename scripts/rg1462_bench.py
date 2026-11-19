"""Prepare benchmark exteriors and evaluate the sealed synthetic repairs."""
from cf1453_data import verified
from er1459_inputs import DEVELOPMENT, OPENED
from er1459_panel import CONTROLS, LABELS
from lr1434_score import Model
from rg1462_common import OLD_WORK, PRIOR, WORK, output
from sc1409_replay_io import parse, pin, read, text_hash, write
from te1444_pins import exterior, score_tail
from to1442_model import weights
from to1442_search import anchor, record

BENCHMARK = (
    ("dev_EN_a", 1), ("dev_fi0", 2), ("dev_EN_c", 3), ("dev_fi0", 4),
    ("dev_EN_a", 5), ("dev_fi0", 6), ("dev_en1", 7), ("dev_fi0", 9),
)


def name_for(label, message):
    return f"{label}_{message}"


def spec_path(name):
    return WORK / "inputs" / f"{name}.spec.json"


def answer(label):
    path = OLD_WORK / "answers" / f"{label}.json"
    manifest = read(PRIOR / "BULK_MANIFEST.json")["artifacts"]
    spec = next(row for row in manifest if row["path"] == str(path))
    return read(verified(spec))


def prepare():
    panel = read(PRIOR / "FREEZE.json")["inputs"]
    result = {}
    for label, number in BENCHMARK:
        name = name_for(label, number)
        packet = verified(panel[label]["packet"])
        case = parse(packet)
        planted = answer(label)
        record(case, planted)
        message = number - 1
        start = anchor(case, planted, message, "whole")
        outside = exterior(planted["plaintext"], message, start)
        path = WORK / "inputs" / f"{name}.exterior.json"
        write(path, outside)
        write(spec_path(name), dict(packet=str(packet), exterior=str(path), message=number,
                                   start=start, width="whole"))
        result[name] = dict(packet=pin(packet), spec=pin(spec_path(name)),
                            exterior=pin(path), message=number, start=start,
                            known_exterior=sum(map(len, outside)), language=Model(case).language)
    for label, inputs in panel.items():
        if inputs["leader"]:
            write(spec_path(label), dict(packet=str(verified(inputs["packet"])),
                leader=str(verified(inputs["leader"])), width="whole"))
    write(output("bench_prepare"), result)


def accuracy(left, right):
    return sum(a == b for a, b in zip(left, right, strict=True))


def assess(case, run, planted, outside, *, mixed_legal=None):
    message, start = run["message"] - 1, run["start"]
    line = planted["plaintext"][message]
    mixed_line = outside[message] + line[start:]
    compatible = exterior(planted["plaintext"], message, start) == outside
    if compatible:
        record(case, planted)
    scores = weights(case, "TAILOPT")
    planted_score = score_tail(scores, mixed_line, start)
    assert run["exterior"] == text_hash(outside)
    candidates = run.get("candidates", [])
    for row in candidates:
        key = row["witness"]
        record(case, key)
        assert exterior(key["plaintext"], message, start) == outside
        assert row["objective"] == score_tail(scores, key["plaintext"][message], start)
    best = max(candidates, key=lambda r: r["objective"], default=None)
    best_score = best["objective"] if best else None
    bound = run.get("best_bound")
    if bound is not None and bound > 0:
        bound = None  # The CP-SAT default zero is not an informative upper bound here.
    if best and bound is not None:
        assert best_score <= bound + 1e-6
    if compatible and bound is not None:
        assert planted_score <= bound + 1e-6, (planted_score, bound)
    selected_digest = run.get("selection", {}).get("text_sha256")
    selected = next((row for row in candidates if row["text_sha256"] == selected_digest), best)

    def correct(row):
        return accuracy(line, row["witness"]["plaintext"][message]) if row else None

    selected_correct = correct(selected)
    best_correct = correct(best)
    any_correct = max(map(correct, candidates), default=None)
    best_released = (accuracy(line[start:], best["witness"]["plaintext"][message][start:])
                     if best else None)
    selected_released = (accuracy(line[start:], selected["witness"]["plaintext"][message][start:])
                         if selected else None)
    solved = best_released == len(line) - start
    if solved:
        label = "solved"
    elif not compatible and mixed_legal is not True:
        label = "infeasible_splice" if mixed_legal is False else "unresolved_splice"
    elif best_score is None or planted_score > best_score:
        label = "search_limited"
    elif planted_score < best_score:
        label = "selection_limited"
    else:
        label = "score_tie"
    passing = selected_correct is not None and selected_correct * 100 >= 98 * len(line)
    return dict(classification=label, planted_objective=planted_score, found_objective=best_score,
                bound=bound, selected_correct=selected_correct, objective_leader_correct=best_correct,
                maximum_found_correct=any_correct, total=len(line), start=start, message=message+1,
                status=run["status"], candidates=len(candidates), planted_exterior=compatible,
                splice_legal=True if compatible or solved else mixed_legal,
                released_correct=selected_released,
                released_total=len(line)-start, pass_98=passing,
                selected_exact=selected_correct == len(line),
                any_98=any_correct is not None and any_correct * 100 >= 98 * len(line))


def compare_benchmark(arm, timings, labels):
    result = {}
    for label, message in BENCHMARK:
        tag = name_for(label, message)
        if tag not in labels:
            continue
        spec = read(spec_path(tag))
        key = answer(label)
        case = parse(spec["packet"])
        filename = output(f"{arm}_{tag}")
        run = read(filename)
        result[tag] = assess(case, run, key, read(spec["exterior"])) | dict(
            timing=timings[f"{arm}_{tag}"], output=pin(filename), language=Model(case).language)
    return result


def compare_panel():
    from rg1462_splice import splice

    panel = read(PRIOR / "STAGE3.json")["runs"]
    inputs = read(PRIOR / "FREEZE.json")["inputs"]
    summary = {}
    for label in LABELS:
        run = panel[label]
        if not run["attempts"]:
            summary[label] = dict(classification="no_release")
            continue
        case = parse(verified(inputs[label]["packet"]))
        seed = read(verified(inputs[label]["leader"]))["witness"]
        planted = seed if label in CONTROLS else answer(label)
        rows = []
        for attempt in run["attempts"]:
            path = verified(attempt["output"])
            saved = read(path)
            number, start = saved["message"], saved["start"]
            outside = exterior(seed["plaintext"], number-1, start)
            compatible = exterior(planted["plaintext"], number-1, start) == outside
            mixed_legal = splice(case, seed, planted, number-1, start,
                                 output(f"splice_{label}_{attempt['width']}")) if not compatible else True
            rows.append(assess(case, saved, planted, outside, mixed_legal=mixed_legal) | dict(
                receipt=pin(path), peak_rss_bytes=attempt["peak_rss_bytes"]))
        summary[label] = dict(attempts=rows, control=label in CONTROLS,
                              classification=rows[0]["classification"])
    write(output("panel_diagnosis"), summary)

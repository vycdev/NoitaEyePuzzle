"""Enumerate the cross-product of chart corrections and single crib substitutions."""

from collections import Counter
from hashlib import sha256
from time import process_time

from edit_proofs import certificates
from screen import JOIN_LIMITS, decision, project
from settings import GENERATED, chart_rows, corrected_chart, digest, menu, read_json, write_json

SCREEN_CPU = 260
DECISION_CPU = 220


def offered_names(windows):
    return sorted({name for window in windows for name in window["names"]})


def changed_rows(rows, index, name):
    s, _, t = rows[index]
    return rows[:index] + ((s, name, t),) + rows[index + 1:]


def changed_windows(windows, tag):
    if tag is None:
        return windows
    index, new = tag
    copy = [{"glyphs": w["glyphs"], "names": list(w["names"])} for w in windows]
    for window in copy:
        width = len(window["glyphs"]) - 1
        if index < width:
            window["names"][index] = new
            return copy
        index -= width
    raise AssertionError("edit location outside the disclosed action sequence")


def local_trial(rows, p, deadline):
    if process_time() >= deadline:
        return {"status": "UNKNOWN", "reason": "pool_cpu"}
    result = decision(rows, p, deadline, JOIN_LIMITS)
    result.pop("nodes", None)
    result.pop("components", None)
    return result


def joined_chart(packet, chart, deadline):
    windows = packet["windows"]
    p = len(chart)
    rows = chart_rows(windows, chart)
    names = offered_names(windows)
    proofs, potential = certificates(rows, p)
    if proofs:
        unchanged = {"status": "UNSAT", "reason": "certificate"}
    else:
        unchanged = local_trial(rows, p, deadline)
    trials = []
    for index in potential:
        for name in names:
            if name == rows[index][1]:
                continue
            trial = local_trial(changed_rows(rows, index, name), p, deadline)
            trials.append([index, name, trial])
    return {"proofs": proofs, "unchanged": unchanged, "trials": trials,
            "pruned": (len(rows) - len(potential)) * (len(names) - 1)}


def solution_list(record):
    for chart_index, entry in enumerate(record["charts"]):
        yield chart_index, None, entry["unchanged"]
        for index, name, trial in entry["trials"]:
            yield chart_index, [index, name], trial


def run(public):
    start = process_time()
    all_reports = {}
    packets = public["packets"]
    totals = Counter()
    for label, packet in sorted(packets.items()):
        corrections = menu(packet)
        charts = [
            joined_chart(packet, corrected_chart(packet["chart"], change), start + DECISION_CPU)
            for change in corrections
        ]
        report = {"menu": corrections, "charts": charts}
        all_reports[label] = report
        summary = Counter(trial["status"] for _, _, trial in solution_list(report))
        summary["pruned"] = sum(chart["pruned"] for chart in charts)
        summary["chart_corrections"] = len(corrections)
        summary["proofs"] = sum(len(chart["proofs"]) for chart in charts)
        summary["tested"] = sum(len(chart["trials"]) + 1 for chart in charts)
        totals.update(summary)
    for label, report in all_reports.items():
        viable = [(chart, edit) for chart, edit, trial in solution_list(report) if trial["status"] == "SAT"]
        unknown = sum(trial["status"] == "UNKNOWN" for _, _, trial in solution_list(report))
        report["winner"] = viable[0] if len(viable) == 1 and not unknown else None
        report["predictions"] = [[None] * 8 for _ in packets[label]["windows"]]
        if report["winner"] is None:
            continue
        selected_chart, edit = report["winner"]
        chart = corrected_chart(packets[label]["chart"], report["menu"][selected_chart])
        candidate = next(trial for i, tag, trial in solution_list(report) if i == selected_chart and tag == edit)
        windows = changed_windows(packets[label]["windows"], edit)
        projection = project(windows, chart, candidate, start + SCREEN_CPU)
        report["projection"] = projection
        report["predictions"] = [[glyph for status, glyph in row] for row in projection["cells"]]
    return {"public_sha256": digest(public), "packets": all_reports,
            "counts": dict(totals), "cpu_seconds": process_time() - start}


def main():
    public = read_json(GENERATED / "edit_public.json")
    result = run(public)
    path = GENERATED / "edit_seal.json"
    write_json(path, result)
    print(f"{result['counts']} in {result['cpu_seconds']:.3f} CPU s")
    print(f"sealed edit {sha256(path.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()

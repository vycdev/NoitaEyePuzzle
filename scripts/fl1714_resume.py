"""Recover the completed Finnish 720-letter decision from its saved outputs."""

from dt1568_prepare import audit_root
from cl1466_engine import load_case
from nj1606_common import replay
from sc1409_replay_io import text_hash
from sp1665_search import prefix_case
from ss1686_moves import prefix_hits

from fl1714_develop import cpu_seconds, grade_case
from fl1714_proposal import MULTI_CAP, SCHEDULE
from fl1714_run import diagnose
from fl1714_runtime import OUT, RUNS, TMP, answer_path, boundary, checkpoint, inputs, pin, read, setup
from fl1714_stock import ARM_CAP, fallback_order, qualifies


def only_timing(directory, label):
    timing, = (row for path in directory.glob(f"{label}-*.timing.json")
               if (row := read(path))["label"] == label)
    return timing


def recover():
    end = boundary("fl1714_fi720_recovery")
    previous = read(OUT / "fl1714_stage1_progress.json")
    tag = "fl1714_opened-fi-720"
    assert set(previous["cases"]) == {"en-720"}
    directory = RUNS / tag
    packet, root = inputs(tag)
    answer = answer_path("fl1714_opened-fi")
    case = dict(packet=pin(packet), root=pin(root), answer=pin(answer), language="fi")
    data, truth = read(packet), read(answer)
    controls = dict(physical=replay(data, truth, "L1249"),
                    domains=audit_root(read(root), prefix_case(load_case(packet)), truth),
                    export_timing=only_timing(TMP, f"export-{tag}"))
    scores = []
    for i, spec in enumerate(read(SCHEDULE)["starts"]):
        name = f"fl1714_start{i:02d}"
        path = directory / (name + ".json")
        timing = only_timing(directory, name)
        row = dict(index=i, method=spec["method"], timing=timing, status="INCOMPLETE")
        if path.is_file() and timing["returncode"] == 0 and not timing["watchdog"]:
            candidate = read(path)
            hits = prefix_hits(data, candidate)
            assert hits == candidate["prefix_hits"]
            row.update(status="COMPLETE", hits=hits, loss=candidate["stats"]["best_surrogate_loss"],
                       iterations=candidate["stats"]["iterations"], candidate=pin(path))
        scores.append(row)
    complete = [row for row in scores if row["status"] == "COMPLETE"]
    winner = min(complete, key=lambda row: (-row["hits"], row["loss"], row["index"]))
    guess = directory / "fl1714_proposal.json"
    chosen = read(guess)
    source = read(directory / f"fl1714_start{winner['index']:02d}.json")
    assert all(chosen[k] == source[k] for k in ("q", "T", "prefix_hits", "stats"))
    assert chosen["prefix_hits"] == 720
    proposal = dict(method="M", stock=None, multi=dict(scores=scores, selected=winner,
                    n_complete=len(complete), budget=MULTI_CAP),
                    proposal=dict(proposal=pin(guess), prefix_hits=720, timing=only_timing(directory, "fl1714_rank8")))
    first = directory / "P8.json"
    raw = read(first)
    assert raw["status"] == "REPLAY"
    attempt = {k: raw[k] for k in ("elapsed", "build_seconds", "prefix_models", "suffix_clauses", "pins", "sat")}
    attempt.update(route="P8", status="REPLAY", nominal_cap=ARM_CAP,
                   dropped=[], replaced_pin=None, snapshot=pin(first), timing=only_timing(directory, "P8"))
    joint = directory / "P8-joint.selected.json"
    selected = read(joint)
    ending = {key: selected[key] for key in selected if key != "witness"}
    ending["snapshot"] = pin(joint)
    assert ending["status"] == "COMPLETE" and ending["timing"] == only_timing(directory, "P8-joint")
    decision = attempt | dict(order=fallback_order(chosen), joint=ending, ending=ending,
                              physical=replay(data, selected["witness"], "L1249"),
                              text_sha256=text_hash(selected["witness"]["plaintext"]), attempts=[attempt])
    row = dict(proposal=proposal, decision=decision)
    evaluation = grade_case(case, row, directory, end)
    diagnostic = diagnose(row, evaluation, case, directory, end)
    record = dict(input=case, controls=controls, result=row, grade=evaluation, diagnostic=diagnostic)
    previous["cases"]["fi-720"] = record | dict(read=qualifies(evaluation["grade"]), cpu_seconds=cpu_seconds(record))
    previous["lowest_each"]["fi"] = 720
    previous["cpu_seconds"] = cpu_seconds(previous)
    for field in ("utc", "awake_seconds", "remaining_awake_seconds"):
        del previous[field]
    checkpoint("fl1714_stage1_progress", **previous)
    checkpoint("fl1714_fi720_recovery", status="PASS", recovered=pin(joint),
               correct=evaluation["grade"]["correct"], cause=diagnostic["cause"])


if __name__ == "__main__":
    setup()
    recover()

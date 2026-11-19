"""Replay frozen C1 on explicitly opened W4 puzzle pools."""
from collections import Counter
from itertools import chain
from pathlib import Path
import subprocess

from cl1466_engine import load_case
from lr1434_score import FLOOR, MARGIN, Model, select
from pf1451_pool import score_config
from sc1409_replay_io import pin, read, verify
from w4r1482_run import CASES, OLD, LADDER, inputs, manifest, matching, verified_path
from w4g1486_watch import OUT, WORK, checkpoint, remaining, setup

REPAIR = Path("results/w4repair_1482_20261119")
REVISION = "0ec0def1b"
THRESHOLD = 1007


def pinned_file(path, revision):
    expected = subprocess.check_output(["git", "show", f"{revision}:{path}"])
    assert Path(path).read_bytes() == expected, path
    return pin(path)


def collapse(records, attempts):
    """Use the best-S5 descendant or seed, in original seed encounter order."""
    parent = {}
    for attempt in attempts:
        accepted = attempt["accepted"]
        if accepted is not None:
            digest = accepted["text_sha256"]
            assert digest not in parent
            parent[digest] = attempt["incumbent_sha256"]
    roots, selected = {}, {}
    for row in records:
        digest = row["text_sha256"]
        assert digest not in roots
        if row.get("origin") == "window":
            root = roots[parent.pop(digest)]
        else:
            root = digest
        roots[digest] = root
        if root not in selected or row["S5"] > selected[root]["S5"]:
            selected[root] = row
    assert not parent
    return list(selected.values())


def diagnostics(model, records, scores, indices, floors):
    if not scores:
        return dict(reason="empty pool")
    top = sorted(range(len(scores)), key=lambda i: (-scores[i]["S"], i))[:20]
    texts = [bytes(chain.from_iterable(records[i]["witness"]["plaintext"])) for i in top]
    size = len(texts[0])

    def distance(a, b):
        return sum(x != y for x, y in zip(a, b, strict=True))

    consensus = bytes(Counter(column).most_common(1)[0][0] for column in zip(*texts, strict=True))
    center = min(range(len(top)), key=lambda i: distance(texts[i], consensus))
    spread = max(distance(texts[center], other) for other in texts)
    center_old4 = scores[top[center]]["old4"]
    lead = scores[top[0]]
    gap = lead["S"] - scores[top[1]]["S"] if len(top) > 1 else None
    worst = model.worst(records[top[0]]["witness"]["plaintext"])
    r2 = dict(center_sha256=scores[top[center]]["sha256"], old4=center_old4, old4_floor=FLOOR,
              max_distance=spread, allowed_distance=size * .02,
              agreement_ok=spread <= size * .02, floor_ok=center_old4 >= FLOOR)
    r0 = dict(leader_sha256=lead["sha256"], S5=lead["S"], margin=gap, margin_threshold=MARGIN,
              old4=lead["old4"], old4_floor=FLOOR, worst_message=worst,
              worst_message_floor=floors[model.language],
              margin_ok=gap is None or gap > MARGIN, floor_ok=lead["old4"] >= FLOOR,
              worst_message_ok=worst >= floors[model.language])
    assert (indices["R2"] is not None) == (r2["agreement_ok"] and r2["floor_ok"])
    assert (indices["R0_guarded"] is not None) == (
        r0["margin_ok"] and r0["floor_ok"] and r0["worst_message_ok"])
    return dict(R2=r2, R0_guarded=r0, old4_at_or_above_floor=sum(r["old4"] >= FLOOR for r in scores))


def decision(model, records, truth=None):
    floors = score_config()["thresholds"]
    indices, scores = select(model, records, floors)
    chosen = indices["C1"]
    candidate = None if chosen is None else records[chosen]
    digest = None if candidate is None else scores[chosen]["sha256"]
    correct = (None if candidate is None or truth is None else
               matching(truth, candidate["witness"]["plaintext"]))
    summary = dict(pool=len(records), selected_sha256=digest, correct=correct,
                   rule=next((name for name in ("R2", "R0_guarded") if indices[name] is not None), None),
                   guards=diagnostics(model, records, scores, indices, floors))
    return summary, scores


def archived_pools():
    for name in CASES:
        for arm in ("P", "PR"):
            yield REPAIR, "w4r1482", f"panel_{arm}_{name}", name
    for name in ("A_en", "C_en", "C_fi"):
        yield REPAIR, "w4r1482", f"panel_control_{name}", name
    for tag, name in (("pilot_PR_A_en", "A_en"), ("pilot_P_new_en_C1", "new_en_C1"),
                      ("pilot_variance_new_en_C1", "new_en_C1")):
        yield REPAIR, "w4r1482", tag, name
    for name in CASES:
        yield OLD, "w4e1476", f"fix_{name}", name
        if name.startswith("new_"):
            yield OLD, "w4e1476", f"control_{name}", name
    for name in ("A_en", "C_en"):
        for oracle in range(5):
            yield OLD, "w4e1476", f"{name}_O{oracle}", name
    for name in ("A_fi", "C_fi"):
        yield OLD, "w4e1476", f"exact_{name}", name
    for name in ("A_en", "A_fi"):
        yield OLD, "w4e1476", f"replay_{name}", name


def stage0():
    setup()
    checkpoint("STAGE0_START", status="STARTED", start=read(WORK / "start.json"))
    revision = subprocess.check_output(["git", "rev-parse", REVISION + "^{commit}"]).decode().strip()
    subprocess.run(["git", "merge-base", "--is-ancestor", revision, "HEAD"], check=True)
    frozen_inputs = (
        *(REPAIR / f"{name}.json" for name in ("FREEZE", "PANEL_PLAN", "PILOT_PIN", "STAGE3",
                                               "STAGE3_SUPPLEMENT", "BULK_MANIFEST")),
        REPAIR / "REPRODUCE.md", OLD / "BULK_MANIFEST.json", OLD / "DEV_INPUTS.json",
        OLD / "STAGE3.json", LADDER / "DEV_INPUTS.json", LADDER / "FREEZE.json",
        Path("results/tailenc_1444_20261119/FREEZE.json"),
        *(Path(f"scripts/{name}.py") for name in (
            "lr1434_score", "cn1420_stages", "mc1383_run", "lb1394_common", "pf1451_pool",
            "w4r1482_run", "w4r1482_engine", "w4r1482_paths", "w4r1482_panel",
            "cl1466_engine", "cl1466_lean", "w4l1473_engine", "w4l1473_moves",
            "cs1464_engine", "cg1426_pool", "sc1409_sat", "sc1409_replay_sat",
            "w4c1471_engine", "w4c1471_grade", "sc1409_replay_io")),
    )
    tracked = [pinned_file(path, revision) for path in frozen_inputs]
    freeze = read(LADDER / "FREEZE.json")
    assets = [verify(asset) for asset in freeze["assets"]]
    assert Path(assets[0]["path"]).resolve() == Path("/Users/vycdev/eyeloop/venv/bin/python").resolve()
    specs = inputs(include_answers=True)
    old_finnish = read(LADDER / "DEV_INPUTS.json")["cases"]["A_fi"]
    specs["A_fi"] = {kind: verified_path(old_finnish[kind], Path(f"generated/w4l1473/{category}/A_fi.json"))
                     for kind, category in (("packet", "inputs"), ("answer", "answers"))}
    case_truth = {name: (Model(load_case(spec["packet"])), read(spec["answer"])["plaintext"])
                  for name, spec in specs.items()}
    assert all(FLOOR == -2.46 and MARGIN == .00533242767891994 for _ in [0])
    manifests = {folder: manifest(folder) for folder in (REPAIR, OLD)}
    panel = read(REPAIR / "STAGE3.json")["cases"]
    panel.update(read(REPAIR / "STAGE3_SUPPLEMENT.json")["cases"])
    earlier_panel = read(OLD / "STAGE3.json")["cases"]
    rows = {}
    for folder, bulk, tag, name in archived_pools():
        path = f"generated/{bulk}/outputs/{tag}.json"
        archive = manifests[folder][path]
        captured = read(verified_path(archive, path))
        model, truth = case_truth[name]
        records, attempts = captured["certificates"], captured.get("repair_attempts", [])
        archived, _ = decision(model, records, truth)
        reduced = collapse(records, attempts)
        collapsed = archived if len(reduced) == len(records) else decision(model, reduced, truth)[0]
        expected = panel.get(tag) if folder == REPAIR else earlier_panel.get(tag)
        if expected is not None:
            assert archived["pool"] == expected["certificates"], tag
            assert archived["correct"] == (expected["C1"] or {}).get("correct"), tag
        summary = dict(case=name, archive=archive, archived=archived, collapsed=collapsed)
        if tag == "panel_PR_new_en_A":
            seeds = [row for row in records if row.get("origin") != "window"]
            summary["seeds_only"] = decision(model, seeds, truth)[0]
        rows[tag] = summary
    newly_wrong = [tag for tag, row in rows.items() if row["collapsed"]["correct"] is not None
                   and row["collapsed"]["correct"] < THRESHOLD
                   and row["collapsed"]["selected_sha256"] != row["archived"]["selected_sha256"]]
    finnish_loss = [tag for tag, row in rows.items() if row["case"] == "C_fi"
                    and row["archived"]["correct"] == 1027 and row["collapsed"]["correct"] != 1027]
    assert rows["panel_PR_C_fi"]["archived"]["correct"] == 1027
    selected = "archived_distinct_texts" if newly_wrong or finnish_loss else "lineage_collapse"
    checkpoint("STAGE0", status="PASS", revision=revision, start=read(WORK / "start.json"), tracked=tracked,
               assets=assets, input_pins={name: {kind: pin(path) for kind, path in spec.items()}
                                          for name, spec in specs.items()},
               thresholds=score_config()["thresholds"], case_pools=len(rows),
               newly_wrong=newly_wrong, C_fi_exact_losses=finnish_loss, pools=rows, pool_rule=selected)
    checkpoint("LINEAGE_FREEZE", status="FROZEN_BEFORE_STAGE1", revision=revision, replay=pin(OUT / "STAGE0.json"),
               pool_rule=selected, lineage="Retain the highest-S5 member of each seed and its descendants, "
               "ties by earliest encounter, lineages in seed encounter order. Repair parent is the archived "
               "incumbent digest. No score thresholds changed. G retains every key certificate; identical "
               "texts contribute once, at first encounter, to frozen C1.", authorizing_archive_safety=True)


if __name__ == "__main__":
    stage0()

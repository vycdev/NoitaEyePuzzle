"""Reproduce SELECT38 and export letter-free masks before calibration."""
from collections import Counter
import sys

from gd1404_clock import GEN, OUT, ROOT, clock, load, pin, verify, write
import sl1403_panel as panel
import sl1403_common as frozen_common
from sl1403_replay import roundtrip

# The frozen modules default to SELECT38's output/cache paths.
import gd1404_clock
from importlib import reload
reload(gd1404_clock)
panel.clock = lambda label: clock(label, 0)

BASE = ROOT / "results/select38_1403_20261118"
FALSE_CASE = ("1396 development and controls", "SEARCH_EN_b")


def freeze_pins(freeze):
    items = {s["path"]: s for s in freeze["pins"] + freeze["model_tables"] +
             freeze["prior_protocols"] + [freeze["replay_105"]]}
    for row in freeze["datasets"] + freeze["finite_controls"]:
        for spec in row["pins"]:
            if spec["path"] in items and items[spec["path"]] != spec:
                raise ValueError(f"Conflicting pins for {spec['path']}")
            items[spec["path"]] = spec
    for spec in items.values():
        verify(spec)
    return list(items.values())


def hidden_masks(p, records, truth, masks):
    if not records or truth is None:
        return
    target = panel.np.frombuffer(panel.flat(truth), panel.np.uint8)
    candidates = panel.matrix(records, p)
    for i, distance in enumerate(panel.np.count_nonzero(candidates != target, axis=1)):
        if not 21 <= distance <= 90:
            continue
        wrong = candidates[i]
        groups = {}
        for pos in panel.np.flatnonzero(wrong != target):
            # Never export the old or new letter. Group only the changed
            # positions that share a directed hidden-name change.
            edge = (target[pos].item(), wrong[pos].item())
            groups.setdefault(edge, []).append(int(pos))
        masks.add(tuple(sorted(tuple(positions) for positions in groups.values())))


def stage0():
    clock("Stage 0 begin", 0, begin=True)
    paths = [BASE / f"{s}.json" for s in ("SELECTION_FREEZE", "STAGE2", "ROLE_CORRECTION")]
    freeze, past, correction = (load(path) for path in paths)
    pins = freeze_pins(freeze)
    clock("Frozen inputs verified", 0)
    old_rows = { (row["cohort"], row["tag"]): row for row in past["rows"] }
    results = []
    picked = []
    masks = set()
    skipped = []
    for frozen, (row, p, pool, truth) in zip(freeze["datasets"], panel.joined(skipped), strict=True):
        assert frozen == row, (frozen, row)
        identity = (row["cohort"], row["tag"])
        old = old_rows[identity]
        verify_empty = dict(returned=False, correct=None, false_accept=False, exact=False,
                            equivalent=False, order4=None, text_sha256=None)
        r0 = panel.summarize(p, pool, truth, ("R0",))["rules"]["R0"] if p else verify_empty
        assert r0 == old["rules"]["R0"], (identity, r0)
        role = correction["correct_role"] if "/".join(identity) == correction["case"] else row["role"]
        results.append(dict(cohort=identity[0], tag=identity[1], role=role, **r0))
        if r0["returned"]:
            witness = next(w for w in pool if panel.sha(panel.flat(w)) == r0["text_sha256"])
            roundtrip(p, witness)
            picked.append(dict(cohort=identity[0], tag=identity[1], language=p["language"],
                               text=panel.flat(witness).hex(), lengths=list(map(len, p["crib"])),
                               known=[[x is not None for x in line] for line in p["crib"]]))
        hidden_masks(p, pool, truth, masks)
    assert skipped == freeze["unavailable"]
    assert len(results) == 134 and len(picked) == 33
    false, = [r for r in results if r["false_accept"]]
    assert (false["cohort"], false["tag"]) == FALSE_CASE
    assert false["correct"] == 989 and false["order4"] == -2.432473924729396
    control_seal = load(panel.BF / "SEAL_CONTROL_EN_a.json")
    control_grade = load(panel.BF / "GRADE_CONTROL_EN_a.json")
    known = load(verify(control_grade["selected_witness"]))
    p = panel.packet(verify(control_seal["input"]))
    roundtrip(p, known)
    assert Counter(r["role"] for r in results) == correction["corrected_counts"]
    mask_path = GEN / "difference_masks.json"
    mask_rows = sorted(masks, key=lambda m: (sum(map(len, m)), m))
    write(mask_path, mask_rows)
    pick_path = GEN / "r0_selected.json"
    write(pick_path, picked)
    write(OUT / "STAGE0.json", dict(
        status="PASS", pins=sorted(pins + [pin(p) for p in paths] + [
            control_grade["selected_witness"],
            *[pin(frozen_common.G / f"opened_{tag}.json") for tag in panel.PANEL[:-1]],
        ], key=lambda spec: spec["path"]),
        replay=results, returns=33, false_accept=false,
        known_key_round_trip=dict(case="1396 CONTROL_EN_a", messages=9, characters=1027),
        calibration_masks=dict(pin=pin(mask_path), count=len(mask_rows),
                               sizes=dict(Counter(sum(map(len, m)) for m in mask_rows))),
        quarantined_r0_selections=pin(pick_path),
        **clock("Stage 0 checkpoint", 0)))


if __name__ == "__main__":
    stage0()

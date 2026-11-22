"""Run the held-layout practice panel, suffix shuffle, and retained-layout timing."""
from fm1577_common import read, write
from wl1585_cases import TRUE, clamped, relpin
from wl1585_runtime import ARCHIVE, OLD, OUT, RESERVE, begin, launch, remaining, setup, stamp
from wl1585_stage1 import qualify, seal, task

def survivor_receipt(case):
    return ARCHIVE / f"REFUTE_{case}.json"


def survivors(case):
    path = survivor_receipt(case)
    data = read(path)
    kept = [row["layout"] for row in data["rows"] if row["status"] not in {"UNSAT", "UNSAT_ROOT"}]
    assert not data["unscanned"] and len(data["rows"]) == data["layouts"] == 82
    assert kept == data["survivors"]
    return kept


def run_group(label, declared, arm, cap):
    begin(label, runs=declared, arm=arm, cap=cap)
    specs = [task(tag, clamped(case, layout), cap, arm) for tag, case, layout in declared]
    timings = launch(specs)
    rows = {}
    for (tag, case, layout), spec, timing in zip(declared, specs, timings, strict=True):
        row = seal(spec, timing, case, layout, arm)
        facts = row["solver"].pop("added_facts", [])
        if facts:
            path = OUT / f"R2_{tag}_FACTS.json"
            write(path, facts)
            row["facts"] = relpin(path)
        rows[tag] = row
    stamp(label, status="SEALED", runs=rows)
    return rows


def result(cause, remedy, count, fi0, en0, alarm):
    if cause == "PASSAGE-CAUSE":
        return cause
    if remedy and count >= 3 and fi0 and not alarm:
        return "LAYOUT-FIXED"
    if en0 and count >= 2:
        return "LAYOUT-PARTIAL"
    if cause == "LAYOUT-CAUSE" and not remedy:
        return "LAYOUT-NOREMEDY"
    return "NO_DEFINED_VERDICT"


def main():
    setup()
    stage1, stage2 = (read(OUT / f"STAGE{i}.json") for i in (1, 2))
    assert relpin(OUT / "PLAN.md") == read(OUT / "FREEZE.json")["protocol"]
    arm = stage2["selected_arm"]
    begin("STAGE3", arm=arm)
    fi0_layout, = survivors("fi0")
    stamp("FI0_LAYOUT", status="SOLE_SURVIVOR", source=relpin(survivor_receipt("fi0")),
          survivor=fi0_layout, tested=82, others_refuted=81)
    panel = run_group("PANEL_PAIR", [("panel-fi0", "fi0", fi0_layout),
                                   ("panel-en1", "en1", TRUE["en1"])], arm, 1800)
    drops = {}
    if remaining() >= 1800+600+RESERVE+10:
        panel.update(run_group("PANEL_FI1", [("panel-fi1", "fi1", TRUE["fi1"])], arm, 1800))
    else:
        drops["FI1"] = "Insufficient time for 1,800 seconds plus the 600-second shuffle and closeout."
        stamp("PANEL_FI1", status="DROPPED_DEADLINE", reason=drops["FI1"])
    control_cap = 900 if remaining() >= 900+RESERVE+5 else 600
    if remaining() >= control_cap+RESERVE+3:
        control = run_group("SHUFFLE", [("shuffle-en0", "null", TRUE["en0"])], arm,
                            control_cap)["shuffle-en0"]
    else:
        drops["shuffle"] = "Insufficient time for even the 600-second control and closeout."
        control = dict(status="DROPPED_DEADLINE")
        stamp("SHUFFLE", **control)
    alarm = "certificate" in control
    if alarm:
        print("SOUNDNESS ALARM: matched EN0 suffix shuffle has a replayed certificate", flush=True)
    wrong = {}
    wrong_survivors = [site for site in survivors("en1") if site != TRUE["en1"]][:2]
    # Leave room for serial execution in case memory drops during the pair.
    if remaining() >= 1200+RESERVE+5:
        wrong = run_group("WRONG_LAYOUTS", [(f"wrong-en1-{site}", "en1", site)
                                            for site in wrong_survivors], arm, 600)
    else:
        drops["wrong_layouts"] = "Insufficient time to reserve two 600-second launches and closeout."
        stamp("WRONG_LAYOUTS", status="DROPPED_DEADLINE", reason=drops["wrong_layouts"])
    for row in (*panel.values(), *wrong.values()):
        qualify(row, OLD / "answers" / f"{row['case']}.json")
    en0 = (stage2["arms"][arm]["run"] if arm != "baseline" else stage1["pairs"]["en0"][0])
    graded = {"en0": en0, **{row["case"]: row for row in panel.values()}}
    exact = [case for case, row in graded.items() if row.get("grade", {}).get("passes")]
    verdict = result(stage1["status"], arm != "baseline", len(exact), "fi0" in exact, "en0" in exact, alarm)
    stamp("STAGE3", status="COMPLETE", verdict=verdict, arm=arm, plants=graded,
          selected_fi0_layout=fi0_layout, fi0_layout_withheld=True, graded_passes=exact,
          shuffle=control, shuffle_alarm=alarm, wrong_layouts=wrong, dropped=drops)


if __name__ == "__main__":
    main()

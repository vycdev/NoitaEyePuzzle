"""Finish exact counts using first-row arc branches on leading-first paths."""

import json
import sys

from pr1857_resume import ORIGINAL, SETTINGS as INDEXED, inputs
from pr1857_run import git_pin
from pr1857_runtime import OUT, ROOT, WORK, TAGS, begin, checkpoint, panel, pin, pinned, read, verify, write
from pr1857_stages import CODE, grade_menu

SETTINGS = OUT / "pr1857_projection_protocol.json"


def freeze():
    begin("projection_controls")
    indexed = read(INDEXED)
    kept = {}
    for tag, size in (("dev-fi", "2"), ("w6-en", "3")):
        stream = WORK / f"pr1857_resume-{tag}-window{size}.jsonl"
        count = groups = 0
        with stream.open("rb") as f:
            for line in f:
                if line.endswith(b"\n"):
                    count += json.loads(line)["count"]
                    groups += 1
        kept[f"{tag}-{size}"] = dict(file=pin(stream), groups=groups, lower_bound=count)
    checkpoint("indexed_interruption", status="INTERRUPTED", partial=kept, active_workers_reaped=2,
               note="Indexed exact counter checked, but its controller stopped before completing either outstanding count.")
    packet = inputs()["2", "w6-en"]
    checks = panel([("projection-toys", "project_toys", {}, 240),
                    ("projection-baseline", "project_first", packet, 600)])
    assert checks["projection-toys"]["status"] == "PASS"
    assert checks["projection-baseline"]["status"] == "EXACT_MENU"
    assert checks["projection-baseline"]["count"] == read(ORIGINAL)["trials"]["2"]["w6-en"]["count"]
    checkpoint("projection_controls", status="PASS", checks=checks)
    write(SETTINGS, dict(
        original_pilot=pin(ORIGINAL), indexed=pin(INDEXED), controls=pin(OUT / "pr1857_projection_controls.json"),
        code=[pin(ROOT / "scripts" / path) for path in (*CODE, "pr1857_resume.py",
                                                       "pr1857_project_first.py", "pr1857_projection.py")],
        unresolved=indexed["unresolved"], cpu_seconds_per_cell=1800,
        scope="Same exact prefixes and W6 counts. When first-row uses precede later rows on each glyph path, "
              "split disjointly by the first-row arcs, then use one exact existential proof for the later maps.",
    ))


def run():
    begin("projection")
    published = git_pin("origin/main", str(SETTINGS.relative_to(ROOT)))
    settings = read(SETTINGS)
    for spec in (*settings["code"], settings["controls"], settings["original_pilot"], settings["indexed"]):
        verify(spec)
    original = read(ORIGINAL)
    prior = read(OUT / "pr1857_stage0.json")
    packets = inputs()
    remaining = [tuple(key) for key in settings["unresolved"]]
    results = panel([(f"projection-{tag}-window{size}", "project_first", packets[size, tag],
                      settings["cpu_seconds_per_cell"]) for size, tag in remaining])
    for size, tag in remaining:
        trial = results.get(f"projection-{tag}-window{size}")
        if trial is None:
            continue
        case = prior["cases"][tag]
        original["trials"][size][tag] = grade_menu(trial, packets[size, tag], pinned(case["key"]),
                                                  case["1855_count"])
    achieved = {}
    for size, trials in original["trials"].items():
        achieved[size] = dict(exact=sum(row["status"] == "EXACT_MENU" for row in trials.values()),
                              planted=sum(row.get("planted_joint_present", False) for row in trials.values()),
                              qualifies=sum(row.get("qualifies", False) for row in trials.values()))
    assert all(row["qualifies"] <= 2 for row in achieved.values())
    checkpoint("projection", status="EXACT_POWER_STOP" if all(row["exact"] == 4 for row in achieved.values())
               else "UNRESOLVED_COUNTS", trials=original["trials"], by_size=achieved, protocol=published)
    checkpoint("stage2", status="GATED", reason="Both window sizes failed the first-move power gate.",
               plant_launches=0)
    checkpoint("stage3", status="GATED", reason="The full eight-row replay gate stayed closed.",
               plant_launches=0)
    checkpoint("stage4", status="GATED", reason="The all-used replay gate stayed closed.",
               plant_launches=0)


if __name__ == "__main__":
    {"freeze": freeze, "run": run}[sys.argv[1]]()

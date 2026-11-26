"""Recount capped window cells with an indexed cover and the same exact gates."""

import sys

from pr1857_run import PROTOCOL, git_pin
from pr1857_runtime import OUT, ROOT, TAGS, begin, checkpoint, panel, pinned, read, verify, write
from pr1857_stages import CODE, grade_menu, request

SETTINGS = OUT / "pr1857_resume_protocol.json"
ORIGINAL = OUT / "pr1857_stage2_pilot.json"
CPU_BUDGET = 1800


def inputs():
    prior = read(OUT / "pr1857_stage0.json")
    return {(size, tag): request(prior["cases"][tag]["archive_requests"]["8"], int(size))
            | {"upper": prior["cases"][tag]["1855_count"]}
            for size in ("2", "3") for tag in TAGS}


def freeze():
    begin("resume_controls")
    original = read(ORIGINAL)
    capped = [(size, tag) for size in original["trials"] for tag in TAGS
              if original["trials"][size].get(tag, {}).get("status") != "EXACT_MENU"]
    if not capped:
        return
    ref = inputs()["2", "w6-en"]
    checks = panel([("resume-toys", "toys", {}, 240),
                    ("resume-baseline", "menu", ref, 600)])
    assert checks["resume-toys"]["status"] == "PASS"
    assert checks["resume-baseline"]["status"] == "EXACT_MENU"
    assert checks["resume-baseline"]["count"] == original["trials"]["2"]["w6-en"]["count"]
    checkpoint("resume_controls", status="PASS", checks=checks)
    from pr1857_runtime import pin
    write(SETTINGS, dict(
        original_protocol=pin(PROTOCOL), original_pilot=pin(ORIGINAL),
        controls=pin(OUT / "pr1857_resume_controls.json"),
        code=[pin(ROOT / "scripts" / path) for path in (*CODE, "pr1857_resume.py")],
        unresolved=capped, cpu_seconds_per_cell=CPU_BUDGET,
        scope="Identical route equations, input packets, group law and gate. Index incompatible covers "
              "by their bound arcs, and omit diagonals already implied by six moved sites from blocking clauses.",
    ))


def run():
    begin("resume")
    published = git_pin("origin/main", str(SETTINGS.relative_to(ROOT)))
    settings = read(SETTINGS)
    for spec in (*settings["code"], settings["controls"], settings["original_pilot"], settings["original_protocol"]):
        verify(spec)
    original = read(ORIGINAL)
    prior = read(OUT / "pr1857_stage0.json")
    packets = inputs()
    remaining = [tuple(key) for key in settings["unresolved"]]
    results = panel([(f"resume-{tag}-window{size}", "menu", packets[size, tag], CPU_BUDGET)
                     for size, tag in remaining])
    for size, tag in remaining:
        trial = results.get(f"resume-{tag}-window{size}")
        if trial is None:
            continue
        case = prior["cases"][tag]
        original["trials"][size][tag] = grade_menu(trial, packets[size, tag], pinned(case["key"]),
                                                  case["1855_count"])
    trial_counts = {
        size: dict(exact=sum(row["status"] == "EXACT_MENU" for row in trials.values()),
                   planted=sum(row.get("planted_joint_present", False) for row in trials.values()),
                   qualifies=sum(row.get("qualifies", False) for row in trials.values()))
        for size, trials in original["trials"].items()
    }
    assert all(row["qualifies"] <= 2 for row in trial_counts.values())
    checkpoint("resume", status="EXACT_POWER_STOP" if all(row["exact"] == 4 for row in trial_counts.values())
               else "UNRESOLVED_COUNTS", trials=original["trials"], by_size=trial_counts, protocol=published)
    checkpoint("stage2", status="GATED", reason="Both window sizes failed the first-move power gate.",
               plant_launches=0)
    checkpoint("stage3", status="GATED", reason="The full eight-row replay gate stayed closed.",
               plant_launches=0)
    checkpoint("stage4", status="GATED", reason="The all-used replay gate stayed closed.",
               plant_launches=0)


if __name__ == "__main__":
    {"freeze": freeze, "run": run}[sys.argv[1]]()

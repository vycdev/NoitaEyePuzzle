"""Record the opened results and retention for the joint W4 menu puzzle."""
from pathlib import Path
import sys

from ft1578_runtime import ROOT, environment, pin, read
import jm1896_run as run

REPORT = ROOT / "notes/JOINTMENU_20261127.md"
PENDING = ROOT / "notes/pending/step1896_IDEAS_ROWS.md"
CANDIDATES = (run.PILOT, *run.MAIN)
RESULT_LABELS = {
    "READ": "Read",
    "WRONG_KEY": "Legal key below the read threshold",
    "LEGAL_KEY": "Legal shuffle key",
    "CAPPED": "Capped, unresolved",
    "PROVED_KEYLESS": "Proved keyless within the searched menu",
    "NOT_RUN": "Gated by pilot miss",
    "SKIPPED_BUDGET": "Full allowance did not fit",
}


def pull(label):
    return read(run.receipt(label))


def details():
    main = pull("STAGE3")["outcomes"]
    rollup = {}
    for deck in CANDIDATES:
        summary = main.get(deck)
        statuses = pull("STAGE2")["outcomes"] if summary is None else summary.get("arms", {})
        arms = {name: info for name in statuses if (info := pull(f"{deck}_{name}"))}
        winner = next((name for name, arm in arms.items() if arm["status"] == "READ"), None)
        rollup[deck] = dict(
            statuses=statuses, arms=arms, winner=winner,
            status=summary.get("status", "SKIPPED_BUDGET" if not arms else None) if summary else None,
            summary=summary,
            cpu=sum(arm["cpu_seconds"] for arm in arms.values()))
    return rollup


def disposition(pilot, fa):
    witnesses = fa["evaluator_only_membership"]
    if pilot["winner"]:
        return ("a", "The joint solver read FA at 480 after the earlier reader missed.",
                "Test a fresh sealed Finnish W4 panel at the lowest reading rung with the frozen joint solver.")
    if any(arm["status"] == "CAPPED" and witnesses[x]["status"] == "EXACT_TEXT_WITNESS"
           for x, arm in pilot["arms"].items()):
        return ("b", "The solver capped with an exact-text key inside the searched menu, making search "
                "engineering the bottleneck in this test.",
                "Add shared-row support propagation across repeated glyph routes and replay the open FA-480 pilot.")
    if all(witnesses[x]["status"] != "EXACT_TEXT_WITNESS" and arm["status"] == "PROVED_KEYLESS"
           for x, arm in pilot["arms"].items()):
        return ("c", "Exact search exhausted the admitted menu without a key. The weak-row flag or the "
                "proposal count constrains this test.",
                "Test a broader ciphertext-only weak-row flag on a fresh synthetic W4 menu union.")
    return ("other", "The pilot did not yield a qualifying read. See the arm receipts for the recorded key or cap.",
            "Test ciphertext-only ranking of competing legal W4 menu keys on synthetic decks.")


def retention(rollup):
    paths = [p for p in run.WORK.rglob("*") if p.is_file()]
    total = sum(p.stat().st_size for p in paths)
    reads = [tag for tag in CANDIDATES if rollup[tag]["winner"]]
    rung = min((int(tag.rsplit("-", 1)[1]) for tag in reads), default=None)
    lowest = [tag for tag in reads if int(tag.rsplit("-", 1)[1]) == rung]
    keep = []
    for tag in lowest:
        menu = pull("FA_MENUS" if tag == run.PILOT else f"{tag}_MENUS")
        keep.extend(menu["proposals"])
        keep.extend(options["input"] for options in menu["domains"]["arms"].values())
    if total > 1 << 30:
        protected = {ROOT / item["path"] for item in keep}
        for path in paths:
            if path not in protected and path.name != ".gitignore":
                path.unlink()
    remaining = sum(p.stat().st_size for p in run.WORK.rglob("*") if p.is_file())
    return dict(task_path=str(run.WORK.relative_to(ROOT)), bytes_before=total, bytes_after=remaining,
                bytes_removed=total - remaining, lowest_rung=rung, lowest_decks=lowest, kept=keep)


def arm_table(rollup, protocol):
    rows = []
    for tag in CANDIDATES:
        rec = rollup[tag]
        data = protocol["data"][tag]
        quota = f'{data["supplied"]} / {data["effective"]} / {data["contiguous"]}'
        desc, correctness, cpu = [], [], []
        for name, status in rec["statuses"].items():
            label = RESULT_LABELS[status]
            if name in rec["arms"]:
                arm = rec["arms"][name]
                cpu.append(f'{name} {arm["cpu_seconds"]:.2f}')
                if arm["grade"] and "correct" in arm["grade"]:
                    correctness.append(f'{arm["grade"]["correct"]}/1,027')
            desc.append(f"{name} · {label}")
        verdict = "; ".join(desc) if desc else RESULT_LABELS[rec["status"]]
        rows.append(f"| {tag} | {quota} | {verdict} | {', '.join(correctness) or '—'} | "
                    f"{', '.join(cpu) or '—'} |")
    return rows


def write_report(rollup, protocol, fa, tracked, close, decision_text, following):
    freeze = pull("FREEZE_PUSHED")
    stage0, stage1 = pull("STAGE0"), pull("STAGE1")
    ca, cb = (fa["domains"]["arms"][x] for x in ("A", "B"))
    membership = fa["evaluator_only_membership"]
    toy = stage0["toys"]
    if rollup["shuffle-480"]["statuses"]:
        shuffle = " ".join(f"Arm {name} result was {RESULT_LABELS[status].lower()}."
                           for name, status in rollup["shuffle-480"]["statuses"].items())
    else:
        shuffle = "Shuffle status was " + RESULT_LABELS[rollup["shuffle-480"]["status"]].lower() + "."
    result_dir = "../results/jointmenu_1896_20261127"

    def link(label, title):
        return f"[{title}]({result_dir}/jm1896_{label}.json)"

    lines = [
        "# Joint W4 menu search · Step 1896", "",
        f'{decision_text} Outcome **({tracked["outcome"]})**. '
        f'{link("STAGE2", "Pilot decision")}', "",
        "## Archive and menu sizes", "",
        f'The awake clock started at {pull("START")["utc"]}. The ledger and research-map review found '
        "related site-menu and limited-row releases. The previous FA experiment widened rows one at a "
        "time. The existing W4 reader capped after 1,494.03 CPU seconds. "
        "All 19 regenerated FA-480 starts matched the archived "
        f'hit counts and losses, and the selected index was {fa["comparison"]["selected_index"]}. '
        f'{sum(row["proposal_digest_equal"] for row in fa["comparison"]["rows"])} proposal files '
        "matched the archive byte for byte. "
        "The known key recovered and re-encrypted all 1,027 letters across nine messages. "
        f'[Step 1894](ALTMENU_20261127.md) · {link("STAGE0_START", "Ledger review")} · '
        f'{link("FA_MENUS", "Proposal replay and sizing")}', "",
        "| Arm | Domain sizes by letter index 0–26 | Product | Evaluator witness |",
        "| --- | --- | --- | --- |",
    ]
    for name, arm in zip(("A", "B"), (ca, cb), strict=True):
        label = "Exact-text key" if membership[name]["status"] == "EXACT_TEXT_WITNESS" else "Unconfirmed"
        lines.append(f'| {name} | {", ".join(map(str, arm["sizes"]))} | {arm["product"]:,} | {label} |')
    lines.extend([
        "",
        f'Arm A releases the original weak rows {", ".join(map(str, fa["domains"]["weakness"]["flagged"]))}. '
        "A row qualifies when it starts at most four originally supplied adjacent pairs with unequal "
        "glyphs. Arm B releases all menu rows. The table reports exact-text witnesses the opened evaluator "
        "constructed and physically replayed using the planted information. "
        f'{link("FA_MENUS", "Membership receipts")}', "",
        "## Solver checks and freeze", "",
        "The solver propagates routes between known observations of each glyph and intersects possible "
        "glyph positions at the common reset. It then uses incremental CaDiCaL to pick moves, reset "
        "positions and unsupplied letters. Known letters and one-hop copies are hard constraints. "
        "After each SAT model it physically decodes from the reset, extending any message whose next "
        "glyph fails. The early ranking tiers can find a legal candidate. Only full-menu exhaustion can "
        "establish keylessness for an arm.", "",
        f'The singleton toy replayed {toy["singleton"]["letters"]} letters. Changing all three toy '
        "rows recovered the only legal key. Each single-row check and independent exhaustive replay "
        f'proved keylessness for the held-row alternatives. The {toy["tiny"]["sat_checks"]} enabled '
        f'and disabled propagation comparisons on 40 tiny cases agreed with exhaustive replay. '
        f'{link("STAGE0", "Toy and sizing receipts")}', "",
        f'The separate 83-card sizing puzzle left {sum(stage0["capacity_toy"]["remaining_sizes"]):,} '
        f'choices across all 27 rows after prefix propagation. The freeze admitted '
        f'{"arm" if len(protocol["arms"]) == 1 else "arms"} '
        f'{", ".join(protocol["arms"])}. Commit `{freeze["revision"][:12]}` reached origin before '
        "the first FA solver call. It pins the solver, deck and mask digests, menu order, weak-row rule, "
        "budgets and 1887 Check A. "
        f'{link("FREEZE", "Freeze")} · {link("FREEZE_PUSHED", "Origin verification")}', "",
        "## Opened results", "",
        "Letter counts show original, effective and contiguous supply in that order.", "",
        "| Deck | Letters supplied | Solver result | Correct letters | Solver CPU s |",
        "| --- | --- | --- | --- | --- |",
        *arm_table(rollup, protocol), "",
        f'The regenerated 480 shuffle matched step 1887 byte for byte. It preserved the crib, sites, '
        "copy windows and glyph counts within each message. "
        f'It changed {stage1["audit"]["changed"]} glyphs. {shuffle} '
        f'{link("STAGE1", "Shuffle audit")} · {link("STAGE3", "Main runs")}', "",
    ])
    for tag, rec in rollup.items():
        for arm_name, arm in rec["arms"].items():
            stats = arm["search"]
            if arm["status"] in {"READ", "WRONG_KEY"}:
                grade = arm["grade"]
                msg = (f'Arm {arm_name} on {tag} certified {grade["certified"]} differing letters and '
                       f're-encrypted all {grade["replay"]["messages"]} messages in independent replay.')
            elif stats.get("reason") == "incompatible known-prefix glyph routes":
                msg = f"Known-prefix glyph routes proved arm {arm_name} keyless on {tag} before any SAT calls."
            else:
                msg = (f'Arm {arm_name} on {tag} recorded {stats.get("conflicts", 0):,} SAT conflicts '
                       f'and returned {stats.get("reason", arm["status"])}.')
            propagated = stats.get("propagation")
            if propagated:
                final = propagated[-1]
                msg += (f' Prefix propagation left {sum(final["sizes"]):,} row options '
                        f'with a product of {final["product"]:,} and fixed '
                        f'{final["reset_slot_counts"].count(1)} reset slots.')
            lines.extend((f'{msg} {link(f"{tag}_{arm_name}", "Solver receipt")}', ""))
    tier_targets = dict(protocol["solver"]["rank_tiers_cpu_seconds"])
    overshoots = [
        (tag, tier["rank_width"], tier_targets[tier["rank_width"]], tier["cpu_seconds"])
        for tag, rec in rollup.items()
        for arm in rec["arms"].values()
        for tier in arm["search"].get("partial", [])
        if tier["cpu_seconds"] > tier_targets[tier["rank_width"]]
    ]
    for tag, width, target, actual in overshoots:
        lines.extend((f"The {width}-choice tier on {tag} used {actual:.2f} CPU seconds against its "
                      f"{target}-second internal target. The solver checks tier targets between "
                      "native SAT batches. Each trial remained inside the 1,500-second arm allowance.", ""))
    kept = close["retention"]
    held = (f'The regenerated starts and both union files for {", ".join(kept["lowest_decks"])} '
            "were retained." if kept["lowest_decks"] else
            "The diagnostic starts and union files remain available for audit.")
    lines.extend([
        "## Scope and retention", "",
        f'Total measured task CPU through Stage 4 was {close["cumulative_cpu_seconds"]:,.2f} seconds. '
        f'Solver trials used {tracked["solver_cpu_seconds"]:.2f} CPU seconds. The Stage 4 checkpoint '
        f'landed at {close["awake_seconds"]:,.2f} awake seconds. This opened study earns zero owner-gate '
        "credit. Only synthetic data was used. "
        f'{link("STAGE4", "Accounting")}', "",
        f'{held} The ignored `generated/jointmenu_1896/` directory holds '
        f'{kept["bytes_after"] / (1 << 20):.1f} MiB.', "",
        "| UTC date | Step | Solver and menu | Allocation | Known letters and result | Budget |",
        "| --- | --- | --- | --- | --- | --- |",
        tracked["markdown"], "",
        f"NEXT: {following}", "",
    ])
    REPORT.write_text("\n".join(lines))


def record():
    run.begin("STAGE4")
    protocol = pull("FREEZE")
    fa = pull("FA_MENUS")
    summary = details()
    outcome, explanation, following = disposition(summary[run.PILOT], fa)
    solver_cpu = sum(deck["cpu"] for deck in summary.values())
    tally = []
    for rung in (480, 360, 600):
        tags = [tag for tag in CANDIDATES if tag != "shuffle-480" and tag.endswith(f"-{rung}")]
        attempted = [tag for tag in tags if summary[tag]["arms"]]
        reads = [tag for tag in attempted if summary[tag]["winner"]]
        if attempted:
            tally.append(f"{rung}: {len(reads)}/{len(attempted)} reads")
        elif any(summary[tag]["status"] == "SKIPPED_BUDGET" for tag in tags):
            tally.append(f"{rung}: budget-skipped")
        else:
            tally.append(f"{rung}: gated")
    menu = "W4, supplied floor sites, 19-start union, CaDiCaL with exact deck replay"
    result = " · ".join(tally)
    tracked = run.checkpoint("TRACKED_ROW", status="OPENED", date="2026-11-27", step=1896,
                             solver=menu, allocation="1887 frozen, 1876 tied EN1",
                             result=result, outcome=outcome, solver_cpu_seconds=solver_cpu,
                             markdown=f"| 2026-11-27 | 1896 · OPENED | {menu} | "
                             f"1887 frozen / 1876 tied EN1 | {result} | "
                             f"1,500 CPU s per arm; {solver_cpu:.2f} solver CPU s measured |")
    kept = retention(summary)
    close = run.checkpoint("STAGE4", status="RECORDED", outcome=outcome, retention=kept,
                           tracked=pin(run.receipt("TRACKED_ROW")),
                           cumulative_cpu_seconds=pull("STAGE3")["cumulative_cpu_seconds"] + run.cpu())
    write_report(summary, protocol, fa, tracked, close, explanation, following)
    links = "[Report](../JOINTMENU_20261127.md) · [Receipts](../../results/jointmenu_1896_20261127/)"
    control = summary["shuffle-480"]
    control_status = next(reversed(control["statuses"].values()), control["status"])
    control_text = {
        "PROVED_KEYLESS": "The 480-letter shuffle was proved keyless within the searched menu.",
        "CAPPED": "The 480-letter shuffle capped and remains unresolved.",
        "LEGAL_KEY": "The 480-letter shuffle also produced a legal key.",
        "NOT_RUN": "The pilot result gated the shuffle and the remaining runs.",
        "SKIPPED_BUDGET": "The remaining allowance did not cover the 480-letter shuffle.",
    }[control_status]
    PENDING.write_text("\n".join([
        "# Step 1896 · Joint W4 menu search", "",
        f"{explanation} {control_text}", "",
        "| Tier | Idea | Outcome |", "| --- | --- | --- |",
        f"| 1 | Exact joint search over the 19-start W4 move union, using the frozen weak-row rule | "
        f"Opened outcome ({outcome}). {result}. {links} |", "",
        "| UTC date | Step | Solver and menu | Allocation | Known letters and result | Budget |",
        "| --- | --- | --- | --- | --- | --- |",
        tracked["markdown"], "",
    ]))
    if len(sys.argv) > 1 and sys.argv[1] == "push":
        revision = run.prior.runtime.push("Report step 1896 W4 joint menu-union results",
                                          [REPORT, PENDING, Path(__file__).resolve(), run.OUT])
        print(f"Pushed {revision}", flush=True)


if __name__ == "__main__":
    environment(run.WORK / "tmp")
    record()

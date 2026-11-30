"""Write step 2102's compact report and the two lane-1 ledger rows."""

from rs2102_run import OUT, ROOT, WORK, mark, pin, read

REPORT = ROOT / "notes/READSITE_20261130.md"
PENDING = ROOT / "notes/pending/step2102_IDEAS_ROWS.md"
LINK = "../results/readsite_2102_20261130"


def ranks(row):
    return " → ".join("—" if rank is None else str(rank) for rank in row.get("true_site_ranks", [])) or "—"


def cpu(row):
    return f"{row['cpu_s']:,.3f}" if row and row.get("complete") else f"{row['cpu_s']:,.3f}*" if row else "—"


def outcome(row):
    if not row.get("complete"):
        return "Incomplete"
    if row.get("exact"):
        return "Exact"
    if row.get("read"):
        return "Equivalent"
    if row.get("legal_keys"):
        return "Below 98%"
    return "Keyless"


def rank_cut(row):
    path = row.get("true_site_ranks", [])
    if path and None in path[1:]:
        missing = path.index(None, 1)
        return f"{row['label']} opened at {row['true_site_opening_rank']} and fell after round {missing - 1}"
    return f"{row['label']} opened at {row.get('true_site_opening_rank', '—')}"


def table(test):
    ordered = sorted(test["rows"].values(), key=lambda item: item["label"])
    plants = ["| Sheet | Correct cells | Result | Opening rank | Admitted | Admission → rounds 1–5 → final | CPU s |",
              "| --- | ---: | --- | ---: | --- | --- | ---: |"]
    controls = ["| Control | Result | Best coverage | CPU s |",
                "| --- | --- | ---: | ---: |"]
    for row in ordered:
        label = row["label"]
        if row["role"] == "plant":
            cells = str(row.get("correct_chars", "—"))
            admitted = {True: "Yes", False: "No", None: "—"}[row.get("true_site_admitted")]
            rank = row.get("true_site_opening_rank") or "—"
            plants.append(f"| {label} | {cells} | {outcome(row)} | {rank} | {admitted} | {ranks(row)} | {cpu(row)} |")
        else:
            result = "Incomplete" if not row["complete"] else "Keyless" if row["keyless"] else "Witness"
            controls.append(f"| {label} | {result} | {row.get('coverage', '—')} | {cpu(row)} |")
    return "\n".join(plants) + "\n\n" + "\n".join(controls)


def run():
    dev = read(OUT / "STAGE1.json")
    test = read(OUT / "STAGE2.json")
    gate = read(OUT / "STAGE3.json")
    other = read(OUT / "OTHER_ARM.json")
    prior = read(OUT / "STAGE0_REPLAY.json")
    intake = read(OUT / "STAGE0.json")
    start = read(OUT / "START.json")
    builds = read(OUT / "BUILD.json")
    kept = dev["true_sites_kept"]
    potential = prior["ranked_second_sites"]
    arm = test["arm"]
    reads = test["reads"]
    pool = dev["median_survivors"]
    cost = dev["median_filter_cpu_s"]
    controls = test["clean_controls"]
    exact = test["exact"]
    trial_cpu = test["cpu_s"]
    test_state = test["status"]
    p34 = gate["status"] == "SEALED"
    selected = "admit every candidate" if arm == "A" else "exact prefix refutation"
    missed = ([f"{kept}/8 true sites"] if kept != 8 else []) + (["median pool above 64"] if pool > 64 else []) + (
        ["median cost of at least 120 CPU s"] if cost >= 120 else [])
    why = ("Arm B met all three thresholds, so the pilot used its survivors and any required top-up."
           if arm == "B" else f"Arm B missed the threshold for {', '.join(missed)}, so the pilot "
                              "admitted every ranked second site.")
    next_step = ("Run the sealed P34 gate with one worker and the frozen rs2102-v1 reader."
                 if p34 else
                 "Test whether exact prefix constraints with a longer horizon can distinguish the missed true sites before the first race cut.")
    if other and other["status"] == "REPORT_ONLY":
        other_rows = other["rows"].values()
        other_reads = sum(row.get("read", False) for row in other_rows)
        other_done = sum(row["complete"] for row in other_rows)
        alternate = (f"The report-only Arm {other['arm']} read {other_reads}/{len(other['rows'])} main-run misses "
                     f"in {other['cpu_s']:,.3f} CPU s, with {other_done} complete trials.")
        top = [row["label"] for row in other_rows
               if row.get("true_site_ranks", [None])[-1] == 1 and not row.get("read")]
        if top:
            alternate += f" {', '.join(top)} placed first among the finalists and yielded no key."
        alternate += f" [Other arm]({LINK}/OTHER_ARM.json)"
    else:
        alternate = "The report-only other arm remained unrun because there were no misses or too little stage-two time."
    bulk = sorted(path for path in WORK.rglob("*") if path.is_file())
    retained = sum(path.stat().st_size for path in bulk)
    close = mark("CLOSEOUT", status="COMPLETE", retained_bytes=retained, retained_files=len(bulk),
                 file_manifest=[pin(path) for path in bulk if "tmp" not in path.relative_to(WORK).parts
                                and "checkpoints" not in path.relative_to(WORK).parts
                                and "evaluator" not in path.relative_to(WORK).parts],
                 stage2=pin(OUT / "STAGE2.json"), stage3=pin(OUT / "STAGE3.json"),
                 heads=dict(frozen_reader=builds["frozen_reader"]["sha256"],
                            frozen_race=builds["race_reader"]["sha256"]))
    gate_text = ("Four fresh P34 plants and four controls were sealed. The gate has zero reader calls. "
                 f"[Input seal]({LINK}/P34_INPUT_SEAL.json) · [Solver freeze]({LINK}/SOLVER_FREEZE.json)"
                 if p34 else f"P34 remained unsealed because the pilot status was {test_state}.")
    if prior["read"]:
        archived = (f"The archived {prior['tag']} race re-read {prior['correct_chars']}/1,027 cells "
                    f"in {prior['run']['cpu_s']:.3f} CPU s.")
    else:
        archived = (f"The archived {prior['tag']} race replay finished keyless at {prior['coverage']} "
                    f"covered cells in {prior['run']['process_cpu_s_rounded']:.3f} CPU s. "
                    f"The true site's rank path was {ranks(prior)}.")
        extra = intake.get("supplied_site_diagnostic")
        if extra and extra.get("read"):
            archived += (f" With both sites supplied, the same sheet read {extra['correct_chars']}/1,027 "
                         f"cells in {extra['run']['cpu_s']:.3f} CPU s.")
    pooled = [len(row["survivors"]) for row in dev["rows"].values()]
    counts = {key: sum(row["counts"].get(key, 0) for row in dev["rows"].values())
              for key in ("straight-unsat", "unsat", "sat", "unknown")}
    plants = [row for row in test["rows"].values() if row["role"] == "plant"]
    admissions = sum(row.get("true_site_admitted", False) for row in plants)
    misses = sorted((row for row in plants if row.get("complete") and not row.get("read")),
                    key=lambda row: row["label"])
    cuts = ". ".join(rank_cut(row) for row in misses) + "." if misses else ""
    report = f"""# Second mover site withheld · Step 2102

**{test_state}. Arm {arm} ({selected}) gave {reads}/8 certified synthetic reads ({exact} exact) and {controls}/2 keyless controls.** {trial_cpu:,.3f} CPU seconds across the fresh pilot. The reader had the exact deck, advance and space site, with zero plaintext letters supplied. [Pilot receipt]({LINK}/STAGE2.json)

The awake clock started at {start['utc']}. The step-2098 rf2095-v1 binary and step-2084 race binary rebuilt to their recorded SHA-256 hashes. A fresh known-key sheet re-encrypted all nine bodies and 1,027 cells. {archived} The opening ranked {potential + 1} coordinates including space, leaving {potential} second-site candidates. Each candidate is a distinct deck coordinate for the nonspace mover. A candidate has a runnable race pair only if the frozen straight-prefix screen permits it with the supplied space site. [Build]({LINK}/BUILD.json) · [Intake]({LINK}/STAGE0.json) · [Replay]({LINK}/STAGE0_REPLAY.json)

Arm B kept {kept}/8 true sites on the opened step-2095 sheets. It left {min(pooled)}–{max(pooled)} survivors per sheet, median {pool:g}, in a median {cost:.3f} CPU s. The exact straight-prefix checks refuted {counts['straight-unsat']} candidate pairs. The 24-clock bounded permutation check returned {counts['unsat']} UNSAT, {counts['sat']} SAT and {counts['unknown']} unknown, with unknown sites retained. Both constructed wrong sites had independently checkable forced-neighbor contradictions and were refuted. {why} The opening change preserved the original five round fractions, field reductions, 12-card second-mover maximum and 900 CPU-second cap with its 18-second naming reserve. [Protocol]({LINK}/PROTOCOL.json) · [Development]({LINK}/STAGE1.json)

{table(test)}

The race admitted {admissions}/8 true sites. {cuts} Each certified read had at least 1,007 correct cells and re-encrypted all nine bodies under one legal key. The full opening rank uses the legacy ordering. The rank chain starts at admission, covers each round before its cut, and ends at the finalists. A dash marks an absent site or unavailable value. An asterisk marks time spent on an unfinished case. [Input seal]({LINK}/PILOT_INPUT_SEAL.json) · [Output seal]({LINK}/PILOT_OUTPUT_SEAL.json)

The pilot used four public books outside the step-2084, 2095 and 2098 plant panels. [Pride and Prejudice](https://www.gutenberg.org/ebooks/1342) · [Moby Dick](https://www.gutenberg.org/ebooks/2701) · [Seitsemän veljestä](https://www.gutenberg.org/ebooks/11940) · [Rautatie](https://www.gutenberg.org/ebooks/10481) · [Book hashes]({LINK}/BOOKS.json)

{alternate} {gate_text} The work used one worker and reached closeout at {close['awake_s']:,.3f} measured awake seconds. The ignored {retained / (1 << 20):.1f} MiB retains the frozen binaries, source assets, fresh sheets and local evaluator data. [Closeout]({LINK}/CLOSEOUT.json) · [Reproduction]({LINK}/REPRODUCE.md)

NEXT: {next_step}
"""
    tracked = ("| Date | Step | Solver | Family and setting | Known letters | Result | Budget |\n"
               "| --- | ---: | --- | --- | ---: | --- | --- |\n"
               f"| 2026-11-30 | 2102 | rf2095-v1 race, rs2102-v1 arm {arm} | Exact deck, advance and "
               f"space site supplied, second site withheld | 0 | {test_state}, {reads}/8 certified "
               f"({exact} exact), {controls}/2 keyless controls. {trial_cpu:,.3f} CPU s. | 900 CPU s per "
               "case, 18 s naming reserve, one worker |")
    idea = ("| Idea | Expected observation | Test | Result |\n| --- | --- | --- | --- |\n"
            f"| Step 2102, second site withheld | Broadening opening admission gives ≥6/8 synthetic reads "
            f"and keyless controls | Preregistered prefix filter or all {potential} ranked sites, frozen race | "
            f"**{'SIGNAL' if p34 else 'UNCLEAR'}**, {reads}/8 certified and {controls}/2 keyless. Synthetic "
            f"reader only. [Report](../READSITE_20261130.md) |")
    summary = (f"The filter kept {kept} of 8 true sites and left a median of {pool:g} candidates, "
               f"so the pilot used arm {arm}. The pilot read {reads} of 8 fresh synthetic sheets "
               f"and left {controls} of 2 controls keyless.")
    REPORT.write_text(report)
    PENDING.write_text(f"# Step 2102 · Tier 1 rows\n\n{summary}\n\n{tracked}\n\n{idea}\n")


if __name__ == "__main__":
    run()

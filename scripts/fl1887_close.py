"""Record the Finnish W4 ladder result and preserve only requested packets."""

from shutil import rmtree
from time import process_time

from fl1887_intake import CASES, OUT, QUOTAS, WORK, begin, checkpoint, load, path
from ft1578_runtime import ROOT, environment, read, verify
from se1731_panel import confirm_pushed
from wr1784_runtime import push

REPORT = ROOT / "notes/FINLADDERW4_20261127.md"
PENDING = ROOT / "notes/pending/step1887_IDEAS_ROWS.md"
STAGE2_REASONS = {
    "RUNG_MISS": "The first rung with fewer than two reads stopped the ladder.",
    "ALL_RUNGS_TRIED": "The ladder reached its lowest planned rung.",
    "FULL_NEXT_RUNG_AND_SHUFFLE_BUDGET_DOES_NOT_FIT":
        "The next rung and its control could not fit at full budgets.",
}


def receipt_link(label, title):
    return f"[{title}](../results/{OUT.name}/{path(label).name})"


def summarize_rungs(rungs):
    return " · ".join(f"{quota} letters {rungs[quota]['reads']}/2" if quota in rungs else
                     f"{quota} letters gated" for quota in QUOTAS)


def describe_shuffle(shuffle):
    if not shuffle:
        return "The shuffle did not run."
    signal = {
        "CAPPED_UNRESOLVED": "returned no key before its cap and remains unresolved",
        "PROVED_KEYLESS": "finished with a proof that no key fits",
        "KEY_FOUND": "returned a legal key",
        "BUDGET_BLOCKED": "could not fit within the remaining full allowance",
        "UNRESOLVED": "finished without a resolved key decision",
    }[shuffle["status"]]
    return f"The {shuffle['quota']}-letter shuffle {signal}."


def diagnosis_lines(rungs):
    lines = []
    for quota, trial in rungs.items():
        for tag in CASES:
            grade = trial["grades"][tag]
            if grade["read"]:
                continue
            diagnostic = grade["diagnosis"]
            if diagnostic is None:
                lines.append(f"- {tag} at {quota} had no completed proposal to score.")
                continue
            wrong = diagnostic["wrong_letters"]
            details = ", ".join(
                f"{x} ({diagnostic['exposure'][str(x)]['original']}/"
                f"{diagnostic['exposure'][str(x)]['copied']})" for x in wrong
            )
            ranks = ", ".join(str(diagnostic["effective_ranks"][str(x)]["less_exposed"]) for x in wrong)
            if wrong:
                effective = {int(x): item["original"] + item["copied"]
                             for x, item in diagnostic["exposure"].items()}
                highest_wrong = max(effective[x] for x in wrong)
                below = [x for x, total in effective.items() if x not in wrong and total < highest_wrong]
                exposure_result = (
                    f"{len(below)} correct or equivalent rows had fewer effective uses than "
                    "the most exposed wrong row." if below else
                    "The wrong rows occupied the bottom of the effective exposure ranking, allowing ties."
                )
                lines.append(f"- {tag} at {quota} had {diagnostic['raw_wrong']} raw wrong rows and "
                             f"{len(wrong)} still wrong on replay. Rows and original/copied "
                             f"uses were {details}. The numbers of rows with fewer effective uses were "
                             f"{ranks}, respectively. {exposure_result}")
            else:
                lines.append(f"- {tag} at {quota} had {diagnostic['raw_wrong']} raw wrong rows "
                             "and zero still wrong on replay.")
    return lines


def retain(lowest, decks):
    kept = [verify(decks[tag]["rungs"][str(lowest)][kind])
            for tag in CASES for kind in ("packet", "mask")] if lowest else []
    retained = {ROOT / item["path"] for item in kept}
    files = [file for file in WORK.rglob("*") if file.is_file()]
    removed = sum(file.stat().st_size for file in files if file not in retained)
    for directory in WORK.iterdir():
        if directory.name == "inputs":
            for file in directory.iterdir():
                if file not in retained:
                    file.unlink()
        elif directory.name == ".gitignore":
            continue
        elif directory.is_dir():
            rmtree(directory)
        else:
            directory.unlink()
    assert all(verify(item) == item for item in kept)
    return kept, removed


def compact_certificates(rungs, decks):
    witnesses = {}
    for quota, trial in rungs.items():
        by_deck = {}
        for tag, grade in trial["grades"].items():
            if not grade["witness"]:
                continue
            expected, actual = load(decks[tag]["answer"]), load(grade["witness"])
            substitutions = [
                [letter, [[i, y] for i, (x, y) in enumerate(zip(left, right, strict=True)) if x != y]]
                for letter, (left, right) in enumerate(zip(expected["T"], actual["T"], strict=True))
                if left != right
            ]
            rows = [row.copy() for row in expected["T"]]
            for letter, edits in substitutions:
                for slot, source in edits:
                    rows[letter][slot] = source
            text = [row.copy() for row in expected["plaintext"]]
            certificate = grade["certificate"]
            for m, i, before, after in certificate["differences"]:
                assert text[m][i] == before
                text[m][i] = after
            q = None if certificate["same_reset_as_plant"] else actual["q"]
            assert dict(q=q if q is not None else expected["q"], T=rows, plaintext=text) == actual
            by_deck[tag] = dict(
                reset_override=q, move_edits=substitutions, text_edits=certificate["differences"],
                recovered_key_sha256=grade["witness"]["sha256"], correct=certificate["correct"],
                read=grade["read"])
        witnesses[quota] = by_deck
    return checkpoint("CERTIFICATES", status="WITNESSES_RECONSTRUCTED", rungs=witnesses,
                      reconstruction="Regenerate the planted key using the frozen draw, apply move "
                                     "and text edits, and apply the reset override when present.")


def report(rungs, shuffle, tracked, stage2, retained, removed):
    lowest = stage2["lowest_passing"]
    fresh_read = any(trial["reads"] for trial in rungs.values())
    result = ("Readable synthetic Finnish appeared in the fresh ladder." if fresh_read else
              "No fresh Finnish deck yielded a qualifying read.")
    passes = (f"The lowest passing rung on FA and FB was {lowest} supplied letters." if lowest else
              "No rung passed on both decks.")
    summaries = [result, passes, STAGE2_REASONS[stage2["reason"]]]
    if shuffle:
        summaries.append(describe_shuffle(shuffle))
    sources = read(path("SOURCES"))
    books = sources["chosen"]
    stage1 = read(path("STAGE1"))["decks"]
    lines = [
        "# Finnish W4 supply ladder · Step 1887",
        "",
        " ".join(summaries),
        "",
        "## Archived replay",
        "",
        ("Check A certified **4/4** differences in the two archived FI0 arms. The same recovered key "
         "gave 1,023/1,027 letters and exact replay of all nine ciphertexts with the planted reset deck. "
         "The step 1878 fixed-schedule checker used the W4 row predicate and pinned the reset to verify "
         "the recovered text. The original key also round-tripped all nine messages."),
        receipt_link("CHECK_A", "Replay certificate"),
        "",
        "Check B kept the other moves, reset and planted text fixed for each single-row replay.",
        "",
        "| Archived deck | Untied raw → truly wrong | Tied raw → truly wrong |",
        "| --- | ---: | ---: |",
    ]
    archive_rows = read(path("CHECK_B"))["decks"]
    for tag, arms in archive_rows.items():
        counts = [f"{arms[name]['raw_wrong']} → {arms[name]['truly_wrong']}" for name in ("untied", "tied")]
        lines.append(f"| {tag.upper()} | {' | '.join(counts)} |")
    lines += [
        "",
        "Parentheses give original supplied and copied uses of each truly wrong row.",
        receipt_link("CHECK_B", "Six-arm replay scores and exposure"),
        "",
    ]
    for tag, arms in archive_rows.items():
        tied = set(arms["tied"]["wrong_letters"])
        untied = set(arms["untied"]["wrong_letters"])
        exposure = arms["untied"]["exposure"] | arms["tied"]["exposure"]
        details = ", ".join(
            f"{row} ({exposure[str(row)]['original']}/{exposure[str(row)]['copied']})"
            + (" untied only" if row in untied - tied else " tied only" if row in tied - untied else "")
            for row in sorted(tied | untied)
        )
        lines.append(f"- {tag.upper()} — {details}.")
    lines += [
        "",
        "## Fresh Finnish decks",
        "",
        (f"FA used *{books['FA']['title']}* (PG{books['FA']['id']}). Step 1493 had cached it before "
         f"source selection and drew its fresh decks from other editions. FB used *{books['FB']['title']}* "
         f"(PG{books['FB']['id']}). The step 1083 catalogue pinned its edition ID, and this run restored "
         f"the public text from the Gutenberg mirror. The audit covered {sources['checked_records']:,} "
         "tracked records and excluded lane 1’s five step 1885 editions. Both fresh decks passed "
         "all nine planted-key round trips. They used the 18-window source template, and every copy accepted "
         "by the frozen tie rule matched its planted letter."),
        receipt_link("SOURCES", "Source audit"),
        "",
        (f"The freeze reached origin at `{stage2['freeze_commit'][:9]}` before the first ladder reader. "
         "The original 19 starts and copy-tied prefix adapter ran with the supplied floor sites. "
         "The shuffle reused FA’s proposal menus only when the prepared inputs matched. "
         "When the allocation left a whole message without a legal distinct rearrangement, "
         "the shuffle kept that message fixed and still changed the other eligible positions."),
        receipt_link("FREEZE", "Frozen protocol"),
        "",
        "| Supply | Deck | Effective / contiguous letters | Starts | Status | Correct | Proposal / reader CPU s |",
        "| ---: | --- | ---: | ---: | --- | ---: | ---: |",
    ]
    for quota in QUOTAS:
        for tag in CASES:
            info = stage1[tag]["rungs"][str(quota)]
            if quota not in rungs:
                lines.append(f"| {quota} | {tag} | {info['effective']} / {info['contiguous']} | — | Gated | — | — |")
                continue
            grade = rungs[quota]["grades"][tag]
            correct = grade["certificate"]["correct"] if grade["certificate"] else "—"
            outcome = ("Read" if grade["read"] else "Below 98%" if grade["certificate"] else
                       grade["reader_status"].replace("_", " ").lower())
            lines.append(f"| {quota} | {tag} | {grade['effective']} / {grade['contiguous']} | "
                         f"{grade['starts_completed']} | {outcome} | {correct} | "
                         f"{grade['proposal_cpu_seconds']:.2f} / {grade['reader_cpu_seconds']:.2f} |")
    lines.append("")
    for quota in rungs:
        lines.append(receipt_link(f"RUNG_{quota}", f"{quota}-letter checkpoint"))
    lines.append(receipt_link("CERTIFICATES", "Reconstructible replay witnesses"))
    if shuffle:
        changed = stage1["FA"]["rungs"][str(shuffle["quota"])]["shuffle_audit"]["changed"]
        lines.extend(("", describe_shuffle(shuffle) +
                      f" It changed {changed} glyphs and used {shuffle['reader_cpu_seconds']:.2f} reader CPU seconds.",
                      receipt_link("SHUFFLE", "Shuffle decision")))
    lines.extend(("", *diagnosis_lines(rungs), ""))
    lines.extend((
        (f"The clock started at {read(path('START'))['utc']} and the ladder and shuffle ended after "
         f"{stage2['awake_seconds']:.1f} awake seconds. The measured run charged "
         f"{tracked['measured_cpu_seconds']:.2f} CPU seconds. "
         "These opened synthetic trials earned zero owner-gate credit."),
        (f"Kept the two packets and masks for {lowest} under `generated/finladder_1887/inputs/` "
         f"({sum(x['bytes'] for x in retained):,} bytes). Removed {removed:,} bytes of task scratch."
         if retained else f"Removed {removed:,} bytes of task scratch. No rung qualified for packet retention."),
        "",
        "| UTC date | Step | Solver and menu | Known letters and results | Budget |",
        "| --- | ---: | --- | --- | --- |",
        f"| {tracked['date']} | 1887 | {tracked['solver']} | {tracked['result']} | "
        "19 starts, 1,100 proposal and 1,500 reader CPU s per deck. 1,500 shuffle reader CPU s. |",
        "",
        receipt_link("TRACKED_ROW", "Tracked number"),
        "",
        f"NEXT: {tracked['next']}",
        "",
    ))
    REPORT.write_text("\n".join(lines))
    pending = [
        "<!-- BEGIN_FINLADDERW4_1887 -->",
        "## Step 1887 · FINLADDERW4",
        "",
        f"{result} {passes}",
        "",
        "| Tier / step | Hypothesis and expected observation | Test | Result |",
        "| --- | --- | --- | --- |",
        ("| 1 / 1887 archive | Equivalent moves should not count as wrong rows. | Replay the two FI0 keys "
         "and all six proposal arms from 1876. | FI0 certified 4/4 differing letters. Untied/tied truly wrong "
         "counts EN0 15/15, EN1 4/3, and FI0 1/1. [Report](../FINLADDERW4_20261127.md) |"),
        f"| 1 / 1887 ladder | Both fresh Finnish decks should read with shorter supplied cribs. | "
        "1791 W4, supplied floor sites, 1876 copy ties, and the pinned reader. | "
        f"{tracked['result']}. {describe_shuffle(shuffle)} [Report](../FINLADDERW4_20261127.md) |",
        f"| 1 / 1887 tracked | 2026-11-27 · {tracked['solver']}. | 19 starts with 1,100 proposal and 1,500 reader CPU s per deck. | "
        f"{tracked['measured_cpu_seconds']:.2f} measured CPU s. [Tracked row](../../results/{OUT.name}/{path('TRACKED_ROW').name}) |",
        "",
        "<!-- END_FINLADDERW4_1887 -->",
        "",
    ]
    PENDING.write_text("\n".join(pending))


def close():
    started = process_time()
    begin("STAGE3", reserve=40)
    stage2 = read(path("STAGE2"))
    assert stage2["status"] == "COMPLETE"
    assert confirm_pushed(path("FREEZE")) == stage2["freeze_commit"]
    rungs = {quota: read(path(f"RUNG_{quota}")) for quota in QUOTAS if path(f"RUNG_{quota}").exists()}
    shuffle = read(path("SHUFFLE"))
    lowest = stage2["lowest_passing"]
    decks = read(path("STAGE1"))["decks"]
    compact_certificates(rungs, decks)
    kept, removed = retain(lowest, decks)
    if stage2["reason"] == "RUNG_MISS":
        next_task = (f"Run the same reader on the {stage2['lowest_tried']}-letter misses with the planted "
                     "move schedules supplied to separate proposal errors from reader limits.")
    elif stage2["reason"] == "FULL_NEXT_RUNG_AND_SHUFFLE_BUDGET_DOES_NOT_FIT":
        quota = next(q for q in QUOTAS if q not in rungs)
        next_task = f"Run the unchanged W4 pair and matched shuffle at {quota} letters with a fresh full budget."
    else:
        next_task = "Test the lowest passing supply on four fresh sealed Finnish W4 decks and a matched shuffle."
    tracked = checkpoint(
        "TRACKED_ROW", status="RECORDED", date="2026-11-27", step=1887,
        solver="1791 W4 + wr1784@5abe84da8, floor sites supplied, 1876 copy-tied menu",
        result=summarize_rungs(rungs), known_letters=QUOTAS,
        reads={quota: rungs[quota]["reads"] if quota in rungs else None for quota in QUOTAS},
        lowest_passing=lowest, shuffle=stage2["shuffle"], budget=read(path("FREEZE"))["budgets"],
        measured_cpu_seconds=round(stage2["cpu_seconds"] + process_time() - started, 6),
        retained=kept, removed_scratch_bytes=removed, next=next_task, owner_gate_credit=False)
    report(rungs, shuffle, tracked, stage2, kept, removed)
    checkpoint("STAGE3", status="COMPLETE", report=str(REPORT.relative_to(ROOT)),
               ledger=str(PENDING.relative_to(ROOT)), tracked=path("TRACKED_ROW").name, retained=kept,
               measured_cpu_seconds=tracked["measured_cpu_seconds"], removed_scratch_bytes=removed)
    print("Report pushed", push("Report the step 1887 Finnish W4 supply ladder",
                               [REPORT, PENDING, OUT, ROOT / "scripts/fl1887_close.py"]), flush=True)


if __name__ == "__main__":
    environment(WORK / "tmp")
    close()

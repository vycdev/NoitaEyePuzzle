"""Write the experiment report, handoff row, and local retention manifest."""

from h43_1607_ladder import ANCHOR, same_frozen_decoder
from h43_1607_run import OUT, WORK, checkpoint
from nj1606_common import ROOT, awake, pin, read, setup, verify

NOTE = ROOT / "notes/HIDDEN43FI_20261122.md"
PENDING = ROOT / "notes/pending/step1607_IDEAS_ROWS.md"
CONTROL = "29-en-960"
RESULTS = [f"43-fi-{rung}{suffix}" for rung in (960, 899, 800)
           for suffix in ("", "-shuffle")]
TABLE = [
    "| Practice input | Letters correct | Hidden correct | Awake / CPU s | Conflicts | Peak GiB | Outcome |",
    "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
]


def receipt(label):
    return read(OUT / f"RUN_{label}.json")


def td(label):
    return f"[{label}](../results/{OUT.name}/RUN_{label}.json)"


def table_row(label, result, not_run_reason):
    if result is None:
        return f"| {label} | — | — | — | — | — | {not_run_reason} |"
    timing, grade = result["timing"], result.get("grade")
    correct = f"{grade['correct']:,}/1,027" if grade else "—"
    hidden = f"{grade['hidden_correct']}/{grade['hidden']}" if grade else "—"
    conflicts = result.get("conflicts")
    conflicts = f"{conflicts:,}" if conflicts is not None else "—"
    outcome = "Read" if result.get("read") else result["outcome"]
    if label.endswith("-shuffle") and outcome in {"TIME_CAP", "LOAD_CAP", "MEMORY_CAP"}:
        outcome += ", no legal ending"
    peak = timing["peak_rss_bytes"] / 2**30
    return (f"| {td(label)} | {correct} | {hidden} | "
            f"{timing['awake_seconds']:,.2f} / {timing['cpu_seconds']:,.2f} | "
            f"{conflicts} | {peak:.2f} | {outcome} |")


def next_task(verdict, lowest, rows):
    if verdict == "NULL-ALARM":
        return "Audit the legal shuffle ending and test whether frozen Finnish C1 selects it against matched practice endings."
    if verdict == "STAGE0-FAIL" or verdict == "UNSOUND":
        return "Reproduce the first failed precheck on the archived practice control before restarting the ladder."
    if lowest is not None:
        null = rows.get(f"43-fi-{lowest}-shuffle") or {}
        if null.get("outcome") in {"TIME_CAP", "LOAD_CAP", "MEMORY_CAP"}:
            return f"Extend the frozen 43-card Finnish {lowest}-letter shuffle search."
        return "Run the next lower Finnish 43-card known-prefix rung with its frozen matched shuffle."
    if (rows[ANCHOR] or {}).get("read"):
        return "Give the frozen 43-card Finnish 960-letter packet a longer budget, with its matched shuffle after a read."
    return ("Compare frozen prefix replay with the 1568 suffix-aware search on the same "
            "37-card Finnish 899-letter packet and budget.")


def retained():
    pinned = []
    for path in sorted(WORK.rglob("*")):
        if path.is_file() and path.name != ".gitignore":
            pinned.append(pin(path))
    return pinned


def stopping_sentence(ladder):
    stop = ladder.get("stopped")
    if not stop:
        return ""
    label, matched, outcome = stop.partition(" ended with ")
    if matched and label.startswith("43-fi-"):
        rung = label.split("-")[2]
        noun = "shuffle" if label.endswith("-shuffle") else "search"
        cap = {"TIME_CAP": "time limit", "LOAD_CAP": "time limit while building the formula",
               "MEMORY_CAP": "memory limit"}.get(outcome)
        if cap:
            return f"The {rung}-letter {noun} reached its {cap} and stopped the ladder."
    return f"{stop.rstrip('.')}."


def close():
    start = read(OUT / "START.json")
    assert awake() - start["start_awake"] < start["hard_awake_seconds"]
    stage0 = read(OUT / "STAGE0.json") or {}
    stage1 = read(OUT / "STAGE1.json") or {}
    ladder = read(OUT / "STAGE2.json") or {}
    stage3 = read(OUT / "STAGE3.json") or {}
    verdict = ladder.get("status", stage1.get("status", stage0.get("status")))
    assert verdict and verdict != "PASS"
    rows = {label: receipt(label) for label in (CONTROL, *RESULTS, ANCHOR)}
    lowest = min(ladder["reads"]) if ladder.get("reads") else None
    next_job = next_task(verdict, lowest, rows)
    initial_memory, initial_disk = 19899465728, 136396800000
    checkpoint("INITIAL_RESOURCES", status="RECORDED", observed_utc=start["start_utc"],
               vm_page_bytes=16384, free_pages=711825, inactive_pages=502742,
               free_plus_inactive_bytes=initial_memory, disk_available_bytes=initial_disk)
    body = [f"# HIDDEN43FI · Step 1607 · November 22, 2026", "", f"**{verdict}.**"]
    if lowest is not None:
        grade = rows[f"43-fi-{lowest}"]["grade"]
        body[-1] += (f" Finnish read {grade['correct']:,}/1,027 letters from {lowest} supplied "
                     f"letters on 43 cards, recovering {grade['hidden_correct']}/{grade['hidden']} "
                     "hidden letters with a legal key that replayed all nine messages exactly.")
    else:
        body[-1] += " The Finnish 43-card ladder produced no qualifying read."
    stop = stopping_sentence(ladder)
    if stop:
        body[-1] += f" {stop}"
    elif stage1.get("error") or stage0.get("error"):
        body[-1] += f" First failed check: `{stage1.get('error') or stage0['error']}`."
    body += ["", *TABLE]
    reason = "Did not run under the stopping rule"
    body += [table_row(label, rows[label], reason) for label in (CONTROL, *RESULTS, ANCHOR)]
    anchor = rows[ANCHOR] or {}
    if anchor.get("read"):
        body += [
            "",
            f"The 37-card anchor produced its first legal ending in "
            f"{anchor['first_certificate_awake_seconds']:,.2f} awake seconds. Its "
            f"{anchor['prefix_key_models']:,} prefix-key models yielded "
            f"{anchor['candidate_count']} distinct replayable text. The 43-card run "
            "reached its cap with zero prefix keys.",
        ]
    elif anchor.get("outcome") == "TIME_CAP":
        body += [
            "",
            "The 37-card anchor also reached its time limit. The earlier 37-card Finnish read "
            "at 899 supplied letters used a formula that included the hidden ciphertext in the "
            "search. This run leaves the effect of the prefix-only formula and deck size unresolved. "
            "[Earlier 37-card read](DECKTEXT83_20261121.md)",
        ]
    if stage0.get("status") == "PASS":
        body += [
            "",
            "The 43-card source packet and key matched the 1568 and 1606 receipts. The 899-letter mask, "
            "root domains, and shuffle matched the archived construction. The other masks reused the "
            "1606 cuts at 960 and its proportional builder at 800. Each shuffle retained its per-message "
            "histogram, protected positions, known prefix, and lack of adjacent equalities. The Finnish "
            "C1 table hashes matched steps 1603 and 1605. "
            f"[Source and table pins](../results/{OUT.name}/STAGE0.json) · "
            f"[Frozen decoder](../results/{OUT.name}/FROZEN_1606.json)",
        ]
    if stage1.get("status") == "PASS":
        body += [
            "",
            "The planted key passed the frozen prefix formula for all four prepared inputs. Packet and "
            f"shuffle hashes were committed at `{stage1['committed_packet_manifest'][:12]}` before the "
            "ladder began. Candidate grading required at least 1,007 correct letters and nine exact "
            "replays under a legal alternative key for any residual differences. "
            f"[Packet manifest](../results/{OUT.name}/PACKETS.json) · "
            f"[Planted-key checks](../results/{OUT.name}/STAGE1.json) · "
            f"[Stopping decision](../results/{OUT.name}/STAGE2.json)",
        ]
    if stage3.get("addendum"):
        body += ["", "The draft addendum proposes the lowest read rung and the next lower rung, "
                 "each with a matched shuffle and a budget of roughly ten times the observed time. "
                 "The draft identifies estimated budgets and awaits separate direction. "
                 f"[Job addendum](../results/{OUT.name}/JOB_ADDENDUM.json)"]
    body += [
        "",
        f"The run started at {start['start_utc'][11:19]} UTC with {initial_memory/2**30:.2f} GiB free "
        f"plus inactive memory and {initial_disk/2**30:.2f} GiB free disk. Searches used one thread and "
        "a 5 GiB RSS ceiling. Conflict counts come from the last saved solver snapshot. The data are "
        "opened synthetic practice inputs with zero recovery-gate credit. "
        f"[Start](../results/{OUT.name}/START.json) · "
        f"[Retention](../results/{OUT.name}/RETENTION.json)",
    ]
    NOTE.write_text("\n".join(body) + "\n")

    tracked = str(lowest) if lowest is not None else "No qualifying read at 960"
    detail = (f"Finnish recovered {grade['correct']:,}/1,027 letters at {lowest} known."
              if lowest is not None else "The 43-card Finnish test did not recover a qualifying ending.")
    summary = stop or f"The run ended with {verdict}."
    if anchor.get("read"):
        hidden = anchor["grade"]["hidden_correct"]
        summary = f"The 37-card anchor recovered {hidden} hidden letters and replayed all nine messages."
    note_link = "[Report](../HIDDEN43FI_20261122.md)"
    PENDING.write_text(
        "# Step 1607 · Tier 1 handoff\n\n"
        f"{detail} {summary}\n\n"
        "| ID | Idea | Frozen test | Result |\n"
        "| --- | --- | --- | --- |\n"
        "| 1607-HIDDEN43FI | Test whether known prefixes permit 43-card Finnish hidden-letter recovery. | "
        "Frozen 1606 E+P and full key replay at 960, 899, and 800 letters with matched shuffles. | "
        f"{verdict}. {detail} {note_link} |\n\n"
        "| Law | Readers | Cards | Language | Known letters reached | Budget |\n"
        "| --- | --- | ---: | --- | --- | --- |\n"
        f"| L1249 | Floor | 43 | Finnish | {tracked} | 3,600 awake s per rung, 1,800 per shuffle |\n"
    )
    pinned = retained()
    checkpoint("RETENTION", status="KEPT", bytes=sum(spec["bytes"] for spec in pinned), files=pinned,
               large_solver_dumps_or_formula_caches=0,
               purpose="Verify and reproduce the packets, root domains, keys, and solver outcomes.")
    for result in rows.values():
        if result and result["snapshot"]:
            verify(result["snapshot"])
    same_frozen_decoder()
    for name in ("PROGRESS", "CAPACITY_WAIT"):
        (OUT / f"{name}.json").unlink(missing_ok=True)
    checkpoint("CLOSEOUT", status=verdict, report=pin(NOTE), pending=pin(PENDING),
               retention=pin(OUT / "RETENTION.json"), next_task=next_job)


if __name__ == "__main__":
    setup(WORK / "tmp")
    close()

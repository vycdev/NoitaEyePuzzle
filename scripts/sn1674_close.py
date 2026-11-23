"""Summarize sealed receipts and fold pending rows into the shared puzzle ledger."""

import argparse
import re

from sn1674_preflight import OUT, ROOT, WORK, checkpoint, configure, pin, read

NOTE = ROOT / "notes/SUFFIXNOGOOD37_20261123.md"
LEDGER = ROOT / "notes/IDEAS.md"
LINK = "../results/suffixnogood37_1674_20261123"
ORDER = (
    "fi0-960", "fi0-960-shuffle", "pilot-en-960", "fi1-960-shuffle",
    "en0-960", "en1-960", "en0-960-shuffle", "en1-960-shuffle", "fi1-960",
)
DISPLAY = {
    "fi0-960": "FI0 opened plant", "fi0-960-shuffle": "FI0 shuffle",
    "pilot-en-960": "Opened English pilot", "fi1-960-shuffle": "FI1 shuffle",
    "en0-960": "EN0 sealed plant", "en1-960": "EN1 sealed plant",
    "en0-960-shuffle": "EN0 shuffle", "en1-960-shuffle": "EN1 shuffle", "fi1-960": "FI1 opened plant",
}
WORDS = {
    "READ": "Exact legal replay", "REPLAY_BELOW_THRESHOLD": "Replay below threshold",
    "PREFIX_EXHAUSTED": "Exhausted", "TIME_CAP": "Time cap", "C1_ABSTAIN": "Selector abstained",
    "C1_PICK": "Selector picked", "SKIPPED": "Gate closed", "SKIPPED_TIME": "Skipped for time",
    "MEMORY_CAP": "Memory cap", "ERROR": "Worker error",
}


def rec(name):
    return read(OUT / f"{name}.json") or {}


def finite_cases():
    cases = {}
    grades = {}
    for name in ("STAGE2A", "STAGE2B", "STAGE3"):
        cases.update(rec(name + "_DECISIONS").get("decisions", {}))
        grades.update(rec(name).get("grades", {}))
    return {
        tag: dict(decision=cases.get(tag, {}), grade=grades.get(tag, {}),
                  outcome=grades.get(tag, {}).get("outcome", cases.get(tag, {}).get("status", "SKIPPED")))
        for tag in ORDER
    }


def result(cases):
    first, second, sealed = (rec(stage)["status"] for stage in ("STAGE2A", "STAGE2B", "STAGE3"))
    if first == "STOP":
        reason = "The FI0 gate stopped the follow-on runs."
        if cases["fi0-960-shuffle"]["outcome"] == "TIME_CAP":
            return ("SUFFIXNOGOOD37-FI0-SHUFFLE-CAP", reason,
                    "Test whether encoding the first hidden read in each message closes the remaining FI0 shuffle pieces.")
        return ("SUFFIXNOGOOD37-FI0-GATE-STOP", reason,
                "Find which constraint prevented the first opened FI0 gate from passing.")
    if second == "STOP":
        if cases["pilot-en-960"]["outcome"] == "TIME_CAP":
            return ("SUFFIXNOGOOD37-OPENED-EN-PILOT-CAP", "The opened English pilot stopped the sealed panel.",
                    "Benchmark a formula built from consecutive sightings of each glyph on the unresolved English pilot pieces to find its first key.")
        return ("SUFFIXNOGOOD37-SECOND-GATE-STOP", "The second opened gate stopped the sealed panel.",
                "Test whether encoding the first hidden read in each message closes the remaining FI1 shuffle pieces.")
    if sealed == "PASS":
        return ("SUFFIXNOGOOD37-PANEL-PASS", "The 960-letter practice panel passed.",
                "Freeze and test the stored 899-letter 37-card practice panel with the same replay clauses.")
    return ("SUFFIXNOGOOD37-PANEL-DID-NOT-PASS", "The 960-letter practice panel fell short.",
            "Use the sealed decision receipts to isolate the earliest unresolved piece in the English practice panel.")


def fmt(value, digits=2):
    return "—" if value is None else f"{value:,.{digits}f}"


def bound_text(value):
    return f"{value:,.0f}" if value < 10**15 else f"{value:.3g}"


def table(cases):
    lines = [
        "| Practice case | Outcome | Awake s | Root closed / total | Keys / s | Clauses | Mean / median cells |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for tag, case in cases.items():
        decision, grade = case["decision"], case["grade"]
        profile, counters = decision.get("profile") or {}, decision.get("counters", {})
        status = WORDS.get(case["outcome"], case["outcome"])
        if "correct" in grade:
            status = f"{grade['correct']:,}/1,027"
        roots = (f"{counters['root_closed']} / {counters['root_total']}"
                 if "root_closed" in counters else "—")
        widths = (f"{fmt(profile['explanation_mean'])} / {fmt(profile['explanation_median'], 1)}"
                  if profile.get("clauses") else "—")
        lines.append(f"| {DISPLAY[tag]} | {status} | {fmt(decision.get('timing', {}).get('awake_seconds'))} "
                     f"| {roots} | {fmt(counters.get('prefix_models_per_awake_s'), 3)} "
                     f"| {fmt(profile.get('clauses'), 0)} | {widths} |")
    return lines


def retention(cases):
    files = {}
    deleted = []
    for case in cases.values():
        for field in ("search_seal", "clause_log", "log", "c1_seal"):
            spec = case["decision"].get(field)
            if spec is not None:
                files[spec["path"]] = spec
    temporary = WORK / "tmp"
    for path in temporary.iterdir():
        if path.is_file() and path.stat().st_size > 2**30:
            deleted.append(pin(path))
            path.unlink()
    unopened = sorted(set(("en0", "en1")) - {
        tag.removesuffix("-960") for tag in rec("STAGE3").get("english_revealed", [])
    })
    stage0 = rec("STAGE0")
    frozen = OUT / "FREEZE.json"
    inherited = stage0["inputs"]
    packet_pins = {tag: inherited[tag] for label in unopened
                   for suffix in ("-960", "-960-shuffle", "-899", "-899-shuffle")
                   if (tag := label + suffix) in inherited}
    return checkpoint("RETENTION", status="RECORDED", clause_logs_and_snapshots=files,
                      retained_bytes=sum(spec["bytes"] for spec in files.values()),
                      inherited_freeze=stage0["frozen"]["freeze"],
                      sealed_panel_freeze=pin(frozen) if frozen.exists() else None,
                      preserved_unopened_english_labels=unopened,
                      unopened_packet_pins=packet_pins,
                      unopened_answer_commitments={k: stage0["sealed_answer_manifest_pins"][k] for k in unopened},
                      removed_large_temporary_files=deleted)


def update_ledger(summary=None):
    files = sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md"))
    if summary is None and not files:
        return []
    current = LEDGER.read_text()
    folded = [pin(path) for path in files]
    sections = [re.sub(r"(?<=\]\()\.\./", "", path.read_text()).strip() for path in files]
    if summary is None:
        anchor = f"[Report](SUFFIXNOGOOD37_20261123.md) · [Tracked row]({LINK}/TRACKED_ROW.json)\n\n"
        head, tail = current.split(anchor, 1)
        value = head + anchor + "\n\n".join(sections) + "\n\n" + tail
    else:
        assert "## Step 1674 · SUFFIXNOGOOD37" not in current
        value = "\n\n".join([summary, *sections, current])
    temp = WORK / "tmp/IDEAS.md"
    temp.write_text(value)
    temp.replace(LEDGER)
    for path in files:
        path.unlink()
    return folded


def close():
    cases = finite_cases()
    row, answer, next_step = result(cases)
    timed = {tag: case for tag, case in cases.items() if case["decision"].get("timing")}
    reads = {tag: case["grade"]["correct"] for tag, case in cases.items() if case["outcome"] == "READ"}
    silent = [tag for tag, case in cases.items() if case["grade"].get("silent")]
    retained = retention(cases)
    tracked = checkpoint("TRACKED_ROW", status=row, cards=37, supplied=960, synthetic_only=True,
                         owner_gate_credit=0, decision=answer, reads=reads, silent_shuffles=silent,
                         opened_finnish=True, english_sealed_at_entry=True,
                         english_unopened_at_finish=retained["preserved_unopened_english_labels"],
                         cases={tag: case | {"decision": {k: v for k, v in case["decision"].items()
                                if k in ("timing", "counters", "profile", "clause_log", "search_seal")}}
                                for tag, case in cases.items()},
                         next=next_step)
    pilot = rec("STAGE0")["english_diagnosis"]
    tiny = rec("STAGE1")["tiny"]
    mutation = rec("STAGE1")["keyed"]["legal_changed_row"]
    first = ("The search recovered readable synthetic text in " + ", ".join(
        f"{DISPLAY[tag]} ({score:,}/1,027)" for tag, score in reads.items()) + "."
        if reads else "No readable synthetic ending was recovered.")
    paragraphs = [
        "# Blocking failed 37-card endings · step 1674 · November 23, 2026",
        "",
        f"**{first}** {answer} [Tracked row]({LINK}/TRACKED_ROW.json)",
        "",
        f"The archived English pilot closed {pilot['roots_closed']} of {pilot['roots_total']} roots in "
        f"{pilot['watchdog_awake_seconds']:,.2f} seconds. Setup and partitioning took "
        f"{pilot['setup_and_partition_awake_s']:.2f} seconds and the recorded search interval took "
        f"{pilot['search_interval_awake_s']:,.2f} seconds. Zero prefix keys reached replay, so replay "
        f"failures took zero seconds. A replay clause cannot help before the first key. [Diagnosis]({LINK}/STAGE0.json)",
        "",
        f"At a hidden position one glyph can occupy only one reader slot. The proof follows that glyph "
        f"from a supplied emission or a previously certified hidden emission, recording its move cells. "
        f"Agreement on those cells reproduces every earlier hidden read in the failed message and its "
        f"first unreadable slot. All {tiny['clauses']} clauses preserved the complete legal replay set across "
        f"{len(tiny['cases'])} tiny cases and {tiny['literal_keys']:,} literal keys, including "
        f"{tiny['no_full_replay']} cases with no legal replay. The 37-card key passed forward and reverse replay. "
        f"A legal one-row change failed the {'hidden replay' if mutation['prefix_sat'] else 'supplied prefix'} "
        f"with its arcs still in-domain. [Checks]({LINK}/STAGE1.json)",
        "",
        *table(cases),
        "",
    ]
    for tag, case in timed.items():
        profile = case["decision"].get("profile") or {}
        if not profile.get("clauses"):
            continue
        histogram = profile["removal_lower_bound_histogram"]
        terms = ", ".join(f"{int(number):,} × {bound_text(int(bound))} keys" for bound, number in
                          sorted(histogram.items(), key=lambda item: int(item[0])))
        width = (str(profile["explanation_min"]) if profile["explanation_min"] == profile["explanation_max"]
                 else f"{profile['explanation_min']}–{profile['explanation_max']}")
        detail = f" ({terms})" if profile["clauses"] > 1 else ""
        paragraphs.append(f"{DISPLAY[tag]} used {width} literals per clause versus "
                          f"{profile['full_key_clause_literals']} in the old block. "
                          f"The clauses ruled out at least {bound_text(profile['certified_removed'])} "
                          f"prefix keys{detail}.")
    english_pilot = cases["pilot-en-960"]["decision"]
    if cases["pilot-en-960"]["outcome"] == "TIME_CAP":
        snapshot = read(ROOT / english_pilot["search_seal"]["path"])
        frontier = ", ".join(".".join(map(str, piece["path"])) for piece in snapshot["open_frontier"])
        paragraphs.extend([
            f"The longer English run still saw {snapshot['prefix_models']} prefix keys and learned "
            f"{snapshot['profile']['clauses']} clauses. Its open terminal frontier was {frontier}.",
            "",
        ])
    paragraphs += [
        "The counts vary wholly unused rows and give disjoint lower bounds. Exact removal counts are available "
        "for the tiny cases. The baseline visited 20,404 and 21,382 failed keys before the Finnish shuffles "
        f"capped at about 1,799 seconds each. [Independent shuffle audit]({LINK}/SHUFFLE_AUDIT.json) · "
        f"[First opened gate]({LINK}/STAGE2A_DECISIONS.json) · [Second opened gate]({LINK}/STAGE2B.json)",
        "",
        f"Started at {rec('START')['start_utc']} on the Mac awake clock. Kept clause logs, snapshots, "
        f"the inherited freeze and committed pins, and the unopened English packets in the 1668 archive. "
        f"The Finnish cases were opened practice inputs. This run earned zero actual-puzzle recovery credit. "
        f"[Retention]({LINK}/RETENTION.json)",
        "",
        f"NEXT: {next_step}",
        "",
    ]
    NOTE.write_text("\n".join(paragraphs))
    if len(reads) == 1:
        plant_line = "The search recovered one practice text that reproduced the scrambled messages exactly."
    elif reads:
        plant_line = f"The search recovered {len(reads)} practice texts that reproduced the scrambled messages exactly."
    else:
        plant_line = "The search recovered no qualifying practice text."
    silent_line = (f"It ruled out every legal ending for {len(silent)} shuffled copies."
                   if silent and all(cases[tag]["outcome"] == "PREFIX_EXHAUSTED" for tag in silent)
                   else f"The shuffle checks counted {len(silent)} silent copies.")
    sealed_line = ("Both English answers stayed sealed." if len(retained["preserved_unopened_english_labels"]) == 2
                   else "The English decisions were recorded before grading any eligible answer.")
    ledger = "\n".join([
        "## Daily summary — November 23, 2026 UTC, step 1674",
        "",
        "The experiment used short lists of card moves to rule out failed endings in a practice cipher.",
        plant_line,
        silent_line,
        sealed_line,
        ("The next test will look for the first key in the unfinished English trial."
         if row == "SUFFIXNOGOOD37-OPENED-EN-PILOT-CAP"
         else "The next test will check the remaining practice endings under the recorded rules."),
        "",
        "## Step 1674 · SUFFIXNOGOOD37",
        "",
        "| Tier 1 ID | Hypothesis and test | Result |",
        "| --- | --- | --- |",
        f"| 1674-SUFFIXNOGOOD-EXACT | Compare every move-only clause and replay key against literal enumeration. "
        f"| PASS. {len(tiny['cases'])} cases, {tiny['literal_keys']:,} tuples and {tiny['clauses']} sound clauses. |",
        f"| 1674-SUFFIXNOGOOD-OPENED | Finish the opened shuffle gates and retain the plant reads. "
        f"| FI0 gate {rec('STAGE2A')['status']}, second gate {rec('STAGE2B')['status']}. |",
        f"| 1674-SUFFIXNOGOOD-SEALED | Require three qualifying practice reads and four silent shuffles before "
        f"advancing. | {tracked['status']}. Sealed panel {rec('STAGE3')['status']}. |",
        "",
        f"[Report](SUFFIXNOGOOD37_20261123.md) · [Tracked row]({LINK}/TRACKED_ROW.json)",
    ])
    folded = update_ledger(ledger)
    checkpoint("CLOSEOUT", status="RECORDED", folded_pending=folded, started=pin(OUT / "START.json"),
               tracked_row=pin(OUT / "TRACKED_ROW.json"), report=pin(NOTE), retention=pin(OUT / "RETENTION.json"))


if __name__ == "__main__":
    arguments = argparse.ArgumentParser(description=__doc__)
    arguments.add_argument("--fold-after-rebase", action="store_true")
    configure()
    if arguments.parse_args().fold_after_rebase:
        pending = update_ledger()
        if pending:
            receipt = rec("CLOSEOUT")
            for field in ("utc", "awake_seconds", "remaining_awake_seconds"):
                receipt.pop(field)
            receipt["folded_pending"].extend(pending)
            checkpoint("CLOSEOUT", **receipt)
    else:
        close()

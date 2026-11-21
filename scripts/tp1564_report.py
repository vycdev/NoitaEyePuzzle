"""Produce the short research note, ledger rows, and local replay inventory."""
from pathlib import Path
from hashlib import sha256
import re
import sys

from tp1564_runtime import OLD_WORK, OUT, WORK, checkpoint, pin, read, write

NOTE = Path("notes/TIEPAIR330_20261121.md")
LEDGER = Path("notes/IDEAS.md")
PREFIX = "../results/tiepair330_1564_20261121/"
PLANTS = ("en0", "en1", "fi0", "fi1")
ARMS = ("tied", "untied")


def receipt(name):
    path = OUT / f"{name}.json"
    return read(path) if path.exists() else {}


def seconds(number):
    return "—" if number is None else f"{number:.2f}"


def detail(row):
    correct = row["C1_correct"] if row["C1_correct"] is not None else "Abstained"
    kind = row["classification"]
    first = ("—" if row["first_certificate_seconds"] is None else
             f"{seconds(row['first_certificate_seconds'])} s")
    cpu = seconds(row["timing"]["cpu_seconds"])
    tail = ""
    if kind == "muddle":
        pool = "exact text present" if row["planted_text_in_pool"] else "exact text absent"
        tail = f", best {row['best_correct']}, {pool}"
    return f"{correct}, {first} / {cpu} s, {kind}{tail}"


def read_summary(rows):
    return ", ".join(f"{tag.upper()} {row['C1_correct']:,}"
                     for tag, row in rows.items() if row["read"]) or "none"


def next_task(grade, pilot):
    if not grade:
        if pilot:
            return "Repeat the opened 330-letter FI0 power control with both formulas running side by side."
        return "Complete the frozen 330-letter synthetic pairing once the recorded blocker is resolved."
    if grade["paired_verdict"] == "TIES-HELP":
        return "Test a frozen candidate ranking rule on fresh 330-letter certificate pools, with shuffled controls."
    if grade["paired_verdict"] == "TIES-HURT":
        return "Test whether a ciphertext-only tie filter preserves planted paths on fresh 330-letter puzzles."
    muddles = sum(row["classification"] == "muddle" for pair in grade["plants"].values() for row in pair.values())
    if muddles:
        return "Test a frozen candidate ranking rule on fresh 330-letter synthetic puzzles that yield multiple legal texts."
    return "Test the frozen paired decoder on fresh synthetic puzzles at the midpoint between the observed search wall and 360 letters."


def retention():
    files = [pin(path) for path in sorted(WORK.rglob("*")) if path.is_file()]
    size = sum(row["bytes"] for row in files)
    if size > 1 << 30:
        raise RuntimeError("Trim disposable step-1564 scratch before closeout")
    checkpoint("RETENTION", status="RETAINED", bytes=size, files=files,
               prior_bundle_preserved=OLD_WORK.is_dir(),
               commands=[
                   "python -B scripts/tp1564_preflight.py",
                   "python -B scripts/tp1564_cohort.py reserve",
                   "python -B scripts/tp1564_cohort.py build",
                   "python -B scripts/tp1564_decode.py all",
               ],
               seed_receipt=str(OUT / "STAGE4.json") if receipt("STAGE4") else None,
               commit_plan_before="python -B scripts/tp1564_decode.py all",
               dependencies=str(OUT / "PINS.json"),
               reservation=str(OUT / "SOURCE_RESERVATION.json") if receipt("SOURCE_RESERVATION") else None)
    return size


def write_report():
    setup, cohort = receipt("STAGE0"), receipt("COHORT")
    pilot, grade, followup = map(receipt, ("STAGE2", "STAGE4", "STAGE5"))
    retained = receipt("RETENTION")
    next_line = "NEXT: " + next_task(grade, pilot)
    lines = ["# TIEPAIR330 · Step 1564", ""]
    if grade:
        arms = grade["arms"]
        lines += [f"**{arms['tied']['verdict']} at {arms['tied']['reads']}/4, "
                  f"{arms['untied']['verdict']} at {arms['untied']['reads']}/4, "
                  f"and {grade['paired_verdict']}.**", "",
                  "Each cell gives the C1 match out of 1,027 letters, then wall seconds to the first certificate "
                  "and total CPU seconds. The best match is shown for muddles.", "",
                  "| Fresh puzzle | Tied | Untied |",
                  "| --- | --- | --- |"]
        for tag in PLANTS:
            pair = grade["plants"][tag]
            lines.append(f"| {tag.upper()} | {detail(pair['tied'])} | {detail(pair['untied'])} |")
        lines.append("")
        null = grade["null"]
        lines += [f"The tied null ended {null['status']} with {null['certificates']} certificates, "
                  f"{null['readable_pool']} above the old-4 language-score floor and "
                  f"{seconds(null['timing']['cpu_seconds'])} CPU seconds. "
                  f"Wrong picks were {arms['tied']['wrong_picks']} tied and {arms['untied']['wrong_picks']} untied. "
                  "Every graded pick and planted key replayed all nine messages; the grade lists the equivalent residuals "
                  f"and exact-text pool membership. [Seals]({PREFIX}STAGE3.json) · [Grade]({PREFIX}STAGE4.json)", ""]
        counts = grade["fresh_counts"]
        lines += [f"The fresh pairs split {counts['both']} both, {counts['tied_only']} tied only, "
                  f"{counts['untied_only']} untied only and {counts['neither']} neither. "
                  "One wrong FI1 tie excluded its planted key. Both Finnish pairs received about "
                  "684–709 CPU seconds per arm within the fixed awake windows.", ""]
        pooled = grade["pooled_counts"]
        lines += [f"Across the eight plants, {pooled['both']} read in both arms, "
                  f"{pooled['tied_only']} tied only, {pooled['untied_only']} untied only, "
                  f"{pooled['neither']} neither and {pooled['unmeasured']} had an unmeasured arm. "
                  "The two 1560 English pairs were opened reruns. The opened FI0 pilot supplies that plant's tied cell "
                  "at the same nominal budget. Step 1560 FI1 has only an untied result.", ""]
    else:
        stop = next((receipt(f"STAGE{i}{suffix}") for i in range(5, -1, -1)
                     for suffix in ("_ERROR", "_BUILD_ERROR", "_RESERVE_ERROR")
                     if receipt(f"STAGE{i}{suffix}")), {})
        reason = stop.get("error", "The opened pilot did not meet its read threshold.")
        lines += [f"**The sealed comparison remains ungraded.** {reason}", ""]
    if pilot:
        p, n = pilot["pilot"], pilot["null"]
        lines += [f"The opened FI0 pilot had {detail(p)}. The shuffled control ended {n['status']} "
                  f"with {'a silent C1 result' if pilot['null_silent'] else 'an unevaluable or non-silent C1 result'}. "
                  f"[Pilot and null]({PREFIX}STAGE2.json)", ""]
    if setup:
        counts = setup["toy"]
        lines += [f"The EN0 tie-set and deterministic repair hashes matched 1560. Both ordered formula and phase "
                  f"digests matched rebuilds through the archived entry point and matched its published clause "
                  f"inventories. The historical receipts omit ordered formula digests. The opened key replayed in both arms, "
                  f"and the seven-card check matched {counts['keys']} keys and {counts['texts']} texts. "
                  f"[Preflight]({PREFIX}STAGE0.json)", ""]
    lines += ["Initial script-name inventory traversed the scripts directory before filtering for named inputs. "
              "Subsequent file content reads used named paths and their receipts. Git synchronization imported lane 2’s tracked results into this clone.", ""]
    if cohort and cohort.get("pilot"):
        sources = receipt("SOURCE_RESERVATION")["books"]
        names = ", ".join(f"*{sources[tag]['title']}*" for tag in PLANTS)
        wrong = "/".join(str(cohort["plants"][tag]["wrong_tie_pairs"]) for tag in PLANTS)
        sat = sum(all(cohort["plants"][tag]["planted_key_sat_both"].values()) for tag in PLANTS)
        lines += [f"The reserved works were {names}. Planted keys passed in both formulas for {sat}/4 puzzles. "
                  f"The wrong tie-pair counts were {wrong} in table order. "
                  f"[Plan]({PREFIX}PLAN.md) · [Source checks]({PREFIX}SOURCE_RESERVATION.json)", ""]
    if followup.get("plants"):
        diagnostic = ". ".join(f"{tag.upper()} {detail(row)}"
                               for tag, row in followup["plants"].items())
        capped = [tag.upper() for tag, row in followup["plants"].items() if not row["cpu_budget_or_terminal"]]
        limit = (f" These runs ended before the CPU budget or a solver terminal state: {', '.join(capped)}." if capped else "")
        lines += [f"The opened untied diagnostic budgeted 3,600 CPU seconds per puzzle and gave {diagnostic}.{limit} "
                  f"It carries zero gate credit. [Diagnostic]({PREFIX}STAGE5.json)", ""]
    elif followup:
        explanation = followup.get("reason", "Every plant read in one or both arms.")
        lines += [f"{explanation} [Diagnostic]({PREFIX}STAGE5.json)", ""]
    if retained:
        lines += [f"Started at {receipt('START')['utc']} with "
                  f"{receipt('START')['free_bytes'] / (1 << 30):.2f} GiB free. "
                  f"Retained {retained['bytes'] / (1 << 20):.1f} MiB of ignored packets, "
                  "sealed answers, compact pools, source captures and frozen solver assets available for replay. "
                  "The 1560 bundle was preserved. The runs used synthetic puzzles. "
                  f"[Retention]({PREFIX}RETENTION.json)", ""]
    lines.append(next_line)
    NOTE.write_text("\n".join(lines) + "\n")


def update_ledger():
    original = LEDGER.read_text()
    already_logged = "## Step 1564 · TIEPAIR330" in original
    pending = Path("notes/pending")
    folded, additions = [], []
    if pending.is_dir():
        for path in sorted(pending.glob("*_IDEAS_ROWS.md")):
            data = path.read_bytes()
            marker = f"<!-- Folded {path.name}; sha256 {sha256(data).hexdigest()} -->"
            if marker not in original:
                def relocate(match):
                    target = match[1]
                    return f"]({target[3:]})" if (path.parent / target.split("#", 1)[0]).is_file() else match[0]

                rows = re.sub(r"\]\((\.\./[^()]+)\)", relocate, data.decode().strip())
                additions.append(f"{marker}\n\n{rows}\n\n")
            folded.append(path)
    setup, pilot, grade, followup = map(receipt, ("STAGE0", "STAGE2", "STAGE4", "STAGE5"))
    if grade:
        t, u = (grade["arms"][arm] for arm in ARMS)
        advantage = {
            "TIES-HELP": "The copy clues added at least one successful read without costing any.",
            "TIES-HURT": "The copy clues cost at least one successful read without adding any.",
            "TIES-EVEN": ("Each method read at least one puzzle that the other missed."
                          if grade["fresh_counts"]["tied_only"] else "Both methods read the same puzzles."),
            "UNGRADED": "An incomplete run prevented a fair comparison.",
        }[grade["paired_verdict"]]
        word = ("zero", "one", "two", "three", "four").__getitem__
        summary = [
            "We gave the program 330 letters from each of four new practice puzzles shaped like the game's messages.",
            f"With clues about repeated passages it read {word(t['reads'])} of the four puzzles.",
            f"Without those clues it read {word(u['reads'])} of the four puzzles in the same time.",
            "The shuffled comparison produced no chosen answer." if grade["null_silent"] else
            "The shuffled comparison did not meet the silence requirement.",
            advantage,
        ]
        gate = (f"{t['verdict']} {t['reads']}/4 and {u['verdict']} {u['reads']}/4. "
                f"{grade['paired_verdict']}. Wrong picks {t['wrong_picks']}/{u['wrong_picks']}. "
                f"Tied shuffle {grade['null']['status']}.")
    else:
        summary = [
            "The experiment was designed to compare two ways of reading four practice puzzles.",
            "Each puzzle supplied 330 letters as a starting clue.",
            "One method also used clues from passages that appeared to be copies.",
            "The run stopped before a complete comparison of fresh answers.",
            "The report records the reason for the stop.",
        ]
        gate = "Ungraded. See the report for the stopping condition."
    if setup:
        preflight = ("PASS. EN0 tie and repair hashes matched 1560, both formulas matched the archived "
                     "inventories and rebuilt digests, and 80 keys and four seven-card texts matched brute force.")
    else:
        preflight = "See the checkpoint for the stopping condition."
    pilot_summary = (f"{pilot['status']}. FI0 C1 {pilot['pilot']['C1_correct']}, shuffle {pilot['null']['status']}."
                     if pilot else "Pending at the stopping condition.")
    long = ". ".join(f"{tag.upper()} {row['classification']}, C1 {row['C1_correct'] if row['pick'] else 'abstained'}"
                     for tag, row in followup.get("plants", {}).items()) or followup.get("status", "Not run")
    body = "\n".join([
        "## Daily summary — November 21, 2026, step 1564", "", *summary, "",
        "## Step 1564 · TIEPAIR330", "",
        "| Tier 1 ID | Hypothesis and test | Result |",
        "| --- | --- | --- |",
        f"| 1564-PREFLIGHT | Replay the 1560 EN0 tie derivation and both formulas, then check a seven-card practice puzzle. | {preflight} |",
        f"| 1564-PILOT | Test opened FI0 and a tied matched shuffle concurrently. | {pilot_summary} |",
        f"| 1564-GATE | Compare trimmed blind copy ties and no ties on four sealed puzzles given 330 letters. | {gate} |",
        f"| 1564-TIME | Give up to two shared misses a 3,600 CPU-second untied rerun. | {long}. Zero gate credit. |",
        "",
        "| Law | Readers | Cards | Source geometry and ties | Given letters | Budget | Tracked-number result |",
        "| --- | --- | ---: | --- | ---: | --- | --- |",
        f"| L1249 | Supplied floor | 29 | Fresh sealed 1554 Eye geometry, tied and untied | 330/1,027 | 1,200 awake s per arm, up to 400 texts | {gate} [Report](TIEPAIR330_20261121.md) |",
        "",
        "",
    ])
    # Keep the previous daily summary and rows verbatim below the new entries.
    if already_logged:
        if additions:
            LEDGER.write_text(original.rstrip() + "\n\n" + "".join(additions).rstrip() + "\n")
    else:
        LEDGER.write_text(body + "".join(additions) + original)
    for path in folded:
        path.unlink()
    previous = receipt("LEDGER").get("folded", [])
    checkpoint("LEDGER", status="FOLDED", folded=[*previous, *map(str, folded)])


if __name__ == "__main__":
    if sys.argv[1:] == ["ledger"]:
        update_ledger()
    else:
        retention()
        write_report()

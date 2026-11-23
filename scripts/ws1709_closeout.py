"""Collect scoped resources and write the short practice report and shared ledger."""
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

from ft1578_runtime import ROOT, environment, pin, read, write
from ws1709_panel import FRESH_PLANTS, OPEN_NULL, OPEN_PLANTS, git, publish
from ws1709_run import OUT, WORK, checkpoint

NOTE = ROOT / "notes/SEALED57_20261123.md"
IDEAS = ROOT / "notes/IDEAS.md"
MAP = ROOT / "data/research-map.json"


def loaded(name):
    return read(OUT / f"{name}.json") or {}


def resources():
    timings = {}
    # The immutable English archive is a replay input and its historical CPU
    # is excluded from this run's measured worker use.
    for stage in ("57-fi-full", "stage0_checks", "opened-first-attempt", "opened", "open-null-retry",
                  "generation", "sealed", "report83"):
        raw = read(WORK / "run" / f"ws1709_{stage}.timings.json") or {}
        for tag, entry in raw.items():
            timings[f"{stage}/{tag}"] = entry
    assert all(t["reaped"] for t in timings.values())
    cpu = sum(t["cpu_seconds"] for t in timings.values())
    peak = max((t["peak_rss_bytes"] for t in timings.values()), default=0)
    row = checkpoint("RESOURCES", status="REAPED", children=len(timings),
                     cpu_seconds=cpu, peak_rss_bytes=peak,
                     peak_threads=max((t["peak_sampled_threads"] for t in timings.values()), default=0),
                     timings=timings)
    return row


def retention():
    def files():
        return [p for p in sorted(WORK.rglob("*")) if p.is_file() and p.name != ".gitignore"]

    inventory = files()
    before = sum(p.stat().st_size for p in inventory)
    deleted = []
    if before > 1 << 30:
        for dir_name in ("starts", "tmp"):
            folder = WORK / dir_name
            deleted.extend(pin(p) for p in inventory if p.is_relative_to(folder))
            shutil.rmtree(folder)
    retained = [{**pin(p)} for p in files()]
    return checkpoint("RETENTION", status="RETAINED", before_bytes=before,
                      retained_bytes=sum(p["bytes"] for p in retained), retained=retained,
                      removed_scratch=deleted)


def status_word(status):
    return {
        "CERTIFIED": "Certified", "PROVED_KEYLESS": "Proved keyless",
        "PROVED_ABOVE_BOUND": "No key within six row changes",
        "TIME_CAP": "Capped, unresolved", "NOT_RUN_TIME_LIMIT": "Timed out before launch",
        "ERROR": "Worker error", "MEMORY_CAP": "Memory cap", "RUN_TIME_LIMIT": "Truncated by the run deadline",
        "PROPOSAL_INCOMPLETE": "Proposal incomplete",
    }.get(status, "Unrun" if not status else status.replace("_", " ").capitalize())


def agreement(row):
    if not row:
        return "—"
    return (f'{row["used_rows_right"]}/{row["used_rows_total"]} rows, '
            f'{row["names_right"]}/{row["names_total"]} names')


def summary(report_cpu, retained):
    opened, sealed, report83 = (loaded(name) for name in ("STAGE1", "STAGE3", "STAGE4"))
    grade, decisions = opened.get("grades", {}), loaded("OPENED_DECISIONS").get("cases", {})
    open_certs = [tag for tag in OPEN_PLANTS if grade.get(tag, {}).get("status") == "CERTIFIED"]
    heading = {
        0: "The 57-card practice search produced no independently verified reading.",
        1: f"**Readable {('English' if 'en' in open_certs[0] else 'Finnish')} practice text replayed exactly across all nine messages at 57 cards.**",
        2: "**Readable English and Finnish practice text replayed exactly across all nine messages at 57 cards.**",
    }[len(open_certs)]
    selection = loaded("OPENED_PLANT_SELECTION").get("choices", {})
    en = selection.get(OPEN_PLANTS[0]) or loaded("ENGLISH_REPLAY")
    fi = selection.get(OPEN_PLANTS[1], {})
    results = [
        "# Whole-text practice at 57 cards · Step 1709", "", heading, "",
        "| Opened case | First → selected replay | Selected agreement | Search result | Certificate agreement |",
        "| --- | ---: | --- | --- | --- |",
    ]
    tags = [*OPEN_PLANTS, OPEN_NULL]
    for tag in tags:
        case = decisions.get(tag, {})
        choice = case.get("selection") or selection.get(tag) or (en if tag == OPEN_PLANTS[0] else None)
        denominator = 899 if tag == OPEN_NULL else 1027
        score = f'{choice["first"]:,} → {choice["best"]["hits"]:,}/{denominator:,}' if (
            choice and choice.get("best")) else "—"
        detail = grade.get(tag, {})
        decision = case.get("decision", {})
        result = status_word(decision.get("status"))
        if decision.get("certificate_seconds") is not None:
            result += f' in {decision["certificate_seconds"]:.2f} s'
        if decision.get("engine"):
            result += f' ({decision["engine"]})'
        name = {"57-en-full": "English", "57-fi-full": "Finnish", OPEN_NULL: "English suffix shuffle"}[tag]
        results.append(f'| {name} | {score} | {agreement(detail.get("proposal"))} | {result} '
                       f'| {agreement(detail.get("certificate"))} |')
    results += [
        "", "Row counts cover variable moves exercised before a later emission. Known-key controls "
        "checked both directions and every opening-root mask on the two archived plants. The English "
        "selection re-scored the 16 saved step 1705 starts. The old long job finished at 20:22:43 UTC "
        "with both 57 English and 83 Finnish at their 108,000-second caps. "
        "[Opened decisions](../results/sealed57_1709_20261123/OPENED_DECISIONS.json) · "
        "[Long-job caps](../results/sealed57_1709_20261123/longjob1578/EXCERPT.json)",
        "",
        "The first solver launch stopped at an unset reset-name variable in the adapter. "
        "The corrected launch used the same proposals and the original stage deadline. "
        "The shuffle fallback also hit an empty-route error after establishing an impossible "
        "emission. The corrected replay kept the remaining search budget. "
        "[Retry receipt](../results/sealed57_1709_20261123/STAGE1_ADAPTER_RETRY.json)",
    ]
    if sealed.get("grades"):
        results += ["", "## Fresh sealed panel", "",
                    "| Case | First → selected replay | Selected agreement | Plant grade | Shuffle |",
                    "| --- | ---: | --- | --- | --- |"]
        seal_rows = loaded("SEALED_DECISIONS").get("cases", {})
        for tag in FRESH_PLANTS:
            detail = sealed["grades"][tag]
            decision = seal_rows[tag]["decision"]
            pick = seal_rows[tag]["selection"]
            score = f'{pick["first"]:,} → {pick["best"]["hits"]:,}/1,027' if pick and pick.get("best") else "—"
            letters = f'{detail["correct"]:,}/1,027 in {detail["certificate_seconds"]:.2f} s' if (
                "correct" in detail) else status_word(decision.get("status"))
            shuffle = status_word(sealed["grades"][tag + "-shuffle"]["status"])
            results.append(f'| {tag.upper()} | {score} | {agreement(detail.get("proposal"))} '
                           f'| {letters} | {shuffle} |')
        results += ["", f'**{sealed["certificates"]}/4 independently verified legal replays.** '
                    "All 1,027 letters were supplied on each plant. The shuffled copies retained 899 "
                    "letters, protected positions and each message’s card counts. Input and decision "
                    "commitments were pushed before solving and grading, respectively. "
                    "[Sealed results](../results/sealed57_1709_20261123/STAGE3.json)"]
        results += ["", "The four public source books were screened against the earlier practice receipts. "
                    "[Three Men in a Boat](https://www.gutenberg.org/ebooks/308) · "
                    "[The Warden](https://www.gutenberg.org/ebooks/619) · "
                    "[Laulu tulipunaisesta kukasta](https://www.gutenberg.org/ebooks/12780) · "
                    "[Vaaralla](https://www.gutenberg.org/ebooks/11879)"]
    elif sealed.get("status") == "PACKETS_ONLY_TIME_LIMIT":
        results += ["", "The sealed input hashes were pushed. The remaining awake budget fell below "
                    "100 minutes, so the four plants and four shuffles stayed sealed for a future run. "
                    "[Input commitments](../results/sealed57_1709_20261123/SEALED_INPUTS.json)"]
    else:
        reason = "The opened gate did not pass." if opened.get("status") != "PASS" else (
            "The sealed phase stopped before grading. Its latest checkpoint records the reason.")
        results += ["", reason]

    ladder = report83.get("cases", {})
    if ladder:
        pairs = []
        for tag, row in ladder.items():
            if row.get("best"):
                pairs.append(f'{tag[3:5].upper()} {row["first"]:,} → {row["best"]["hits"]:,}/1,027')
            else:
                pairs.append(f'{tag[3:5].upper()} {status_word(row.get("status")).lower()}')
        results += ["", "The 83-card report measured " + " and ".join(pairs) + " using proposal replay alone. "
                    "[83-card replay](../results/sealed57_1709_20261123/STAGE4.json)"]
    elif report83.get("status") == "NOT_RUN_TIME_LIMIT":
        results += ["", "The 83-card report stayed closed because fewer than 30 minutes remained."]

    next_task = (
        "Run the frozen 57-card solver on the four retained sealed practice cases and their shuffles."
        if sealed.get("status") == "PACKETS_ONLY_TIME_LIMIT"
        else "Apply the frozen 16-start search and exact row repair to the 83-card Finnish whole-text practice case."
        if sealed.get("status") == "PASS"
        else "Finish the frozen 57-card practice panel and resolve its unfinished shuffle searches."
        if sealed.get("status") == "INCOMPLETE"
        else "Use contradiction cores to repair the selected 57-card English practice guess with a full fallback budget."
        if OPEN_PLANTS[0] not in open_certs
        else "Measure which 57-card proposal errors survived the sealed panel and test targeted row repair."
    )
    results += ["", f'The run started at 21:26 UTC. Its {report_cpu["children"]} reaped children used '
                f'{report_cpu["cpu_seconds"]:,.2f} CPU seconds and peaked at '
                f'{report_cpu["peak_rss_bytes"]/(1<<30):.2f} GiB per child. '
                f'Task-owned ignored storage holds {retained["retained_bytes"]/(1<<20):.2f} MiB, '
                'including selected proposals, witnesses and any sealed packets. The experiment used '
                'synthetic practice text and earned no Eye recovery-gate credit. '
                '[Resources](../results/sealed57_1709_20261123/RESOURCES.json) · '
                '[Retained files](../results/sealed57_1709_20261123/RETENTION.json)',
                "", "NEXT: " + next_task, ""]
    NOTE.write_text("\n".join(results))

    line1 = "Sixteen starting guesses improved how well the archived English and Finnish practice keys matched the encrypted messages."
    line2 = {0: "The search found no verified reading at fifty-seven cards.",
             1: "One practice key reproduced all nine encrypted messages and verified readable text.",
             2: "The search verified readable English and Finnish practice text by reproducing all nine encrypted messages for each."}[len(open_certs)]
    null = grade.get(OPEN_NULL, {}).get("status")
    line3 = {"PROVED_KEYLESS": "The shuffled English copy was proved impossible under the puzzle rules.",
             "CERTIFIED": "The shuffled English copy also yielded a key, so the comparison failed.",
             "TIME_CAP": "The shuffled English copy ran out of time without yielding a key.",
             "PROVED_ABOVE_BOUND": "The shuffled English copy had no key within six changes to its starting guess."}.get(
        null, "The shuffled English copy had no complete outcome.")
    line4 = (f'The fresh panel verified {sealed["certificates"]} of four practice puzzles, with separate checks on the shuffled copies.'
             if sealed.get("grades") else "The fresh practice panel remained unopened.")
    line5 = "The next step is to " + next_task[0].lower() + next_task[1:]
    daily = "\n".join((line1, line2, line3, line4, line5))
    en_best = en.get("best", {}).get("hits")
    fi_best = fi.get("best", {}).get("hits")
    takeaway = f'English {en_best}/1,027 and Finnish {fi_best}/1,027 after selection. '
    takeaway += f'{len(open_certs)}/2 opened certificates. '
    takeaway += f'English shuffle {status_word(null).lower()}.'
    sealed_stats = (f'{sealed["certificates"]}/4 exact and {sealed["controls"]}.'
                    if "certificates" in sealed else status_word(sealed.get("status")) + ".")
    return daily, takeaway, sealed_stats, line4, next_task


def update_ledgers(daily, takeaway, sealed_stats, line4, _next_task):
    text = IDEAS.read_text()
    marker = "## Daily summary — November 23, 2026 UTC, step 1709"
    if text.startswith(marker):
        raise ValueError("Step 1709 is already in the shared ledger")
    fold = []
    for path in sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md")):
        contents = path.read_text()
        digest = sha256(contents.encode()).hexdigest()
        fixed = re.sub(r"(?<=\]\()\.\./", "", contents)
        fold.append(f'<!-- FOLDED1709 {path.relative_to(ROOT)} {digest} -->\n{fixed.strip()}\n')
        path.unlink()
    rows = [
        marker, "", daily, "", "## Step 1709 · SEALED57", "",
        "| Tier 1 ID | Hypothesis and test | Result |", "| --- | --- | --- |",
        "| 1709-SEALED57-OPEN | Select by physical replay among 16 starts, then attempt exact whole-text repair under the archived rules. | " + takeaway + " |",
        "| 1709-SEALED57-PANEL | Freeze the workflow and check fresh supplied-text cases and matched suffix shuffles. | " + sealed_stats + " |",
        "", "[Report](SEALED57_20261123.md)", "",
    ]
    IDEAS.write_text("\n".join(rows) + "\n" + "\n".join(fold) + "\n" + text)
    ledger = read(MAP)
    node = next(item for item in ledger["nodes"] if item["id"] == "fg1412-sealed-seven-sixteenths")
    node["observed"] += " Step 1709 SEALED57. " + takeaway + " " + line4
    node["evidence"].append(dict(label="Step 1709 57-card whole-text practice",
                                 path="notes/SEALED57_20261123.md"))
    raw = json.dumps(ledger, ensure_ascii=False, indent=2) + "\n"
    MAP.write_text(raw)


def main():
    environment(WORK / "tmp")
    git("pull", "--rebase", "origin", "main")
    report_cpu, retained = resources(), retention()
    summary_values = summary(report_cpu, retained)
    update_ledgers(*summary_values)
    subprocess.run([sys.executable, "-B", "scripts/build_research_map.py"], cwd=ROOT, check=True)
    subprocess.run(["node", "tests/test_research_map.cjs"], cwd=ROOT, check=True)
    checkpoint("CLOSEOUT", status="READY_TO_PUSH", next_task=summary_values[-1])
    publish([OUT, NOTE, IDEAS, MAP, ROOT / "research-map.html", ROOT / "notes/pending",
             WORK / ".gitignore", *sorted((ROOT / "scripts").glob("ws1709_*.py"))],
            "Report the 57-card whole-text practice panel")


if __name__ == "__main__":
    main()

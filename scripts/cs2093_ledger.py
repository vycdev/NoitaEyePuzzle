"""Fold pending lane entries and install the step 2093 ledger and map rows."""

import json
import re
import subprocess

from cs2093_run import OUT, ROOT, pin, read, utc, write

LEDGER = ROOT / "notes/IDEAS.md"
MAP = ROOT / "data/research-map.json"
MARKER = "<!-- Step 2093 daily entry -->"
END = "<!-- End step 2093 daily entry -->"
NODE = "cribshortlist-2093-two-tier"
REPORT = "CRIBSHORTLIST_20261129.md"
RESULTS = OUT.relative_to(ROOT)


def fold(ledger):
    receipt = OUT / "LEDGER_FOLD.json"
    previous = read(receipt) or {"folded": []}
    files = sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md"))
    for path in files:
        item = pin(path)
        body = path.read_text().strip().replace("(../../results/", "(../results/").replace("(../notes/", "(")
        body = re.sub(r"\(\.\./([^/()]+\.md)(?=[)#])", r"(\1", body)
        if item["sha256"] not in ledger:
            ledger += f"\n\n<!-- Folded in step 2093 · {item['path']} · {item['sha256']} -->\n\n{body}\n"
        if item not in previous["folded"]:
            previous["folded"].append(item)
    origin_tree = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", "origin/main", "--", "notes/pending"],
        cwd=ROOT, text=True, timeout=20).splitlines()
    origin_commit = subprocess.check_output(["git", "rev-parse", "origin/main"], cwd=ROOT,
                                            text=True, timeout=20).strip()
    requested = [f"notes/pending/step{step}_IDEAS_ROWS.md" for step in (2091, 2092)]
    updates = dict(origin_commit=origin_commit, pending_on_origin=origin_tree,
                   requested_absent_on_origin=[name for name in requested if name not in origin_tree])
    if any(previous.get(k) != v for k, v in updates.items()):
        write(receipt, {**previous, **updates, "utc": utc()})
    return ledger, files


def install():
    tracked = read(OUT / "TRACKED_ROW.json")
    public = read(OUT / "CLOSEOUT.json")
    ledger = LEDGER.read_text()
    if MARKER in ledger:
        before, after = ledger.split(MARKER, 1)
        ledger = before + after.split(END, 1)[1].lstrip("\n")
    ledger, folded = fold(ledger)
    assert len(public["daily"]) == 5
    daily = "\n".join(public["daily"])
    observed = tracked["result"]
    table = f"""{MARKER}

## Daily summary on November 29, 2026 UTC for step 2093

{daily}

| Step / tier | Hypothesis | Test | Result |
| --- | --- | --- | --- |
| 2093 / 1 | A short rejection pass leaves few enough opening guesses for the full reader. | Count neighbours in 8,240 recorded guesses, then give surviving practice openings the 2020 read budget. | **{public["ledger_status"]}.** {observed} [Report]({REPORT}) |

| Date | Step | Solver | Supplied | Cells per body | Result | Budget |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-29 | 2093 | js2005-v1 two-tier | No key components or letter names | 30 | {observed} | {tracked["budget"]} [Tracked row](../{RESULTS}/TRACKED_ROW.json) |

{END}

"""
    LEDGER.write_text(table + ledger)
    for path in folded:
        path.unlink()

    content = MAP.read_text()
    record = dict(
        id=NODE, parent="cribdrag-2089-short-refutation", kind="test", status="inconclusive",
        title="Two-tier shortlist for Separator opening guesses",
        entryCondition="Eight opened practice sheets with 30 opening equality cells and no key components or letter names.",
        rule="Send 30-second filter survivors to the exact width-16 reader for 1,800 CPU seconds. "
             "Advance to P28 only with at most eight projected 90th-percentile survivors, at least five "
             "true reads in six sheets and successful wrong-crib and shuffle controls.",
        observed=observed, description="Tier 1 step 2093 on November 29, 2026.",
        limits="The price projection assumes step 2089's filter behaviour transfers to both banks. "
               "The practice sheets span move sizes 8–16. All original puzzle inputs stayed closed.",
        next=public["next"], revisitWhen="A fresh width-matched comparison measures true-opening recovery.",
        evidence=[
            dict(label="Step 2093 report", path=f"notes/{REPORT}"),
            dict(label="Bank-neighbour census", path=f"{RESULTS}/STAGE1.json"),
            dict(label="Full-budget practice pilot", path=f"{RESULTS}/STAGE2.json"),
        ],
    )
    if NODE in content:
        assert record in json.loads(content)["nodes"]
    else:
        cut = content.rfind("\n  ]")
        assert cut > 0 and json.loads(content)["nodes"]
        rendered = "\n".join("    " + line for line in json.dumps(record, ensure_ascii=False, indent=2).splitlines())
        MAP.write_text(content[:cut] + ",\n" + rendered + content[cut:])


if __name__ == "__main__":
    install()

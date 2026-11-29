"""Write the lane 1 daily rows and fold pending handoffs into the ledger."""
import json
import re
import subprocess

from ft1578_runtime import ROOT, pin, read, utc, write
from sf2097_run import OUT

NOTE = "SIZEFREECRIB_20261129.md"
LEDGER = ROOT / "notes/IDEAS.md"
MAP = ROOT / "data/research-map.json"
BEGIN = "<!-- Step 2097 daily entry -->"
END = "<!-- End step 2097 daily entry -->"
NODE = "sizefreecrib-2097-portfolio"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True, timeout=30).strip()


def fold(text):
    path = OUT / "LEDGER_FOLD.json"
    prior = read(path) or {"folded": []}
    folded = {row["sha256"]: row for row in prior["folded"]}
    pending = sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md"))
    for item in pending:
        desc = pin(item)
        digest = desc["sha256"]
        body = item.read_text().strip().replace("(../../results/", "(../results/").replace("(../notes/", "(")
        body = re.sub(r"\(\.\./([^/()]+\.md)(?=[)#])", r"(\1", body)
        if digest not in text:
            text += f"\n\n<!-- Folded in step 2097 · {desc['path']} · {digest} -->\n\n{body}\n"
        folded[digest] = desc
    on_origin = git("ls-tree", "-r", "--name-only", "origin/main", "--", "notes/pending").splitlines()
    earlier = [f"notes/pending/step{step}_IDEAS_ROWS.md" for step in (2095, 2096)]
    write(path, dict(utc=utc(), origin_commit=git("rev-parse", "origin/main"), pending_on_origin=on_origin,
                     requested_absent_on_origin=[name for name in earlier if name not in on_origin],
                     folded=list(folded.values())))
    return text, pending


def install():
    tracked = read(OUT / "TRACKED_ROW.json")
    public = read(OUT / "CLOSEOUT.json")
    text = LEDGER.read_text()
    if BEGIN in text:
        prior, written = text.split(BEGIN, 1)
        text = prior + written.split(END, 1)[1].lstrip("\n")
    text, folded = fold(text)
    lines = public["daily"]
    assert len(lines) == 5 and all(line.endswith(".") for line in lines)
    daily = "\n".join(lines)
    results = OUT.relative_to(ROOT)
    observed = tracked["result"]
    entry = f"""{BEGIN}

## Daily summary on November 29, 2026 UTC for step 2097

{daily}

| Step / tier | Hypothesis | Test | Result |
| --- | --- | --- | --- |
| 2097 / 1 | A 30-cell Separator crib can be read with the move size withheld across 8–16 cards. | Check the true-size reader first, then profile wrong sizes and test a bounded portfolio if the baseline qualifies. | **{public["ledger_status"]}.** {observed} [Report]({NOTE}) |

| Date | Step | Reader | Setting | Cells per body | Result | Budget |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-29 | 2097 | {tracked["reader"]} | Move size withheld, 8–16 cards | 30 | {observed} | {tracked["budget"]} [Tracked row](../{results}/TRACKED_ROW.json) |

{END}

"""
    LEDGER.write_text(entry + text)
    for item in folded:
        item.unlink()
    record = dict(
        id=NODE, parent="cribshortlist-2093-two-tier", kind="test", status="inconclusive",
        title="Thirty-cell Separator reader with move size withheld",
        entryCondition="Synthetic nine-body sheets with true 30-cell equality cribs and move sizes 8–16.",
        rule="Advance to the 30-second size screen only if a true-size baseline reads at least one sheet. "
             "Require three reads on four development sheets at 98% with exact replay "
             "and clean controls before sealing P31.",
        observed=observed, description="Tier 1 step 2097 on November 29, 2026.",
        limits=public["limits"], next=public["next"], revisitWhen=public["revisit"],
        evidence=[
            dict(label="Step 2097 report", path=f"notes/{NOTE}"),
            dict(label="True-size baseline", path=f"{results}/BASELINE.json"),
            dict(label="Wrong-size screen", path=f"{results}/STAGE1.json"),
            dict(label="Portfolio", path=f"{results}/STAGE2.json"),
        ],
    )
    content = MAP.read_text()
    if NODE in {node["id"] for node in json.loads(content)["nodes"]}:
        assert record in json.loads(content)["nodes"]
    else:
        stop = content.rfind("\n  ]")
        rendered = "\n".join("    " + line for line in json.dumps(record, ensure_ascii=False, indent=2).splitlines())
        MAP.write_text(content[:stop] + ",\n" + rendered + content[stop:])


if __name__ == "__main__":
    install()

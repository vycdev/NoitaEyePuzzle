"""Fold lane handoffs and publish the compact step 2100 ledger rows."""
from argparse import ArgumentParser
import json
import re

from cg2100_runtime import OUT, checkpoint, git
from ft1578_runtime import ROOT, pin, read, utc, write

LEDGER = ROOT / "notes/IDEAS.md"
RESEARCH_MAP = ROOT / "data/research-map.json"
REPORT = "CRIBGATE_20261129.md"
RESULTS = OUT.relative_to(ROOT)
MARKER = "<!-- Step 2100 daily entry -->"
END = "<!-- End step 2100 daily entry -->"
NODE = "cribgate-2100-p31"


def fold():
    receipt = OUT / "LEDGER_FOLD.json"
    previous = read(receipt) or {"folded": []}
    ledger = LEDGER.read_text()
    items = sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md"))
    on_origin = git("ls-tree", "-r", "--name-only", "origin/main", "--", "notes/pending").decode().splitlines()
    for path in items:
        item = pin(path)
        body = path.read_text().strip().replace("(../../results/", "(../results/").replace("(../notes/", "(")
        body = re.sub(r"\(\.\./([^/()]+\.md)(?=[)#])", r"(\1", body)
        if item["sha256"] not in ledger:
            ledger += f"\n\n<!-- Folded in step 2100 · {item['path']} · {item['sha256']} -->\n\n{body}\n"
        if item not in previous["folded"]:
            previous["folded"].append(item)
    if items:
        LEDGER.write_text(ledger)
        for item in items:
            item.unlink()
    requested = [f"notes/pending/step{step}_IDEAS_ROWS.md" for step in (2097, 2098, 2099)]
    records = dict(origin_revision=git("rev-parse", "origin/main").decode().strip(), pending_on_origin=on_origin,
                   requested_absent=[item for item in requested if item not in on_origin])
    if any(previous.get(k) != v for k, v in records.items()):
        write(receipt, {**previous, **records, "utc": utc()})


def install():
    fold()
    tracked = read(OUT / "TRACKED_ROW.json")
    close = read(OUT / "CLOSEOUT.json")
    ledger = LEDGER.read_text()
    if MARKER in ledger:
        before, after = ledger.split(MARKER, 1)
        ledger = before + after.split(END, 1)[1].lstrip("\n")
    assert len(close["daily"]) == 5 and all(line.endswith(".") for line in close["daily"])
    story = "\n".join(close["daily"])
    observed = tracked["result"]
    table = f"""{MARKER}

## Daily summary on November 29, 2026 UTC for step 2100

{story}

| Step / tier | Hypothesis | Test | Result |
| --- | --- | --- | --- |
| 2100 / 1 | A 30-cell Separator opening identifies the full text even with the move size withheld. | Run the unchanged 2097 portfolio on four sealed synthetic sheets and three equally budgeted controls. | **{close['ledger_status']}.** {observed} [Report]({REPORT}) |

| Date | Step | Reader | Setting | Cells per body | Result | Budget |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-29 | 2100 | {tracked['reader']} | Move size withheld, 8–16 cards | 30 | {observed} | {tracked['budget']} [Tracked row](../{RESULTS}/TRACKED_ROW.json) |

{END}

"""
    LEDGER.write_text(table + ledger)
    evidence = [dict(label="Step 2100 report", path=f"notes/{REPORT}")]
    for label, filename in (("Archived replay", "D2_REPLAY.json"), ("Frozen P31 protocol", "P31_FREEZE.json"),
                            ("Gate verdict", "STAGE2.json"), ("Projected Eye screen cost", "EYE_PLAN_COST.json")):
        if (OUT / filename).exists():
            evidence.append(dict(label=label, path=f"{RESULTS}/{filename}"))
    node = dict(id=NODE, parent="sizefreecrib-2097-portfolio", kind="test",
                status=close["map_status"], title="Sealed P31 30-cell opening recovery gate",
                entryCondition="Four fresh synthetic nine-body sheets, a 30-cell crib and move support withheld across 8–16.",
                rule="Recover at least 98% on three of four sheets, certify every residual and replay all nine bodies. "
                     "Require all three controls to prove keyless across the size range.",
                observed=observed, description="Tier 1 step 2100 with a frozen, sealed synthetic recovery gate.",
                limits=close["limits"], next=close["next"], revisitWhen=close["revisit"], evidence=evidence)
    content = RESEARCH_MAP.read_text()
    current = {entry["id"]: entry for entry in json.loads(content)["nodes"]}
    if NODE in current:
        assert current[NODE] == node
    else:
        cut = content.rfind("\n  ]")
        assert cut > 0
        rendered = "\n".join("    " + line for line in json.dumps(node, ensure_ascii=False, indent=2).splitlines())
        RESEARCH_MAP.write_text(content[:cut] + ",\n" + rendered + content[cut:])
    checkpoint("LEDGER", status="UPDATED", pending_fold=pin(OUT / "LEDGER_FOLD.json"))


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("fold", "install"))
    globals()[parser.parse_args().stage]()


if __name__ == "__main__":
    main()

"""Fold the shared lane-1 handoffs without opening any lane's generated data."""

from pathlib import Path
import re
import subprocess

from ft1578_runtime import ROOT, pin, read, write

OUT = ROOT / "results/holecost_2054_20261129"
IDEAS = ROOT / "notes/IDEAS.md"
FACTS = ROOT / "notes/EYE_FACTS.md"


def fold():
    ledger = IDEAS.read_text()
    facts = FACTS.read_text()
    receipt = read(OUT / "LEDGER.json") or {"folded": [], "facts": []}
    files = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", "origin/main", "notes/pending"],
        cwd=ROOT, text=True,
    ).splitlines()
    handoffs = []
    for path in sorted(set(files) | {str(p.relative_to(ROOT)) for p in
                                    (ROOT / "notes/pending").glob("*_IDEAS_ROWS.md")}):
        file = ROOT / path
        if not path.endswith("_IDEAS_ROWS.md") or not file.is_file():
            continue
        item = pin(file)
        if not any(item["sha256"] == old["sha256"] for old in receipt["folded"]):
            receipt["folded"].append(item)
        body = re.sub(r"\]\(\.\./", "](", file.read_text().strip())
        marker = f'<!-- Folded in step 2054 · {path} · {item["sha256"]} -->'
        if marker not in ledger:
            handoffs.append(f"{marker}\n\n{body}")
        file.unlink()
    if handoffs:
        ledger = ledger.rstrip() + "\n\n" + "\n\n".join(handoffs) + "\n"
        IDEAS.write_text(ledger)

    def add_fact(title, body):
        nonlocal facts
        number = max(map(int, re.findall(r"^(\d+)\. \*\*", facts, re.M))) + 1
        facts = facts.rstrip() + f"\n\n{number}. **{title}** {body}\n"
        receipt["facts"].append(number)

    if "orderscan_2049/" not in facts and "orderscan_2049_20261128/" not in facts:
        proposed = re.search(r"^\*\*ORDERSCAN step 2049 \(EXPLORATORY\)\.\*\* (.+)$", ledger, re.M)
        assert proposed, "Missing the already-folded step 2049 proposal"
        add_fact("ORDERSCAN step 2049 (EXPLORATORY).", proposed[1])
    if "Step 2052" in ledger and "ORDERCAL step 2052" not in facts:
        proposal = re.search(r"^\*\*ORDERCAL step 2052[^\n*]*\*\* (.+)$", ledger, re.M)
        if proposal:
            title = re.search(r"^\*\*(ORDERCAL step 2052[^\n*]*)\*\*", ledger, re.M)[1]
            handoff = ledger[ledger.rfind("# Step 2052"):].split("NEXT:", 1)[0]
            if not re.search(r"\bGate C passed\b", handoff, re.I):
                title = title.rstrip(".") + " (EXPLORATORY)."
            add_fact(title, proposal[1])
    FACTS.write_text(facts)
    receipt.update(origin_head=subprocess.check_output(["git", "rev-parse", "origin/main"],
                                                        cwd=ROOT, text=True).strip(),
                   duplicate_check={
                       "searched": ["notes/IDEAS.md", "data/research-map.json", "research-map.html"],
                       "outcome": "No exact repeat of the 2050 reader with supplied move and space "
                                  "or a blind 9–15 hole rung",
                       "closest": ["2050 supplied 67 or 75 reset slots with move withheld",
                                   "1956 supplied the full reader bank as well as the move, "
                                   "to a different full-deck solver",
                                   "2043, 2046 and 2053 used different starting-deck searches"],
                   })
    write(OUT / "LEDGER.json", receipt)


if __name__ == "__main__":
    fold()

"""Preserve compact W6 evidence and fold the lane's shared ledger handoffs."""

import re
import shutil
import sys

from ra1818_run import DEVELOPMENT, NULL, OUT, ROOT, WORK, checkpoint, setup
from ft1578_runtime import pin, read, write

LEDGER = ROOT / "notes/IDEAS.md"
MARKER = "<!-- END_RESETANCHOR_1818 -->"


def fold_pending():
    body = LEDGER.read_text()
    pending = sorted((LEDGER.parent / "pending").glob("*_IDEAS_ROWS.md"))
    blocks = []
    for path in pending:
        spec = pin(path)
        if spec["sha256"] in body:
            continue
        raw = path.read_text().strip()
        fixed = raw.replace("(../../results/", "(../results/").replace("(../notes/", "(")
        fixed = re.sub(r"\(\.\./([^/()]+\.md)(?=[)#])", r"(\1", fixed)
        blocks.append(f"\n\n<!-- FOLDED1818 {spec['path']} {spec['sha256']} -->\n\n{fixed}\n")
    if blocks:
        assert body.count(MARKER) == 1
        LEDGER.write_text(body.replace(MARKER, MARKER + "".join(blocks), 1))
    for path in pending:
        path.unlink()
    return len(pending)


def retain():
    verdict = read(OUT / "STAGE1.json")
    sealed = read(OUT / "STAGE1_SEAL.json")["decisions"]
    assert verdict is not None
    menus = {}
    preserved = []
    for tag in (*DEVELOPMENT, NULL):
        path = WORK / "decisions" / (tag + ".json")
        row = read(path)
        if row is None:
            continue
        menus[tag] = {k: row[k] for k in ("status", "menus", "forced", "observations") if k in row}
        if "key" in row:
            preserved.append(pin(path))
    write(OUT / "MENUS.json", menus)
    timings = read(OUT / "STAGE1_TIMINGS.json")
    errors = {}
    for tag, run in timings.items():
        if run["status"] in {"ERROR", "MEMORY_CAP"}:
            log = ROOT / run["log"]["path"]
            errors[tag] = log.read_text()[-5000:]
    if errors:
        write(OUT / "ERROR_LOGS.json", errors)
    keep = [pin(p) for p in sorted((WORK / "inputs").glob("*.json"))] + preserved
    keep_paths = {k["path"] for k in keep}
    cleaned = 0
    for name in ("tmp", "logs", "decisions"):
        folder = WORK / name
        for path in folder.iterdir():
            if str(path.relative_to(ROOT)) in keep_paths:
                continue
            if path.is_dir() and not path.is_symlink():
                cleaned += sum(p.stat().st_size for p in path.rglob("*") if p.is_file())
                shutil.rmtree(path)
            else:
                cleaned += path.stat().st_size
                path.unlink()
    checkpoint("RETENTION", status="COMPACTED", local_replay_inputs=keep,
               local_bytes=sum(k["bytes"] for k in keep), removed_bytes=cleaned,
               archived_decision_hashes={tag: spec["sha256"] for tag, spec in sealed.items()},
               archived_menu_receipt="MENUS.json",
               reason="Input-only exports preserve the exact supplied-reset cases for reproduction. "
                      "Candidates and controls are in tracked receipts. Deleted transient paths "
                      "in timing and seal receipts are historical digests.",
               regenerate="python -B scripts/ra1818_run.py preflight <current-UTC-ISO> and "
                          "python -B scripts/ra1818_run.py opened, in an isolated replay checkout "
                          "with a fresh step receipt directory and the pinned practice inputs.")


if __name__ == "__main__":
    setup()
    if sys.argv[1] == "fold":
        print(f"Folded or verified {fold_pending()} pending files")
    elif sys.argv[1] == "retain":
        retain()
    else:
        raise ValueError(sys.argv[1])

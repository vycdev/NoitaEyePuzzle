"""Record task-owned retention and merge the lane ledger rows."""

import json
from pathlib import Path
import sys

from se1731_panel import git
from sf1934_run import OUT, ROOT, WORK, checkpoint, pin, read, receipt

NOTE = ROOT / "notes/SEALFF600_20261127.md"
IDEAS = ROOT / "notes/IDEAS.md"
PENDING = ROOT / "notes/pending"
MAP = ROOT / "data/research-map.json"


def retention():
    if receipt("RETENTION").exists():
        return read(receipt("RETENTION"))
    files = [path for path in WORK.rglob("*") if path.is_file()]
    before = sum(path.stat().st_size for path in files)
    removed = []
    if before > 1 << 30:
        candidates = [path for path in files
                      if (path.parent == WORK / "solve" and ".start" in path.name)
                      or path.name.startswith("ff1926_set_row") or path.is_relative_to(WORK / "tmp")]
        for path in sorted(candidates, key=lambda path: path.stat().st_size, reverse=True):
            removed.append(pin(path))
            path.unlink()
    remaining_files = [path for path in files if path.exists()]
    kept = {}
    for path in remaining_files:
        relative = path.relative_to(WORK)
        label = relative.parts[0]
        kept[label] = kept.get(label, 0) + path.stat().st_size
    return checkpoint(
        "RETENTION", "RECORDED", task_bytes_before=before, kept_bytes=sum(kept.values()),
        kept_bytes_by_directory=kept, removed_bytes=sum(item["bytes"] for item in removed),
        removed=removed,
        scope="Packets, masks, vaults, frozen assets, decisions and replay keys retained for audit.",
        regeneration="Use sf1934_run.py intake and sf1934_panel.py with the pinned assets. "
                     "The retained evaluator files give the exact draw and shuffle seeds."
    )


def current_readout():
    archive = read(receipt("ARCHIVE_REPLAY")) or {}
    start = read(receipt("START"))
    stages = {name: read(receipt(name)) for name in (
        "STAGE0_REPLAY", "STAGE0", "STAGE1", "STAGE2", "STAGE3", "LIFT",
        "REHEARSAL_STOP", "SEALED_STOP", "GRADE_STOP")}
    decisions = {path.stem.removeprefix("DECISION_"): read(path)
                 for path in sorted(OUT.glob("DECISION_*.json"))
                 if not path.stem.endswith("_START")}
    menus = {path.stem.removeprefix("MENU_"): read(path)
             for path in sorted(OUT.glob("MENU_*.json"))}
    phase_cpu = {
        "archived_solver": sum(row["decision"]["solver_cpu_seconds"]
                               for row in archive.get("results", {}).values()),
        "rehearsal_solver": sum(row["solver_cpu_seconds"] for case, row in decisions.items()
                                if case.startswith("R")),
        "sealed_solver": sum(row["solver_cpu_seconds"] for case, row in decisions.items()
                             if case.startswith("S")),
        "proposer": sum(row["proposal_cpu_seconds"] for row in menus.values()),
        "root": sum(row["root_cpu_seconds"] for row in menus.values()),
    }
    return dict(archive=archive, utc_start=start["utc"], stages=stages, decisions=decisions,
                menus=menus, charged_cpu_seconds={k: round(v, 3) for k, v in phase_cpu.items()})


def fold_pending():
    idea_text = IDEAS.read_text()
    folded = []
    inserted = []
    for path in sorted(PENDING.glob("*_IDEAS_ROWS.md")):
        spec = pin(path)
        marker = f"<!-- Folded in step 1934 · {spec['path']} · {spec['sha256']} -->"
        if marker not in idea_text:
            inserted.append(marker + "\n\n" + path.read_text().strip() + "\n\n")
        folded.append(spec)
        path.unlink()
    if inserted:
        marker = "<!-- END_SEALFF600_1934 -->\n\n"
        position = idea_text.index(marker) + len(marker)
        IDEAS.write_text(idea_text[:position] + "".join(inserted) + idea_text[position:])
    prior = read(receipt("LEDGER_FOLD")) or {}
    files = list({spec["path"]: spec for spec in prior.get("folded", []) + folded}.values())
    return checkpoint("LEDGER_FOLD", "FOLDED", folded=files,
                      origin_revision=git("rev-parse", "origin/main").stdout.decode().strip(),
                      requested={str(step): any(Path(p["path"]).name == f"step{step}_IDEAS_ROWS.md"
                                                for p in files) for step in (1930, 1933)})


def update_map(observed, next_task):
    data = json.loads(MAP.read_text())
    node = dict(
        id="sealed-finnish-w4-600-1934", parent="tc-k0-unpowered-1234", kind="test", status="calibration",
        title="Frozen Finnish W4 readers at 600 known letters",
        entryCondition="Verify both readers on the opened FB-600 packet, then test two fresh rehearsal decks and a matched shuffle.",
        rule="Use the frontier-first reader with up to 1000 CPU seconds, then arm A only after a scoped keyless proof, within 1500 solver CPU seconds total. Require exact re-encryption, a certified text with at least 98% agreement, and a 3 of 4 sealed pass with four keyless shuffles and zero wrong keys.",
        observed=observed,
        description="Tests whether the known-letter benchmark moves from 720 to 600 on fresh sealed Finnish W4 practice decks.",
        limits="Synthetic calibration with supplied letter-reading sites and copied-letter constraints. Zero Eye-input or owner recovery-gate credit.",
        next=next_task,
        evidence=[dict(label="Step 1934 report", path=str(NOTE.relative_to(ROOT))),
                  dict(label="Tracked result", path=str(receipt("TRACKED_ROW").relative_to(ROOT)))],
    )
    data["nodes"] = [row for row in data["nodes"] if row["id"] != node["id"]] + [node]
    MAP.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "retention":
        retention()
    elif action == "fold":
        fold_pending()
    elif action == "stats":
        print(json.dumps(current_readout()["charged_cpu_seconds"], indent=2))
    elif action == "map":
        update_map(*args)
    else:
        raise ValueError(action)

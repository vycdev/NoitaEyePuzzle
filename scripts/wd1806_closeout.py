"""Summarize guarded runs and retain compact, regenerable receipts."""

import re
import sys

from wd1806_data import DEVELOPMENT, OUT, ROOT, WORK, checkpoint, pin, read, setup, write
from wd1806_run import assess_legacy, job_path


def stage1():
    oracle_timing = read(OUT / "ORACLE_TIMINGS.json")
    legacy_timing = read(OUT / "LEGACY_TIMINGS.json")
    cases = {}
    for tag in DEVELOPMENT:
        oracle = read(job_path(tag, "oracle-crosscheck")) or read(job_path(tag, "oracle"))
        joint = read(job_path(tag, "known-reset")) or {}
        timing = oracle_timing[f"{tag}/known-reset"]
        latest = joint.get("best") or {}
        cases[tag] = dict(
            exact_projection=oracle,
            known_reset_only=dict(
                solver_status=joint.get("status"), worker_status=timing["status"],
                certified=joint.get("status") == "CERTIFIED",
                cpu_seconds=timing["cpu_seconds"], depth_attempted=joint.get("depth"),
                deepest_solved=latest.get("depth"), physical_hits=latest.get("raw_hits"),
                fixed_moves_best_name_assignment_hits=latest.get("best_reset_hits"),
                root_support_clauses=joint.get("root_support_clauses"),
                worker=timing),
            frozen_proposal=assess_legacy(tag),
        )
        for follow in ("old-root",):
            if timing := legacy_timing.get(f"{tag}/{follow}"):
                cases[tag]["frozen_proposal"][follow] = timing
        if tag.startswith("dev-"):
            starts = [result for name, result in legacy_timing.items()
                      if name.startswith(f"{tag}/old-start")]
            cases[tag]["frozen_proposal"]["attempted_starts"] = len(starts)
            cases[tag]["frozen_proposal"]["cpu_seconds"] = sum(run["cpu_seconds"] for run in starts)
    certified = sum(c["known_reset_only"]["certified"] for c in cases.values())
    checkpoint("STAGE1", status="PASS" if certified >= 2 else "GATE_MISS",
               known_reset_only_certified=certified, total_decks=len(cases), cases=cases,
               finite_conditional=read(job_path("finite", "tiny")),
               finite_extended=read(job_path("finite-extended", "tiny")),
               known_reset_cpu_cap=600, legacy_start_cap_cpu=210,
               legacy_scope="Frozen score, initialization and W6 ranker. Explicit-site adapter only.")
    if certified < 2:
        checkpoint("STAGE2", status="GATED_BY_ORACLE", development_fits=0, shuffle_fits=0,
                   w4_regression_fits=0, method_changes=0, cpu_budget_per_deck=1500,
                   reason="At least three supplied-reset cases failed to certify within 600 CPU seconds.")
        checkpoint("STAGE3", status="GATED_BY_ORACLE", pilot_english="UNRUN",
                   pilot_finnish="UNRUN", shuffle="UNRUN", sealed_draws=0)
        write(OUT / "TRACKED_ROWS.json", {
            "step": 1806, "model": "W6", "cards": 83, "layout": "non-adjacent",
            "supplied_letters": 1027, "sites_supplied": True, "opened": True,
            "oracle_budget_cpu_seconds_per_deck": 600,
            "fresh_opened_budget_cpu_seconds_per_deck": 1500,
            "fresh_opened_status": "GATED", "fresh_opened_decks_run": 0,
            "qualifying_fresh_decks": 0, "gate_credit": 0,
        })


def manifest():
    # This catalog is confined to the directory owned by step 1806.
    kept = [pin(file) for folder in ("inputs", "evaluator", "sources", "solve", "logs", "assets", "tmp")
            for file in sorted((WORK / folder).iterdir()) if file.is_file()]
    checkpoint("RETENTION", status="KEPT", files=kept, bytes=sum(row["bytes"] for row in kept),
               replay_inputs_command="python -B scripts/wd1806_data.py replay-inputs",
               commands=[
                   "python -B scripts/wd1806_data.py preflight",
                   "python -B scripts/wd1806_data.py development",
                   "python -B scripts/wd1806_data.py audit-development",
                   "python -B scripts/wd1806_run.py oracles",
                   "python -B scripts/wd1806_run.py legacy",
                   "python -B scripts/wd1806_closeout.py stage1",
               ],
               dependencies=["Python 3.12", "numpy", "scipy", "python-sat with CaDiCaL 1.9.5",
                             "clang++", "1758 pre-exec and ranking assets", "frozen 1705 starts"],
               preserved_trees=["generated/w4repair_1784", "generated/rowgen_1797",
                                "generated/rowrepair_1798", "generated/sealw4na720_1801",
                                "generated/width83_1758", "committed sealed packets"])


def fold_pending():
    ledger = ROOT / "notes/IDEAS.md"
    body = ledger.read_text()
    pending = sorted(ledger.parent.joinpath("pending").glob("*_IDEAS_ROWS.md"))
    rows = []
    for path in pending:
        info = pin(path)
        marker = f"<!-- FOLDED1806 {info['path']} {info['sha256']} -->"
        if info["sha256"] not in body:
            text = path.read_text().strip()
            text = text.replace("(../../results/", "(../results/").replace("(../notes/", "(")
            text = re.sub(r"\(\.\./([^/()]+\.md)(?=[)#])", r"(\1", text)
            rows.append(f"{marker}\n\n{text}\n")
    if rows:
        # Keep the active five-sentence summary at the top.
        marker = "<!-- END_WIDE6_1806 -->"
        assert marker in body
        before, after = body.split(marker, 1)
        ledger.write_text(before + marker + "\n\n" + "\n".join(rows) + after)
    for path in pending:
        path.unlink()
    print(f"Folded or verified {len(pending)} pending ledger files")


if __name__ == "__main__":
    setup()
    command, = sys.argv[1:]
    {"stage1": stage1, "manifest": manifest, "fold-pending": fold_pending}[command]()

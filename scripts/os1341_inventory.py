#!/usr/bin/env python3
"""Render/check the manually assessed repository source register for step 1341."""
import csv
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/outside_1341_20261116"
spec = importlib.util.spec_from_file_location("os1341_survey", ROOT / "scripts/os1341_survey.py")
survey = importlib.util.module_from_spec(spec)
spec.loader.exec_module(survey)


def table(headers, rows):
    def cell(value):
        return str(value).replace("|", "\\|").replace("\n", " ")
    return "\n".join(["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |",
                      *["| " + " | ".join(map(cell, row)) + " |" for row in rows]])


def main():
    checked = list(csv.DictReader((OUT / "inventory.tsv").open(), delimiter="\t"))
    gaps = list(csv.DictReader((OUT / "unchecked.tsv").open(), delimiter="\t"))
    assert len({r["id"] for r in checked + gaps}) == len(checked) + len(gaps)
    blocked = ("mr1338", "ls1339", "tl1340", "trajlazy_1340", "tctime_1298_resume", "tc1326")
    references = set()
    for row in checked:
        for name in row["record"].split(";"):
            assert name.startswith("notes/") and name.endswith(".md")
            assert not any(x in name.lower() for x in blocked)
            assert (ROOT / name).is_file(), name
            references.add(name)
    def score(row):
        if row["chance_percent_subjective"] == "Unknown" or row["minutes_low"] == "Unknown":
            return -1
        return float(row["chance_percent_subjective"]) / ((float(row["minutes_low"]) + float(row["minutes_high"])) / 2)
    ranked = sorted(gaps, key=lambda row: -score(row))
    lines = ["# Outside-source inventory, step 1341", "",
             f"Repository-only synthesis at stage 1: **{len(checked)} examined source groups; {len(gaps)} unfinished or unexamined questions**. These are grouped source units, not counts of individual assets, webpages or independent discoveries. The category table preserves the stated scope of each historical check. No prior experiment is rerun.", "",
             "A linked source is not necessarily fully read. 'Unexamined' means no completed check was evidenced in the selected source notes and filename/content discovery over allowed notes, not proof that nobody ever checked it. Old access gaps are updated where later notes close them. All dates and prior results are historical claims from the linked records; they were not independently refreshed here.", "",
             "## Examined sources", "",
             table(["ID", "Category / source", "What was examined", "Result / limits", "Record"],
                   [[r["id"], r["category"] + ": " + r["source"], r["what_was_examined"], r["result_and_limit"],
                     "; ".join(f"[{Path(n).stem}](../../{n})" for n in r["record"].split(";"))] for r in checked]), "",
             "## Stage-1 gaps ranked by subjective chance / midpoint cost", "",
             "Percentages are rough planning judgements for finding a useful long crib, literal key or move rule in that bounded item, not measured probabilities or a posterior over cipher families. Login/game/contact exclusions override ranking. Unknown costs/probabilities are unranked. Stage 2 addresses U02 and stage 4 addresses U01; final status is in the main report.", "",
             table(["Rank / ID", "Source / unfinished question", "Prior coverage", "Minutes on Mac", "Rough chance", "% / minute", "Login / game", "Feasibility / rationale"],
                   [[f"{i+1} / {r['id']}", r["source_or_unfinished_question"], r["prior_status"],
                     f"{r['minutes_low']}–{r['minutes_high']}", r["chance_percent_subjective"],
                     "unranked" if score(r) < 0 else f"{score(r):.4f}", r["requires_login_or_game"],
                     r["feasible_this_mac"] + "; " + r["rationale_and_action"]] for i, r in enumerate(ranked)]), ""]
    (OUT / "inventory.md").write_text("\n".join(lines))
    source_pins = [survey.pin(ROOT / name) for name in sorted(references)]
    source_pins.append(survey.pin(ROOT / "research-map.html"))
    survey.dump(OUT / "inventory_scope.json", {"examined_source_groups": len(checked), "gap_questions_before_new_network_checks": len(gaps),
                "source_register_notes": len(references), "evidence_files": source_pins,
                "discovery": "git ls-files notes followed by source-term filename/content selection; prohibited task names and notes/pending excluded before content reads; no scratch/results/raw/truth traversal",
                "source_access": "Selected notes and research-map.html read; no game bytes, Eye input, private fixture or historical solver answers opened or hashed.",
                "top_three_stage1": [r["id"] for r in ranked[:3]]})
    survey.clock("stage1", "checkpoint", examined_source_groups=len(checked), gap_questions=len(gaps), reference_notes=len(references))


if __name__ == "__main__":
    main()

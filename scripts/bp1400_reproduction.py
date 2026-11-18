"""Check reproduction against the historically returned controls."""
import sys

from bp1400_run import BF, R, checkpoint, pin, read

CONTROLS = ("EN_a", "FI0")


def reference():
    references = {}
    for tag in CONTROLS:
        source = BF / f"GRADE_CONTROL_{tag}.json"
        grade = read(source)
        selected = grade["chosen"]
        historical = grade["rules"][selected]
        diagnostic = grade["rules"]["R2R0"]
        assert selected == "R0" and historical["correct"] == 1027
        assert historical["returned"] and historical["text_sha256"] != diagnostic["text_sha256"]
        references[tag] = dict(
            receipt=pin(source), historical_rule=selected, exact_text_sha256=historical["text_sha256"],
            diagnostic_R2R0_text_sha256=diagnostic["text_sha256"],
            diagnostic_R2R0_correct=diagnostic["correct"],
        )
    checkpoint("CONTROL_REFERENCE", references=references,
               reason="Stage 1 runner points its reproduces field to the prior diagnostic R2R0 hashes. The freeze requires the historical exact returns, which 1396 selected using R0.",
               effect="Reporting-only correction before the two control calls. Widths, certificates, selector, scores, and decode caps are unchanged.")


def verdict():
    references = read(R / "CONTROL_REFERENCE.json")["references"]
    stage = read(R / "STAGE1.json")
    rows = {row["tag"]: row for row in stage["rows"]}
    reproductions = {}
    for tag, item in references.items():
        row = rows[tag]
        reproductions[tag] = dict(
            correct=row["correct"], origins=row["origins"],
            reproduces_exact_historical_text=(row["pass98"] and row["correct"] == 1027 and
                                               row["returned_text_sha256"] == item["exact_text_sha256"]),
            matches_diagnostic_R2R0_text=row["reproduces"],
        )
    targets = {tag: rows[tag]["pass98"] for tag in ("EN_b", "FI_c", "FI_b")}
    null = rows["gate_null"]["clean_null"]
    success = null and all(targets.values()) and all(
        item["reproduces_exact_historical_text"] for item in reproductions.values())
    checkpoint("STAGE1_VERDICT", status="PASS" if success else "FAIL",
               development_success=success, target_passes=targets, null_clean=null,
               reproductions=reproductions, reference=pin(R / "CONTROL_REFERENCE.json"),
               raw_stage=pin(R / "STAGE1.json"))


if __name__ == "__main__":
    {"reference": reference, "verdict": verdict}[sys.argv[1]]()

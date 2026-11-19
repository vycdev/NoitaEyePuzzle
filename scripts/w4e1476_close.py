"""Summarize the completed W4 English stages and package their compact receipts."""
from pathlib import Path
import sys

from lb1394_common import LENGTHS, PREFIXES, READERS
from sc1409_replay_io import pin, read
from w4e1476_run import commit, git
from w4e1476_watch import OUT, WORK, checkpoint, setup

REPORT = Path("notes/W4ENGLISH_20261119.md")
PENDING = Path("notes/pending/step1476_IDEAS_ROWS.md")
CASES = ("A_en", "C_en", "new_en_C1", "new_en_C2", "new_en_A", "C_fi")
FIX_NAMES = {"F1": "move-type branching", "F2": "four-gram suffix phases", "F3": "reset-label branching"}
FIX_DETAIL = {
    "F1": ("Root propagation runs first. Remaining selectors branch in move-frequency order over rows "
           "compatible with propagated arcs and floor readers."),
    "F2": ("A four-gram beam uses the language favored by the known prefix. New certificates update "
           "the preferred phases using the best-scoring line from the pool for each message."),
    "F3": ("The order follows ciphertext glyph frequency in the known prefixes, then branches on "
           "each glyph's unresolved reset-slot bits from high to low. Backtracking may reverse every choice."),
}


def load(name):
    path = OUT / f"{name}.json"
    return read(path) if path.is_file() else None


def required_next(dev, ladder):
    if dev and dev["status"] == "PASS":
        return "Run the sealed W4 7/16 gate on four alias-checked synthetic plants with the matched suffix-shuffle null."
    if dev and dev["status"] == "FAIL":
        if any(row["miss"] == "selection-limited" for name, row in dev["cases"].items()
               if name.startswith("fix_") and name != "fix_C_fi"):
            return ("Trace the frozen C1 rejection of English certificates at or above 1,007/1,027 "
                    "on the opened development panel.")
        return ("Use the opened English certificates to locate the first suffix divergence and test whether "
                "a prefix-derived ordering of the remaining move positions reduces it on fresh synthetic puzzles.")
    if ladder:
        return ("Profile the first failed Finnish control under the selected order against the pinned baseline "
                "on synthetic puzzles.")
    return "Resolve the first replay mismatch on the pinned 1473 synthetic inputs."


def cell(value):
    return "—" if value is None else str(value)


def c1(row):
    picked = row["C1"]
    return str(picked["correct"]) if picked else "abstain"


def summary(row):
    return f'{row["certificates"]} / {cell(row["best_correct"])} / {c1(row)}'


def gate_protocol(dev):
    checkpoint("STAGE4_START", status="STARTED")
    if not dev or dev["status"] != "PASS":
        checkpoint("STAGE4", status="NOT_AUTHORIZED", reason="English development acceptance rule did not pass")
        return
    checkpoint(
        "GATE_HANDOFF", status="PROTOCOL_FROZEN_FOR_LANE_3",
        freeze=pin(OUT / "FIX_FREEZE.json"), development=pin(OUT / "STAGE3.json"),
        model={"law": "W4 rung C", "n": 29, "readers": list(READERS), "lengths": list(LENGTHS),
               "prefix_lengths": list(PREFIXES), "names": "unknown", "known": 449},
        budget={"awake_seconds_per_case": 1200, "distinct_text_limit": 400, "seed": 1409,
                "watchdog_gib": 4, "disk_floor_gib": 6, "parallel_workers": 2},
        cases={label: dict(language=label[:2], text_seed=14761300 + i, key_seed=10000014761400 + i)
               for i, label in enumerate(("en0", "fi0", "en1", "fi1"))},
        sources=("Reserve four fresh public works and commit edition and normalized body hashes before generation. "
                 "Check public Gutenberg IDs, linked editions, normalized titles and authors, body hashes and "
                 "selected passage overlap against prior opened sources and current public lane reservations. "
                 "Use four different works and no protected packet or historical answer to audit freshness."),
        generator="Pinned 1414 source generator and ordered W4 sampler, independently round-trip all nine messages.",
        null={"parent": "en0", "seed": 14761500,
              "method": "fg1389_run.match_null with fg1412_sources.audit_null",
              "rule": "Preserve ciphertext prefixes, readers, lengths, suffix histograms and the no-adjacent-repeat property."},
        sealing=("Commit the source freeze before generating. Commit packet and evaluator-answer hashes before search. "
                 "Keep answer files outside the solver intake and unreadable by the solver. Commit all output "
                 "hashes and chosen C1 certificate hashes before unsealing any evaluator answers."),
        scoring=("Unchanged C1 on each case. A plant needs at least 1007 of 1027 characters and all nine "
                 "messages reproduced exactly by a legal key. Independently replay the planted and selected keys "
                 "and record every residual position and its ciphertext-equivalence witness."),
        gate=("At least three of four fresh plants qualify in the frozen budget. The matched null must return "
              "no C1 text and no certificate at or above the frozen readability floor. A resource-aborted null "
              "does not earn a pass. A pass authorizes one actual-input run under the same frozen settings."),
        execution="Handoff only; no gate packet generation, solver run or answer opening in step 1476.",
    )
    checkpoint("STAGE4", status="HANDOFF_WRITTEN", protocol=pin(OUT / "GATE_HANDOFF.json"))


def render(stages):
    replay, ladder, exact, dev = (stages[key] for key in ("STAGE0", "STAGE1", "STAGE2", "STAGE3"))
    next_task = required_next(dev, ladder)
    if not ladder:
        primary = "The English oracle ladder did not reach grading."
    else:
        choice = ladder["selection"]
        fix = FIX_NAMES[choice["fix"]]
        oracle = choice["chosen_oracle"]
        qualified = choice["qualifying_oracle"]
        if qualified:
            primary = f'{qualified} reached the 1,007-character C1 threshold on both opened English puzzles.'
        elif oracle:
            primary = (f'{oracle} ({choice["bottleneck"]}) won the best-text fallback. '
                       'The oracle ladder had no two-case C1 pass.')
        else:
            primary = 'The frozen rule reported “not a type, label or phase problem.”'
        if dev and dev["status"] in {"PASS", "FAIL"}:
            primary += (f' {choice["fix"]} ({fix}) qualified on {dev["fix_english_passes"]}/'
                        f'{dev["fix_english_cases"]} English development puzzles. The paired new cases '
                        f'were {dev["matched_new_fix_passes"]}/{len(dev["new_paired_cases"])} with the fix '
                        f'and {dev["matched_new_control_passes"]}/{len(dev["new_paired_cases"])} with the frozen engine.')
        elif exact:
            primary += f' {choice["fix"]} ({fix}) did not clear the Finnish no-regression requirement.'
    lines = ["# W4 English recovery at 7/16 · step 1476", "", f"**{primary}**", ""]
    if replay:
        fi = replay["replay"]["fi"]
        en = replay["replay"]["en"]
        lines += [
            "The rebuild pinned `3cd51e63c` and reproduced the four archived native root-domain arrays. "
            f'The first five English texts and keys matched {en["equal_witness_count"]}/5 in order. '
            f'Finnish matched {fi["equal_text_count"]}/400 ordered texts and C1 returned {fi["C1"]["correct"]:,}/1,027. '
            'Runtime fields varied. [Pins and replay](../results/w4english_1476_20261119/STAGE0.json)',
            "",
        ]
    if ladder:
        lines += [
            "## Opened oracle ladder", "",
            "Each arm had 600 awake seconds and up to 400 distinct legal texts. The long crib supplied the "
            "77 hidden characters of message 5. C1 always scored against the original 449 known characters. "
            "[Frozen rule](../results/w4english_1476_20261119/ORACLE_RULE.json) · "
            "[Grades](../results/w4english_1476_20261119/STAGE1.json)",
            "",
            "| Plant | Arm | Certs | First s | Best | C1 | Conflicts |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
        ]
        for case in ("A_en", "C_en"):
            for arm in ("O0", "O1", "O2", "O3", "O4"):
                row = ladder["results"][case].get(arm)
                if row:
                    first = "—" if row["first_from_launch"] is None else f'{row["first_from_launch"]:.1f}'
                    lines += [f'| {case} | {arm} | {row["certificates"]} | {first} | {cell(row["best_correct"])} '
                              f'| {c1(row)} | {row["sat"]["conflicts"]:,} |']
        sums = ladder["selection"]["sum_best"]
        lines += ["", "Summed best characters for O0/O1/O2/O3 were "
                  + "/".join(str(sums[arm]) for arm in ("O0", "O1", "O2", "O3")) + "."]
        phase = ladder["results"]["C_en"]["O3"]
        if phase["complete_models"] == 0:
            lines += [f'Rung C with planted phases exposed {phase["phased_emissions"]} hidden emissions '
                      'and never reached a complete SAT model in its budget.']
        lines += [""]
    if exact:
        toys = load("TOYS")
        rows = exact["controls"]
        lines += [
            "## Answer-free order and English development", "",
            FIX_DETAIL[exact["chosen"]["fix"]],
            f'{toys["toys"]} seven-card puzzles agreed with the frozen engine and exhaustive enumeration '
            f'on {toys["keys"]:,} legal keys and {toys["texts"]:,} case-level distinct texts. '
            f'Finnish validation C1 was {c1(rows["A_fi"])}/{c1(rows["C_fi"])} on A/C. '
            "[Exactness](../results/w4english_1476_20261119/STAGE2.json)",
            "",
        ]
    if dev and dev["status"] in {"PASS", "FAIL", "CONTROLS_ONLY_FIX_BLOCKED"}:
        lines += [
            "All panel searches used rung C with 29 cards, floor readers supplied and names unknown. "
            "The limit was 1,200 awake seconds and 400 texts per case. Each certificate reproduced all nine "
            "messages, and C1 grades record the positions and exact re-encryption for every residual. "
            "[Panel grades](../results/w4english_1476_20261119/STAGE3.json)",
            "",
            "| Plant | Fix certs / best / C1 | Fix miss | Control certs / best / C1 | Control miss |",
            "| --- | --- | --- | --- | --- |",
        ]
        results = dev["cases"]
        available = CASES if dev["status"] != "CONTROLS_ONLY_FIX_BLOCKED" else CASES[2:5]
        for case in available:
            fixed, control = results.get("fix_" + case), results.get("control_" + case)
            lines += [f'| {case} | {summary(fixed) if fixed else "omitted"} | {cell(fixed["miss"]) if fixed else "—"} '
                      f'| {summary(control) if control else "—"} | {cell(control["miss"]) if control else "—"} |']
        lines += [""]
    state = load("STAGE4")
    if state and state["status"] == "HANDOFF_WRITTEN":
        lines += ["The synthetic gate protocol is ready for lane 3. "
                  "[Handoff](../results/w4english_1476_20261119/GATE_HANDOFF.json)", ""]
    elif state:
        lines += ["The English development rule did not authorize a fresh gate.", ""]
    clock = load("PREFLIGHT") or load("START")["initial"]
    lines += [
        f'Preflight recorded {clock["utc"]} and {clock["free_kib"] / (1 << 20):.2f} GiB free. '
        'Every solver child had a 4 GiB watchdog and 6 GiB launch floor. '
        'All work used synthetic puzzle inputs. '
        '[Reproduction and input allowlist](../results/w4english_1476_20261119/REPRODUCE.md) · '
        '[Bulk hashes](../results/w4english_1476_20261119/BULK_MANIFEST.json)',
        "", "NEXT: " + next_task, "",
    ]
    REPORT.write_text("\n".join(lines))
    if ladder:
        chosen = ladder["selection"]
        if chosen["qualifying_oracle"]:
            pending_oracle = f'{chosen["qualifying_oracle"]} cleared the C1 threshold on both English plants.'
        elif chosen["chosen_oracle"]:
            pending_oracle = (f'Supplying {chosen["bottleneck"]} gave the best combined English result '
                              'among the eligible oracles while C1 missed the cutoff.')
        else:
            pending_oracle = "The eligible clues did not raise the combined score by 30 characters."
    else:
        pending_oracle = "The English oracle ladder stopped before grading."
    if dev and dev["status"] in {"PASS", "FAIL"}:
        result = (f'{dev["fix_english_passes"]}/{dev["fix_english_cases"]} English fix runs qualified, with '
                  f'{dev["matched_new_fix_passes"]} fix passes and {dev["matched_new_control_passes"]} '
                  'control passes on the paired new plants.')
    elif dev and dev["status"] == "CONTROLS_ONLY_FIX_BLOCKED":
        result = (f'Finnish validation blocked the fix, and the frozen engine passed '
                  f'{dev["new_control_passes"]}/{dev["new_control_cases"]} new English controls.')
    else:
        result = "The answer-free fix did not reach an English development comparison."
    PENDING.write_text(
        "# Step 1476 pending Tier 1 row\n\n" + pending_oracle + " " + result + "\n\n"
        "| Date | Step | Tier | Hypothesis and test | Result | Budget | Receipt |\n"
        "| --- | ---: | ---: | --- | --- | --- | --- |\n"
        "| 2026-11-19 | 1476 | 1 | W4 rung C, 29 cards, names unknown, floor readers supplied, 7/16 known. "
        "Use two opened English plants to choose one answer-free clause order and test the wider dev panel. | "
        + result + " | 600 s/oracle, 1,200 s/dev, 400 texts/case and 4 GiB/watchdog. | "
        "[W4ENGLISH](../W4ENGLISH_20261119.md) |\n"
    )


def finish():
    setup()
    stages = {tag: load(tag) for tag in ("STAGE0", "STAGE1", "STAGE2", "STAGE3")}
    gate_protocol(stages["STAGE3"])
    receipts = Path("results/w4english_1476_20261119")
    files = [pin(path) for path in sorted(WORK.rglob("*"))
             if path.is_file() and "cache" not in path.parts and "tmp" not in path.parts
             and path.name not in {"fix_engine_prepared.py", "fix_order_prepared.py"}]
    checkpoint("BULK_MANIFEST", files=files, reproduction="REPRODUCE.md")
    render(stages)
    timings = [read(path) for path in sorted((WORK / "outputs").glob("*.timing.json"))]
    reaped = [row for row in timings if row.get("reaped")]
    assert all(row["free_bytes_before"] >= 6 * (1 << 30) for row in reaped)
    checkpoint("CLOSEOUT", status="COMPLETE" if all(stages.values()) else "INCOMPLETE",
               reaped_children=len(reaped), recorded_timings=len(timings),
               peak_child_rss_bytes=max(row["peak_rss_bytes"] for row in reaped),
               min_launch_free_bytes=min(row["free_bytes_before"] for row in reaped),
               stage_status={tag: row["status"] if row else None for tag, row in stages.items()})
    if "--commit" in sys.argv:
        revision = commit("Report W4 English oracle and frozen development search", [
            REPORT, PENDING, *sorted(receipts.glob("*")), *sorted(Path("scripts").glob("w4e1476_*.py")),
        ])
        print(f"Closeout commit {revision}", flush=True)


if __name__ == "__main__":
    finish()

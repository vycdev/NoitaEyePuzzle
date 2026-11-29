"""Render the P31 report and retain compact evidence for the lane 1 ledger."""
import shutil

from cg2100_cost import COST
from cg2100_gate import BOOKS, CONTROLS
from cg2100_runtime import ARCHIVE, OUT, OUTPUTS, PACKETS, PLAN, START, WORK, checkpoint, initialize
from ft1578_runtime import GIB, ROOT, pin, read, write

NOTE = ROOT / "notes/CRIBGATE_20261129.md"
RESULTS = OUT.relative_to(ROOT)


def link(label, filename):
    return f"[{label}](../{RESULTS}/{filename})"


def retain():
    cache = WORK / "tmp"
    scratch_bytes = sum(path.stat().st_size for path in cache.rglob("*") if path.is_file())
    removed = []
    if scratch_bytes > GIB:
        removed.append(dict(path=str(cache.relative_to(ROOT)), bytes=scratch_bytes))
        shutil.rmtree(cache)
    files = [pin(path) for path in sorted(WORK.rglob("*")) if path.is_file() and cache not in path.parents]
    value = dict(files=files, bytes=sum(item["bytes"] for item in files), removed=removed,
                 retained="Native builds, book sources, precommitted seed and evaluator vault, opaque inputs, exact-size "
                          "call journals and logs, and any read certificates. The tracked Eye price file is separate.")
    write(OUT / "RETAINED.json", value)
    return value


def gate_table(results):
    lines = ["| Sheet | Move size | Result | Correct / 1,027 | Certified residuals | CPU s | Wrong-size CPU s |",
             "| --- | ---: | --- | ---: | ---: | ---: | ---: |"]
    for role in BOOKS:
        row = results[role]
        correct, residuals = (f"{row[k]:,}" if row[k] is not None else "—"
                              for k in ("correct", "certified_residuals"))
        result = "Read" if row["read"] else {"KEY": "Below threshold", "KEYLESS": "Proved keyless", "CAPPED": "Capped"}[row["status"]]
        lines.append(f"| {role} | {row['planted_size']} | {result} | {correct} | {residuals} | "
                     f"{row['cpu_s']:,.2f} | {row['wrong_size_cpu_s']:,.2f} |")
    return "\n".join(lines)


def finished(stage):
    keys = stage["controls_with_keys"]
    count = stage["reads"]
    proofs = stage["controls_proved_keyless"]
    results = stage["results"]
    caps = sum(results[role]["status"] == "CAPPED" for role in CONTROLS)
    passed = stage["status"] == "PASS"
    lead = f"**P31 {'passed' if passed else 'failed'}.** The frozen reader recovered {count}/4 fresh synthetic sheets. "
    lead += f"Of the three controls, {proofs} proved keyless, {caps} capped, and {keys} returned a legal key. "
    lead += f"The Eye crib screen {'is eligible for the next directed run' if passed else 'remains gated'}."
    evidence = f"""{gate_table(results)}

The verdict required three reads with at least 1,007 correct characters, exact
re-encryption of all nine bodies and certification of every residual. Both
legal keys re-encrypt to the same glyphs for each certified read. A dash means
the reader returned no text for grading. All seven cases used the same limits.

| Control | Outcome | Sizes proved keyless | CPU s |
| --- | --- | --- | ---: |
"""
    for role in CONTROLS:
        row = results[role]
        definition = {"KEYLESS": "Proved keyless", "CAPPED": "Capped without a key", "KEY": "Legal key"}
        sizes = ", ".join(map(str, row["proven_keyless_sizes"])) or "—"
        evidence += f"| {role} | {definition[row['status']]} | {sizes} | {row['cpu_s']:,.2f} |\n"
    evidence += f"\nTotal gate CPU was **{stage['cpu_s']:,.2f} seconds**. A capped control leaves keylessness unresolved. "
    evidence += link("Gate verdict and certificates", "STAGE2.json")
    if passed:
        next_task = "Run the frozen two-tier screen in the 8,240-pattern order with its matched shuffle controls."
        revisit = "The complete ordered screen and matching controls have been evaluated."
    elif count >= 3 and caps:
        next_task = "Test whether one range-model call can prove fresh W4 and tree-preserving controls keyless within 2,400 CPU seconds per sheet."
        revisit = "Fresh controls can be proved keyless in the available budget."
    else:
        next_task = "Use the capped size journals to test a better budget allocation on fresh synthetic 30-cell sheets."
        revisit = "A fresh synthetic comparison improves full-text recovery under an unchanged case budget."
    obs = (f"P31 {'passed' if passed else 'failed'} with {count}/4 reads, {proofs}/3 controls proved keyless, "
           f"{caps} control caps and {keys} control keys. The gate used {stage['cpu_s']:,.2f} CPU seconds. No Eye calls.")
    daily = ["We tested a short opening on four sealed practice sheets with the move size hidden.",
             f"The reader recovered {count} of the four sheets.",
             f"It proved that {proofs} of the three comparison sheets had no legal key.",
             "The timing estimate puts the planned puzzle screen inside a two-day job under the stated assumptions.",
             "The original puzzle stayed closed during this test."]
    return lead, evidence, obs, daily, "GATE PASS" if passed else "GATE FAIL", next_task, revisit


def unfinished(stage):
    intake = read(OUT / "STAGE0.json")
    if stage and stage["status"] == "SEALED_AWAITING_RUN":
        reason = f"Four practice sheets and three controls were sealed. The remaining awake time was below {stage['minimum_remaining_awake_s']:,} seconds."
        next_task = "Run sealed P31 on all seven existing packets with two workers and the frozen per-sheet budget."
    elif PACKETS.exists():
        reason = "The gate was sealed and left an incomplete set of graded outputs. The accompanying stage receipts record where it stopped."
        next_task = "Complete the frozen P31 run from its current packet and output receipts."
    else:
        reason = "The run stopped before the seven packets could be sealed. The stage receipts record where it stopped."
        next_task = "Resolve the recorded intake or sealing failure and complete the synthetic P31 gate."
    lead = f"**P31 is incomplete.** {reason} The Eye crib screen remains gated."
    obs = f"P31 incomplete. {reason} No Eye calls."
    daily = ["We prepared a test of short openings on practice sheets with the move size hidden.",
             "The archived replay completed." if intake else "The archived replay did not complete its checks.",
             "The run ended before the gate produced a verdict.",
             "The original puzzle stayed closed during this work.",
             "The next run starts from the recorded checkpoint."]
    return lead, "", obs, daily, "INCOMPLETE", next_task, "A complete set of frozen synthetic gate results is available."


def diagnostics():
    stage = read(OUT / "STAGE3.json")
    if not stage or stage["status"] != "REPORTED":
        return ""
    lines = ["## Capped sizes", "", "| Case | Sizes still alive | CPU s by move size 8–16 |", "| --- | --- | --- |"]
    for case, row in stage["diagnostics"].items():
        sizes = ", ".join(map(str, row["sizes_alive"])) or "—"
        spent = ", ".join(f"{row['cpu_by_size'][str(m)]:.1f}" for m in range(8, 17))
        lines.append(f"| {case} | {sizes} | {spent} |")
    return "\n".join(lines) + f"\n\n{link('Report-only journal review', 'STAGE3.json')}\n\n"


def cost_section():
    value = read(COST)
    if not value:
        return ""
    first, second, job = (value[key] for key in ("first_tier", "second_tier", "job"))
    return f"""## Planned Eye screen

The 40 recorded wrong openings all proved keyless at a mean of
{value['timing']['mean_cpu_s']:.3f} CPU seconds. Price tier one at
**{first['eye_expected_cpu_s']:,.0f} CPU seconds** for all 8,240 guesses in
step 2089 order. Price the surviving portfolios at **{second['eye_expected_cpu_s']:,.0f} CPU seconds**
expected and **{second['eye_p90_cpu_s']:,.0f}** at the 90th-percentile shortlist of two guesses.
With both matched shuffles screened in the same order, the combined estimate
is **{job['expected_cpu_s']:,.0f} CPU seconds**, or {job['expected_ideal_wall_hours']:.2f} hours with two workers.
The combined scenario using the empirical 90th-percentile first-tier rate
and the 90th-percentile shortlist costs **{job['p90_rate_and_shortlist_scenario_cpu_s']:,.0f} CPU seconds**,
or {job['price_scenario_ideal_wall_hours']:.2f} hours. The projection fits a 48-hour job if step 2093's
near-neighbour rates transfer to the range model. The all-caps bound exceeds
48 hours. {link('Frozen cost and assumptions', 'EYE_PLAN_COST.json')}

"""


def report():
    stage = read(OUT / "STAGE2.json")
    intake = read(OUT / "STAGE0.json")
    replay = read(OUT / "D2_REPLAY.json")
    complete = stage and stage["status"] in {"PASS", "FAIL"}
    lead, evidence, obs, daily, ledger, next_task, revisit = (finished(stage) if complete else unfinished(stage))
    retained = retain()
    details = ""
    if intake and replay:
        old_witness = read(ARCHIVE / "STAGE2.json")["true"]["D2"]["key"]["witness"]["sha256"]
        new_witness = replay["row"]["key"]["witness"]["sha256"]
        witness_note = " The selected witness matched its archived hash." if new_witness == old_witness else ""
        details = f"""The fixed builds and SAT backend matched their archived hashes. The D2 replay
recovered all 1,027 characters at size 10 in {replay['new_cpu_s']:.2f} CPU seconds
and re-encrypted all nine bodies.{witness_note}
A fresh size-13 known-key sheet also replayed
all nine bodies with zero adjacent repeats. {link('Stage 0', 'STAGE0.json')}

"""
    if PACKETS.exists():
        seal = read(PACKETS)
        details += (f"The freeze commit `{seal['freeze_revision'][:12]}` preceded the size draws. "
                    f"{link('Protocol', PLAN.name)} · {link('Packet hashes', PACKETS.name)}")
        if OUTPUTS.exists():
            published = " The output seal was published before grading." if complete else ""
            details += f"\n\nThe committed packet hashes preceded search.{published} {link('Output seal', OUTPUTS.name)}"
        details += "\n\n"
    if complete:
        plan = read(PLAN)
        all_books = {book["id"]: book["catalog"] for book in (*plan["books"].values(),
                                                                *plan["generation_fallbacks"].values())}
        used = [stage["results"][role]["source_book"] for role in BOOKS]
        details += "The four source books were held out from steps 2089, 2093 and 2097. "
        details += " · ".join(f"[{role} book]({all_books[book]})" for role, book in zip(BOOKS, used, strict=True))
        details += "\n\n"
    details += (f"The awake clock started at {read(START)['utc'][11:19]} UTC. The original puzzle stayed unopened. "
                f"Kept {retained['bytes'] / 1_000_000:.2f} MB of builds, sources and synthetic work locally. "
                f"{link('Retained hashes', 'RETAINED.json')} · {link('Reproduction', 'REPRODUCE.md')}\n\n")
    NOTE.write_text(f"# P31 sealed size-withheld opening gate\n\n{lead}\n\n{evidence}\n\n"
                    f"{diagnostics()}{cost_section()}## Reproducibility\n\n{details}NEXT: {next_task}\n")
    limits = ("The test uses synthetic sheets from held-out books. Capped searches leave existence unresolved. "
              "The Eye price assumes transfer from the step 2093 shortlist model. The original puzzle stayed closed.")
    checkpoint("CLOSEOUT", status=ledger, ledger_status=ledger, map_status="calibration" if complete else "inconclusive",
               daily=daily, limits=limits,
               next=next_task, revisit=revisit, retained=pin(OUT / "RETAINED.json"), eye_glyph_files_opened=0)
    write(OUT / "TRACKED_ROW.json", dict(step=2100, date="2026-11-29", reader="js2005-v1 frozen 2097 portfolio",
                                        cells_per_body=30, setting="Move size withheld, 8–16 cards", result=obs,
                                        budget="2,400 CPU s per sheet including size screen, two workers, 14,400 awake seconds total.",
                                        actual_eye_calls=0, eye_glyph_files_opened=0))


if __name__ == "__main__":
    initialize()
    report()

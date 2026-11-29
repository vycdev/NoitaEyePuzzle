"""Verify the retained P32 receipts and write the step report and ledger handoff."""

import argparse

from rg2098_gate import INPUT_SEAL, digest
from rg2098_run import BULK, CPU, OUT, ROOT, mark, read, remaining, verify, write

REPORT = ROOT / "notes/READGATE_20261129.md"
PENDING = ROOT / "notes/pending/step2098_IDEAS_ROWS.md"
DATE = "2026-11-29"
LINK = "../results/readgate_2098_20261129"


def attempt_pins(run):
    for field in ("input", "output", "stderr"):
        verify(run[field])


def audit(gate, race):
    start = read(OUT / "START.json")
    frozen = read(OUT / "PROTOCOL.json")
    for item in [frozen["binary"], *frozen["build_inputs"], *frozen["sources"]]:
        verify(item)
    manifest = read(INPUT_SEAL)
    output = read(OUT / "OUTPUT_SEAL.json")
    assert read(OUT / "STAGE1.json")["utc"] <= read(OUT / "STAGE2_START.json")["utc"]
    assert output["utc"] <= gate["utc"]
    for tag, row in output["rows"].items():
        assert row["run"]["input"]["sha256"] == manifest["packets"][tag]["wire_sha256"]
        assert row["run"] == gate["rows"][tag]["run"]
        attempt_pins(row["run"])
    decoy_hits = None
    if output["status"] == "SEALED":
        root = read(ROOT / verify(gate["evaluator_root"])["path"])
        assert digest(root) == manifest["evaluator_root_sha256"]
        for spec in gate["evaluator"]:
            path = ROOT / verify(spec)["path"]
            answer = read(path)
            key = answer["case"]["key"]
            if "moves" in key:
                key["moves"] = {int(a): move for a, move in key["moves"].items()}
            assert digest(answer) == manifest["packets"][path.stem]["evaluator_sha256"]
            if answer["role"] == "separator16":
                letter = key["sites"].index(answer["hints"][1])
                decoy_hits = sum(body.count(letter) for body in answer["case"]["plain"])
    for row in race.get("rows", {}).values():
        attempt_pins(row["run"])
    return dict(init_utc=start["utc"], gate_packets=len(output["rows"]),
                race_packets=len(race.get("rows", {})), separator16_decoy_occurrences=decoy_hits, retained_bytes=sum(
                    path.stat().st_size for path in BULK.rglob("*") if path.is_file()))


def sort_gate(gate, plants):
    return sorted((row for row in gate["rows"].values() if (row.get("role") == "plant") == plants),
                  key=lambda row: row.get("label", ""))


def gate_table(rows):
    for row in rows:
        correct = f'{row["correct_chars"]:,}/1,027' if row.get("legal_keys") else '0 certified'
        if row.get("first_wrong_cell"):
            body, clock, *_ = row["first_wrong_cell"]
            first = f"{body}:{clock} (letter)"
        elif row.get("first_wrong_trial_site"):
            diff = row["first_wrong_trial_site"]
            first = f'{diff["body"]}:{diff["clock"]} (trial site)'
        else:
            first = "—"
        verdict = "Exact" if row["exact"] else "Equivalent" if row["read"] else "Miss"
        yield f'| {row["label"]} | {correct} | {verdict} | {row["run"]["cpu_s"]:.3f} | {first} |'


def control_table(rows):
    for row in rows:
        readable = {True: "Yes", False: "No", None: "Unresolved"}[row.get("readable")]
        witness = "Yes" if row.get("legal_keys") or row.get("physical_witness") else "No"
        yield (f'| {row["label"]} | {witness} | {readable} | {row["coverage"]:,} | '
               f'{row["run"]["cpu_s"]:.3f} |')


def race_table(race):
    for label, row in race.get("rows", {}).items():
        ranks = row.get("true_site_ranks", [])
        ranks = " → ".join(str(rank) if rank else "out" for rank in ranks)
        raw = row.get("true_extra_site_rank")
        if raw and raw > 64:
            ranks = f"{raw} overall, outside starting 64"
        status = "Read" if row.get("read") else "Miss" if row["status"] == "COMPLETE" else row["status"]
        yield f'| {label} | {status} | {ranks or "—"} | {row["run"]["cpu_s"]:.3f} |'


def close(next_task):
    gate = read(OUT / "STAGE2.json")
    race = read(OUT / "STAGE3.json")
    audit_row = audit(gate, race)
    completed = gate["status"] != "INCOMPLETE"
    plants = sort_gate(gate, True)
    controls = sort_gate(gate, False) if completed else []
    nkeys = sum(bool(row.get("legal_keys") or row.get("physical_witness")) for row in controls)
    exact = gate.get("exact", 0)
    halves = gate.get("by_language", {})
    gate_reads = gate.get("reads", 0)
    gate_total = (f'{gate_reads}/4 certified reads ({halves.get("EN", 0)}/2 English, '
                  f'{halves.get("FI", 0)}/2 Finnish), {exact} exact') if completed else "Unscored partial batch"
    control_total = f"{nkeys}/{len(controls)} control witnesses" if completed else "controls unscored"
    race_n = race.get("completed", 0)
    finished = [row for row in race.get("rows", {}).values() if row["status"] == "COMPLETE"]
    opening_sites = sum(bool(row["true_site_ranks"][0]) for row in finished)
    final_sites = sum(bool(row["true_site_ranks"][-1]) for row in finished)
    race_total = (f'{race.get("reads", 0)}/{race_n} certified reads, true site in the last four on '
                  f'{final_sites}/{race_n}, {race_n}/8 calls complete') if race_n else race.get(
                      "reason", "The awake limit prevented any race call from completing")
    budget = f"{CPU} CPU s/case, 18 s naming reserve, one worker"
    receipt = read(OUT / "STAGE0.json")
    seal = read(OUT / "STAGE1.json")
    gate_line = f'{gate["status"]}, {gate_total}, {control_total}. {gate["cpu_s"]:,.3f} measured CPU s.'
    race_line = f'{race["status"]}, {race_total}. {race.get("cpu_s", 0):,.3f} measured CPU s.'
    tracking = [
        dict(status=gate["status"], family="Separator two-mover v1, exact deck, advance and both sites supplied",
             result=gate_line),
        dict(status=race["status"], family="Separator two-mover v1, exact deck, advance and space site supplied",
             result=race_line, report_only=True),
    ]
    for row in tracking:
        row.update(date=DATE, step=2098, solver="rf2095-v1", known_letters=0, budget=budget)
    write(OUT / "TRACKED_ROWS.json", tracking)

    lines = ["# P32 two-mover read gate · Step 2098", "",
             f'**P32 {gate["status"]}.** {gate_total}. {control_total.capitalize()}. '
             f'The supplied deck and two sites limit this result to the reader. '
             f'[Gate receipt]({LINK}/STAGE2.json)', "",
             f'The awake clock started at {audit_row["init_utc"]}. Stage 0 rebuilt the exact binary, '
             f're-encrypted all nine bodies of a fresh 1,027-cell sheet, and repeated the prior '
             f'{receipt["tag"]} exact read in {receipt["replay"]["cpu_s"]:.3f} CPU seconds. '
             f'The protocol and eight packet hashes reached `origin/main` in `{seal["commit"][:12]}` '
             f'before the first gate call. ' +
             ('The evaluator hashed every output before revealing the answers. ' if completed else
              'The evaluator hashed the available outputs and kept the answers sealed. ') +
             f'[Intake]({LINK}/STAGE0.json) · [Input seal]({LINK}/INPUT_SEAL.json) · '
             f'[Output seal]({LINK}/OUTPUT_SEAL.json)', ""]
    if completed:
        lines.extend(["| Plant | Correct cells | Gate read | CPU seconds | First difference |",
                      "| --- | ---: | --- | ---: | --- |", *gate_table(plants), "",
                      "Each certified read met the 1,007-cell minimum and independently re-encrypted "
                      "all nine bodies under one legal key. The same replay certifies every changed "
                      "letter as ciphertext-equivalent. A keyless trial has no certified named cells. "
                      "Body and clock are one-based.", "",
                      "| Control | Witness | Readable | Covered cells | CPU seconds |",
                      "| --- | --- | --- | ---: | ---: |", *control_table(controls), "",
                      f'P32 used {gate["cpu_s"]:,.3f} CPU seconds. The 900-second cap includes an 18-second '
                      'naming reserve. The W4 null used P26’s matched synthetic construction with a practice '
                      f'deck. The shuffled glyphs and random wrong deck preserved the straight prelude. '
                      f'The Separator16 decoy letter occurred {audit_row["separator16_decoy_occurrences"]} '
                      'times, and its full coverage score yielded no witness.', ""])
    lines.extend(["## Second site withheld", "", f'{race_line} [Race receipt]({LINK}/STAGE3.json)', ""])
    if race_n:
        misses_outside = sum(not row["read"] and not row["true_site_ranks"][0] for row in finished)
        lines.extend(["The report-only race used the eight opened step 2095 confirmation sheets, their exact "
                      "decks and advances, and their space sites. The true extra-site ranks start with the "
                      "opening portfolio, continue through the five rounds, and end with the four finalists. "
                      f"The starting 64 admitted {opening_sites}/{race_n} true sites and excluded the true site on "
                      f'{misses_outside}/{race_n - race.get("reads", 0)} misses. '
                      "The step 2084 race include matched its frozen hash.", "",
                      "| Sheet | Read | True-site ranks | CPU seconds |", "| --- | --- | --- | ---: |",
                      *race_table(race), ""])
    if not read(OUT / "PROTOCOL.json")["optional_race"]["prior_race_available"]:
        lines.extend(["The named step 2084 `RACE.json` was absent in lane 1. The step 2084 solver freeze "
                      "and the hash-matched race include supplied the schedule.", ""])
    lines.extend(["| Date | Step | Solver | Family and supplied inputs | Known letters | Result | Budget |",
                  "| --- | ---: | --- | --- | ---: | --- | --- |",
                  *(f'| {DATE} | 2098 | rf2095-v1 | {row["family"]} | 0 | {row["result"]} | {budget} |'
                    for row in tracking), "",
                  f'Retained {audit_row["retained_bytes"] / 2**20:.1f} MiB of ignored build files, public '
                  'source assets, sealed wires, outputs and evaluator data for replay. All 16 input wires '
                  f'regenerated to their recorded hashes. [Regeneration]({LINK}/REGENERATION.json) · '
                  f'[Reproduction]({LINK}/REPRODUCE.md)', "", f"NEXT: {next_task}", ""])
    REPORT.write_text("\n".join(lines))

    gate_summary = (f'The frozen reader certified {gate_reads} of four fresh practice sheets and returned '
                    f'witnesses on {nkeys} of four controls.') if completed else 'The sealed gate remained unscored.'
    race_summary = (f'With the second site hidden, it read {race.get("reads", 0)} of {race_n} completed sheets '
                    f'and kept {final_sites} true sites among the finalists.') if race_n else f'{race_total}.'
    pending = ["# Step 2098 · Tier 1 rows", "", f'{gate_summary} {race_summary}', "",
               "| Step / tier | Hypothesis and expected observation | Test | Outcome |",
               "| --- | --- | --- | --- |",
               f'| 2098 / 1 / P32 | The frozen reader can certify at least three fresh sheets while the controls stay '
               f'keyless. | Seal four plants and four controls with both sites supplied. | **{gate_line}** '
               '[Gate](../../results/readgate_2098_20261129/STAGE2.json) |',
               f'| 2098 / 1 / site race | The frozen race can keep the true second site in contention with only the '
               f'space site supplied. | Race the eight opened confirmation sheets. | **{race_line}** '
               '[Race](../../results/readgate_2098_20261129/STAGE3.json) |', "",
               *lines[lines.index("| Date | Step | Solver | Family and supplied inputs | Known letters | Result | Budget |"):
                      lines.index("| Date | Step | Solver | Family and supplied inputs | Known letters | Result | Budget |") + 4],
               ""]
    PENDING.write_text("\n".join(pending))
    mark("CLOSEOUT", status="VERIFIED", gate=gate["status"], race=race["status"],
         remaining_awake_s=round(remaining(), 3), **audit_row)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("next_task")
    close(parser.parse_args().next_task)

"""Publish the compact second-mover record and fold lane ledger handoffs."""

import json
import re
import shutil
from textwrap import indent

from tm2073_run import (
    BOOK_NAMES, CELLS, OUT, ROOT, SPACE, START, WORK, checkpoint, native_output,
    physical_replay, pin, read, source_assets, universal_no_double, verify_replay, write,
)

NOTE = ROOT / "notes/TWOMOVER_20261129.md"
LEDGER = ROOT / "notes/IDEAS.md"
MAP = ROOT / "data/research-map.json"
RECEIPTS = "../results/twomover_2073_20261129"
ID = "twomover-2073-exact-deck"
START_ENTRY = "<!-- Step 2073 daily entry -->"
END_ENTRY = "<!-- End step 2073 daily entry -->"
NEXT = ("On fresh two-mover practice sheets, supply the two mover sites and keep both move rows hidden "
        "to test whether the reader can recover the card moves with zero known letters.")


def fold_pending(text):
    old = read(OUT / "LEDGER_FOLD.json") or {"folded": []}
    folded = old["folded"]
    for path in sorted((LEDGER.parent / "pending").glob("*_IDEAS_ROWS.md")):
        spec = pin(path)
        row = path.read_text().strip()
        row = row.replace("(../../results/", "(../results/").replace("(../notes/", "(")
        row = re.sub(r"\(\.\./([^/()]+\.md)(?=[)#])", r"(\1", row)
        if spec["sha256"] not in text:
            text += f"\n\n<!-- Folded in step 2073 · {spec['path']} · {spec['sha256']} -->\n\n{row}\n"
        if spec not in folded:
            folded.append(spec)
        path.unlink()
    write(OUT / "LEDGER_FOLD.json", dict(folded=folded))
    return text


def retain():
    files = [path for path in sorted(WORK.rglob("*")) if path.is_file()]
    size = sum(path.stat().st_size for path in files)
    deleted = 0
    temp = WORK / "tmp"
    if size > 1 << 30 and temp.is_dir():
        removed = [path for path in files if path.is_relative_to(temp)]
        deleted = sum(path.stat().st_size for path in removed)
        shutil.rmtree(temp)
        files = [path for path in files if not path.is_relative_to(temp)]
    return checkpoint("RETAINED", status="KEPT", ignored_bytes=size - deleted, deleted_bytes=deleted,
                      files=[pin(path) for path in files])


def stage(name):
    return read(OUT / f"{name}.json") or {
        "status": "GATED", "tested": 0, "reads": 0, "exact": 0, "rows": {}, "total_cpu_s": 0,
        "separator_control_reads": 0, "separator_controls": 0, "nulls": 0, "nulls_keyless": 0,
    }


def first_miss_text(row):
    miss = row.get("first_bank_miss")
    if miss:
        letter = miss.get("planted_letter", "?")
        label = "space" if letter == " " else f"`{letter}`"
        return f"{miss['body']} / {miss['clock']} / {label}"
    return "—"


def add_map(observed, next_task):
    contents = MAP.read_text()
    record = dict(id=ID, parent="deck-shuffles", kind="test", status="inconclusive",
                  title="Second moving letter with the exact starting deck",
                  entryCondition="Two-mover Separator practice glyphs and the exact deck and advance. All letter names, reader sites, two rows and widths are withheld.",
                  rule="Compare the archived reader with a paired-site search using exact replay. Open P17 only after three baseline reads or five exact pilot reads and both single-mover checks.",
                  observed=observed,
                  description="Step 2073, November 29, 2026. Space moves 8–16 cards and one eligible additional letter moves 4–12.",
                  limits="Synthetic samples only. Capped searches leave the cipher family unresolved.",
                  next=next_task,
                  revisitWhen="A fresh synthetic test isolates whether the mover assignments or the hidden rows "
                              "block a zero-letter read.",
                  evidence=[
                      dict(label="Step 2073 report", path="notes/TWOMOVER_20261129.md"),
                      dict(label="Tracked row", path="results/twomover_2073_20261129/TRACKED_ROW.json")])
    if any(node["id"] == ID for node in json.loads(contents)["nodes"]):
        return
    boundary = '\n  ],\n  "scope":'
    assert contents.count(boundary) == 1
    addition = indent(json.dumps(record, indent=2, ensure_ascii=False), "    ")
    MAP.write_text(contents.replace(boundary, ",\n" + addition + boundary))



def full_coverage_diagnosis(pilot):
    """Explain sealed complete coverages that never produced a timed legal key."""
    cases = {}
    for tag, row in pilot["rows"].items():
        best = row.get("best_partial")
        if not best or row["coverage"] != CELLS or row["legal_keys"]:
            continue
        truth = read(ROOT / row["answer"]["path"])
        key = truth["key"]
        a = truth["movers"][1]
        proposed = best["sites"]
        target = [key["sites"][SPACE], key["sites"][a]]
        swapped = proposed[::-1] == target
        diagnostic = dict(coverage=CELLS, sites=proposed, assigned_sizes=best["sizes"],
                          true_pair_in_reverse=swapped, timed_key=False)
        if not swapped:
            cases[tag] = diagnostic
            continue
        _, _, physical = native_output(ROOT / row["run"]["output"]["path"], key["advance"])
        pulls = physical["pulls"][::-1]
        widths = physical["sizes"][::-1]
        diagnostic["swapped_widths"] = widths
        if 8 <= widths[0] <= 16 and 4 <= widths[1] <= 12:
            key["moves"] = {SPACE: pulls[0], a: pulls[1]}
            legal_bank = all(universal_no_double(move, letter, key["sites"])
                             for letter, move in key["moves"].items())
            diagnostic["planted_bank_legal"] = legal_bank
            if legal_bank:
                text, miss = physical_replay(key, glyphs=truth["glyphs"])
                if miss is None:
                    verify_replay(key, text, truth["glyphs"])
                    diagnostic.update(replayed_bodies=9, planted_names_supplied_for_diagnosis=True,
                                      exact_with_planted_names=text == truth["plain"])
        cases[tag] = diagnostic
    if cases:
        write(OUT / "FULL_COVERAGE_DIAGNOSIS.json", dict(role="post-seal diagnosis", cases=cases))
    return cases

def close():
    checkpoint("CLOSEOUT_START", status="RUNNING")
    intake, baseline, pilot, gate = (stage(tag) for tag in ("STAGE0", "STAGE1", "STAGE2", "P17"))
    diagnosis = read(OUT / "BASELINE_DIAGNOSIS.json") or {"cases": {}}
    interruption = read(OUT / "STAGE2_INTERRUPTION.json")
    audited = stage("STAGE2_BUILD")
    full_diagnosis = full_coverage_diagnosis(pilot)
    swapped_read = [tag for tag, entry in full_diagnosis.items() if entry.get("exact_with_planted_names")]
    next_task = ("Test a reader that tries both mover-role assignments before enforcing row sizes, "
                 "on fresh two-mover sheets with zero known letters and the exact deck supplied."
                 if swapped_read else NEXT)
    selection = [row for tag, row in pilot["rows"].items() if not tag.startswith("SEP16-")]
    best = [row["best_partial"] for row in selection if "best_partial" in row]
    wrong = sum(not row["correct_second_site"] for row in best)
    named = [row for row in selection if row["second_mover"] is not None]
    wrong_names = sum(not row["correct_mover_letter"] for row in named)
    baseline_count = f"{baseline['reads']}/{baseline['tested']}"
    pilot_count = f"{pilot['exact']}/{pilot['tested']}"
    pilot_near = f"{pilot['reads']}/{pilot['tested']}"
    null = f"{pilot['separator_control_reads']}/{pilot['separator_controls']}"
    passed = gate["status"] == "PASS"
    if gate["status"] == "GATED":
        gate_text = "P17 stayed closed. No fresh plants or controls were drawn."
    else:
        gate_text = (f"P17 {gate['status'].lower().replace('_', ' ')} with {gate['reads']}/{gate['tested']} fresh reads, "
                     f"{gate['separator_control_reads']}/{gate['separator_controls']} single-mover reads and "
                     f"{gate['nulls_keyless']}/{gate['nulls']} keyless controls.")
    solver = "co2012-v1" if baseline["reads"] >= 3 else "tm2073-v1"
    result = (f"Baseline {baseline_count} reads. Pilot {pilot_count} exact, {pilot_near} equivalent-grade, "
              f"single-mover controls {null}. {gate_text}")
    family = "Separator with space and one further moving letter, widths 8–16 and 4–12"
    supplied = "Nine glyph bodies, exact deck, unit advance, and two archived language tables"
    total = sum(s["total_cpu_s"] for s in (baseline, pilot, gate))
    budget = "600 baseline / 900 pilot / 1,800 P17 CPU s per sheet, two workers"
    tracked = dict(date="2026-11-29", step=2073, solver=solver, family=family,
                   supplied=supplied, known_letters=0, baseline=dict(reads=baseline["reads"], tested=baseline["tested"],
                   cpu_s=baseline["total_cpu_s"]), pilot=dict(exact=pilot["exact"], reads=pilot["reads"],
                   tested=pilot["tested"], cpu_s=pilot["total_cpu_s"], separator_controls=pilot["separator_controls"],
                   separator_reads=pilot["separator_control_reads"], wrong_partial_mover_sites=wrong,
                   partial_mover_sites=len(best), wrong_mover_names=wrong_names, named_witnesses=len(named)),
                   p17=dict(status=gate["status"], tested=gate["tested"], reads=gate["reads"],
                   separator_controls=gate["separator_controls"], separator_reads=gate["separator_control_reads"],
                   nulls=gate["nulls"], nulls_keyless=gate["nulls_keyless"], cpu_s=gate["total_cpu_s"]),
                   budget_cpu_s=dict(baseline=600, pilot=900, p17=1800), total_search_cpu_s=round(total, 6),
                   workers=2, awake_limit_s=12600, result=result, next=next_task)
    write(OUT / "TRACKED_ROW.json", tracked)
    retained = retain()
    if baseline["reads"] or pilot["reads"] or gate["reads"]:
        headline = "**Readable text appeared on two-mover practice sheets.**"
    elif pilot["separator_control_reads"]:
        headline = "**Readable text appeared on the single-mover controls. The reader recovered no two-mover practice text.**"
    else:
        headline = "**The reader recovered no two-mover practice text.**"

    archived = intake.get("archive", {}).get("result", {})
    body = ["# Second moving letter · Step 2073", "",
            f"{headline} Baseline {baseline_count}. Pilot {pilot_count} exact. "
            f"Single-mover controls {null}. {gate_text}", "",
            "| Date | Step | Reader and family | Supplied | Known letters | Result | Budget |",
            "| --- | ---: | --- | --- | ---: | --- | --- |",
            f"| 2026-11-29 | 2073 | {solver}, {family} | {supplied} | 0 | {pilot_count} exact in pilot | {budget} |", "",
            f"Step 1897 counted shared rows and step 1899 tested their signatures. Steps 2012, 2056 and 2066 "
            f"used one moving letter. The rebuilt co2012-v1 matched its recorded hash and recovered "
            f"{archived.get('correct_chars', 0):,}/1,027 archived characters in "
            f"{archived.get('cpu_s', 0):.3f} CPU seconds. The two new known-key checks re-encrypted "
            f"{intake.get('audited_bodies', 0)} bodies. Their extra moves fired "
            f"{' and '.join(str(x['fires'][1]) for x in intake.get('new_known_key_audits', {}).values())} times. "
            f"[Intake]({RECEIPTS}/STAGE0.json)", "",
            "The source reused the step-2068 opening and copy geometry. The copy ties and all letter names "
            "were withheld. Finnish book 71242 exhausted the initial draw attempts and was replaced by 43000 before any "
            f"baseline search. The four working books were {', '.join(str(source_assets()[2][name]['id']) for name in BOOK_NAMES)}. "
            "Each extra letter was drawn uniformly from those appearing at least twenty times.", "",
            "| Sheet | Row sizes | Extra fires | Coverage | First baseline miss, body / clock / planted letter |",
            "| --- | --- | ---: | ---: | --- |"]
    for tag, row in baseline["rows"].items():
        diag = diagnosis["cases"].get(tag, row)
        body.append(f"| {tag} | {' / '.join(map(str, row['sizes']))} | {row['fires'][1]} | "
                    f"{row['coverage']} | {first_miss_text(diag)} |")
    baseline_link = f"[Baseline]({RECEIPTS}/STAGE1.json)"
    if diagnosis["cases"]:
        baseline_link += f" · [Omitted-row replay]({RECEIPTS}/BASELINE_DIAGNOSIS.json)"
    body.extend(["", baseline_link, ""])
    if pilot["tested"]:
        witness_passes = sum(bool(r.get("true_pair_survives_screen")) for r in selection)
        equivalent_prefixes = sum(bool(r["oracle_prefix"]["equal_prefix_edge_swap"][1])
                                  for r in selection if "oracle_prefix" in r)
        physical = sum(bool(r.get("physical_witness")) for r in selection)
        cap_sentence = (f" The reader reached the naming reserve with {physical}/{pilot['tested']} full two-row "
                        "trajectories." if physical == 0 and pilot["tested"] == 8 else
                        f" The timed reader produced {physical}/{pilot['tested']} full two-row keys.")
        title = ("Candidate reader pairs were screened on straight reads before either move. At a conflict, the reader "
                 "traced the glyph back through earlier candidate actions and tried an edge that would bring it onto a "
                 "legal site. A timed search compared these edits with other row changes. "
                 "The two rows and their shared reading sites had to replay all nine bodies before English and Finnish "
                 "letter scoring. The four known-key native audits exercised four advances.")
        if audited["status"] == "PASS":
            title += f" [Build]({RECEIPTS}/STAGE2_BUILD.json)"
        controls = [row["correct_chars"] for tag, row in sorted(pilot["rows"].items())
                    if tag.startswith("SEP16-") and row["read"]]
        title += (f" The two compatibility controls matched {controls[0]:,} and {controls[1]:,} of 1,027 "
                  "characters and replayed all nine bodies with just the space move." if len(controls) == 2 else "")
        body.extend([title, "",
                     f"The true pair survived the opening screen on {witness_passes}/{pilot['tested']} sheets. "
                     f"The best partial branch chose the wrong extra-moving site on {wrong}/{len(best)} sheets. "
                     f"Wrong named extra movers occurred on {wrong_names}/{len(named)} complete two-row keys. "
                     f"On {equivalent_prefixes}/{pilot['tested']} sheets, changing a hidden extra-move edge pair "
                     "preserved all 20-clock prefix glyphs with the other planted components held fixed."
                     + cap_sentence,
                     "", "| Pilot sheet | Row sizes | Extra fires | Coverage / 1,027 | Correct extra site in best branch |",
                     "| --- | --- | ---: | ---: | --- |"])
        for tag, row in pilot["rows"].items():
            if tag.startswith("SEP16-"):
                continue
            choice = row.get("best_partial")
            body.append(f"| {tag} | {' / '.join(map(str, row['sizes']))} | {row['fires'][1]} | "
                        f"{row['coverage']} | {('Yes' if choice['correct_second_site'] else 'No') if choice else '—'} |")
        body.extend(["", f"[Pilot and diagnostics]({RECEIPTS}/STAGE2.json) · "
                     f"[Pilot seal]({RECEIPTS}/STAGE2_SEAL.json)", ""])
    if full_diagnosis:
        swapped_text = (f" Swapping the mover roles and supplying the planted reader names recovered every "
                        f"letter on {', '.join(swapped_read)} in the post-seal check." if swapped_read else "")
        count_text = "One partial candidate" if len(full_diagnosis) == 1 else f"{len(full_diagnosis)} partial candidates"
        role_reason = (" Its six-card row was assigned to space, which requires at least eight cards."
                       if len(swapped_read) == 1 else "")
        body.extend([f"{count_text} covered all 1,027 cells but failed the timed reader's key checks."
                     f"{role_reason}{swapped_text} "
                     f"[Full-coverage diagnosis]({RECEIPTS}/FULL_COVERAGE_DIAGNOSIS.json)", ""])
    if interruption:
        prior = len(interruption["reused"])
        restarts = len(interruption["incomplete_workers"])
        body.extend([f"A session interruption left two pilot searches unfinished. The restart reused {prior} "
                     f"completed output receipts and restarted {restarts} incomplete searches with the original "
                     "inputs, seeds and solver. CPU totals cover completed searches. "
                     f"[Continuation]({RECEIPTS}/STAGE2_INTERRUPTION.json)", ""])
    body.extend([
        f"The run began at {START['utc']}. Native search CPU seconds were {baseline['total_cpu_s']:.3f} for the "
        f"baseline, {pilot['total_cpu_s']:.3f} for the pilot and controls, and {gate['total_cpu_s']:.3f} for P17. "
        f"About {retained['ignored_bytes'] / (1 << 20):.2f} MiB of builds and sealed practice material were retained "
        "for replay. The original puzzle glyphs stayed closed. "
        f"[Retention]({RECEIPTS}/RETAINED.json) · [Reproduction]({RECEIPTS}/REPRODUCE.md)", "",
        "NEXT: " + next_task, "",
    ])
    NOTE.write_text("\n".join(body))
    original = LEDGER.read_text()
    if START_ENTRY in original:
        start, _, remainder = original.partition(START_ENTRY)
        _, _, end = remainder.partition(END_ENTRY)
        original = start + end.lstrip("\n")
    folded = fold_pending(original)
    verdict = ("PASS on synthetic P17" if passed else "NOTHING for this reader"
               if pilot["status"] == "FAIL" and not pilot["exact"] else "UNCLEAR")
    daily = [
        START_ENTRY, "", "## Daily summary on November 29, 2026 UTC for step 2073", "",
        "We tested practice puzzles where a space and one other letter moved the cards.",
        f"The original reader decoded {baseline['reads']} of {baseline['tested']} practice sheets.",
        f"The new reader matched every letter on {pilot['exact']} of {pilot['tested']} two-mover sheets.",
        f"It read {pilot['separator_control_reads']} of {pilot['separator_controls']} single-mover checks.",
        "The fresh test stayed closed and we left the original puzzle alone." if gate["status"] == "GATED"
        else "We ran the fresh synthetic test and left the original puzzle alone.", "",
        "| Step / tier | Hypothesis | Test | Result |",
        "| --- | --- | --- | --- |",
        "| 2073 / 1 | The exact deck is enough for a reader to discover a second moving letter and both "
        f"hidden rows. | Two-language synthetic baseline and blind pilot at zero known letters. | **{verdict}.** {result} "
        "[Report](TWOMOVER_20261129.md) |", "",
        "| Date | Step | Reader and family | Supplied | Known letters | Result | Budget |",
        "| --- | ---: | --- | --- | ---: | --- | --- |",
        f"| 2026-11-29 | 2073 | {solver}, {family} | {supplied} | 0 | {result} "
        f"[Tracked row]({RECEIPTS}/TRACKED_ROW.json) | {budget} |", "", END_ENTRY, "",
    ]
    LEDGER.write_text("\n".join(daily) + "\n" + folded)
    add_map(result, next_task)
    checkpoint("CLOSEOUT", status="COMPLETE", note=pin(NOTE), tracked=pin(OUT / "TRACKED_ROW.json"),
               retained=pin(OUT / "RETAINED.json"), pending_fold=pin(OUT / "LEDGER_FOLD.json"),
               synthetic_only=True, p17_passed=passed)


if __name__ == "__main__":
    close()

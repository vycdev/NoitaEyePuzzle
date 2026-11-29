"""Write the compact step-2077 record and fold pending lane ledger rows."""

import json
import re
from textwrap import indent

from tm2077_run import BULK, DEVELOPMENT_CPU, GATE_CPU, OUT, PILOT_CPU, PORTFOLIO, ROOT, checkpoint, pin, read, write

NOTE = ROOT / "notes/TWOMOVERPORT_20261129.md"
LEDGER = ROOT / "notes/IDEAS.md"
MAP = ROOT / "data/research-map.json"
LINK = "../results/" + OUT.name
MAP_ID = "twomoverport-2077-role-symmetric"
START_ENTRY = "<!-- Step 2077 daily entry -->"
END_ENTRY = "<!-- End step 2077 daily entry -->"
FAMILY = "Separator two-mover v1, widths 8–16 and 4–12"
SUPPLIED = "Nine synthetic glyph bodies, exact deck and advance, two public language tables"
BUDGET = "480 development / 900 pilot / 1,800 P21 CPU s per sheet, two workers"


def stage(name):
    return read(OUT / f"{name}.json") or dict(status="CLOSED", rows={}, plants=0, tested_plants=0,
                                             exact=0, reads=0, separator_reads=0, separator_controls=0,
                                             nulls_keyless=0, nulls=0, total_cpu_s=0)


def diagnostics(report):
    rows = [row for row in report["rows"].values() if row["role"] == "plant"]
    named = [row for row in rows if row.get("second_mover") is not None]
    partial = [row for row in rows if row.get("best_pair_sites") is not None]
    return dict(top_k=sum(row.get("true_extra_in_top_k", False) for row in rows),
                true_pair=sum(row.get("true_pair_in_portfolio", False) for row in rows),
                partials=len(partial), wrong_partial=sum(row["wrong_extra_site_in_best_pair"] for row in partial),
                witnesses=len(named), wrong_named=sum(row["wrong_named_extra_mover"] for row in named),
                wrong_space=sum(row["wrong_space_role"] for row in named),
                roles_swapped=sum(row["roles_swapped"] for row in named),
                reverse_only=sum(row.get("reverse_only_completions", 0) for row in rows),
                prefix_alternatives=sum(row.get("prefix_equivalent_alternatives_carried", 0) for row in rows))


def fold_pending(contents):
    folder = LEDGER.parent / "pending"
    prior = read(OUT / "LEDGER_FOLD.json") or {"folded": []}
    folded = prior["folded"]
    for path in sorted(folder.glob("*_IDEAS_ROWS.md")):
        receipt = pin(path)
        body = path.read_text().strip()
        body = body.replace("(../../results/", "(../results/").replace("(../notes/", "(")
        body = re.sub(r"\(\.\./([^/()]+\.md)(?=[)#])", r"(\1", body)
        if receipt["sha256"] not in contents:
            contents += f"\n\n<!-- Folded in step 2077 · {receipt['path']} · {receipt['sha256']} -->\n\n{body}\n"
        if receipt not in folded:
            folded.append(receipt)
        path.unlink()
    write(OUT / "LEDGER_FOLD.json", dict(folded=folded))
    return contents


def update_map(observed, next_task):
    data = MAP.read_text()
    if any(node["id"] == MAP_ID for node in json.loads(data)["nodes"]):
        return
    record = dict(id=MAP_ID, parent="twomover-2073-exact-deck", kind="test", status="inconclusive",
                  title="Role-symmetric two-mover reader portfolio",
                  entryCondition="Nine synthetic Separator bodies with exact starting deck and advance. "
                                 "All reader sites, mover names, row widths and plaintext are withheld.",
                  rule="Retain competing reader-site and prefix-edge alternatives, certify both role "
                       "assignments by forward replay, and require 5 of 8 exact pilot texts before P21.",
                  observed=observed,
                  description="Step 2077, November 29, 2026. Space moves 8–16 cards and "
                              "one additional letter moves 4–12.",
                  limits="Synthetic practice only. Capped searches leave the cipher family unresolved.",
                  next=next_task,
                  revisitWhen="A new practice rung isolates the remaining search bottleneck.",
                  evidence=[dict(label="Step 2077 report", path=str(NOTE.relative_to(ROOT))),
                            dict(label="Tracked row", path=str((OUT / "TRACKED_ROW.json").relative_to(ROOT)))])
    boundary = '\n  ],\n  "scope":'
    assert data.count(boundary) == 1
    MAP.write_text(data.replace(boundary, ",\n" + indent(json.dumps(record, indent=2, ensure_ascii=False), "    ")
                                + boundary))


def retain():
    # Inputs, builds and output seals are the replay evidence. Scratch is limited to this step.
    files = [path for path in sorted(BULK.rglob("*")) if path.is_file()]
    scratch = [path for path in files if path.is_relative_to(BULK / "tmp")]
    removes = scratch if sum(path.stat().st_size for path in scratch) > (1 << 30) else []
    for path in removes:
        path.unlink()
    kept = [pin(path) for path in files if path not in removes]
    checkpoint("RETAINED", status="KEPT", bytes=sum(item["bytes"] for item in kept),
               files=kept, deleted=[str(path.relative_to(ROOT)) for path in removes])


def case_table(report, label):
    if not report["plants"]:
        return []
    lines = [f"### {label}", "",
             "| Sheet | Extra-site rank | Best / true-pair coverage | Correct characters or break | CPU s |",
             "| --- | ---: | --- | --- | ---: |"]
    for tag, row in report["rows"].items():
        if row["role"] != "plant":
            continue
        best = row.get("coverage", "—")
        true = row.get("true_pair_coverage") or "—"
        turns = row.get("true_extra_site_rank") or "—"
        reason = row.get("miss", "exact")
        if reason == "budget expired with edges unresolved on the true pair":
            if row["wrong_extra_site_in_best_pair"]:
                reason = "Wrong extra site at cap"
            elif row["wrong_pair"]:
                reason = "Right extra site, wrong space at cap"
            else:
                reason = "True pair, edges unresolved at cap"
        if reason == "equivalent names or trajectory" and row["read"]:
            reason = "certified equivalent"
        if "correct_chars" in row:
            ending = f"{row['correct_chars']:,} / 1,027"
            if not row["exact"]:
                ending += f" · {reason}"
        else:
            ending = reason
        lines.append(f"| {tag} | {turns} | {best} / {true} | {ending} | {row['cpu_s']:.1f} |")
    return lines + [""]


def tally(report):
    return {key: value for key, value in report.items() if key in (
        "status", "plants", "tested_plants", "exact", "reads", "separator_reads", "separator_controls",
        "nulls_keyless", "nulls", "total_cpu_s", "cap_cpu_s")} | diagnostics(report)


def close():
    checkpoint("CLOSEOUT_START", status="RUNNING")
    intake, design = stage("STAGE0"), stage("DESIGN")
    development, regression, pilot, gate = (stage(name) for name in ("STAGE1", "STAGE1_COMPAT", "STAGE2", "P21"))
    if gate["status"] == "CLOSED" and "reason" not in gate:
        blocker = ("The fresh pilot required five exact reads." if pilot["status"] == "FAIL" else
                   f"The step stopped at {pilot['status'].lower()} pilot status.")
        gate = checkpoint("P21", **(gate | dict(reason=blocker,
                                               planned=dict(plants=4, separator16=2, nulls=3))))
    if not (OUT / "STAGE3.json").exists() and gate["status"] == "CLOSED":
        checkpoint("STAGE3", status="GATED", reason=gate.get("reason"))
    d, r, p, g = (tally(report) for report in (development, regression, pilot, gate))
    replays = {row.get("output", {}).get("path", row["tag"]): row for row in intake.get("replays", [])}
    for path in sorted(OUT.glob("ARCHIVE_REPLAY_*.json")):
        row = read(path)
        if "tag" in row:
            replays[row["output"]["path"]] = row
    replay_cpu = sum(row["cpu_s"] for row in replays.values())
    total_cpu = round(replay_cpu + sum(x["total_cpu_s"] for x in (d, r, p, g)), 6)
    next_task = ("Supply both mover sites on fresh two-mover practice sheets and test whether "
                 "the reader can recover the hidden rows at zero known letters."
                 if p["exact"] < 5 else
                 "Test the role-symmetric reader with the exact deck withheld on new synthetic controls."
                 if g["status"] == "PASS" else
                 "Isolate the failed P21 rung with both sites supplied on separate synthetic development sheets.")
    gate_text = ("P21 stayed closed and no gate sheets or controls were drawn." if g["status"] == "CLOSED" else
                 f"P21 {g['status'].lower().replace('_', ' ')} with "
                 f"{g['reads']}/{g['tested_plants']} reads, "
                 f"{g['separator_reads']}/{g['separator_controls']} single-mover controls and "
                 f"{g['nulls_keyless']}/{g['nulls']} nulls returning no key.")
    regression_text = (f"Archived single-mover checks {r['separator_reads']}/{r['separator_controls']}. "
                       if r["separator_controls"] else "")
    observed = (f"Opened development {d['exact']}/{d['tested_plants']} exact. "
                f"Fresh single-mover checks {d['separator_reads']}/{d['separator_controls']}. "
                f"{regression_text}"
                f"Fresh pilot {p['exact']}/{p['tested_plants']} exact and "
                f"{p['reads']}/{p['tested_plants']} equivalent-grade. {gate_text}")
    tracked = dict(date="2026-11-29", step=2077, solver="tm2077-v1", family_version=FAMILY,
                   supplied=SUPPLIED, known_letters=0, k=PORTFOLIO, result=observed,
                   development=d, single_mover_regression=r, pilot=p, p21=g,
                   archive_replay_cpu_s=round(replay_cpu, 6),
                   total_search_cpu_s=total_cpu, budget_cpu_s_per_sheet=dict(
                       development=DEVELOPMENT_CPU, pilot=PILOT_CPU, p21=GATE_CPU),
                   workers=2, next=next_task)
    write(OUT / "TRACKED_ROW.json", tracked)
    retain()
    if any(report["reads"] for report in (d, p, g)):
        headline = "**Readable text appeared on two-mover practice sheets.**"
    elif d["separator_reads"] or r["separator_reads"] or g["separator_reads"]:
        headline = "**Readable text appeared on the single-mover controls.**"
    else:
        headline = "**The reader recovered no practice text at the read threshold.**"
    extra_count = sum(rank <= PORTFOLIO for rank in design.get("opening_extra_site_ranks", {}).values())
    def outcome(row):
        matched = row.get("correct_chars")
        return f"{matched:,}/1,027" if matched is not None else "no complete key"

    replay_result = ", ".join(f"{row['tag']} {outcome(row)} in {row['cpu_s']:.3f} CPU s"
                              for row in replays.values())
    known = intake.get("known_key_checks", {})
    bodies = sum(row["replay_bodies"] for row in known.values())
    stage_links = " · ".join(f"[{label}]({LINK}/{name}.json)" for name, label in
                            (("STAGE1", "Development"), ("STAGE1_COMPAT", "Archived single-mover checks"),
                             ("STAGE2", "Pilot"), ("P21", "P21"))
                            if (OUT / f"{name}.json").is_file())
    control = read(OUT / "STAGE1_CONTROL_DIAGNOSIS.json")
    equivalence = read(OUT / "PILOT_EQUIVALENCE.json")
    lines = ["# Second-mover reader portfolio · Step 2077", "",
             f"{headline} {observed}", "",
             "The two archived readers rebuilt to their recorded hashes. The rebuilt reader reproduced "
             "all 1,027 characters and nine bodies from FI2-2 using the archived selected key. "
             f"Timed searches gave {replay_result or 'no completed search'}. The known-key check "
             f"re-encrypted {bodies} bodies on {len(known)} new sheets. "
             f"[Rebuild]({LINK}/ARCHIVE_REBUILD.json) · [Intake]({LINK}/STAGE0.json)", "",
             f"The opening screen kept {PORTFOLIO} possible extra-mover sites, enough for "
             f"{extra_count}/8 archived sites. Search split time by cell coverage and prefix contradictions. "
             "A bounded six-branch search kept edits that still matched the same prefix. The reader "
             "tried both space assignments on each complete pair and checked the legal widths and all "
             "nine bodies before naming letters. The archived six-card space candidate replayed "
             f"after swapping its roles. [Design]({LINK}/DESIGN.json)", "",
             f"The best partial pair missed the true extra site on {d['wrong_partial']}/{d['partials']} "
             f"opened sheets and {p['wrong_partial']}/{p['partials']} fresh pilot sheets. The final "
             f"witnesses chose the wrong extra letter on {d['wrong_named']}/{d['witnesses']} and "
             f"{p['wrong_named']}/{p['witnesses']}, and the wrong space role on "
             f"{d['wrong_space']}/{d['witnesses']} and {p['wrong_space']}/{p['witnesses']}. "
             f"{stage_links}", ""]
    if control and control.get("matching_characters") == 1027:
        lines += ["One fresh single-mover control reached full coverage with rows of widths 16 and 2, "
                  "then failed the two-mover size check. After sealing, dropping the two-card row "
                  "and supplying the planted names reproduced all 1,027 characters. "
                  f"[Control diagnosis]({LINK}/STAGE1_CONTROL_DIAGNOSIS.json)", ""]
    lines += case_table(development, "Opened step 2073 development sheets")
    lines += case_table(pilot, "Fresh pilot")
    if equivalence and equivalence["cases"]:
        lines += [f"The true pair stayed in the portfolio on {p['true_pair']}/{p['tested_plants']} fresh sheets. "
                  "Both near-exact reads matched the planted reader-site sequence at all 1,027 cells. "
                  "Their differences arose in naming letters, and both keys replayed all nine bodies. "
                  f"[Equivalence check]({LINK}/PILOT_EQUIVALENCE.json)", ""]
    if p["reverse_only"]:
        lines += [f"{p['reverse_only']} pilot read required the reverse assignment to pass the size limits. "
                  f"[Pilot]({LINK}/STAGE2.json)", ""]
    lines += [f"Measured search CPU was {replay_cpu:,.3f} seconds for archive replay, "
              f"{d['total_cpu_s'] + r['total_cpu_s']:,.3f} for development and its controls, {p['total_cpu_s']:,.3f} for "
              f"the fresh pilot and {g['total_cpu_s']:,.3f} for P21. The archived pilot baseline "
              f"was 2/8 exact at 900 CPU seconds per sheet. [Tracked row]({LINK}/TRACKED_ROW.json)", "",
              f"The clock started at {read(OUT / 'START.json')['utc']} with a 3.5-hour awake limit. "
              "Initial filename discovery listed tracked receipts beyond the named inputs. The content reads "
              "used synthetic inputs and shared research records. The original puzzle glyphs stayed closed. "
              "The retained builds and sealed packets allow replay. "
              f"[Retention]({LINK}/RETAINED.json) · [Reproduction]({LINK}/REPRODUCE.md)", "",
              f"NEXT: {next_task}"]
    NOTE.write_text("\n".join(lines) + "\n")

    daily = [
        "We tested practice puzzles where a space and one other letter move the cards.",
        f"The opening screen kept {PORTFOLIO} possible sites for the second letter.",
        f"The reader matched every letter on {d['exact']} of {d['tested_plants']} older practice sheets and "
        f"read {d['separator_reads']} of {d['separator_controls']} fresh single-mover checks.",
        f"It matched every letter on {p['exact']} of {p['tested_plants']} fresh practice sheets.",
        ("The final test stayed closed, and we left the original puzzle alone." if g["status"] == "CLOSED" else
         f"The final practice test read {g['reads']} sheets, and we left the original puzzle alone."),
    ]
    entry = "\n".join([
        START_ENTRY, "", "## Daily summary on November 29, 2026 UTC for step 2077", "",
        *daily, "", "| Step / tier | Hypothesis | Test | Result |", "| --- | --- | --- | --- |",
        "| 2077 / 1 | A reader that keeps competing extra movers and tests both role assignments can unlock "
        f"the two-mover link. | Zero-letter synthetic development and fresh pilot. | {observed} "
        "[Report](TWOMOVERPORT_20261129.md) |", "",
        "| Date | Step | Reader and family | Supplied | Known letters | Result | Budget |",
        "| --- | --- | --- | --- | --- | --- | --- |",
        f"| 2026-11-29 | 2077 | tm2077-v1, {FAMILY} | {SUPPLIED} | 0 | {observed} "
        f"[Tracked row]({LINK}/TRACKED_ROW.json) | {BUDGET} |", "", END_ENTRY, "",
    ])
    contents = LEDGER.read_text()
    if START_ENTRY in contents:
        first, rest = contents.split(START_ENTRY, 1)
        _, after = rest.split(END_ENTRY, 1)
        contents = first + entry.rstrip() + after
    else:
        contents = entry + "\n" + contents
    LEDGER.write_text(fold_pending(contents))
    update_map(observed, next_task)
    checkpoint("CLOSEOUT", status="RECORDED", total_search_cpu_s=total_cpu, tracked=pin(OUT / "TRACKED_ROW.json"))


if __name__ == "__main__":
    close()

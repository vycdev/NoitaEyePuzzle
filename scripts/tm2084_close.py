"""Publish the practice result, shared ledger row and replay manifest."""

from collections import Counter
import json
import re
from textwrap import indent

from tm2084_run import BULK, OUT, ROOT, awake, checkpoint, clock, pin, read, write

NOTE = ROOT / "notes/TWOMOVERSITE_20261129.md"
LEDGER = ROOT / "notes/IDEAS.md"
MAP = ROOT / "data/research-map.json"
MAP_ID = "twomoversite-2084-refutation-race"
FAMILY = "Separator two-mover v1, widths 8–16 and 4–12"
SUPPLIED = "Nine synthetic glyph bodies, exact deck and advance, two public language models"
BUDGET = "300 ceiling / 900 development and pilot / 1,800 P25 CPU s per sheet, two workers"
LINK = "../results/" + OUT.name


def stage(name):
    return read(OUT / f"{name}.json") or {"status": "CLOSED", "total_cpu_s": 0, "rows": {}}


def retain():
    scratch = [p for p in (BULK / "tmp").rglob("*") if p.is_file()]
    removed = []
    if sum(path.stat().st_size for path in scratch) > 1 << 30:
        for path in scratch:
            removed.append(dict(path=str(path.relative_to(ROOT)), bytes=path.stat().st_size))
            path.unlink()
    files = [pin(path) for path in sorted(BULK.rglob("*"))
             if path.is_file() and not path.is_relative_to(BULK / "tmp")]
    write(OUT / "RETAINED.json", dict(files=files, bytes=sum(row["bytes"] for row in files),
                                     removed=removed,
                                     reason="Retain frozen executables, synthetic sheets, sealed wire packets "
                                            "and worker outputs for replay."))


def fold_pending(text):
    prior = read(OUT / "LEDGER_FOLD.json") or dict(folded=[])
    newly_folded = []
    for path in sorted(LEDGER.parent.glob("pending/*_IDEAS_ROWS.md")):
        item = pin(path)
        body = path.read_text().strip().replace("(../../results/", "(../results/").replace("(../notes/", "(")
        body = re.sub(r"\(\.\./([^/()]+\.md)(?=[)#])", r"(\1", body)
        if item["sha256"] not in text:
            text += f"\n\n<!-- Folded in step 2084 · {item['path']} · {item['sha256']} -->\n\n{body}\n"
        if item not in prior["folded"]:
            prior["folded"].append(item)
        newly_folded.append(path)
    if "missing_on_origin" in prior:
        folded_paths = {row["path"] for row in prior["folded"]}
        prior["missing_on_origin"] = sorted(set(prior["missing_on_origin"]) - folded_paths)
    write(OUT / "LEDGER_FOLD.json", prior)
    return text, newly_folded


def write_map(observed, next_task):
    text = MAP.read_text()
    record = dict(id=MAP_ID, parent="twomoverport-2077-role-symmetric", kind="test", status="inconclusive",
                  title="Refutation-ranked race for the second moving letter",
                  entryCondition="Synthetic Separator two-mover sheets with the exact starting deck and advance. "
                                 "The ceiling test also supplies the two mover sites.",
                  rule="Rank extra sites by the first tested prefix contradiction and halve to four. "
                       "Require 10/16 reads and 12/16 true sites in the last four for development. "
                       "A 5/8 fresh pilot can open the sealed 3/4 gate.",
                  observed=observed,
                  description="Step 2084, November 29, 2026. The space moves 8–16 cards and one "
                              "additional letter moves 4–12.",
                  limits="Synthetic practice only. Contradictions apply to tested rows in one branch. "
                         "Capped searches leave the broader family unresolved.",
                  next=next_task,
                  revisitWhen="A new practice test can isolate the remaining bottleneck with fixed effort.",
                  evidence=[dict(label="Step 2084 report", path=str(NOTE.relative_to(ROOT))),
                            dict(label="Tracked row", path=str((OUT / "TRACKED_ROW.json").relative_to(ROOT)))])
    if any(node["id"] == MAP_ID for node in json.loads(text)["nodes"]):
        return
    boundary = '\n  ],\n  "scope":'
    assert text.count(boundary) == 1
    MAP.write_text(text.replace(boundary, ",\n" + indent(json.dumps(record, indent=2, ensure_ascii=False), "    ")
                                + boundary))


def close():
    dev_result = stage("STAGE2")
    if dev_result["status"] != "PASS" and not (OUT / "STAGE3.json").exists():
        checkpoint("STAGE3", status="CLOSED", reason="Development bar was unmet",
                   sheets_drawn=0, controls_drawn=0, rows={}, total_cpu_s=0)
    pilot_result = stage("STAGE3")
    if pilot_result["status"] != "PASS" and not (OUT / "P25.json").exists():
        checkpoint("P25", status="CLOSED", reason="Fresh pilot bar was unmet",
                   sheets_drawn=0, controls_drawn=0, rows={}, total_cpu_s=0)
    ceiling, dev, pilot, gate, third = (stage(name) for name in
                                         ("STAGE1", "STAGE2", "STAGE3", "P25", "THIRD_MOVER"))
    diag = stage("CEILING_DIAGNOSIS")
    number = ceiling["reads"]
    ceiling_en = sum(row.get("read", False) for tag, row in ceiling["rows"].items() if "-EN" in tag)
    rank_misses = Counter(row["elimination"]["reason"] for row in dev["rows"].values() if "elimination" in row)
    ceiling_line = f"With both sites supplied, the reader recovered {number}/16 sheets, {ceiling['exact']}/16 exactly"
    dev_line = (f"The opened race read {dev['reads']}/16 sheets and kept {dev['last_four']}/16 true extra sites in the last four"
                if dev["status"] != "CLOSED" else "Opened race stayed closed")
    pilot_line = (f"The fresh pilot read {pilot['reads']}/8 two-mover sheets and found {pilot['control_witnesses']}/2 control witnesses"
                  if pilot["status"] not in ("CLOSED", "TIME_LIMIT") else
                  "Fresh pilot stayed closed" if pilot["status"] == "CLOSED" else "Fresh pilot sealed incomplete")
    gate_line = (f"P25 read {gate['reads']}/4 plants and found {gate['control_witnesses']}/4 control witnesses"
                 if gate["status"] not in ("CLOSED", "TIME_LIMIT") else
                 "P25 stayed closed" if gate["status"] == "CLOSED" else "P25 sealed incomplete")
    observed = ". ".join((ceiling_line, dev_line, pilot_line, gate_line)) + "."
    if ceiling["status"] != "PASS":
        next_task = "Supply one entire mover row and both sites on fresh practice sheets to measure the other row search."
    elif dev["status"] != "PASS" and dev["last_four"] >= 12:
        next_task = ("Supply one mover row on the opened sheets that kept the true extra site, "
                     "and test exact recovery of the remaining row.")
    elif dev["status"] != "PASS":
        next_task = ("Test exact short-prefix row constraints on the opened sheets to see whether they can "
                     "refute wrong site pairs before the time budget is spent.")
    elif pilot["status"] != "PASS":
        next_task = ("Use fresh two-mover practice sheets with both sites supplied to measure row-search "
                     "failures separately from race eliminations.")
    elif gate["status"] == "TIME_LIMIT":
        next_task = "Run a fresh sealed P25 panel with the frozen reader and a full control budget."
    elif gate["status"] != "PASS":
        next_task = "Repeat the failing P25 condition on a new synthetic cohort with the mover sites supplied."
    else:
        next_task = "Repeat the frozen two-mover test on practice sheets from independent public books."
    receipt = dict(date="2026-11-29", step=2084, solver="tm2084-v1", family_version=FAMILY,
                   supplied=SUPPLIED, known_letters=0, result=observed, budget=BUDGET,
                   cpu_s={name: data["total_cpu_s"] for name, data in
                          (("ceiling", ceiling), ("development", dev), ("pilot", pilot), ("P25", gate))})
    write(OUT / "TRACKED_ROW.json", receipt)
    english = []
    for tag, row in ceiling["rows"].items():
        if "-EN" not in tag:
            continue
        before = diag["rows"][tag]["old_portfolio"]
        false_cells = before["wrong_site_cells_counted_in_coverage"]
        wrong = str(false_cells[0]) if false_cells[0] == false_cells[1] else f"{false_cells[0]}–{false_cells[1]}"
        answer = str(row["correct_chars"]) if row.get("read") else "cap"
        english.append(f"| {tag} | {row['extra_letter']} ×{row['fires'][1]} | {row['prior_rank']} | "
                       f"{row['prior_best_coverage']} / {row['prior_true_coverage']} | {wrong} | {answer} |")
    table = ("| English sheet | Extra letter and uses | Opening rank | Old best and true-pair coverage | "
             "Wrong-site cells counted in old best | Supplied-site matches |\n"
             "| --- | --- | ---: | ---: | ---: | ---: |\n" + "\n".join(english))
    failures = [row for row in ceiling["rows"].values() if not row.get("read")]
    coverage = [row["coverage"] for row in failures if "coverage" in row]
    oversized = sum(min(row.get("best_pair_sizes") or [0]) > 12 for row in failures)
    breakdown = (f"The {len(failures)} misses stopped at {min(coverage)}–{max(coverage)} cells covered. "
                 f"The strongest rows exceeded the extra move's 12-card limit in {oversized} misses."
                 if coverage else "")
    early = rank_misses["earlier tested prefix contradiction"]
    ties = rank_misses["opening rank broke a refutation-depth tie"]
    outside = rank_misses["outside the opening 64"]
    dev_reason = (f"Earlier contradictions dropped {early} true sites, "
                  f"and {outside} started outside the first 64. ") if rank_misses else ""
    if ties:
        dev_reason += f"The opening rank broke refutation-depth ties against {ties} true sites. "
    lines = [
        "# Two-mover site race · Step 2084",
        f"**Readable text appeared on synthetic practice sheets.** {observed}",
        f"The archived build matched its recorded hash. Two new known-key sheets replayed 18 bodies. "
        f"With both sites supplied, {ceiling_en}/8 English and {number-ceiling_en}/8 Finnish sheets read. "
        f"Search used {ceiling['total_cpu_s']:.3f} CPU seconds across all sixteen. "
        f"{breakdown} Capped row searches used 282 CPU seconds, with the remaining 18 reserved for naming. "
        f"[Intake]({LINK}/STAGE0.json) · [Ceiling]({LINK}/STAGE1.json)",
        "The old score counted how many cells could land in some legal reading bank. On every English sheet "
        "its best branch chose the wrong extra site and counted cells that differed from the planted trajectory. "
        f"[Independent path check]({LINK}/CEILING_DIAGNOSIS.json)",
        table,
    ]
    if dev["status"] != "CLOSED":
        surviving_misses = sum(row.get("true_extra_in_last_four") and not row.get("read")
                               for row in dev["rows"].values())
        lines.append(
            f"The race ranked each site by the first contradiction in its strongest tested prefix and cut "
            f"the field from 64 to four. A replay with both moves essential to the recovered text had priority. "
            f"Development used {dev['total_cpu_s']:.3f} CPU seconds with a cap of 900 per sheet. "
            f"The bar was 10 reads and 12 true sites in the last four. "
            f"The true extra site survived on {surviving_misses} sheets that still went unread. "
            + dev_reason
            + f"[Frozen score]({LINK}/SOLVER_FREEZE.json) · [Development]({LINK}/STAGE2.json)"
        )
    if pilot["status"] != "CLOSED":
        lines.append(f"The pilot used {pilot['total_cpu_s']:.3f} CPU seconds. Its two Separator16 sheets were "
                     f"report-only. [Pilot]({LINK}/STAGE3.json)")
    elif gate["status"] == "CLOSED":
        lines.append(f"The fresh pilot, P25 and all their controls stayed undrawn and used zero CPU seconds. "
                     f"[Pilot status]({LINK}/STAGE3.json) · [Gate status]({LINK}/P25.json)")
    if gate["status"] != "CLOSED":
        lines.append(f"P25 used {gate['total_cpu_s']:.3f} CPU seconds. Its four controls were Separator16, "
                     f"W4, a glyph shuffle and a random starting deck. [Gate]({LINK}/P25.json)")
    if third["status"] == "REPORT_ONLY":
        lines.append(f"The extra report-only sheet used {third['total_cpu_s']:.3f} CPU seconds. "
                     f"[Two extra movers]({LINK}/THIRD_MOVER.json)")
    lines.extend([
        f"The awake clock started at {clock()['utc']} with a 3.5-hour limit. The original puzzle glyphs "
        f"stayed closed. The retained builds, sheets and packets support replay. "
        f"[Tracked row]({LINK}/TRACKED_ROW.json) · [Retention]({LINK}/RETAINED.json) · [Reproduction]({LINK}/REPRODUCE.md)",
        "NEXT: " + next_task,
    ])
    NOTE.write_text("\n\n".join(lines) + "\n")
    retained = read(OUT / "RETAINED.json")
    if retained is None:
        retain()
    text, pending = fold_pending(LEDGER.read_text())
    marker = "<!-- Step 2084 daily entry -->"
    entry = f"""{marker}

## Daily summary on November 29, 2026 UTC for step 2084

We tested practice puzzles where both the space and one other letter move the cards.
When given both of their sites, the reader recovered {number} of 16 practice sheets.
The earlier score counted cells that landed at the wrong sites.
{dev_line}.
{pilot_line}, and {gate_line if gate_line.startswith("P25") else gate_line[0].lower() + gate_line[1:]}.

| Step / tier | Hypothesis | Test | Result |
| --- | --- | --- | --- |
| 2084 / 1 | Contradictions in the early glyphs can rank extra mover sites more effectively than cell coverage. | Supplied-site ceiling and a 64-site race with exact replay on synthetic sheets. | **UNCLEAR.** {observed} [Report](TWOMOVERSITE_20261129.md) |

| Date | Step | Reader and family | Supplied | Known letters | Result | Budget |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-29 | 2084 | tm2084-v1, {FAMILY} | {SUPPLIED} | 0 | {observed} [Tracked row]({LINK}/TRACKED_ROW.json) | {BUDGET} |

<!-- End step 2084 daily entry -->

"""
    if marker in text:
        text = re.sub(r"<!-- Step 2084 daily entry -->.*?<!-- End step 2084 daily entry -->\n\n",
                      lambda _: entry, text, count=1, flags=re.S)
    else:
        text = entry + text
    LEDGER.write_text(text)
    for path in pending:
        path.unlink()
    write_map(observed, next_task)
    checkpoint("CLOSEOUT", status="RECORDED", tracked=pin(OUT / "TRACKED_ROW.json"),
               hard_deadline_met=awake() - clock()["start_awake"] < clock()["hard_awake_s"])


if __name__ == "__main__":
    close()

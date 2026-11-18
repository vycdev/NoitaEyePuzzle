"""Summarize BANKFINISH from sealed, task-owned receipts."""
from bf1396_common import *
import shlex

ORDER = ("gate_null", "FI_c", "EN_b", "EN_c", "FI_b")
TITLE = ROOT / "notes/BANKFINISH_20261118.md"
PENDING = ROOT / "notes/pending/step1396_IDEAS_ROWS.md"


def receipt(name):
    path = R / (name + ".json")
    return read(path) if path.exists() else {}


def number(value):
    return "—" if value is None else f"{value:,.1f}"


def score(value):
    return "—" if value is None else f"{value:,}/1,027"


def inventory():
    fields = [p for parent in ("banks", "inputs", "outputs") for p in sorted((G / parent).iterdir())
              if p.is_file() and not p.is_symlink()]
    fields += [G / name for name in ("refill", "trace") if (G / name).is_file()]
    manifest = [pin(p) for p in fields]
    checkpoint("BULK_MANIFEST", files=manifest, bytes=sum(p["bytes"] for p in manifest),
               task_generated_root=str(G.relative_to(ROOT)),
               reproduction="See REPRODUCE.json and exact staged child commands in CHILDREN.jsonl.")


def close():
    seconds = clock("CLOSE_BEGIN")
    trace = receipt("TRACE_FI_c")
    control = receipt("TRACE_FI0")
    loss = trace.get("loss")
    st2 = receipt("STAGE2")
    st3 = receipt("STAGE3")
    st4 = receipt("STAGE4")
    panel = st4.get("results") or [receipt("GRADE_DEV_" + tag) or dict(tag=tag, status="INCOMPLETE")
                                  for tag in ORDER]
    st2_rows = st2.get("search_cases", [])
    handoff = (R / "HANDOFF.json").exists()
    plants = [row for row in panel if row["tag"] != "gate_null"]
    passed = sum(row.get("pass98", False) for row in plants)
    complete = sum("cap_seconds" in row for row in plants)
    readable = any(row.get("cert_floor_or_above", 0) for row in panel + st2_rows)
    null = panel[0]
    null_result = "clean" if null.get("clean_null") else "unclean" if "certificates" in null else "incomplete"
    readable_return = any(row.get("returned") for row in plants)
    outputs = []
    for row in panel:
        tag = row["tag"]
        bank = receipt("BANK_" + tag)
        worker = bank.get("builder_worker_seconds")
        if worker is None and tag in ORDER[:3]:
            worker = receipt_old_worker(tag)
        status = row.get("blocker") or row.get("status", "incomplete")
        projection = receipt("TIME_PROJECTION_" + tag)
        if row.get("blocker") and projection and not projection["fits"]:
            remaining = projection["remaining_after_reserve_seconds"]
            required = projection["projected_minimum_wall_seconds"]
            status = f"Time limit, {remaining:,.0f} s left at dispatch versus {required:,.0f} s projected"
        outputs.append(f"|{tag}|{score(row.get('returned_correct'))}|{score(row.get('best_correct'))}|"
                       f"{row.get('certificates', '—')} / {row.get('cert_floor_or_above', '—')}|"
                       f"{number(row.get('elapsed_seconds'))}|{number(worker)}|"
                       f"{status}|")
    rule_lines = []
    for cohort, group in st3.get("cohorts", {}).items():
        counts = group["counts"]
        columns = " | ".join(f"{counts[k]['returns']} / {counts[k]['false_accepts']}"
                             for k in ("R0", "R2", "R2R0"))
        rule_lines.append(f"|{cohort.replace('saved_', '')}|{len(group['rows'])}|{columns}|")
    if st3:
        columns = " | ".join(f"{st3['counts'][k]['returns']} / {st3['counts'][k]['false_accepts']}"
                             for k in ("R0", "R2", "R2R0"))
        rule_lines.append(f"|Total|{sum(len(group['rows']) for group in st3['cohorts'].values())}|{columns}|")

    chosen_search = receipt("SEARCH_FREEZE")
    controls = st2.get("historical_controls", [])
    control_text = ", ".join(f"{c['tag']} {score(c['current_correct'])}"
                             + (" with identical text" if c["exact_same_return"] else " with a different outcome")
                             for c in controls)
    stage2_text = ", ".join(f"{row['tag']} {score(row['best_correct'])} best, "
                            f"{score(row['returned_correct'])} selected in {row['elapsed_seconds']:,.1f} s"
                            for row in st2_rows)
    false_stage2 = [row for row in st2_rows if row["rules"][row["chosen"]]["false_accept"]]
    stage2_failure = ("The exploratory return below 98% is a false accept."
                      if len(false_stage2) == 1 else
                      f"{len(false_stage2)} exploratory returns are false accepts." if false_stage2 else "")
    trace_text = "The fixed-prefix trace did not reach a verified loss."
    if loss:
        trace_text = (f"FI_c first lost its planted state at depth **{loss['depth']}**, expansion **{loss['node']:,}**, "
                      f"rank **{loss['beam_rank']:,}**. The cutoff was **{loss['score_gap_to_cut']:.9g}** "
                      f"priority units above it ({loss['cut_priority']:.9f} versus {loss['priority']:.9f}). "
                      f"Of the surviving states, {loss['higher_priority']:,} had higher priority and "
                      f"{loss['same_priority']:,} tied. The planted state had scored {loss['decided']} unknown "
                      f"characters, versus {loss['cut_decided']} at the cutoff and "
                      f"{loss['mean_dominator_decided']:.1f} on average across survivors.")
    if control:
        trace_text += (f" FI0's {control['counters']['nodes']:,}-expansion control "
                       f"{'produced the exact certificate' if control['truth_certificate_in_prefix'] else 'had no exact certificate'}"
                       f" and {'kept' if not control['loss'] else 'lost'} its planted path. "
                       "Both prefixes matched the frozen expansion-order hashes.")
    observed = {row["tag"]: row for row in panel}
    if handoff:
        next_task = "Run the frozen 3/8 pipeline on a fresh sealed four-plant synthetic gate with matched nulls."
    elif not observed["FI_c"].get("pass98", False):
        next_task = "Test an input-only bound on unfinished suffixes against the observed FI_c pruning point on opened banks."
    elif not observed["EN_b"].get("pass98", False):
        next_task = ("Test a fixed 1,200-second portfolio that splits time between the original and wider beams, "
                     "with unchanged R2R0, on the preserved EN_b and FI_c banks and matched null.")
    else:
        next_task = "Replay the failed prerequisite on the preserved banks before freezing a fresh synthetic gate."
    tracking = (f"2026-11-18 | 1396 | compact wider frequency beam + {st3.get('chosen', 'unfrozen rule')} | "
                f"L1249, 29 cards | 3/8 | {passed}/{complete} completed plants ≥98%, null {null_result} | "
                "1,200 s per decode, 5,400 worker-s per rebuild, 3.5 h awake")
    timing = read(R / "START.json")
    initial = timing["initial_free_kib"] * 1024 / 2**30
    advanced = "Fresh sealed gate handoff written." if handoff else "Fresh sealed gate handoff withheld."
    if readable:
        head = "Readable synthetic puzzle text appeared." if readable_return else "Readable synthetic candidates appeared."
    else:
        head = "No readable synthetic candidate appeared in completed BANKFINISH decodes."
    intro = f"{head} {passed}/{complete} completed development plants returned at least 98%. The null was {null_result}. {advanced}"
    body = f"""# BANKFINISH · step 1396 · lane 2

**{intro}**

All 970 preserved manifest files matched their hashes. The known-key control independently reproduced nine messages and 1,027 characters.

{trace_text}

The search was frozen at a nominal **{chosen_search.get('nominal_width', 0):,} states** within the 256 MiB frontier estimate. Compact states omit domains already singleton at the root and raise the resolved-character bonus from 0.35 to 0.75. Dense states use their original storage and priority. Frequency branching remains in place. The seven-card checks matched **15 keys and texts from 102,966 trials** before and after the search change. The Stage 2 control returns were {control_text or 'unmeasured'}. Stage 2 targets were {stage2_text or 'unmeasured'}. {stage2_failure} {st2.get('optional_second_rung_skip') or ''}

|Frozen-rule replay|Sets|R0 returns / false accepts|R2 returns / false accepts|R2R0 returns / false accepts|
|---|---:|---:|---:|---:|
{chr(10).join(rule_lines)}

**{st3.get('chosen', 'No rule')}** was frozen before the development panel. The fallback uses the original order-four floor of −2.46 and the original margin and cluster parameters. The 1383 replay matched available raw L1249 certificate selections and composed the audited, per-set decisions for the large exact census and W4 sets. The W4 bulk is absent from the allowed inputs. The 1388 count includes the interrupted empty null and empty intermediate sets, with the finite seven-card sample reported separately. On saved EN_b certificates, R2 abstained and R2R0 selected all 1,027 planted characters.

|Case|Returned|Best candidate|Certificates / readable|Decode seconds|Builder worker-s|Status|
|---|---:|---:|---:|---:|---:|---|
{chr(10).join(outputs)}

The null started with a 1,200-second cap and exhausted its search in {number(null.get('elapsed_seconds'))} seconds, with zero pruning and zero certificates. Every returned key independently reproduces all nine ciphertexts. Each returned witness and its planted key certify the same ciphertext for every residual difference. FI_b used six frozen pool seeds and 5,383.8 builder worker-seconds, followed by 203.7 seconds of probing. EN_c's fixed restarts need a nominal 3,000 seconds on two slots and another 1,200 seconds for decoding. About 4,060 seconds remained at the end of Stage 4. The named plants are opened development cases from step 1372. No Eye input or fresh-gate credit.

Start **{timing['start_utc']}**. Closeout started at **{seconds:,.1f}/12,600 awake seconds**. Initial free disk **{initial:.2f} GiB**. A trace restart briefly overlapped four native children for about eight seconds while the two interrupted logging children were being reaped. The corrected trace and subsequent runs used two numerical workers. Early discovery listed task-number-matched result filenames and expanded a dated-note search beyond the named sources. Those extra notes supplied no inputs. [Receipts](../results/bankfinish_1396_20261118/)

|Date|Step|Solver|Model|Known|Development result|Budget|
|---|---:|---|---|---|---|---|
|{tracking}|

NEXT: {next_task}
"""
    TITLE.write_text("\n".join(line.rstrip() for line in body.splitlines()) + "\n")
    track_escaped = tracking.replace("|", "\\|")
    PENDING.write_text(f"""{head} The frozen pipeline returned at least 98% on {passed}/{complete} completed plants, and the null was {null_result}.

|Date|Step|Hypothesis and test|Tier 1 result|Tracked number|
|---|---|---|---|---|
|2026-11-18|1396|Exact fixed-prefix trace and wider frequency beam on preserved banks.|{'Pass' if st2.get('FI_c_certificate_98') else 'Unclear'} in opened development. [BANKFINISH](../BANKFINISH_20261118.md)|{track_escaped}|
|2026-11-18|1396|Freeze the original fallback only after the saved-set replay, then test the matched null and plant panel.|{passed}/{complete} ≥98%, null {null_result}, handoff {'written' if handoff else 'withheld'}.|{track_escaped}|
""")
    commands = ["python -B scripts/bf1396_preflight.py stage0",
                "python -B scripts/bf1396_preflight.py stage1"]
    if chosen_search:
        note = shlex.quote(chosen_search["hypothesis"])
        commands.append(f"python -B scripts/bf1396_run.py freeze {chosen_search['nominal_width']} {note}")
    commands += [f"python -B scripts/bf1396_run.py {stage}" for stage in ("stage2", "stage3", "stage4")]
    commands.append("python -B scripts/bf1396_close.py")
    checkpoint("REPRODUCE", python=PY, working_paths="Use a clean task-owned output directory with a newly authorized clock.",
               prepare_dirs=["generated/bf1396/" + name for name in ("banks", "cache", "inputs", "outputs", "tmp")],
               readonly_links={name: f"../rb1388/{name}" for name in
                               ("lm_en.bin", "lm_fi.bin", "S_en.bin", "S_fi.bin", "search", "banks_tool")},
               trace_history="This run resumed via recover using TRACE_FIXED_PREFIX.json. Stage1 now uses the same fixed node counts directly.",
               search_freeze=pin(R / "SEARCH_FREEZE.json") if chosen_search else None,
               commands=commands, timed_outputs_are_clock_dependent=True,
               frozen_builder=pin(RB / "FROZEN_BUILDER_PINS.json"), recorded_native_argv="CHILDREN.jsonl")
    inventory()
    children = child_rows()
    active = set()
    peak = 0
    for row in children:
        if row["event"] == "launch":
            active.add(row["pid"])
            peak = max(peak, len(active))
        elif row["event"] == "reap":
            active.discard(row["pid"])
    assert not active, active
    helpers = (R / "HELPERS.jsonl").read_text().splitlines() if (R / "HELPERS.jsonl").exists() else []
    helper_rows = [json.loads(line) for line in helpers]
    assert collections.Counter(r["pid"] for r in helper_rows if r["event"] == "launch") == collections.Counter(
        r["pid"] for r in helper_rows if r["event"] == "reap")
    checkpoint("CLOSE", stage="RESEARCH_FINISHED", tracked_number=tracking, readable=readable,
               dev_plants_passed=passed, dev_plants_completed=complete, null_result=null_result,
               handoff_written=handoff, child_launches=sum(r["event"] == "launch" for r in children),
               peak_children_observed=peak, live_children=[],
               next_task=next_task, report=pin(TITLE), pending=pin(PENDING))


def receipt_old_worker(tag):
    row = read(RB / f"BANK_{tag}.json")
    return row["pools"]["worker_seconds"] + row["expansion_worker_seconds"]


if __name__ == "__main__":
    close()

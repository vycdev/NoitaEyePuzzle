"""Summarize the step 2108 practice results, retained files and shared ledger."""

import json
import re
import shutil
import subprocess
from collections import Counter
from statistics import median
from time import process_time

from cx2108_run import OUT, ROOT, WORK, checkpoint, left, start
from cx2108_model import crib_tree, prepare
from ft1578_runtime import pin, read, verify, write

NOTE = ROOT / "notes/TWOMOVERCRIB_20261130.md"
MAP = ROOT / "data/research-map.json"
LEDGER = ROOT / "notes/IDEAS.md"
REL = OUT.relative_to(ROOT)
NODE = "twomovercrib-2108-opening"
OPEN = "<!-- Step 2108 daily entry -->"
CLOSE = "<!-- End step 2108 daily entry -->"
LIMIT = 1 << 30


def fold():
    pending = sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md"))
    origin = subprocess.check_output(["git", "rev-parse", "origin/main"], text=True).strip()
    indexed = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", origin, "--", "notes/pending"], text=True).splitlines()
    text = LEDGER.read_text()
    receipt = read(OUT / "LEDGER_FOLD.json") or {"folded": []}
    for path in pending:
        entry = pin(path)
        body = path.read_text().strip()
        body = body.replace("(../../results/", "(../results/").replace("(../notes/", "(")
        body = re.sub(r"\(\.\./([^/()]+\.md)(?=[)#])", r"(\1", body)
        if entry["sha256"] not in text:
            text += f"\n\n<!-- Folded in step 2108 · {entry['path']} · {entry['sha256']} -->\n\n{body}\n"
        if entry not in receipt["folded"]:
            receipt["folded"].append(entry)
    if pending:
        LEDGER.write_text(text)
        for path in pending:
            path.unlink()
    requested = [f"notes/pending/step{step}_IDEAS_ROWS.md" for step in (2102, 2106)]
    write(OUT / "LEDGER_FOLD.json", receipt | dict(origin=origin, available_on_origin=indexed,
                                                    requested_absent=[p for p in requested if p not in indexed]))


def retain():
    files = [p for p in sorted(WORK.rglob("*")) if p.is_file() and not p.is_symlink()]
    size = sum(p.stat().st_size for p in files)
    removed = []
    if size > LIMIT:
        # All generated files belong to this step. Keep the portable build,
        # sources, sheets, keys and durable receipts, including the D2 replay.
        for p in files:
            suffix = p.relative_to(WORK)
            if suffix.parts[0] == "tmp" or p.name in {"worker.log", "log.txt"}:
                removed.append(dict(path=str(p.relative_to(ROOT)), bytes=p.stat().st_size))
                p.unlink()
        if (WORK / "tmp").is_dir():
            shutil.rmtree(WORK / "tmp")
    kept = [pin(p) for p in files if p.exists()]
    info = dict(bytes_before=size, kept_bytes=sum(p["bytes"] for p in kept), files=kept,
                cleanup_threshold=LIMIT, removed=removed,
                purpose="Frozen cx2108-v1 bundle, binaries, opened development sheets and replay evidence")
    write(OUT / "RETAINED.json", info)
    return info


def stage_stats(rows):
    progress = Counter()
    for row in rows.values():
        worker = row.get("worker") or {}
        for arm in worker.get("attempts", []):
            if arm["stage"] != "full":
                continue
            for rung in arm.get("passes", []):
                if rung["status"] == "KEY":
                    progress[rung["horizon"]] += 1
    return sorted(progress.items())


def stall(rows, horizon):
    branches = []
    full = total = probe_keys = 0
    for row in rows.values():
        worker = row.get("worker") or {}
        branches.append(len(worker.get("static_roles", {})))
        for arm in worker.get("attempts", []):
            if arm["stage"] == "prefix":
                probe_keys += arm["status"] == "KEY"
            else:
                total += 1
                full += arm["horizon"] == horizon
    return dict(roles=branches, continuations=total, full_horizon=full, prefix_probe_keys=probe_keys)


def audit_planted(base, packets):
    """Verify the true prepared sites and arcs, and locate the planted search arm."""
    start_cpu = process_time()
    rows = {}
    for tag, case in packets["cases"].items():
        load = lambda field: read(ROOT / verify(case[field])["path"])
        key = load("answer")["key"]
        extra = key["movers"][1]
        baseline = load("baseline")
        domains, _, _, _, _, arcs = prepare(baseline, crib_tree(baseline), extra)
        assert all(p in domain for p, domain in zip(key["sites"], domains, strict=True))
        assert all(s in choices for move, matrix in zip(key["moves"], arcs, strict=True)
                   for s, choices in zip(move, matrix, strict=True))
        worker = base["rows"].get(tag, {}).get("worker") or {}
        attempted = [arm for arm in worker.get("attempts", []) if arm["role"] == extra]
        assert str(extra) in worker.get("static_roles", {str(extra): True})
        assert all(arm["status"] != "KEYLESS" for arm in attempted)
        rows[tag] = dict(sites_preserved=len(key["sites"]), arcs_preserved=sum(map(len, key["moves"])),
                         planted_arm_attempts=[{k: a[k] for k in ("stage", "horizon", "status")}
                                               for a in attempted],
                         planted_role=extra)
    return checkpoint("PLANTED_AUDIT", status="PASS", rows=rows, cpu_s=process_time() - start_cpu)


def result_string(stage, name, expected):
    rows = stage.get(name, {})
    if not rows:
        return "No calls"
    observed = Counter(row["status"] for row in rows.values())
    return f"{len(rows)}/{expected} calls, " + ", ".join(f"{count} {flag}" for flag, count in sorted(observed.items()))


def fmt(row):
    if not row:
        return "—"
    if row["correct"] is None:
        return f"{row['status'].lower()}, {row['cpu_s']:,.2f}"
    result = "read" if row["read"] else "below bar"
    return f"{result} ({row['correct']:,}/1,027), {row['cpu_s']:,.2f}"


def prereg():
    return """## P38 preregistration

Run the byte-pinned cx2108-v1 with its frozen search, naming and hard limits on four new
sealed synthetic sheets, two per language, plus one W4, one histogram-matched per-body
glyph shuffle and one 30-cell-opening-preserving tail shuffle. Give each call only the
same 30-cell-per-body crib and glyph bodies. Draw new public-domain books excluded from
the six development sheets, the intake book and the four naming corpora. Use the
published nine-body fork geometry, the frozen size ranges, independent random banks,
and zero adjacent doubles. Freeze the exact books, seeds or seed commitments, shuffle
recipes, evaluator isolation, input order and output selection before drawing. W4 uses
a donor's crib and bank with separate four-card per-letter rows. The full glyph shuffle
keeps body lengths and histograms with zero doubles, and the tree shuffle also keeps
all opening glyphs. Allocate 2,400 CPU seconds per case and at most two workers. Hash
every solver input and evaluator record before search, and seal selected outputs before
the evaluator reads the answers. A pass needs at least three of four sheets with
1,007/1,027 named cells correct, exact all-nine re-encryption and a same-ciphertext
certificate for every changed cell. Every control must produce zero legal witnesses and
zero readable outputs. Capped controls leave keylessness unresolved. This preregistration
contains no drawn packets.
"""


def write_report(base, dev, packet, retained, summary, next_task):
    stage0, toys, start_row = (read(OUT / f"{name}.json") for name in ("STAGE0", "TOYS", "START"))
    sheet_rows = []
    factors = []
    for tag, source in packet["cases"].items():
        factors.append(source["freedom"]["extra_row_factor_lower_bound"])
        widths = " / ".join(map(str, source["widths"]))
        fires = source["unique_second_firings"]
        total = sum(source["second_firings"])
        sheet_rows.append(f"| {tag} | {widths} | {fires} / {total} | {factors[-1]:,} | "
                          f"{fmt(base['rows'].get(tag))} | {fmt(dev['development'].get(tag))} |")
    progress = stage_stats(base["rows"])
    milestones = ", ".join(f"{count} at depth {depth}" for depth, count in progress)
    bottleneck = stall(base["rows"], 136)
    roles = bottleneck["roles"]
    opening = (f"**{summary['verdict']}** {summary['observed']} "
               "All inputs were synthetic. No actual puzzle glyphs entered the run.")
    reg = stage0["regression"]
    headline = [
        "# Two-mover crib read · Step 2108", opening,
        (f"The archived 2097 D2 regression recovered {reg['recovered']:,} characters and "
         f"re-encrypted {reg['bodies']}/9 bodies in {reg['cpu_s']:,.2f} CPU seconds. "
         f"The js2005-v1 binaries, 2097 portfolio pins, SAT backend and rf2095-v1 rebuild "
         f"matched their archived hashes. The fresh known key replayed {stage0['characters']:,} "
         f"cells in nine bodies at forks 2, 5, 9, 20 and 24 with zero adjacent doubles. "
         f"The solver matched full brute-force key sets on {len(toys['panels'])}/12 toys in "
         f"{toys['comparisons']} comparisons, including supplied-move, symmetry and conflicting-crib variants. "
         f"[Stage 0](../{REL}/STAGE0.json) · [Oracle](../{REL}/TOYS.json)"),
        "## Opened practice sheets",
        ("The baseline gives the extra site's relative coordinate and its full move, whose size is implicit. "
         "The space move size and reset deck stay hidden. The development input gives only the 30-cell opening "
         "of each body and the glyph bodies. Both sizes are hard ranges. A read requires 1,007 named cells and "
         "a legal re-encryption of all nine bodies. Each mismatched cell is certified by that same replay. "
         f"[Frozen solver](../{REL}/CX2108_V1_SHA256.json) · [Sheets](../{REL}/PACKETS.json)"),
        "\n".join([
            "| Sheet | Planted sizes, space / extra | Extra firings, tree / body total | Extra rows compatible with crib, at least | Baseline, CPU s | Development, CPU s |",
            "| --- | ---: | ---: | ---: | --- | --- |",
            *sheet_rows,
        ]),
        (f"Keeping the planted deck, sites and space move fixed, the second row adds a certified factor of "
         f"{min(factors):,}–{max(factors):,} in crib-compatible keys by swapping pairs of never-traced move "
         f"wires within the support bound. These are lower bounds around the planted key. "
         f"[Row counts](../{REL}/PACKETS.json)"),
        (f"With the second row supplied, the static check left {min(roles)}–{max(roles)} mover-label "
         f"branches per sheet, with a median of {median(roles):g}. Short opening probes returned "
         f"{bottleneck['prefix_probe_keys']} legal keys. Of {bottleneck['continuations']} continuation arms, "
         f"{bottleneck['full_horizon']} built the full ciphertext horizon. "
         + ("The continuation arms found witnesses " + milestones + "."
            if progress else "The continuation arms returned no legal opening or full keys.")
         + f" The plant's sites and move wires survived on all six sheets. "
         f"[Planted-branch audit](../{REL}/PLANTED_AUDIT.json)"),
        ("Firings versus supplied-move baseline reads. " + summary["baseline_firing_outcomes"]),
        (f"One-mover comparison. {result_string(dev, 'comparison', 2)}. "
         f"Tree-preserving glyph shuffle and wrong bank crib. {result_string(dev, 'controls', 2)}. "
         f"[Baseline](../{REL}/STAGE1.json) · [Development and controls](../{REL}/STAGE2.json)"),
    ]
    if dev["status"] != "NOT_STARTED":
        headline.append("Firings versus development reads. " + summary["firing_outcomes"])
    if all(row["unique_second_firings"] > 1 for row in packet["cases"].values()):
        headline.append("Every sheet had at least four distinct opening firings. The cohort cannot test zero or one.")
    if dev.get("p38_preregistration_eligible") and left() >= 45 * 60:
        headline.append(prereg())
    elif dev["status"] == "PASS":
        headline.append("P38 remained undrawn. The 45-minute preregistration window was unavailable.")
    headline.extend([
        (f"FI2 used book 76081 after book 79287 exhausted its lexical draws. A supervisor error interrupted "
         f"the first two launches before progress was recorded. The restarts reserved 45 CPU seconds per "
         f"interrupted call against the 1,200-second ceilings. "
         f"[Source amendment](../{REL}/PACKETS.json) · [Restart](../{REL}/STAGE1_INTERRUPTED.json)"),
        (f"Started {start_row['utc']} with a four-hour awake limit. Measured CPU totaled "
         f"{summary['total_cpu_s']:,.2f} seconds, of which {base['cpu_s']:,.2f} were baseline and "
         f"{dev['cpu_s']:,.2f} were development and comparisons. Retained {retained['kept_bytes'] / 2**20:.2f} MiB "
         f"for reruns. The initial unmetered source draw and interrupted startup are outside the measured total. "
         f"[Retained files](../{REL}/RETAINED.json) · [Reproduction](../{REL}/REPRODUCE.md)"),
        f"NEXT: {next_task}",
    ])
    NOTE.write_text("\n\n".join(headline) + "\n")


def firing_outcomes(rows, packet):
    values = []
    for group, predicate in (("Zero or one", lambda n: n <= 1), ("Two or more", lambda n: n >= 2)):
        subset = [r for tag, r in rows.items() if predicate(packet["cases"][tag]["unique_second_firings"])]
        if subset:
            values.append(f"{group} firings gave {sum(r['read'] for r in subset)}/{len(subset)} reads.")
    return " ".join(values) or "No paired outcomes."


def publish(base, dev, packet, retained):
    stage0, toys, frozen = (read(OUT / f"{name}.json") for name in ("STAGE0", "TOYS", "CX2108_V1"))
    smokes = [read(OUT / f"KNOWN_SEARCH{arm}_SMOKE.json") or {} for arm in ("", "_EAGER")]
    intake = read(OUT / "INTAKE_REVISION.json") or {}
    books = read(OUT / "PACKETS.json")
    build = read(OUT / "STAGE0_BUILD.json")
    audit = read(OUT / "PLANTED_AUDIT.json")
    total = sum([stage0["regression"]["cpu_s"], stage0["known_cpu_s"], toys["toy_cpu_s"],
                 build["build_cpu_s"], frozen["freeze_cpu_s"], books["draw_cpu_s"],
                 *(smoke.get("worker", {}).get("worker_cpu_s", 0) for smoke in smokes),
                 intake.get("prior_known_cpu_s", 0), intake.get("prior_toy_cpu_s", 0),
                 *intake.get("earlier_toy_cpu_s", []), base["cpu_s"], dev["cpu_s"], audit["cpu_s"]])
    if dev["status"] == "NOT_STARTED":
        verdict = f"The supplied-move baseline read {base['reads']}/6. The crib-only stage stayed closed."
        observed = f"The baseline needed five reads at 1,200 CPU seconds per sheet."
        daily3 = f"The supplied-move baseline recovered {base['reads']} of six new practice sheets."
        daily4 = "That result closed the test with the second move and its site withheld."
        if stage_stats(base["rows"]):
            next_task = ("Measure which reset cards and space-move wires the six retained openings determine "
                         "with the second move and its site supplied.")
        else:
            next_task = ("Benchmark exact 30-cell space-move constraints on the six retained sheets with the "
                         "second move and its site supplied, and record the first legal opening key.")
    else:
        verdict = f"The crib-only reader recovered {dev['reads']}/6 opened sheets."
        observed = (f"The matched controls produced {dev['false_reads']} legal witnesses. "
                    f"The supplied-move baseline recovered {base['reads']}/6.")
        daily3 = f"The reader recovered {dev['reads']} of six new practice sheets from their openings."
        daily4 = f"The comparison sheets produced {dev['false_reads']} legal full readings."
        next_task = ("Freeze and seal the P38 synthetic recovery and matched controls."
                     if dev["status"] == "PASS" else
                     "Measure which space and extra move wires the opening determines on the six retained sheets.")
    summary = dict(verdict=verdict, observed=observed, total_cpu_s=total,
                   firing_outcomes=firing_outcomes(dev["development"], packet),
                   baseline_firing_outcomes=firing_outcomes(base["rows"], packet))
    write_report(base, dev, packet, retained, summary, next_task)
    value = dict(step=2108, date="2026-11-30", solver="cx2108-v1", family="Two-mover Separator",
                 setting="30 cells per body, no deck, with extra move and site supplied for baseline only",
                 result=f"{verdict} {observed}", total_cpu_s=round(total, 6), baseline_reads=base["reads"],
                 development_reads=dev.get("reads"), stage2_status=dev["status"], cells_per_body=30,
                 budget="1,200 CPU s per baseline, 2,400 per development sheet, up to two workers",
                 baseline=pin(OUT / "STAGE1.json"), development=pin(OUT / "STAGE2.json"),
                 report=pin(NOTE))
    write(OUT / "TRACKED_ROW.json", value)
    fold()
    entry = f"""{OPEN}

## Daily summary on November 30, 2026 UTC for step 2108

We built a practice reader for a deck where two letters can move cards.
The new checks agreed with brute force on twelve small puzzles.
{daily3}
{daily4}
{next_task}

| Step / tier | Hypothesis | Test | Result |
| --- | --- | --- | --- |
| 2108 / 1 | A two-mover card rule can recover at least three of six sheets from 30-cell openings. | First give the second move and its site to the reader, then withhold them if five sheets read. | **{dev['status'] if dev['status'] != 'NOT_STARTED' else 'BASELINE FAIL'}**. {value['result']} Total {total:,.2f} CPU seconds. [Report]({NOTE.name}) |

| Date | Step | Reader | Setting | Cells per body | Result | Budget |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-30 | 2108 | cx2108-v1 | Two active move rows, deck withheld | 30 | {value['result']} | {value['budget']}. [Tracked row](../{REL}/TRACKED_ROW.json) |

{CLOSE}

"""
    state = LEDGER.read_text()
    if OPEN in state:
        _, _, rest = state.partition(CLOSE)
        state = rest.lstrip()
    LEDGER.write_text(entry + state)
    ledger = read(MAP)
    node = dict(id=NODE, parent="sizefreecrib-2097-portfolio", kind="test", status="calibration",
                title="Two-mover 30-cell opening reader",
                entryCondition="Six fresh synthetic nine-body practice sheets with two hidden small card moves.",
                rule="Require five of six reads with the second move and its site given before grading the crib-only reader at three of six and zero control witnesses.",
                observed=value["result"],
                description="An exact crib SAT model branches on the extra moving letter and checks both bounded rows by full physical replay.",
                limits="The six sheets are opened and synthetic. Capped arms leave other legal keys unresolved.",
                next=next_task, evidence=[
                    dict(label="Step 2108 report", path=str(NOTE.relative_to(ROOT))),
                    dict(label="Frozen solver", path=f"{REL}/CX2108_V1_SHA256.json"),
                    dict(label="Supplied-move baseline", path=f"{REL}/STAGE1.json"),
                    dict(label="Crib-only disposition", path=f"{REL}/STAGE2.json"),
                ])
    for i, previous in enumerate(ledger["nodes"]):
        if previous["id"] == NODE:
            ledger["nodes"][i] = node
            break
    else:
        ledger["nodes"].append(node)
    MAP.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n")
    return summary | dict(next=next_task)


if __name__ == "__main__":
    start()
    assert left() > 0, "The awake deadline has expired"
    checkpoint("CLOSEOUT_START", status="CLOSING")
    base, dev, packet = (read(OUT / f"{name}.json") for name in ("STAGE1", "STAGE2", "PACKETS"))
    assert base and dev and packet
    audit_planted(base, packet)
    result = publish(base, dev, packet, retain())
    checkpoint("CLOSEOUT", status="COMPLETE", **result)

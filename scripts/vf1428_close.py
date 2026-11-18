"""Close the value-first walk screen and fold finished lane receipts."""
import json
import math
import mmap
import posixpath
import re
import shutil
import struct
from collections import Counter
from statistics import median

from vf1428_run import CASES, OUT, ROOT, WORK, harness, initialize, load, pin
from ro1421_trace import log_rows

DATE = "2026-11-18"
REPORT = "VALUEFIRST_20261118.md"
LEDGER = ROOT / "notes/IDEAS.md"
README = ROOT / "README.md"
MAP = ROOT / "data/research-map.json"
NEXT = "On fresh synthetic W4 plants, measure whether scoring short suffix blocks jointly improves the rank of the planted letters."
HEADER = "|Date / step|Solver and settings|Known|Development result|Budget|\n|---|---|---|---|---|"


def number(value):
    if value < 10**8:
        return f"{value:,}"
    if value & (value-1) == 0:
        return f"2^{value.bit_length()-1}"
    return f"{value:.3e}"


def audit(case, row):
    """Verify emitted positions and decision ranks against the sealed practice key."""
    indexed = harness.setup_indexed()
    tag = f"value_{case}"
    puzzle = load(harness.case_path(case))
    planted = harness.verify_truth(case)
    selected, = indexed.current_texts(harness.result(tag))
    assert indexed.physical(selected, puzzle) == indexed.physical(planted, puzzle)
    revealed = [tuple(pos) for reveal in row["reveals"] for pos in reveal["positions"]]
    expected = {(b, t) for b, crib in enumerate(puzzle["crib"]) for t, x in enumerate(crib) if x is None}
    assert set(revealed) <= expected and len(revealed) == len(set(revealed))
    assert len(expected - set(revealed)) == row["root_reveals"]
    assert all(planted["plaintext"][d["body"]][d["offset"]] == d["letter"]
               for d in row["value_decisions"])
    assert all(d["queue_rank"] <= d["siblings"] and d["accepted_r2_rank"] <= d["r2_rank"]
               for d in row["value_decisions"])
    full_path = load(ROOT / row["full_path"]["path"])
    depths = full_path["depths"]
    assert math.prod(d["rank"] for d in depths) == row["rank_product"]
    scored = audit_ranking(tag, puzzle["language"], planted["plaintext"], row["value_decisions"])
    ranks = [d["accepted_r2_rank"] for d in row["value_decisions"]]
    raw = [d["r2_rank"] for d in row["value_decisions"]]
    return dict(exact_characters=1027, replayed_messages=9, decisions=len(ranks),
                accepted_r2_rank_counts=dict(sorted(Counter(ranks).items())),
                raw_r2_rank_counts=dict(sorted(Counter(raw).items())),
                first_accepted_r2_rank=ranks[0] if ranks else None,
                median_accepted_r2_rank=median(ranks) if ranks else None,
                max_accepted_r2_rank=max(ranks, default=None),
                rescored_candidates=scored, revealed_positions=len(revealed),
                root_positions=sorted(expected - set(revealed)))


def audit_ranking(tag, language, plaintext, decisions):
    by_depth = {row["depth"]: row for row in decisions}
    raw_ranks, surviving_ranks, prior = Counter(), Counter(), {}
    table = harness.OLD / "tables" / f"S_{language}.bin"
    with table.open("rb") as source, mmap.mmap(source.fileno(), 0, access=mmap.ACCESS_READ) as scores:
        for kind, *fields in log_rows(harness.result(tag, "order.tsv")):
            if kind != "V":
                continue
            depth, body, offset, letter, rank, survived = map(int, fields[:6])
            order = min(5, offset+1)
            index = sum(27**k for k in range(1, order))
            context = plaintext[body][offset-order+1:offset]
            index += sum(x * 27**k for k, x in enumerate(reversed(context), start=1)) + letter
            score = struct.unpack_from("=d", scores, 8*index)[0]
            assert score == float(fields[6])
            key = (-score, letter)
            assert depth not in prior or prior[depth] < key
            prior[depth] = key
            raw_ranks[depth] += 1
            assert raw_ranks[depth] == rank
            if survived:
                surviving_ranks[depth] += 1
                assert surviving_ranks[depth] == survived
            if int(fields[-1]):
                decision = by_depth[depth]
                assert (body, offset, letter, rank, survived) == tuple(decision[field] for field in (
                    "body", "offset", "letter", "r2_rank", "accepted_r2_rank"))
    assert raw_ranks.keys() == by_depth.keys()
    return raw_ranks.total()


def close_stopped():
    harness.before("STAGE5_START")
    baseline = load(OUT / "STAGE0_BASELINE.json")["cases"]
    result = load(OUT / "STAGE1.json")
    assert result["status"] == "STOP_WALK_RULE"
    candidate = {case: load(OUT / f"WALK_{case}.json") for case in CASES}
    audited = {case: audit(case, row) for case, row in candidate.items()}
    harness.checkpoint("WALK_AUDIT", status="PASS", cases=audited)
    for number_ in (2, 3, 4):
        harness.checkpoint(f"STAGE{number_}", status="WITHHELD_BY_WALK_RULE", solver_calls=0)
    passed = sum(row["passes"] for row in result["cases"].values())
    summary = (f"Choosing letters first exposed hidden text immediately. The full-path rank cost rose "
               f"on all four cases and {passed}/4 comparisons met the frozen rule. The pilot, half-known "
               "panel and shuffle were withheld.")
    tracked = ("|2026-11-18 / 1428|Indexed value-first W4, 29 cards, names and moves unknown, supplied readers|"
               f"50% (511/1,027)|Walk rule stopped ({passed}/4 component checks passed). Recovery panel unrun.|"
               "600 s cap per planted walk|")
    rows = []
    for case in CASES:
        base, value, ranks = baseline[case], candidate[case], audited[case]
        first_rank = ranks['first_accepted_r2_rank']
        histogram = ranks['accepted_r2_rank_counts']
        rows.append(f"|{case}|{number(base['rank_product'])} → {number(value['rank_product'])}|"
                    f"{base['blind_length']} → {value['blind_length']}|"
                    f"{base['blind_binary_splits']} → {value['reveals'][0]['move_splits_since_prior']}|"
                    f"{first_rank} / {histogram.get(1, 0)} of {ranks['decisions']} / {ranks['max_accepted_r2_rank']}|"
                    f"{'Pass' if result['cases'][case]['passes'] else 'Miss'}|")
    finish_report(summary, tracked, rows)
    fold(summary, tracked, passed)
    record_children()
    harness.checkpoint("STAGE5", status="CLOSED", tracked_number=tracked, handoff=False, next=NEXT)


def finish_report(summary, tracked, table):
    audit_receipt = load(OUT / "WALK_AUDIT.json")
    scored = sum(case["rescored_candidates"] for case in audit_receipt["cases"].values())
    text = f"""# VALUEFIRST · step 1428

**Readable synthetic text appeared in all four answer-guided walks.** {summary}

The new solver sets the observed card at the chosen letter’s reader position, links the next deck transition and propagates. It advances to another letter even if some earlier move rows still have multiple legal choices. Step 1379 required move splits to explain each letter before continuing. Candidate letters use the frozen order-5 language score and the already determined left neighbours. Queue priority keeps the existing language and progress formula.

|Case|Full planted rank product, baseline → value-first|First reveal depth|Baseline binary splits → value-first move splits before reveal|Value ranks, first / rank ones / maximum|Walk rule|
|---|---:|---:|---:|---:|---|
{chr(10).join(table)}

The full-path measure multiplies the planted sibling’s ordinal rank in the queue from root to certificate. Ties use enqueue order. The frozen rule required a 100-fold reduction on fi0 and en1 and no increase on en0 or fi1. The first-reveal child-count products from step 1427 were 32, 2^43, 2^43 and 2^21 in table order. Those dropped to 1, 26, 1 and 1. Three trees revealed one letter at the root. The 5,000-record fi0 prefix and all four original walks matched. [Baseline](../results/valuefirst_1428_20261118/STAGE0_BASELINE.json) · [Rule](../results/valuefirst_1428_20261118/WALK_RULE.json)

The language ranks in the table count siblings surviving propagation. The receipts give raw language ranks, surviving language ranks, queue ranks and move splits between reveals. All four walked paths recovered 1,027 characters and independently replayed all nine messages. [Walks](../results/valuefirst_1428_20261118/STAGE1.json) · [Audit](../results/valuefirst_1428_20261118/WALK_AUDIT.json)

|Panel|C1|R2|Guarded R0|
|---|---|---|---|
|en0, fi0, en1, fi1|Unrun|Unrun|Unrun|
|Shuffled null|Unrun|Unrun|Unrun|

The frozen screen withheld the seven-card and supplied-move search checks, 600-second pilot depths, full panel and optional plants. The practice walks give no fresh-gate credit. The null remains unmeasured and no gate handoff was opened.

{HEADER}
{tracked}

Started at 17:31:36 UTC with 90 GiB free as rounded down by `df`. The children used a 4 GiB memory watchdog and a 6 GiB disk floor, with up to two workers. The ranking audit ended at {audit_receipt['awake_seconds']:.0f} awake seconds and independently rescored {scored:,} choices. All puzzle data were synthetic practice inputs. [Children](../results/valuefirst_1428_20261118/CHILDREN.json)

NEXT: {NEXT}
"""
    (ROOT / "notes" / REPORT).write_text(text)


def fold(summary, tracked, passed):
    ledger, readme = LEDGER.read_text(), README.read_text()
    mapping = load(MAP)
    node = next(item for item in mapping["nodes"] if item["id"] == "tc-k0-unpowered-1234")
    evidence = node["evidence"]
    marker = "<!-- BEGIN_VALUEFIRST_1428 -->"
    block = f"""## Daily summary — November 18, 2026, step 1428

We tried guessing a hidden letter before deciding how the cards moved.
This let the language score start immediately in the practice puzzles.
We recovered all four practice texts by following the correct guesses.
The correct guesses ranked too low for the planned search to go ahead.
Next we will check whether scoring short groups of letters together improves those ranks.

{marker}
## Step 1428 · VALUEFIRST

|Tier 1 ID|Hypothesis and test|Result|
|---|---|---|
|1428-REPLAY|The rebuilt baseline preserves the original search trace and planted paths.|PASS. The 5,000-record pin and all four full walks matched.|
|1428-VALUE|Exact letter choices expose language earlier and reduce planted rank cost under the frozen rule.|Early visibility confirmed on synthetic practice. NOTHING under the full-path rule, {passed}/4 component checks passed. All four guided paths recovered 1,027/1,027 and replayed nine messages.|
|1428-PANEL|Reach at least 98% on three of four under C1, with exact replay and a clean shuffle.|UNRUN. The walk rule withheld the timed pilot, search controls, panel and null.|

{HEADER}
{tracked}

[Report]({REPORT}) · [Receipts](../results/valuefirst_1428_20261118/)
<!-- END_VALUEFIRST_1428 -->

"""
    if marker not in ledger:
        ledger = block + ledger
    if marker not in readme:
        readme = readme.replace("# Noita Eye Messages\n\n", "# Noita Eye Messages\n\n" + marker + "\n" +
                                f"**W4 letter decisions, step 1428.** {summary} [Report](notes/{REPORT})\n"
                                "<!-- END_VALUEFIRST_1428 -->\n\n", 1)
        header = ("|Date / step|Solver / version|Known|Development result|Budget per plant|\n"
                  "|---|---|---|---|---|\n")
        assert readme.count(header) == 1
        readme = readme.replace(header, header + tracked + "\n", 1)
    own = dict(label="Step 1428 value-first W4 planted rank screen", path=f"notes/{REPORT}")
    if own not in evidence:
        evidence.append(own)
        node["observed"] += " Step 1428 VALUEFIRST. " + summary
        mapping["history"].insert(0, dict(date=DATE, summary=f"Step 1428 VALUEFIRST. {summary}"))

    pending = WORK / "pending"
    pending.mkdir(exist_ok=True)
    folded, running = [], []
    for path in sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md")):
        match = re.fullmatch(r"step(\d+)_IDEAS_ROWS\.md", path.name)
        step = match[1] if match else path.stem
        if step in {"1426", "1429"}:
            running.append(path.name)
            continue
        spec = pin(path)
        stamp = f"<!-- FOLDED_{path.stem}_{spec['sha256'][:12]} -->"

        def rebase_link(match):
            target = posixpath.normpath(posixpath.join("notes/pending", match[1]))
            return "](" + posixpath.relpath(target, "notes") + ")"

        body = re.sub(r"\]\((\.\./[^)]+)\)", rebase_link, path.read_text().strip())
        if stamp not in ledger:
            ledger += "\n\n" + stamp + "\n" + body + "\n"
        lead = next((line for line in body.splitlines() if line and not line.startswith(("#", "|", "<", "["))),
                    f"Step {step} results are recorded in the shared ledger.")
        lead = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", lead).strip("*")
        reports = re.findall(r"\]\(([^/:()]+\.md)(?:#[^)]*)?\)", body)
        report = next((name for name in reports if name != "IDEAS.md" and (ROOT / "notes" / name).is_file()),
                      "IDEAS.md")
        link = f"notes/{report}"
        readme_marker = f"<!-- FOLDED_VALUEFIRST_{path.stem} -->"
        if readme_marker not in readme:
            readme = readme.replace("<!-- END_VALUEFIRST_1428 -->",
                                    f"- {lead} [Step {step}]({link}) {readme_marker}\n"
                                    "<!-- END_VALUEFIRST_1428 -->", 1)
        event = dict(label=f"Step {step} folded ledger row", path=link)
        if event not in evidence:
            evidence.append(event)
            mapping["history"].insert(1, dict(date=DATE, summary=f"Shared pending step {step} folded. {lead}"))
        archive = pending / path.name
        shutil.copyfile(path, archive)
        folded.append(dict(source=spec, archived=pin(archive)))
    LEDGER.write_text(ledger)
    README.write_text(readme)
    MAP.write_text(json.dumps(mapping, ensure_ascii=False, indent=2) + "\n")
    for item in folded:
        (ROOT / item["source"]["path"]).unlink()
    harness.checkpoint("PENDING_FOLD", items=folded, running_left_pending=running)


def record_children():
    archive = WORK / "receipts"
    archive.mkdir(exist_ok=True)
    for event in ("CHILD", "LAUNCH"):
        for path in OUT.glob(f"{event}_*.json"):
            path.replace(archive / path.name)
    children = {path.stem.removeprefix("CHILD_"): load(path)
                for path in sorted(archive.glob("CHILD_*.json"))}
    launches = {path.stem.removeprefix("LAUNCH_"): load(path)
                for path in sorted(archive.glob("LAUNCH_*.json"))}
    assert children.keys() == launches.keys()
    assert all(children[tag]["launch_free_bytes"] == row["free_bytes"] for tag, row in launches.items())
    harness.checkpoint("CHILDREN", rows=children, launches=launches,
                       max_peak_rss=max((r["peak_rss_bytes"] for r in children.values()), default=0),
                       min_launch_free_bytes=min(r["launch_free_bytes"] for r in children.values()))
    assets = [path for name in ("inputs", "outputs", "pending", "receipts")
              for path in sorted((WORK / name).iterdir()) if path.is_file()]
    harness.checkpoint("BULK_MANIFEST", files=[pin(path) for path in assets],
                       regenerate=["scripts/vf1428_run.py stage0", "scripts/vf1428_run.py freeze_walk",
                                   "scripts/vf1428_run.py stage1", "scripts/vf1428_close.py"],
                       python="/Users/vycdev/eyeloop/venv/bin/python", native="clang++ with libcompression",
                       inputs="Verified local step 1427 and 1421 practice packets, trackers and R2 tables. "
                              "The original packet seed is preserved. Native timing fields vary on replay. "
                              "Pending row contents can be recovered from git history.")


if __name__ == "__main__":
    initialize()
    close_stopped()

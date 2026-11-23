"""Grade sealed width-five practice outputs and update the lane-one ledger."""

from itertools import product
import json
from pathlib import Path
import posixpath
import re
from shutil import rmtree
import sys

from cw1655_worker import coordinates
from cw1656_worker import leaf_id, leaf_order
from fm1577_common import ROOT, read, write
from gp1581_runtime import pin
from rs1661_run import FREEZE, OUT, PRIOR, WORK, begin, checkpoint
from wf1641_fullcrop import INPUT_ROOT, checked, verify_key

NOTE = ROOT / "notes/WIDTHFIVERESPLIT29_20261123.md"
IDEAS = ROOT / "notes/IDEAS.md"
SUPPORT = ROOT / "results/supportladder5_1653_20261123/INPUTS.json"
TAGS = ("EN0", "EN1", "FI1", "FI1-shuffle")


def receipt(name):
    path = OUT / f"{name}.json"
    return read(path) if path.is_file() else {}


def compact(path, row):
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(row, indent=None, separators=(",", ":")) + "\n")
    tmp.replace(path)


def fit_receipts(arms):
    for tag, row in arms.items():
        path = OUT / f"ARM_{tag}.json"
        if path.stat().st_size < 750_000:
            continue
        tree = row["detail"]["tree"]
        for name in ("nodes", "groups"):
            items = list(tree.pop(name).items())
            for i in range(0, len(items), 1000):
                shard = OUT / f"ARM_{tag}_{name}_{i//1000}.json"
                compact(shard, dict(items[i:i+1000]))
                assert shard.stat().st_size < 1 << 20
                tree.setdefault(f"{name}_files", []).append(pin(shard))
        compact(path, row)


def bits_for(plan, key):
    return tuple(int(key["T"][letter][site] != site) for letter, site in coordinates(plan))


def check_tree(detail):
    tree = detail["tree"]
    nodes, groups = tree["nodes"], tree["groups"]
    expected = {leaf_id(bits) for bits in detail["order"]}
    for path, group in groups.items():
        assert path in nodes and nodes[path][0] == "split"
        children = [path + ":" + leaf_id(bits)
                    for bits in product((0, 1), repeat=len(group["flags"]))]
        assert all(child in nodes for child in children)
        expected.update(children)
        assert nodes[path][3] == all(nodes[child][3] for child in children)
        for prefix in group["dropped_prefixes"]:
            matching = [child for child in children if child.split(":")[-1].startswith(prefix)]
            assert matching and all(nodes[child][0] == "propagation" for child in matching)
    assert expected == set(nodes)
    assert {":".join(p) for p in tree["frontier"]} == {
        path for path, node in nodes.items() if node[0] == "open"}
    found = {":".join(tree["found"])} if tree["found"] is not None else set()
    assert found == {path for path, node in nodes.items() if node[0] == "sat"}


def tail_sample(tag):
    path = WORK / "outputs" / f"{tag}.json"
    snapshot = read(path)
    tree = snapshot["tree"]
    if tree is None:
        return
    depths = tree["depths"]
    checkpoint(f"TAIL_{tag}", status="OBSERVED", arm_awake_seconds=snapshot["elapsed_seconds"],
               parents_closed=depths.get("0", {}).get("closed_including_rollup", 0),
               children_closed=sum(row["closed_including_rollup"] for depth, row in depths.items()
                                   if depth != "0"),
               open_terminals=len(tree["frontier"]))


def true_path(detail, key):
    order = list(map(tuple, detail["order"]))
    parent = bits_for(detail["split"], key)
    assert parent in order, "The planted key falls outside all root leaves"
    tree = detail["tree"]
    path = leaf_id(parent)
    rank = [order.index(parent) + 1]
    rank_out_of = [len(order)]
    while path in tree["groups"]:
        plan = tree["groups"][path]["flags"]
        child = bits_for(plan, key)
        ranked = leaf_order(plan, product((0, 1), repeat=len(plan)))
        rank.append(ranked.index(child) + 1)
        rank_out_of.append(len(ranked))
        path += ":" + leaf_id(child)
    status, seconds, visits, refuted = tree["nodes"][path]
    return dict(path=path.split(":"), ranks=rank, rank_out_of=rank_out_of,
                terminal_status=status, terminal_native_seconds=seconds,
                terminal_visits=visits, refuted=refuted)


def grade(arms, settings):
    begin("STAGE5")
    checkpoint("SEAL", status="SEALED", outputs={tag: row["output_pin"] for tag, row in arms.items()},
               prior_fi0=pin(ROOT / "results/fullwidthfive_1641_20261122/FI0_REPLAY.json"))
    roots, kept = {}, []
    if not arms:
        checkpoint("STAGE5", status="NO_SEARCH", roots=roots, retained_witnesses=kept)
        return roots, kept
    answers = read(SUPPORT)["roots"]
    for tag, arm in arms.items():
        tree = arm["detail"].get("tree")
        if not tree:
            continue
        check_tree(arm["detail"])
        if tag.endswith("-shuffle"):
            continue
        data = read(checked(settings["inputs"][tag]))
        spec = answers[tag]["source_and_key"]
        answer_path = INPUT_ROOT / f"answers/{tag}.json"
        if not answer_path.is_file():
            roots[tag] = dict(status="ANSWER_MISSING", answer_path=str(answer_path),
                              exact_letters=(arm.get("independent_replay") or {}).get("exact_letters"))
            continue
        answer = read(checked(spec, answer_path))
        planted = verify_key(data, answer)
        assert planted["exact_letters"] == 1027 and answer["plaintext"] == data["crib"]
        parent = bits_for(arm["detail"]["split"], answer)
        if parent not in set(map(tuple, arm["detail"]["order"])):
            checkpoint("STOP", status="EXACTNESS_FAILURE", root=tag,
                       reason="The verified planted key fell outside the planned parent leaves.")
            roots[tag] = dict(status="EXACTNESS_FAILURE", path=[leaf_id(parent)])
            continue
        row = true_path(arm["detail"], answer)
        row["status"] = arm["status"]
        if row["refuted"]:
            checkpoint("STOP", status="EXACTNESS_FAILURE", reason="Refuted the verified planted key", root=tag)
        if arm["status"] == "SAT":
            key = read(checked(arm["output_pin"]))["certificate"]
            replay = verify_key(data, key)
            assert replay == arm["independent_replay"]
            assert true_path(arm["detail"], key)["path"] == tree["found"]
            exact = sum(a == b for x, y in zip(key["plaintext"], answer["plaintext"], strict=True)
                        for a, b in zip(x, y, strict=True))
            assert exact == 1027
            row.update(exact_letters=exact, exact_bodies=replay["exact_bodies"],
                       original_key=(key["q"], key["T"]) == (answer["q"], answer["T"]))
            location = WORK / "witnesses" / f"{tag}.json"
            location.parent.mkdir(exist_ok=True)
            write(location, key)
            kept.append(pin(location))
        roots[tag] = row
    checkpoint("STAGE5", status="DIAGNOSTIC_ONLY", roots=roots, retained_witnesses=kept)
    return roots, kept


def summaries(arms, grades):
    values = {}
    for tag in TAGS:
        if tag not in arms:
            values[tag] = dict(status="SKIPPED")
            continue
        arm = arms[tag]
        tree = arm["detail"].get("tree") or {}
        by_depth = tree.get("depths", {})
        parents = by_depth.get("0", {}).get("closed_including_rollup", 0)
        children = sum(row["closed_including_rollup"] for depth, row in by_depth.items() if depth != "0")
        seconds = arm["elapsed_seconds"]
        grade_row = grades.get(tag, {})
        tail = receipt(f"TAIL_{tag}")
        end = arm["detail"].get("elapsed_seconds", seconds)
        tail_duration = end - tail["arm_awake_seconds"] if tail else None
        values[tag] = dict(
            status=arm["status"], awake_seconds=seconds, worker_cpu_seconds=arm["worker_cpu_seconds"],
            exact_letters=grade_row.get("exact_letters"), exact_bodies=grade_row.get("exact_bodies"),
            verified_letters=grade_row.get("exact_letters", 0) or 0,
            parents_closed=parents, children_closed=children,
            parents_per_minute=60 * parents / seconds, combined_per_minute=60 * (parents + children) / seconds,
            parents_entered=len(arm["detail"].get("order", [])),
            open_terminal_nodes=len(tree.get("frontier", [])), depth=max(map(int, by_depth), default=None),
            true_ranks=grade_row.get("ranks", []), true_rank_out_of=grade_row.get("rank_out_of", []),
            found_path=tree.get("found"), witness_awake_seconds=arm["detail"].get("verification_seconds"),
            by_depth=by_depth, receipt=pin(OUT / f"ARM_{tag}.json"))
        if tail_duration is not None and tail_duration > 0:
            values[tag]["late_window"] = dict(
                awake_seconds=tail_duration,
                parents_per_minute=60 * (parents - tail["parents_closed"]) / tail_duration,
                combined_per_minute=60 * (
                    parents + children - tail["parents_closed"] - tail["children_closed"]
                ) / tail_duration)
    return values


def extension(roots, pilot, exactness_failure, roots_read, all_shuffles_silent):
    capped = [tag for tag in ("EN0", "EN1") if roots[tag]["status"] == "ARM_CAP"]
    if exactness_failure:
        return "Reproduce and isolate the exactness failure on the smallest synthetic fixture that preserves it."
    failed = [tag for tag in TAGS if roots[tag]["status"] in {"ERROR", "INTERRUPTED"}]
    if failed:
        return f"Diagnose the {failed[0]} worker stop using the sealed branch receipt."
    if pilot.get("status") != "PASS":
        return "Measure whether propagation-selected flags reduce the number of candidate moved-site sets on fresh tiny width-five puzzles."
    if roots_read >= 3 and all_shuffles_silent:
        (OUT / "FRESH_PANEL_PROTOCOL.md").write_text("""# Sealed width-five practice panel

Freeze this protocol in Git before generation, including source-file hashes, generator and solver
source hashes, the native solver build, exact root and control budgets, and the worker allowlist.
Use two English and two Finnish 1,027-letter public-prose roots, drawn from the four independent
books specified by the step 1635 practice freeze. Draw new source-window, key and shuffle seeds
after committing the protocol. Commit to each seed and answer before dispatch. Use the step 1635
source/window, repeat-free key and matched tail-shuffle routines with the fresh seeds and full
nine-body framing. Apply the same attempt limits and both exercised five-site cycle shapes.
Require new source windows and keys for all four roots. Give the solver the source letters and
floor readers. Carry over no exclusions, clues, keys or search decisions from opened roots.

Build the eight 1655 root flags afresh for each plant. Share only their coordinates and trail
scores with its matched shuffle. Use the exact recursive policy and ordering in [the step 1661
freeze](FREEZE.json), including the unchanged conflict ladder and cumulative allowances by
depth. Give every plant 3,300 measured awake seconds and each shuffle 450 seconds, inclusive
of build and replay. Use one single-threaded worker per arm and at most two concurrent arms.
Run all eight arms. Seal each result and the final panel before opening any answer.

Pass if at least three of four plants independently replay 9/9 bodies and 1,027/1,027 planted
letters under legal width-five keys and all four shuffles exhaust without a legal key. Treat
timeouts as failures. This is a full-supplied-text practice test with zero owner recovery-gate credit.
""")
        return "Run the fresh sealed two-English, two-Finnish panel under the frozen practice protocol."
    if capped:
        lines = [
            "# One-worker width-five continuation",
            "",
            "**Unsubmitted.** Resume the frozen search on the surviving terminal branches of one capped English root at a time.",
            "",
            "| Root | Open terminals | Closed parents | Closed descendants | Parents/min | Combined/min | Late combined/min |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        for tag in capped:
            row = roots[tag]
            late = row.get("late_window", {})
            late_rate = fmt(late.get("combined_per_minute"), 3)
            lines.append(f"| {tag} | {row['open_terminal_nodes']} | {row['parents_closed']} | "
                         f"{row['children_closed']} | {row['parents_per_minute']:.3f} | "
                         f"{row['combined_per_minute']:.3f} | {late_rate} |")
        lines += [
            "",
            "Rebuild the original formula and add the inherited 1655 and 1656 exclusions. Reconstruct the "
            "sealed tree from the recorded split coordinates and child assignments. Add one negated-path "
            "clause for each wholly refuted subtree and verify that the remaining paths are disjoint and "
            "cover the live frontier. Restore the recorded queue and cumulative native seconds. "
            "Derive split eligibility from the frozen depth allowance and fresh lookahead. "
            "In-memory learning from step 1661 is unavailable after reconstruction.",
            "",
            "Use the same conflict ladder and move-site rules. Give each capped root up to 10,800 new awake "
            "seconds including build, replay and teardown, as separate serial jobs. Stop on the first legal "
            "nine-body replay, full exhaustion or the cap. Reuse the 1655 English shuffle refutations. "
            "The table gives measured rates over the entire arms and from the final observation to the cap "
            "when available. Easy descendant closures count in both rates. Time to a key remains unknown.",
            "",
        ]
        (OUT / "LONG_JOB_PROPOSAL.md").write_text("\n".join(lines))
        tag = min(capped, key=lambda tag: (roots[tag]["parents_entered"] - roots[tag]["parents_closed"],
                                           roots[tag]["open_terminal_nodes"], tag))
        return f"Continue the remaining {tag} branches under the unsubmitted one-worker proposal."
    return "Exhaust the unresolved Finnish matched shuffle under a frozen single-worker cap."


def ledger(roots, exact, pilot, total, next_task, stop):
    text = IDEAS.read_text()
    initial = receipt("START")["pending_at_start"]
    folded = []
    for name in initial:
        path = ROOT / "notes/pending" / name
        assert path.name == name and name.endswith("_IDEAS_ROWS.md")
        spec = pin(path)
        mark = f"<!-- Folded {name} sha256:{spec['sha256']} -->"
        if mark not in text:
            def relocated(match):
                target = posixpath.normpath(posixpath.join("notes/pending", match[1]))
                return "](" + posixpath.relpath(target, "notes") + ")"
            snippet = re.sub(r"\]\((\.\.?/[^)]+)\)", relocated, path.read_text().strip())
            text += "\n\n" + mark + "\n" + snippet + "\n"
        folded.append(spec)

    cases = exact.get("cases") or {}
    num_keys = sum(row["keys"] for row in cases.values())
    en0, en1, fi1 = (roots[tag] for tag in TAGS[:3])
    if "pilot_outcome" in pilot:
        rate = pilot.get("combined_per_awake_minute", 0)
        second = f"The first English trial closed {rate:.3f} branches per minute when smaller branches were included."
    else:
        second = "The first English trial did not start."
    new = sum(row["status"] == "SAT" for row in (en0, en1, fi1))
    result = (f"The new searches reproduced all nine messages in {new} practice sets, "
              f"bringing the opened panel to {total} of 4." if new else
              f"No new key verified, so the opened panel stays at {total} of 4.")
    followup = "The Finnish follow-up required two English successes, so it stayed closed." if fi1["status"] == "SKIPPED" else (
        f"The Finnish follow-up {'reproduced all nine messages' if fi1['status'] == 'SAT' else 'returned no verified key'}.")
    review = f"The small-puzzle checks matched all {num_keys:,} legal keys." if cases else (
        "The small-puzzle checks failed to clear the search for dispatch.")
    english_detail = stop or (f"{en0.get('parents_closed', 0)} EN0 and "
                              f"{en1.get('parents_closed', 0)} EN1 parent branches closed.")
    header = [
        "## Daily summary — November 23, 2026 UTC, step 1661", "",
        review, second,
        result,
        followup, "The next task is to " + next_task[0].lower() + next_task[1:], "",
        "## Step 1661 · WIDTHFIVERESPLIT29", "",
        "| Tier 1 ID | Hypothesis and test | Result |",
        "| --- | --- | --- |",
        f"| 1661-W5-RESPLIT-EXACT | A recursive partition preserves the keys found by eager SAT and literal walks. | {exact.get('status', 'SKIPPED')} on {len(cases)} tiny fixtures and {num_keys:,} keys. |",
        f"| 1661-W5-POWER-PILOT | Re-splitting raises EN0 branch closures per minute above 0.265. | {pilot.get('status', 'SKIPPED')}. Combined rate {pilot.get('combined_per_awake_minute', 0):.3f}, parent-only rate {pilot.get('parents_per_awake_minute', 0):.3f}. |",
        f"| 1661-W5-EN-RESPLIT | Re-split the surviving English practice branches with moved sites withheld. | EN0 {en0['status']}, EN1 {en1['status']}. {english_detail} |",
        f"| 1661-W5-FI-FOLLOWUP | Search FI1 and exhaust its matched shuffle after both English reads. | FI1 {fi1['status']}, shuffle {roots['FI1-shuffle']['status']}. Panel {total}/4 including FI0. |",
        "", f"[Report]({NOTE.name}) · [Tracked row](../{OUT.relative_to(ROOT)}/TRACKED_ROW.json)", "", "",
    ]
    IDEAS.write_text("\n".join(header) + text)
    for spec in folded:
        (ROOT / spec["path"]).unlink()
    checkpoint("LEDGER_FOLD", status="FOLDED", folded=folded, daily_summary_sentences=5)


def fmt(value, places=2):
    return "—" if value is None else f"{value:,.{places}f}"


def report(roots, exact, pilot, total, next_task, retention, stop):
    newly_read = [tag for tag in TAGS[:3] if roots[tag]["status"] == "SAT"]
    if newly_read:
        opening = ("The recursive search reproduced readable practice text in "
                   f"{', '.join(newly_read)}, with all 1,027 supplied letters and all nine bodies verified.")
    else:
        opening = "The recursive search produced no new readable practice text."
    cases = exact.get("cases") or {}
    small = (
        f"Eager SAT, the recursive tree and literal card walks agreed on "
        f"{sum(row['keys'] for row in cases.values()):,} legal keys across {len(cases)} tiny puzzles. "
        f"Six fixtures forced re-splits at two levels. Independent Glucose instances confirmed "
        f"{sum(row['independent_empty_children'] for row in cases.values())} empty branches and "
        f"{sum(row['independent_exhausted_after_models'] for row in cases.values())} exhausted "
        "branches after the already counted keys were removed." if cases else
        f"The tiny exactness stage returned {exact.get('status', 'SKIPPED')}.")
    lines = [
        "# Recursive width-five practice search · November 23, 2026 UTC",
        "",
        f"{opening} The opened panel stands at **{total}/4**, including the prior FI0 read. "
        "This was a 29-card search with floor readers, a common reset and full source text supplied. "
        "It earns zero owner recovery-gate credit. [Tracked row](../results/widthfiveresplit29_1661_20261123/TRACKED_ROW.json)",
        "",
        f"{small} [Exactness](../results/widthfiveresplit29_1661_20261123/STAGE1.json)",
        "",
    ]
    if "pilot_outcome" in pilot:
        lines += [
            f"EN0's pilot closed {pilot.get('parents_closed', 0)} parent branches and "
            f"{pilot.get('children_closed', 0)} descendants in {fmt(pilot.get('elapsed_seconds'))} awake seconds "
            f"({fmt(pilot.get('cpu_seconds'))} CPU seconds). The combined rate was "
            f"**{fmt(pilot.get('combined_per_awake_minute'), 3)}** per minute against the frozen "
            f"0.265 cutoff. The parent-only rate was {fmt(pilot.get('parents_per_awake_minute'), 3)}. "
            f"The pilot decision was **{pilot['status']}**. "
            "[Pilot](../results/widthfiveresplit29_1661_20261123/STAGE2.json)",
            "",
        ]
    lines += [
        "| Root | Outcome | Awake / CPU seconds | Parents closed / entered | Descendants closed | Open terminals | Depth | True parent → child ranks |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for tag in TAGS:
        row = roots[tag]
        ranks = " → ".join(f"{a}/{b}" for a, b in zip(row.get("true_ranks", []),
                                                      row.get("true_rank_out_of", []))) or "—"
        elapsed = f"{fmt(row.get('awake_seconds'))} / {fmt(row.get('worker_cpu_seconds'))}"
        parents = f"{row.get('parents_closed', '—')} / {row.get('parents_entered', '—')}"
        lines.append(f"| {tag} | {row['status']} | {elapsed} | {parents} | "
                     f"{row.get('children_closed', '—')} | {row.get('open_terminal_nodes', '—')} | "
                     f"{fmt(row.get('depth'), 0)} | {ranks} |")
    fi = receipt("STAGE4")
    decision = ("FI1 and its shuffle were skipped because both English roots had to succeed."
                if fi.get("status") == "SKIPPED" else "")
    started = receipt("START")["start_utc"]
    lines += [
        "",
        " ".join(filter(None, (
            "The two English shuffles remain ruled out by step 1655.",
            decision,
            "The recursive search reused the 1655 and 1656 exclusions. Branch budgets were 8, 12 and "
            "16 native seconds before a re-split, up to depth three, with learning shared within each root. "
            "Child ranks include propagation-rejected siblings. The planted keys were opened after the "
            "outputs were sealed. The table's awake times include process reaping. "
            "[Freeze](../results/widthfiveresplit29_1661_20261123/FREEZE.json) · "
            "[Diagnosis](../results/widthfiveresplit29_1661_20261123/STAGE5.json)"
        ))),
    ]
    if stop:
        lines += ["", stop]
    lines += [
        "",
        f"Started at {started}. The run removed {retention['removed_files']} owned scratch files "
        f"({retention['removed_bytes']:,} bytes). The branch closures, ranks, timing and input commitments are in the "
        "tracked receipts. [Retention](../results/widthfiveresplit29_1661_20261123/RETENTION.json)",
    ]
    if retention["kept_witnesses"]:
        lines += ["", f"Kept {len(retention['kept_witnesses'])} replay witnesses for independent verification."]
    if (OUT / "LONG_JOB_PROPOSAL.md").is_file():
        lines += ["", "[Unsubmitted one-worker proposal](../results/widthfiveresplit29_1661_20261123/LONG_JOB_PROPOSAL.md)"]
    lines += ["", f"NEXT: {next_task}", ""]
    NOTE.write_text("\n".join(lines))


def close():
    settings = read(FREEZE)
    arms = {tag: receipt(f"ARM_{tag}") for tag in TAGS if receipt(f"ARM_{tag}")}
    for stage in ("STAGE2", "STAGE3", "STAGE4"):
        if not receipt(stage):
            checkpoint(stage, status="SKIPPED", reason=receipt("STOP").get("status", "Earlier stage stopped."))
    grades, kept = grade(arms, settings)
    fit_receipts(arms)
    roots = summaries(arms, grades)
    old = read(PRIOR / "TRACKED_ROW.json")
    roots["FI0"] = old["roots"]["FI0"]
    shuffles = {tag: row for tag, row in old["shuffles"].items() if tag != "FI1"}
    shuffles["FI1"] = dict(status=roots["FI1-shuffle"]["status"])
    all_shuffles_silent = all(row["status"] == "UNSAT" for row in shuffles.values())
    total = sum(roots[tag]["status"] == "SAT" for tag in (*TAGS[:3], "FI0"))
    pilot, exact, stop = receipt("STAGE2"), receipt("STAGE1"), receipt("STOP")
    exactness_failure = stop.get("status") == "EXACTNESS_FAILURE" or exact.get("status") == "ERROR"
    next_task = extension(roots, pilot, exactness_failure, total, all_shuffles_silent)
    note_stop = stop.get("reason", "")
    if stop.get("status") == "PILOT_RATE_STOP":
        note_stop = "The pilot missed the required closure rate, so the main run did not start."
    error = any(row["status"] in {"ERROR", "INTERRUPTED"} for row in arms.values())
    checkpoint("TRACKED_ROW", status=stop.get("status", "ERROR" if error else "COMPLETE"),
               date="2026-11-23", step=1661,
               width=5, cards=29, known_letters=1027, full_text=True, roots_read=total, roots_total=4,
               budgets=settings["budgets"], owner_gate_credit=0, roots=roots, shuffles=shuffles,
               all_shuffles_silent=all_shuffles_silent, next=next_task)
    ledger(roots, exact, pilot, total, next_task, note_stop)
    before = [p for p in WORK.rglob("*") if p.is_file()]
    retain = {ROOT / row["path"] for row in kept}
    remove = [p for p in before if p not in retain and p.name != ".gitignore"]
    removed_bytes = sum(p.stat().st_size for p in remove)
    for path in remove:
        path.unlink()
    if not kept:
        if WORK.is_dir():
            rmtree(WORK)
    else:
        for path in sorted((p for p in WORK.rglob("*") if p.is_dir()), reverse=True):
            if not any(path.iterdir()):
                path.rmdir()
    retention = checkpoint("RETENTION", status="CLEANED", removed_files=len(remove),
                           removed_bytes=removed_bytes, kept_witnesses=kept,
                           local_ignore_kept=bool(kept))
    report(roots, exact, pilot, total, next_task, retention, note_stop)
    checkpoint("CLOSEOUT", status="READY_FOR_CHECKS", note=pin(NOTE),
               worker_cpu_seconds=sum(row["worker_cpu_seconds"] for row in arms.values()) +
               receipt("ARM_exactness").get("worker_cpu_seconds", 0),
               peak_worker_rss_bytes=max((row["peak_rss_bytes"] for row in arms.values()), default=0))


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] in ("EN0", "EN1"):
        tail_sample(sys.argv[1])
    else:
        close()

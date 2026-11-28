"""Freeze and measure matching partial schedule queries on eight practice sheets."""

from collections import Counter, defaultdict
from dataclasses import replace
from itertools import pairwise
from math import ceil, log, log1p
from pathlib import Path
from random import Random
from statistics import mean, median
import sys
from time import process_time

from bt2021_inputs import extension_ages, tree_wire
from bt2021_run import parse_curve

from sr2025_run import (
    ARCHIVED, BANK, CALL_CAP, CUTS, NEW, OLD, OUT, ROOT, SCRIPTS, SHEETS, SPACE, WORK, WRONG,
    archive, check, checkpoint, cpu_total, environment, invoke, legal, make_sheet,
    parse_root, pin, prefix_lengths, prefix_schedule, practice_recipe, project, read, replay,
    root_wire, scan, seed, stage, verify, write,
)
from ss1942_inputs import derive, frozen_key
from wj1969_cases import book_tokens, physical


DONORS = {tag: SHEETS[(i + 2) % 4 + 4 * (i // 4)] for i, tag in enumerate(SHEETS)}
SAMPLE = 25
BLOCK = 8


def freeze():
    deadline = stage(1)
    intake = read(OUT / "STAGE0.json")
    assert intake["status"] == "PASS"
    check(deadline)
    old_assets = read(OLD / "STAGE0.json")["assets"]
    prior = pin(BANK / "PRIOR.json")
    books = {name: old_assets["books"][name] for name in NEW.values()}
    for spec in (old_assets["geometry"], *(book["raw"] for book in books.values())):
        verify(spec)
    return checkpoint(
        "FREEZE", status="FROZEN", engine=verify(intake["sr2025_build"]),
        sources=[pin(SCRIPTS / name) for name in ("sr2025_run.py", "sr2025_pilot.py", "sr2025_v1.cpp",
                                                  "bt2021_inputs.py", "bt2021_run.py")],
        bank=intake["bank"], bank_prior=prior, geometry=old_assets["geometry"], books=books,
        development={tag: dict(book=book, starts_with_space=tag.startswith("finnish"),
                               sheet_seed=seed(f"sheet/{tag}"), size_seed=seed(f"width/{tag}"),
                               move_size=Random(seed(f"width/{tag}")).randint(2, 35))
                     for tag, book in NEW.items()},
        draw="1760 copied practice source, 2019 window detector and 1942 key law. Set cell 0 "
             "to space in every Finnish body before copy projection. Retries derive the source, "
             "bank and move from the sheet seed and attempt index. First legal draw, max 256.",
        archived=ARCHIVED, known_letters=0, fractions_percent=CUTS, block_size=BLOCK,
        decision_order="Clock then first eligible body. Identical whole glyph prefixes share a "
                       "bit. Depth is ceil(fraction times shared pre-window decision count).",
        sampling=dict(count_each=SAMPLE, seed_definition="SHA256(sr2025-v1/curve/tag/cut/kind)[:8], "
                                                         "unsigned big endian",
                      block="2021 weighted exponential-race order over distinct wrong 8-bit "
                            "strings using the pinned prior and the true prefix to cut minus 8.",
                      recent="25 draws with replacement, uniform over the last eight positions; "
                             "toggle one bit, copy all other bits through the cut.",
                      anywhere="25 draws with replacement, uniform over the supplied prefix; "
                               "toggle one bit, copy all other bits through the cut."),
        mismatch=dict(donors=DONORS, expectation="Refute each cross-sheet control at each tested "
                                                 "cut. Also test the entire pre-window mask for "
                                                 "each sheet. Paired positions and flags fixed."),
        cpu_cap_per_call_s=CALL_CAP, worker_limit=2,
        g1="At least 6/8 sheets have mean block rejection at 10% and 25% >=90%, all true "
           "prefixes survive, qualifying-sheet median check <=1 CPU s. Cross-sheet assay "
           "expectation reported separately. An unproved or capped alternative counts as surviving.",
        g2="Only after G1: no-space-first depth-first search from empty prefix, root checks "
           "at all nodes; 1200 CPU s per new sheet and per W4/shuffle control, at most two workers. "
           "Require truth among at most 64 complete surviving schedules on >=3/4 dev sheets "
           "and zero complete schedules on both controls.",
        g3="Only after G2 and with time left: run sd2019-v1 for 900 CPU s on top surviving schedules "
           "for one English and one Finnish sheet, then co2000-v1 and exact nine-body replay. "
           "No owner panel in this step.")


def new_sheet(tag, plan, deadline):
    spec = plan["development"][tag]
    book = plan["books"][spec["book"]]
    corpus = book_tokens(book["raw"], book)
    frame = read(ROOT / plan["geometry"]["path"])["framing"]
    opening = list(map(tuple, frame["opening_pairs"]))
    recipe = practice_recipe(opening, frame["opening_tree"])
    recipe["A"] = SPACE + 1
    for attempt in range(256):
        check(deadline)
        base = derive(spec["sheet_seed"], str(attempt))
        plain, offsets = recipe["tree_source"](corpus, derive(base, "source"), "P")
        if spec["starts_with_space"]:
            for body in plain:
                body[0] = SPACE
        plain = project(plain, frame["planted_windows"])
        if prefix_lengths(plain) != opening:
            continue
        key = frozen_key(f"Separator{spec['move_size']}", derive(base, "bank"), derive(base, "move"))
        move = key["rows"][-1]
        physical_key = dict(physical=key["reset"], advance=1, sites=key["sites"], row=move)
        if not legal(physical_key):
            continue
        glyphs = physical(dict(q=key["reset"], sites=key["sites"], separator_row=move,
                               plaintext=plain), frame)
        assert all(a != b for body in glyphs for a, b in pairwise(body))
        assert not spec["starts_with_space"] or all(body[0] == SPACE for body in plain)
        assert sum(i != p for i, p in enumerate(move)) == spec["move_size"]
        assert sum(replay(physical_key, plain, glyphs)) == 1027
        packet = dict(ciphertext=glyphs, windows=scan(glyphs))
        flags = prefix_schedule(packet, plain)
        answer = dict(plaintext=plain, flags=flags, move=move, key=physical_key)
        return packet, answer, dict(attempt=attempt, master=base, offsets=offsets,
                                    replayed_glyphs=1027, **spec)
    raise RuntimeError(f"Could not draw {tag} in 256 declared attempts")


def packets(plan, deadline):
    sheets, keys, records = {}, {}, {}
    for label in SHEETS:
        check(deadline)
        if label in ARCHIVED:
            old, answer, refs = archive(label)
            flags, move = old["flags"], answer["separator_row"]
            assert prefix_schedule(old, answer["plaintext"]) == flags
            record = dict(archive_packet=refs["packet"], archive_evaluator=refs["sealed_answer"])
            packet = {key: old[key] for key in ("ciphertext", "windows")}
        else:
            packet, answer, record = new_sheet(label, plan, deadline)
            flags, move = answer["flags"], answer["move"]
            evaluator = WORK / "packets" / f"{label}-evaluator.json"
            write(evaluator, answer)
            record["evaluator"] = pin(evaluator)
        packet_file = WORK / "packets" / f"{label}.json"
        write(packet_file, packet)
        sheet = make_sheet(packet, flags)
        assert len(sheet.ends) == 9
        assert len(sheet.nodes) >= 160
        sheets[label], keys[label] = sheet, move
        records[label] = dict(
            packet=pin(packet_file), shared_decisions=len(sheet.nodes), physical_decisions=sum(sheet.ends),
            pre_window_ends=sheet.ends, shared_space_decisions=sheet.reference.count("1"),
            physical_spaces=sum(f == 1 for row in flags for f in row),
            leading_spaces=sum(mask[0] == 1 for mask in flags),
            move_support=sum(p != i for i, p in enumerate(move)), **record)
    assert len({row["packet"]["sha256"] for row in records.values()}) == len(SHEETS)
    return sheets, keys, records


def alternatives(tag, sheet, cut, hazard):
    depth = ceil(len(sheet.nodes) * cut / 100)
    reference = sheet.reference[:depth]
    base, true_block = reference[:-BLOCK], reference[-BLOCK:]
    window = sheet.nodes[depth - BLOCK:depth]
    initial_ages = extension_ages(sheet.nodes, base, len(sheet.ends))
    block_rng = Random(seed(f"curve/{tag}/{cut}/block"))

    def priority(bits):
        ages = initial_ages.copy()
        probability = 0.0
        for (_, bodies), bit in zip(window, bits, strict=True):
            age = ages[bodies[0]]
            assert all(ages[body] == age for body in bodies)
            p_space = hazard[min(age + 1, len(hazard) - 1)]
            probability += log(p_space if bit == "1" else 1 - p_space)
            for body in bodies:
                ages[body] = 0 if bit == "1" else max(1, age + 1)
        return log(-log1p(-block_rng.random())) - probability, bits

    universe = (format(value, f"0{BLOCK}b") for value in range(1 << BLOCK))
    chosen = sorted(priority(bits) for bits in universe if bits != true_block)[:SAMPLE]
    jobs = [dict(cut=cut, kind="truth", bits=reference, parent=base)]
    jobs.extend(dict(cut=cut, kind="block", bits=base + block, parent=base) for _, block in chosen)
    for kind, start_index in (("recent", depth - BLOCK), ("anywhere", 0)):
        rng = Random(seed(f"curve/{tag}/{cut}/{kind}"))
        for _ in range(SAMPLE):
            i = rng.randrange(start_index, depth)
            bits = reference[:i] + str(1 - int(reference[i])) + reference[i + 1:]
            jobs.append(dict(cut=cut, kind=kind, bits=bits, parent=reference[:i], flip_index_0=i))
    return jobs


def bank_curves(tag, sheet, move, jobs, hazard, plan, deadline):
    packet = sheet.packet | {"move": move}
    by_base = defaultdict(list)
    for index, job in enumerate(jobs):
        by_base[(job["cut"], job["parent"])].append((index, job["bits"][len(job["parent"]):]))
    groups = [(base, [suffix for _, suffix in rows]) for (_, base), rows in by_base.items()]
    spec = plan["bank"]["width_adapter_binary" if tag == "en11" else "frozen_binary"]
    binary = ROOT / verify(spec)["path"]
    stem = WORK / "curves" / f"{tag}-bank"
    data = tree_wire(replace(sheet, packet=packet), hazard, "curve", CALL_CAP, deadline, groups)
    if tag == "en11":
        # Document the exact frozen wrapper's rejection of the width before using the range adapter.
        frozen = ROOT / plan["bank"]["frozen_binary"]["path"]
        _, precheck, error = invoke([frozen], deadline, stem.with_name(f"{tag}-bank-width-guard"),
                                    data, expected_code=1)
        assert error.strip() == "move width"
    else:
        precheck = None
    raw, process, _ = invoke([binary], deadline, stem, data)
    cpu, parsed, tail = parse_curve(raw, groups)
    assert next(tail, None) is None
    ordered = [None] * len(jobs)
    parent_cpu = 0.0
    for summary, source in zip(parsed, by_base.values(), strict=True):
        parent_cpu += summary["base_cpu_s"]
        for row, (index, _) in zip(summary["queries"], source, strict=True):
            row["reason"] = ("cap" if row["cpu_s"] > CALL_CAP else
                             "bank" if not row["sites"] else "phase" if not row["phase"] else "survives")
            ordered[index] = row
    assert all(row is not None for row in ordered)
    # The adapter must give exactly the original bank/phase decisions on a standard-width sheet.
    parity = None
    if tag == "en2":
        adapter = ROOT / plan["bank"]["width_adapter_binary"]["path"]
        adapted, probe, _ = invoke([adapter], deadline, stem.with_name(f"{tag}-adapter-parity"), data)
        _, witness, extra = parse_curve(adapted, groups)
        assert next(extra, None) is None
        for left, right in zip(parsed, witness, strict=True):
            assert (left["base_sites"], left["base_phase"]) == (right["base_sites"], right["base_phase"])
            assert [(v["mask"], v["phase"]) for v in left["queries"]] == [
                (v["mask"], v["phase"]) for v in right["queries"]]
        parity = dict(matches=len(jobs), groups=len(groups), **probe)
    return ordered, dict(cpu_s=cpu, reused_parent_cpu_s=parent_cpu, engine=spec,
                         width_guard=precheck, parity=parity, **process)


def refuted(row):
    return row["reason"] not in ("cap", "survives")


def metrics(rows):
    times = [row["cpu_s"] for row in rows]
    return dict(attempts=len(rows), rejected=sum(map(refuted, rows)),
                caps=sum(row["reason"] == "cap" for row in rows), reasons=dict(Counter(
                    row["reason"] for row in rows)), cpu_s=round(sum(times), 8),
                median_cpu_s=round(median(times), 8), max_cpu_s=round(max(times), 8))


def evaluate_sheet(tag, sheets, move, hazard, plan, deadline):
    sheet = sheets[tag]
    jobs = [job for cut in CUTS for job in alternatives(tag, sheet, cut, hazard)]
    donor = DONORS[tag]
    for cut in (*CUTS, 100):
        depth = ceil(len(sheet.nodes) * cut / 100)
        jobs.append(dict(cut=cut, kind="mismatch", bits=sheet.reference[:depth], donor=donor))
    stem = WORK / "curves" / f"{tag}-root"
    write(stem.with_suffix(".json"), jobs)
    data = "".join(root_wire(sheets[job.get("donor", tag)].packet["ciphertext"],
                             sheet.flags(job["bits"]), deadline) for job in jobs)
    raw, process, _ = invoke([ROOT / plan["engine"]["path"]], deadline, stem, data)
    for job, row in zip(jobs, map(parse_root, raw.splitlines()), strict=True):
        assert row["cells"] == sum(len(bodies) for _, bodies in sheet.nodes[:len(job["bits"])])
        job["root"] = row
    bank_process = None
    if tag in ARCHIVED:
        paired = [job for job in jobs if job["kind"] != "mismatch"]
        rows, bank_process = bank_curves(tag, sheet, move, paired, hazard, plan, deadline)
        for job, row in zip(paired, rows, strict=True):
            job["bank"] = row
    write(stem.with_name(f"{tag}-results.json"), jobs)
    return jobs, dict(root_process=process, bank_process=bank_process)


def grouped(jobs, engine, cuts=(*CUTS, 100)):
    sections = {}
    for cut in cuts:
        rows = defaultdict(list)
        for job in jobs:
            if job["cut"] == cut and engine in job:
                rows[job["kind"]].append(job[engine])
        if rows:
            sections[str(cut)] = {kind: metrics(values) for kind, values in rows.items()}
    return sections


def gate(rows, jobs):
    by_sheet = {}
    count = 0
    for tag in SHEETS:
        depths = rows[tag]["root"]
        selected = [depths[str(p)]["block"] for p in (10, 25)]
        rate = mean(row["rejected"] / row["attempts"] for row in selected)
        timing = median(job["root"]["cpu_s"] for job in jobs[tag] if job["kind"] in WRONG)
        truth = all(depths[str(p)]["truth"]["reasons"] == {"survives": 1} for p in CUTS)
        passed = rate >= .9 and truth and timing <= 1
        by_sheet[tag] = dict(mean_block_rejection_10_25=rate, median_wrong_check_cpu_s=timing,
                             true_prefixes_survive=truth, passes=passed)
        count += passed
    truth_count = sum(job["root"]["reason"] == "survives" for cases in jobs.values() for job in cases
                      if job["kind"] == "truth")
    return dict(status="PASS" if count >= 6 and truth_count == len(SHEETS) * len(CUTS) else "FAIL",
                passes=count, total_sheets=len(SHEETS), truth_survived=truth_count, truth_total=32,
                by_sheet=by_sheet)


def pilot():
    deadline = stage(1)
    plan = read(OUT / "FREEZE.json")
    assert plan["status"] == "FROZEN"
    for spec in (plan["engine"], plan["bank_prior"], *plan["sources"]):
        verify(spec)
    controller = process_time()
    native = cpu_total()
    hazard = read(ROOT / plan["bank_prior"]["path"])["hazard"]
    sheets, keys, records = packets(plan, deadline)
    checkpoint("STAGE1_PACKETS", status="READY", sheets=records)
    jobs, rows = {}, {}
    for tag in SHEETS:
        jobs[tag], process = evaluate_sheet(tag, sheets, keys[tag], hazard, plan, deadline)
        rows[tag] = dict(root=grouped(jobs[tag], "root"), bank=grouped(jobs[tag], "bank"), **process)
        print(f"Stage 1 {tag}: {len(sheets[tag].nodes)} decisions, "
              f"{sum(refuted(job['root']) for job in jobs[tag] if job['kind'] in WRONG)}/300 "
              "wrong prefixes rejected", flush=True)

    all_jobs = [job for cases in jobs.values() for job in cases]
    paired = [job for job in all_jobs if "bank" in job]
    disagreement = {}
    for cut in CUTS:
        disagreement[str(cut)] = {}
        for kind in WRONG:
            subset = [job for job in paired if job["cut"] == cut and job["kind"] == kind]
            both = sum(refuted(job["root"]) and refuted(job["bank"]) for job in subset)
            disagreement[str(cut)][kind] = dict(
                both=both, withheld_only=sum(refuted(job["root"]) for job in subset) - both,
                supplied_only=sum(refuted(job["bank"]) for job in subset) - both,
                neither=sum(not (refuted(job["root"]) or refuted(job["bank"])) for job in subset))
    g1 = gate(rows, jobs)
    mismatch = {str(cut): metrics([job["root"] for job in all_jobs
                                   if job["cut"] == cut and job["kind"] == "mismatch"])
                for cut in (*CUTS, 100)}
    checkpoint(
        "STAGE1", status="COMPLETE", sheets=rows, root_all=grouped(all_jobs, "root"),
        root_paired=grouped(paired, "root"), bank_paired=grouped(paired, "bank"),
        paired_outcomes=disagreement, mismatch=mismatch,
        native_total_cpu_s=round(cpu_total() - native, 6),
        controller_cpu_s=round(process_time() - controller, 6),
        g1=g1)
    if g1["status"] == "FAIL":
        checkpoint("GATES", status="STOP_G1", g1=g1, g2="gated", g3="gated",
                   readable_recovered=False, sealed_owner_panel="not run", eye_access=False)


if __name__ == "__main__":
    environment(WORK / "tmp")
    {"freeze": freeze, "pilot": pilot}[sys.argv[1]]()

"""Screen the frozen opening bank after the synthetic admission checks pass."""

from collections import Counter
import json
import sqlite3

from ctr2129_controls import frozen, read_mode, source_inputs
from ctr2129_harvest import BANK, row_records, source_for
from ctr2129_precheck import verify_frozen
from ctr2129_protocol import (
    CAPPED, CHUNK, CONSISTENT, FIRST_SAMPLE, MAX_FIRST_SURVIVORS, OUT, RANGES,
    REFUTED, WORK, awake, begin, checkpoint, measure, packed_packet, pin, read, worker_pool, write,
)
from ctr2129_tree import ALPHABET, DEPTH, pattern, unpack

SUFFIX = OUT / "SURVIVORS.json"
INTERVALS = {"8-16": "base", "4-7": "V1", "17-24": "V1"}


def compact_write(path, data):
    target = path.with_suffix(".tmp")
    target.write_text(json.dumps(data, ensure_ascii=True, separators=(",", ":")) + "\n")
    target.replace(path)


def saving_survivors(survivors):
    encoded = json.dumps(survivors, ensure_ascii=True, separators=(",", ":"))
    if len(encoded) < 950_000:
        compact_write(SUFFIX, survivors)
    else:
        detail = WORK / "SURVIVORS_FULL.json"
        compact_write(detail, survivors)
        # Keep the candidate IDs and sequence in compact numbered public receipts.
        chunk_size = 5000
        pins = []
        for start in range(0, len(survivors), chunk_size):
            chunk = OUT / f"SURVIVORS_IDS_{start//chunk_size:04}.json"
            compact_write(chunk, [[r["sequence"], r["id"]] for r in survivors[start:start+chunk_size]])
            pins.append(pin(chunk))
        compact_write(SUFFIX, dict(count=len(survivors), ids=pins, full_details=pin(detail)))


def extract_survivor(record, verdicts, groups):
    row, heads = source_for(groups, record)
    row["source_heads"] = ["".join(ALPHABET[a] for a in body) for body in heads]
    row["pattern"] = unpack(pattern(heads))
    row["variants"] = {v: r for v, r in verdicts.items() if r != REFUTED}
    return row


def stage2():
    previous = read(OUT / "STAGE1.json")
    if previous["status"] != "PASS":
        return checkpoint("STAGE2", status="GATED_BY_STAGE1", eye_calls=0,
                          stage1=pin(OUT / "STAGE1.json"), readable_eye_text=False)
    stop = begin("STAGE2")
    started = measure()
    eye_start = awake()
    contract = frozen()
    archive, _ = verify_frozen()
    geometry = read(OUT / "TREE.json")
    groups = None
    from bv2128_run import load_eyes

    checkpoint("EYE_ACCESS", status="AUTHORIZED_BY_CONTROLS", freeze=pin(OUT / "FREEZE.json"),
               controls=pin(OUT / "STAGE1.json"), prior_eye_knowledge=contract["prior_eye_knowledge"],
               new_prediction=contract["new_prediction"])
    _, glyphs = load_eyes(contract["eye_pin_from_2128"], geometry)
    harvest = read(OUT / "HARVEST.json")
    total = harvest["deduplicated"]
    mode = read_mode()
    counts = {v: Counter() for v in RANGES}
    interval_counts = {label: Counter() for label in INTERVALS}
    refutations = {label: Counter() for label in INTERVALS}
    cpu = Counter()
    survivors = []
    samples = {}
    unique_screened = full_sequence = first_survivors = 0
    status = "RUNNING"
    journal = WORK / "eye_calls.jsonl"
    progress = OUT / "CHECKPOINTS.jsonl"

    def snapshot():
        return dict(status=status, fully_screened=unique_screened, last_complete_sequence=full_sequence,
                    total=total, eye_calls=sum(sum(c.values()) for c in counts.values()),
                    verdicts={v: {s: c[s] for s in (REFUTED, CAPPED, CONSISTENT)} for v, c in counts.items()},
                    interval_verdicts={k: dict(c) for k, c in interval_counts.items()},
                    reasons_by_interval={k: dict(c) for k, c in refutations.items()},
                    survivors=len(survivors), first_sample=samples,
                    worker_cpu_by_variant_s=dict(cpu), worker_cpu_s=sum(cpu.values()),
                    elapsed_screen_awake_s=awake()-eye_start,
                    controller_cpu_s=measure()-started, readable_eye_text=False)

    with (
        sqlite3.connect(f"file:{BANK}?mode=ro", uri=True) as connection,
        worker_pool(archive, "stage2-eye", accelerate=True) as workers,
        journal.open("x") as output,
        progress.open("x") as step_log,
    ):
        start = 1
        while start <= total and awake() < stop:
            end = min(total, FIRST_SAMPLE if start == 1 else ((start-1)//CHUNK+1)*CHUNK)
            block = row_records(connection, start, end)
            assert block and len(block) == end+1-start
            results = {v: {} for v in RANGES}
            for variant in RANGES:
                jobs = []
                for record in block:
                    seq, key = record[:2]
                    crib = (key if mode == "joint-pattern" else
                            pattern([key[i:i+DEPTH] for i in range(0, len(key), DEPTH)]))
                    jobs.append((dict(sequence=seq), packed_packet(glyphs, crib, variant)))
                for row in workers.run(jobs, stop):
                    seq, verdict = row["sequence"], row["status"]
                    assert seq not in results[variant]
                    bands = row.get("ranges", {})
                    detail = {}
                    for name, owner in INTERVALS.items():
                        if owner != variant:
                            continue
                        if name in bands:
                            detail[name] = bands[name]["status"]
                            if detail[name] == REFUTED:
                                refutations[name][bands[name]["reason"]] += 1
                        else:
                            detail[name] = "UNRESOLVED"
                        interval_counts[name][detail[name]] += 1
                    counts[variant][verdict] += 1
                    cpu[variant] += row["cpu_s"]
                    results[variant][seq] = verdict
                    output.write(json.dumps([seq, variant, verdict, round(row["cpu_s"], 7),
                                             row.get("reason"), detail, row.get("consistent_size")],
                                            separators=(",", ":"))+"\n")
            for record in block:
                seq = record[0]
                verdicts = {v: c.get(seq) for v, c in results.items()}
                fully_screened = all(v is not None for v in verdicts.values())
                if fully_screened:
                    unique_screened += 1
                    if full_sequence == seq - 1:
                        full_sequence = seq
                if any(v not in (REFUTED, None) for v in verdicts.values()):
                    if groups is None:
                        _, _, groups = source_inputs(stop)
                    survivors.append(extract_survivor(record, verdicts, groups))
                    first_survivors += seq <= FIRST_SAMPLE
            output.flush()
            if start == 1:
                samples = dict(planned=FIRST_SAMPLE, both_variants=unique_screened,
                               survivors=first_survivors, max_allowed=MAX_FIRST_SURVIVORS)
                if unique_screened == FIRST_SAMPLE and first_survivors > MAX_FIRST_SURVIVORS:
                    status = "STOPPED_LOW_SELECTIVITY"
            if any(len(r) != len(block) for r in results.values()):
                status = "TIME_LIMIT"
            if end == total and status == "RUNNING":
                status = "COMPLETE"
            summary = snapshot()
            durable = {k: summary[k] for k in (
                "status", "fully_screened", "last_complete_sequence", "verdicts",
                "survivors", "worker_cpu_s", "elapsed_screen_awake_s",
            )}
            step_log.write(json.dumps(durable, separators=(",", ":"))+"\n")
            step_log.flush()
            saving_survivors(survivors)
            checkpoint("EYE_PROGRESS", **summary)
            if status != "RUNNING":
                break
            start = end + 1
        resources = workers.stats()
    if status == "RUNNING":
        status = "TIME_LIMIT"
    saving_survivors(survivors)
    result = checkpoint("STAGE2", **snapshot(), worker_resources=resources,
                        freeze=pin(OUT / "FREEZE.json"), eye_verdict_journal=pin(journal),
                        checkpoints=pin(progress), survivor_file=pin(SUFFIX),
                        projected_unscreened_cpu_s=(total-unique_screened)*sum(cpu.values())/max(unique_screened, 1))
    if status == "COMPLETE":
        write(OUT / "FACT190.json", dict(
            fact=190, status="COMPLETE_FROZEN_BANK", screened=total, survivors=len(survivors),
            variants=result["verdicts"], corpus_census=pin(OUT / "SOURCES.json"),
            unsampled_literal_assignments=harvest["unresolved_literal_candidates"],
            context="30 normalized tokens per body, exact fact 106 pairwise opening tree, "
                    "published body order, first glyph stripped, one space mover, "
                    "common reset, shared unit advance and 27 readers, sizes 4 through 24.",
            open="Sources outside the registered units, other framing and alphabets, "
                 "other mover rules, and unsampled or non-literal openings.",
            receipt=pin(OUT / "STAGE2.json"),
        ))
    return result


if __name__ == "__main__":
    from ctr2129_protocol import environment

    environment()
    try:
        stage2()
    except Exception as exc:
        checkpoint("STAGE2_ERROR", status="ERROR", error=repr(exc))
        raise

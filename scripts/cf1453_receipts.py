"""Hash only this run's ignored outputs and audit its owned child lifecycle."""
from cf1453_watch import OUT, WORK, awake, checkpoint, started
from sc1409_replay_io import pin, read, write


def audit_fi1_exterior():
    solver = read(WORK / "outputs/fi1.solver.json")
    truth = read(WORK / "inputs/fi1.answer.json")["plaintext"]
    total = sum(map(len, truth))
    audits = []
    for index, entry in enumerate(solver["repair"]["spans"], 1):
        stem = f"fi1_TAILOPT_span{index:03d}"
        if entry["output"] is None:
            continue
        span = read(entry["output"]["path"])
        leader = read(WORK / "inputs" / f"{stem}.json")["witness"]["plaintext"]
        divergences = [(message, position)
                       for message, (found, target) in enumerate(zip(leader, truth, strict=True), 1)
                       for position, (x, y) in enumerate(zip(found, target, strict=True), 1) if x != y]
        exterior_errors = sum(m != span["message"] or p <= span["start"] for m, p in divergences)
        audits.append(dict(message=span["message"], width=entry["width"], release=span["release"],
                           first_released_position=span["start"]+1, leader_correct=total-len(divergences),
                           wrong_in_fixed_exterior=exterior_errors, exterior_accuracy_ceiling=total-exterior_errors,
                           wrong_positions_by_message={
                               str(m): [p for mm, p in divergences if mm == m]
                               for m in sorted({mm for mm, _ in divergences})
                           }, status=entry["status"], child_peak_rss_bytes=entry["child"]["peak_rss_bytes"]))
    write(OUT / "FI1_REPAIR_DIAGNOSIS.json", dict(
        scope="Opened practice post-run audit. The ceiling holds with the stored exterior fixed, "
              "independently of the repair objective.",
        fi1=audits,
    ))


def audit_oracle_key():
    oracle = read(OUT / "STAGE4_ORACLE.json")
    rows = read(oracle["solver"]["certificates"]["path"])["clause"]
    planted = read(WORK / "inputs/en0.answer.json")
    comparisons = [dict(text_sha256=row["text_sha256"],
                        same_initial_deck=row["witness"]["q"] == planted["q"],
                        same_move_rows=sum(a == b for a, b in zip(
                            row["witness"]["T"], planted["T"], strict=True)),
                        same_plaintext=row["witness"]["plaintext"] == planted["plaintext"])
                   for row in rows]
    write(OUT / "ORACLE_KEY_COMPARISON.json", dict(
        scope="Opened en0 oracle diagnostic only. These certificates are excluded from C1 unions.",
        supplied_move_rows=oracle["solver"]["supplied_move_rows"], comparisons=comparisons,
    ))


def main():
    checkpoint("STAGE5_START", status="WRITING_RECEIPTS")
    audit_fi1_exterior()
    if (OUT / "STAGE4_ORACLE.json").exists():
        audit_oracle_key()
    output_dir = WORK / "outputs"
    children = {}
    for path in sorted(output_dir.glob("*.timing.json")):
        row = read(path)
        if row.get("status") == "NOT_LAUNCHED":
            children[path.stem] = row
            continue
        if not row["reaped"] or row["free_bytes_before"] < 6 * (1 << 30):
            raise ValueError(f"Child lifecycle or disk audit failed for {path}")
        if row["peak_rss_bytes"] >= 4 * (1 << 30) and row["watchdog"] != "memory":
            raise ValueError(f"Memory watchdog receipt missing for {path}")
        children[path.stem] = {k: row[k] for k in (
            "free_bytes_before", "budget_seconds", "awake_seconds", "watchdog", "peak_rss_bytes",
            "returncode", "reaped",
        )}
    if not children:
        raise ValueError("Missing all child timing receipts")
    files = [p for group in (WORK / "inputs", output_dir)
             for p in sorted(group.iterdir()) if p.is_file() and p.suffix != ".tmp"]
    checkpoint("BULK_MANIFEST", status="HASHED", artifacts=[pin(p) for p in files],
               freeze=pin(OUT / "FREEZE.json"), union_retry=pin(OUT / "UNION_AUDIT_RETRY.json"),
               children=children,
               regeneration=(
                   "Use a replay checkout with all pinned dependencies, the opened lane 3 archive, "
                   "and the step 1451 synthetic development artifacts named by STAGE0. "
                   "From repository root create generated/cf1453/{inputs,outputs,tmp,cache}, "
                   "use a replay-local START.json with current CLOCK_UPTIME_RAW as monotonic_start, "
                   "and use /Users/vycdev/eyeloop/venv/bin/python -B. "
                   "Run scripts/cf1453_prepare.py, publish a replay freeze for the replay START/STAGE0, "
                   "then run scripts/cf1453_run.py with arguments 1 and 2 in order. "
                   "Use scripts/cf1453_shards.py with arguments 3 and 4 in order for per-plant replay "
                   "under the published union-audit amendment. "
                   "The wrappers check published freezes before launch. "
                   "Results and wall-capped counts can vary with runtime. "
                   "With saved bulk outputs use scripts/cf1453_evaluate.py case CASE, "
                   "scripts/cf1453_evaluate.py oracle en0_oracle, "
                   "and scripts/cf1453_shards.py one CASE replay_CASE 0 (or 1 to include fi0). "
                   "See FREEZE.json for versions and selector/control seeds."
               ))
    if awake() - started() >= 12600:
        raise SystemExit("Hard awake limit exceeded")
    print("Audited", len(children), "child receipts", flush=True)


if __name__ == "__main__":
    main()

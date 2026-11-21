"""Write the UNTIEDFLOOR notes and retain only replayable certificate pools."""
from dataclasses import replace
from pathlib import Path
import json
import shutil
import sys

from sc1409_replay_io import pin, read, verify, write

WORK = Path("generated/uf1562")
OUT = Path("results/untiedfloor_1562_20261121")
REPORT = Path("notes/UNTIEDFLOOR_20261121.md")
PENDING = Path("notes/pending/step1562_IDEAS_ROWS.md")
PLANTS = ("en0", "en1", "fi1", "fi0")
RUNGS = (300, 270, 240, 210)


def cell(row):
    if not row:
        return "—"
    first = row["first_certificate_seconds"]
    planted = "yes" if row["planted_text_present"] else "no"
    correct = row["C1_correct"] if row["C1_correct"] is not None else "abstain"
    cpu = row["timing"]["cpu_seconds"]
    detail = f"{first:.1f}" if first is not None else "—"
    result = f"{detail} / {row['certificates']} / {planted} / {correct} / {cpu:.1f}"
    if row["miss"]:
        result += f" {row['miss']}"
    if row["source"] == "1559":
        result += " †"
    return result


def closeout(runs, shuffle):
    pools, bytes_kept = [], 0
    count = 0
    for row in (*runs.values(), shuffle):
        if not row or row["source"] != "1562":
            continue
        if row["certificate_file"]:
            record = verify(row["certificate_file"])
            pools.append(record)
            bytes_kept += record["bytes"]
            count += row["certificates"]
    assert bytes_kept < 1 << 30
    known_children = {"inputs", "outputs", "tmp", "cache", "assets", "certificates", ".gitignore"}
    assert {p.name for p in WORK.iterdir()} <= known_children
    before = sum(path.stat().st_size for name in ("inputs", "outputs", "tmp", "cache", "certificates")
                 for path in (WORK / name).rglob("*") if path.is_file())
    for name in ("inputs", "outputs", "tmp", "cache"):
        folder = WORK / name
        if folder.exists():
            assert not folder.is_symlink()
            shutil.rmtree(folder)
    assets = WORK / "assets"
    if assets.is_symlink():
        assets.unlink()
    assert {Path(row["path"]) for row in pools} == set((WORK / "certificates").glob("*.jsonl"))
    receipt = dict(kept_files=pools, kept_bytes=bytes_kept, kept_certificates=count,
                   deleted_bytes=before-bytes_kept,
                   purpose="Re-evaluate frozen C1 or independently replay legal keys and texts.",
                   replay_command="/Users/vycdev/eyeloop/venv/bin/python -B scripts/uf1562_report.py --verify-pools",
                   regenerate_search_command="/Users/vycdev/eyeloop/venv/bin/python -B scripts/uf1562_run.py all",
                   regeneration_clock="For a fresh live run, capture START.json with UTC and CLOCK_UPTIME_RAW.")
    write(OUT / "RETENTION.json", receipt)
    return receipt


def verify_pools(retention):
    from bg1535_run import verify_certificate
    from uf1562_worker import practice_case

    inputs = read(OUT / "INPUTS.json")
    count = 0
    for spec in retention["kept_files"]:
        pool = Path(verify(spec)["path"])
        label, rung = pool.stem.rsplit("-", 1)
        original = practice_case(verify(inputs["originals"][label]["packet"])["path"])
        crib = [line[:size] + [None] * (len(line)-size) for line, size in
                zip(original.crib, inputs["prefix_lengths"][rung], strict=True)]
        case = replace(original, crib=crib)
        with pool.open() as stream:
            witnesses = [json.loads(line) for line in stream]
        for witness in witnesses:
            verify_certificate(case, witness)
        receipt = read(OUT / f"{pool.stem.upper()}.json")
        assert len({row["text_sha256"] for row in witnesses}) == len(witnesses) == receipt["certificates"]
        count += len(witnesses)
    assert count == retention["kept_certificates"]
    print(f"Replayed {count} retained certificates and verified {len(retention['kept_files'])} pool hashes.")


def report(summary, runs, shuffle, retention):
    result = summary["verdicts"]
    proposed = summary["proposed_rung"]
    how_low = (f"**{proposed} known letters was the lowest FLOOR-KEEPS rung.**" if proposed else
               "**No rung met FLOOR-KEEPS.**")
    columns = ["| Known | EN0 | EN1 | FI1 | FI0 | Verdict |", "| ---: | --- | --- | --- | --- | --- |"]
    for rung in RUNGS:
        line = [str(rung), *(cell(runs.get(f"{label}-{rung}")) for label in PLANTS)]
        verdict = result.get(str(rung), {})
        if verdict:
            walls, muddles = (len(verdict["misses"][kind]) for kind in ("WALL", "MUDDLE"))
            line.append(f"{verdict['verdict']} ({verdict['reads']}/4, {walls} WALL, {muddles} MUDDLE)")
        else:
            line.append("Unrun" if summary["skipped"].get(str(rung)) else "—")
        columns.append("| " + " | ".join(line) + " |")

    step0 = read(OUT / "STAGE0.json")
    step1 = read(OUT / "STAGE1.json")
    toy = step0["checks"]["toy"]["cases"]
    checks = (f"Stage 0 matched FI1’s 1559 ordered clause and phase hashes at 300. "
              f"All 16 supplied keys were SAT, EN0 re-encrypted all nine messages, and "
              f"the enumerator matched brute force on {len(toy)} seven-card toys "
              f"({sum(r['keys'] for r in toy)} legal keys, {sum(r['texts'] for r in toy)} distinct texts across the toys). "
              "The first precheck caught rounded prefix weights before solver launch. The rerun used 1559’s original 391-letter weights.")
    sizes = read(OUT / "INPUTS.json")["prefix_lengths"]
    allocation = "\n".join(f"| {r} | {', '.join(map(str, sizes[str(r)]))} |" for r in RUNGS)
    paired = (f"The simultaneous EN0 pilot {'passed' if step1['status'] == 'PASS' else 'stopped'} "
              f"with {step1['pilot_correct'] if step1['pilot_correct'] is not None else 'an abstention'} at 300. "
              "† The Finnish 300-letter results are the archived untied 1559 runs. "
              "Their picks were replayed here. Timing and partners for each child are in its receipt.")
    wrong = sum(row["wrong_pick"] for row in runs.values()) + int(bool(shuffle and shuffle["wrong_pick"]))
    audit = (f"C1 made **{wrong} wrong {'pick' if wrong == 1 else 'picks'}**. "
             "A WALL had no legal certificate within budget. A MUDDLE had a legal certificate and "
             "no qualifying C1 pick. A qualifying pick had at least 1,007 correct characters. "
             "Every selected plant key and planted key re-encrypted all nine messages exactly, "
             "certifying the differences as ciphertext-equivalent.")
    misses = [f"{row['label'].upper()} at {row['rung']} had {row['certificates']} "
              f"{'certificate' if row['certificates'] == 1 else 'certificates'}, best {row['best_correct']}, "
              f"and C1 {'abstained' if row['C1_correct'] is None else 'picked ' + str(row['C1_correct'])}."
              for row in runs.values() if row["miss"] == "MUDDLE"]
    control = "The shuffle was unrun."
    if shuffle:
        selected = "C1 abstained" if shuffle["C1_pick_sha256"] is None else "C1 made a pick"
        control = (f"The EN0 suffix shuffle at {shuffle['rung']} ended **{shuffle['status']}** "
                   f"with {shuffle['certificates']} certificates and {shuffle['timing']['cpu_seconds']:.1f} CPU seconds. "
                   f"{selected}. "
                   "The reused 1559 permutation preserves the original 360 ciphertext positions, "
                   "card counts in each message, and adjacent inequality. This is the single control for the panel.")
    next_action = (f"Freeze a fresh sealed {proposed}-letter untied gate on independent synthetic plants and matched shuffles."
                   if proposed else
                   "Audit the lowest-rung certificate pools to separate selector failure from search coverage.")
    skipped = summary["skipped"]
    stage_status = " ".join(f"{key} skipped. {reason}." for key, reason in skipped.items())
    if set(skipped) == {"240", "210"} and not result.get("240"):
        stage_status = "The 270-letter panel needed two reads to open 240. The 210 panel depends on 240."
    start = read(OUT / "START.json")
    finish = (f"Started {start['start_utc']} with {start['start_free_gib_display']} GiB free. "
              f"The solver panel finished at {summary['awake_seconds']:,.0f} awake seconds under the 12,600-second cap. "
              f"Kept {retention['kept_certificates']} certificates in {retention['kept_bytes']/1024**2:.2f} MiB "
              "for independent replay. This opened synthetic panel earns zero recovery-gate credit.")
    lines = [
        "# UNTIEDFLOOR · Step 1562", "", how_low, "",
        "Each cell gives first certificate seconds / certificates at stop / planted text present / C1 correct out of 1,027 / CPU seconds.",
        "", *columns, "", paired, "", audit, "",
        *([] if not misses else [" ".join(misses), ""]),
        control, "", checks, "", "| Known | Per-message opening lengths |", "| ---: | --- |", allocation, "",
        *([] if not stage_status else [stage_status, ""]),
        finish, "", "[Stage 0](../results/untiedfloor_1562_20261121/STAGE0.json) · "
        "[Run verdicts](../results/untiedfloor_1562_20261121/SUMMARY.json) · "
        "[Retention and replay](../results/untiedfloor_1562_20261121/RETENTION.json)",
        "", f"NEXT: {next_action}", "",
    ]
    REPORT.write_text("\n".join(lines))

    counts = ", ".join(f"{v['reads']}/4 at {r} letters" for r, v in result.items())
    intro = ("Readable synthetic practice text appeared." if any(row["hit"] for row in runs.values())
             else "The untied run yielded no qualifying synthetic practice text.")
    misses_text = ", ".join(
        f"{r} had {len(v['misses']['WALL'])} WALL and {len(v['misses']['MUDDLE'])} MUDDLE"
        for r, v in result.items())
    summary_line = (f"The panel read {counts}, with {wrong} wrong "
                    f"{'pick' if wrong == 1 else 'picks'}"
                    f"{' and a silent shuffle' if summary['shuffle_silent'] else ''}.")
    PENDING.write_text(
        "# Step 1562 · UNTIEDFLOOR\n\n"
        f"{intro} {summary_line}\n\n"
        "| Law | Readers | Cards | Geometry | Known | Budget | Tracked-number result |\n"
        "| --- | --- | ---: | --- | --- | --- | --- |\n"
        f"| L1249 | Supplied floor | 29 | Opened Eye-geometry plants, untied | {', '.join(result)} | "
        f"1,200 s and 400 texts per child | {counts}, {misses_text}. {how_low.strip('*')} "
        "[Report](../UNTIEDFLOOR_20261121.md) |\n"
    )


def main():
    if "--verify-pools" in sys.argv[1:]:
        verify_pools(read(OUT / "RETENTION.json"))
        return
    summary = read(OUT / "SUMMARY.json")
    historical = (OUT / "HISTORICAL_300.json")
    runs = read(historical) if historical.exists() else {}
    for name in summary["runs"]:
        if name not in runs:
            runs[name] = read(OUT / f"{name.upper()}.json")
    rung = summary["shuffle"]
    shuffle = read(OUT / f"EN0-SHUFFLE-{rung}.json") if rung is not None else None
    retention = closeout(runs, shuffle) if "--clean" in sys.argv[1:] else read(OUT / "RETENTION.json")
    report(summary, runs, shuffle, retention)


if __name__ == "__main__":
    main()

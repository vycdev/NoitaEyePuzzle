"""Build the concise research report and retain only representative witnesses."""
from pathlib import Path
import json
import shutil

from ag1539_grade import complete_lines
from bg1535_run import verify_certificate
from me1566_inputs import DEVELOPMENT
from me1566_run import POLICIES
from me1566_runtime import OUT, WORK, checkpoint, configure, pin, read, verify
from me1566_worker import local_case

REPORT = Path("notes/MUDDLEESCAPE_20261121.md")
PENDING = Path("notes/pending/step1566_IDEAS_ROWS.md")


def known_inputs():
    cases = read(OUT / "INPUTS.json")["cases"]
    transfer = OUT / "TRANSFER_INPUTS.json"
    if transfer.exists():
        cases.update(read(transfer)["cases"])
    return cases


def completed():
    for policy in POLICIES:
        for label in DEVELOPMENT:
            path = OUT / f"DEV-{policy.upper()}_{label.upper()}.json"
            if path.exists():
                yield ("development", label, path, read(path)["rows"])
    for stage, label in (("3a", "fi1"), ("3a", "fi0"), ("3b", "1558-fi0-400"), ("3c", "en0-shuffle")):
        path = OUT / f"{stage.upper()}_{label.upper()}.json"
        if path.exists():
            yield (stage, label, path, read(path)["rows"])


def retain():
    cases = known_inputs()
    kept, removed, certificate_files = [], [], set()
    for _, label, _, rows in completed():
        spec = cases[label]
        case = local_case(verify(spec["packet"])["path"])
        truth = read(verify(spec["answer"])["path"])["plaintext"] if "answer" in spec else None
        for views in rows.values():
            full = views["full"]
            if full["certificate_file"]:
                path = Path(verify(full["certificate_file"])["path"])
                certificate_files.add(path)
                records = list(complete_lines(path))
                assert len(records) == full["certificates"]
                if records:
                    examples = {records[0]["text_sha256"]: ("first", records[0])}
                    if truth:
                        def correct(record):
                            return sum(x == y for actual, expected in
                                       zip(record["witness"]["plaintext"], truth, strict=True)
                                       for x, y in zip(actual, expected, strict=True))
                        best = max(records, key=correct)
                        assert correct(best) == full["best_correct"]
                        examples.setdefault(best["text_sha256"], ("best", best))
                    for name, view in views.items():
                        wanted = view["C1_pick_sha256"]
                        if wanted:
                            selected = next(row for row in records if row["text_sha256"] == wanted)
                            examples.setdefault(wanted, (f"{name} pick", selected))
                            certificate_files.add(Path(view["C1_pick"]["path"]))
                    dest = path.with_name(f"{path.stem}-examples.jsonl")
                    with dest.open("w") as stream:
                        for reason, record in examples.values():
                            verify_certificate(case, record)
                            stream.write(json.dumps(dict(record, retained_as=reason), separators=(",", ":")) + "\n")
                    kept.append(dict(pin(dest), witnesses=len(examples)))
            raw = full["solver_snapshot"]
            if raw:
                certificate_files.add(Path(raw["path"]))
    for record in read(OUT / "INPUTS.json")["pools"].values():
        certificate_files.add(Path(record["path"]))
    for path in sorted(certificate_files):
        assert path.is_relative_to(WORK)
        removed.append(pin(path))
        path.unlink()
    for path in sorted((WORK / "outputs").glob("*.json.tmp")):
        removed.append(pin(path))
        path.unlink()
    for name in ("stage3.py", "PLAN-transfer.md"):
        draft = WORK / name
        if draft.exists():
            removed.append(pin(draft))
            draft.unlink()
    for name in ("cache", "tmp"):
        path = WORK / name
        if any(path.iterdir()):
            shutil.rmtree(path)
            path.mkdir()
    total = sum(path.stat().st_size for path in WORK.rglob("*") if path.is_file())
    assert total <= 1 << 30
    return checkpoint("RETENTION", status="COMPLETE", retained_bytes=total,
                      examples=kept, example_count=sum(row["witnesses"] for row in kept),
                      removed=removed, retained="Pinned input packets, opened synthetic keys, roots, solver tables, logs and representative witnesses.",
                      reproduce="Copy the pinned upstream practice inputs and run scripts/me1566_run.py stage0, final-toys and stage2 using ~/eyeloop/venv/bin/python -B. Fresh stopwatch and empty generated output folders required.")


def show(number):
    return "—" if number is None else str(number)


def pick(row):
    return f"{row['C1_correct']:,}" if row["C1_correct"] is not None else (
        "picked" if row["C1_pick"] else "abstain")


def report():
    configure()
    s0 = read(OUT / "STAGE0_FINAL_TOYS.json")
    s1 = read(OUT / "STAGE1.json")["rows"]
    s2 = read(OUT / "STAGE2.json")
    transfer = read(OUT / "STAGE3.json") if (OUT / "STAGE3.json").exists() else None
    verdict = transfer["status"] if transfer else s2["status"]
    retention = read(OUT / "RETENTION.json")
    ranking = {row["policy"]: len(row["rescues"]) for row in s2["ranking"]}
    rows = list(completed())
    hits = sum(view["full"]["hit"] for _, _, _, pair in rows for view in pair.values())
    wrong = sum(view["full"]["wrong_pick"] for _, _, _, pair in rows for view in pair.values())
    any_read = bool(hits)
    outcome = "Readable synthetic text appeared." if any_read else "C1 selected no readable synthetic text."
    decision = {
        "MUDDLE-NONE": "Neither continuation rescued a development muddle at the common CPU budget, so the development rule stopped transfer.",
        "MUDDLE-DEV": "A continuation rescued a development muddle, but the transfer checks did not establish a held-out rescue with retention and a silent shuffle.",
        "MUDDLE-HURTS": "The selected continuation lost a Finnish read that its paired baseline kept.",
        "MUDDLE-FIX": "The selected continuation rescued the held-out muddle, kept the baseline Finnish reads and returned no pick for the shuffle.",
    }[verdict]
    next_task = {
        "MUDDLE-NONE": "Compare the card-move rows shared by each English wrong-text pool with the planted rows to design a temporary post-certificate row constraint.",
        "MUDDLE-DEV": "Locate which card-move rows separate the held-out pool from the planted text before designing another continuation.",
        "MUDDLE-HURTS": "Test whether the continuation can preserve an unchanged enumeration stream while exploring alternate texts within the same budget.",
        "MUDDLE-FIX": "Freeze the winning continuation for a new four-plant sealed 330-letter gate with matched shuffles.",
    }[verdict]
    phase_reached = [views["phase"]["full"]["certificates"] for stage, _, _, views in rows
                     if stage == "development" and "phase" in views]
    if verdict == "MUDDLE-NONE" and phase_reached and not all(phase_reached):
        next_task = ("Compare phase and unchanged enumeration from a reproducible first-certificate "
                     "checkpoint with equal post-certificate CPU.")
    toy_cases = s0["toys"]["cases"]
    texts = sum(row["legal_texts"] for row in toy_cases)
    keys = sum(row["legal_keys"] for row in toy_cases)
    report_lines = ["# MUDDLEESCAPE · Step 1566", "",
                    f"**{outcome} {verdict}.** {decision}", "",
                    f"Stage 0 matched the ordered clause and phase digests from two pinned reconstructions, "
                    "plus the archived inventories and planted-key conflict counts. The 1560 EN0 and EN1 files "
                    "recorded counts and topology without ordered digests. Both planted keys were SAT and "
                    f"replayed nine messages each. All {len(toy_cases)} seven-card toys exhausted to the "
                    f"brute-force text sets ({texts} texts over {keys} legal keys). "
                    "[Formula checks](../results/muddleescape_1566_20261121/STAGE0.json) · "
                    "[Final toys](../results/muddleescape_1566_20261121/STAGE0_FINAL_TOYS.json)", "",
                    "| Archived pool | Certs / texts | Keys per text | Min / median errors | Closest errors in copy windows / first 16 hidden | Unanimously wrong |",
                    "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for caption, key in (("EN0 untied", "en0"), ("EN1 untied", "en1"), ("EN1 tied", "en1-rerun-tied")):
        row = s1[key]
        windows, near = (row[name] for name in ("closest_copy_window_range", "closest_near_cut_range"))
        def bounds(values):
            return str(values[0]) if values[0] == values[1] else f"{values[0]}–{values[1]}"
        report_lines.append(f"| {caption} | {row['certificates']} / {row['distinct_texts']} | 1 | "
                            f"{row['min_distance']} / {row['median_distance']:g} | {bounds(windows)} / {bounds(near)} | "
                            f"{row['unanimously_wrong']} |")
    report_lines += ["", "EN1 varied at 71 hidden sites untied and 74 tied. The untied pool omitted the planted letter at "
                     "31 hidden sites, including two unanimous errors. The tied pool omitted it at 26, all variable. "
                     "The diagnosis receipt indexes each affected message position and letter (0–25 are a–z, 26 is space). "
                     "[Diagnosis](../results/muddleescape_1566_20261121/STAGE1.json)", "",
                     "Each cell gives first certificate in awake seconds / distinct texts / best correct / C1 / CPU seconds. "
                     "Rescue required agreement with the result at the pair's common CPU budget. "
                     "[Frozen methods](../results/muddleescape_1566_20261121/DEVELOPMENT.md)", "",
                     "| Cohort and arm | Continuation | Paired baseline |", "| --- | --- | --- |"]
    for stage, label, path, pair in rows:
        policy = next(name for name in pair if name != "baseline")
        def cell(row):
            row = row["full"]
            first = row["first_certificate_seconds"]
            return (f"{first:.1f}" if first is not None else "—") + (
                f" / {row['certificates']} / {show(row['best_correct'])} / {pick(row)} / "
                f"{row['timing']['cpu_seconds']:.1f}")
        baseline = cell(pair["baseline"]) if "baseline" in pair else "—"
        report_lines.append(f"| {stage} {label.upper()} · {policy} | {cell(pair[policy])} | {baseline} |")
    walls = [f"{label.upper()} ({policy})" for stage, label, _, pair in rows if stage == "development"
             for policy, views in pair.items() if policy != "baseline" and not views["full"]["certificates"]]
    if walls:
        report_lines += ["", f"The continuation never activated on {', '.join(walls)} because its child "
                         "reached the awake cap before the first certificate."]
    report_lines += ["", f"Development rescues by method were {ranking['consensus']} for consensus and "
                     f"{ranking['phase']} for phase. Every accepted certificate replayed all nine messages. "
                     f"The full runs produced {wrong} wrong C1 picks. "
                     "[Pair seals and grades](../results/muddleescape_1566_20261121/)", ""]
    if transfer:
        report_lines += [f"The published plan selected {transfer['policy']}. No-loss, held-out rescue, and shuffle "
                         f"silence were {transfer['no_loss']}, {transfer['held_out_rescue']}, and "
                         f"{transfer['null_silent']}, respectively. The 1558 evidence contains 400 texts at "
                         "360 supplied letters. We rebuilt its requested 400-letter input. Step 1561 used the same "
                         "FI0 plant and had the exact text in its pool, so it supplied no independent muddle. "
                         "[Plan](../results/muddleescape_1566_20261121/PLAN.md) · "
                         "[Transfer](../results/muddleescape_1566_20261121/STAGE3.json)", ""]
    report_lines += [f"The clock started at {read(OUT / 'START.json')['utc']} with 121 GiB free. "
                     f"Research and retention ended after {retention['awake_seconds']:.0f} measured awake seconds. "
                     f"Kept {retention['example_count']} representative certificates and "
                     f"{retention['retained_bytes'] / 2**20:.1f} MiB of local materials for replay. "
                     "Initial preflight loading recursed through its own wrapper, and the first diagnostic call "
                     "passed a string where the archive reader expected a path. Both were corrected before development. "
                     "Some named upstream files were hashed before copying. A header from the already-opened 1561 "
                     "synthetic key was inspected after the development freeze and did not feed either policy. "
                     "The experiment used synthetic puzzles and earns zero recovery-gate credit. "
                     "[Retention](../results/muddleescape_1566_20261121/RETENTION.json)", "",
                     f"NEXT: {next_task}", ""]
    REPORT.write_text("\n".join(report_lines))
    PENDING.write_text(
        "# Step 1566 · MUDDLEESCAPE\n\n"
        f"{outcome} {decision}\n\n"
        "| Tier 1 ID | Hypothesis and test | Result |\n"
        "| --- | --- | --- |\n"
        f"| 1566-MUDDLEESCAPE | After the first legal text, use temporary disagreement constraints or "
        "phase preferences against recent majorities. Compare with unchanged E+P and C1 on opened plants. | "
        f"{verdict}. Consensus {ranking['consensus']}/2 and phase {ranking['phase']}/2 development rescues "
        f"with {wrong} wrong C1 picks in the full runs. [Report](../MUDDLEESCAPE_20261121.md) |\n\n"
        f"Tracked-number line · L1249, floor readers, 29 cards, Eye geometry, 330 known letters, "
        f"consensus {ranking['consensus']}/2 and phase {ranking['phase']}/2 English muddle rescues.\n"
    )


if __name__ == "__main__":
    configure()
    if not (OUT / "RETENTION.json").exists():
        retain()
    report()

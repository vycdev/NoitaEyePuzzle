"""Run the single allowed post-pilot or post-panel reader comparison."""

import subprocess
from unittest.mock import patch

from dh2050_build import build as build_holes
from dr2012_model import MIN_CORRECT, legal, replay, support, trace
from ft1578_runtime import ROOT, interruptible, pin, read, verify, write
from rr2056_run import (
    BUILD, LIMIT, OUT, RESERVE, SOURCE, WORK, archived, begin, checkpoint,
    remaining, run_cases, run_workers, seed, start, summary,
)
from sz1996_practice import digest


def fixed_reader():
    """Keep the reader and naming phases, with width 12 throughout the search."""
    text = SOURCE.read_text()
    replacements = {
        "return MinWidth <= moved && moved <= MaxWidth;": "return moved == 12;",
        "        small_moves(initial);\n": "",
        "constexpr int ReferenceWidth = 16;": "constexpr int ReferenceWidth = 12;",
        "epoch(current, size, 20, i % 3 == 1, i % 3 != 2, true);":
            "epoch(current, size, 20, i % 3 == 1, i % 3 != 2, false);",
    }
    # Remove scouts and ranking across widths. Warm starts and restarts now
    # compete only against previous candidates at the supplied width.
    start_of_scout = text.index("        for (int size = MinWidth; size <= MaxWidth")
    start_of_flexible = text.index("        for (int i = 0; !spaces.empty()", start_of_scout)
    text = text[:start_of_scout] + text[start_of_flexible:]
    rank_start = text.index("            std::stable_sort(sizes.begin()")
    rank_end = text.index("            const int s = spaces[", rank_start)
    text = text[:rank_start] + "            constexpr int size = ReferenceWidth;\n" + text[rank_end:]
    for old, new in replacements.items():
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    text = text.replace("// A capped compatibility rung retains the archived size-16 starting prior.\n"
                        "        // Every width then receives a scout before the variable-width search.",
                        "// The diagnostic starts and stays at the supplied width.")
    target = WORK / "rr2056_fixed12.cpp"
    binary = WORK / "rr2056_fixed12"
    target.write_text(text)
    subprocess.run([*BUILD, str(target), "-o", str(binary)], check=True, timeout=60)
    return target, binary


def diagnosis_of_cap(panel, pilot):
    for stage, receipt in (("STAGE2", panel), ("STAGE1", pilot)):
        for tag, row in receipt.get("rows", {}).items():
            if row.get("true_size") == 12 and not row.get("read") and row.get("power_capped"):
                return stage, tag, row
    return None


def fixed_comparison(selection):
    stage, tag, original = selection
    case = read(ROOT / verify(original["answer"])["path"])
    seal = read(OUT / f"{stage}_SEAL.json")
    seed_value = seal["cases"][tag]["search_seed"]
    target, binary = fixed_reader()
    result = run_cases("STAGE3", {tag: case}, "fixed", 1200, binary=binary, fixed_width=12,
                       seeds={tag: seed_value})
    row = result[tag]
    if row["status"] in ("UNRUN", "WORKER_ERROR", "AWAKE_DEADLINE"):
        inference = "Diagnostic incomplete."
    elif row["read"]:
        inference = "A width-12-only allocation read this capped sheet in the larger diagnostic budget."
    else:
        inference = "Knowing the move size was insufficient for a read on this sheet."
    checkpoint("STAGE3", "FIXED_SIZE", parent_stage=stage, parent=tag, fixed_size=12,
               source=pin(target), binary=pin(binary), inference=inference,
               blind={field: original.get(field) for field in
                      ("cpu_s", "max_coverage", "cpu_s_by_phase", "fixed_cpu_s_by_width",
                       "flexible_cpu_s_by_ending_width", "width_on_exit", "coverage_by_size")},
               rows=result, **summary(result))


def hole_comparison(panel):
    with patch("ft1578_runtime.environment", lambda _: None):
        import dh2050_run as holes
    lane1 = ROOT.parent / "NoitaEyePuzzle/results/deckholes_2050_20261129"
    freeze_path = lane1 / "FREEZE.json"
    plan = read(freeze_path)
    reference = next(p for p in plan["builds"] if p["path"].endswith("/dh2050-v1"))
    archived_binary = lane1 / "generated/build/dh2050-v1"
    lane1_pin = verify(reference, archived_binary) if archived_binary.is_file() else None
    folder = WORK / "stage3"
    solver = folder / "solver"
    solver.mkdir(parents=True)
    build_dir = folder / "build"
    build_holes(build_dir)
    binary = build_dir / "dh2050-v1"
    actual = verify(reference, binary)
    deadline = start()["start_awake"] + LIMIT - RESERVE
    packets, cases, decks = {}, {}, {}
    for index, tag in enumerate(("12-en-1", "12-fi-1")):
        case = read(ROOT / verify(panel["rows"][tag]["answer"])["path"])
        mask_seed = seed(f"stage3/holes/{tag}")
        deck, positions, _ = holes.partial_deck(case, {"holes": mask_seed}, 8)
        rng_seed = seed(f"stage3/hole-search/{tag}")
        path = solver / f"case-{index:02d}.in"
        path.write_text(holes.wire(case["glyphs"], deck, case["key"]["advance"],
                                   600, rng_seed, deadline))
        packets[tag] = dict(input=pin(path), hole_slots=positions, mask_seed=mask_seed,
                            search_seed=rng_seed, answer_sha256=digest(case))
        decks[tag], cases[tag] = deck, case
    checkpoint("STAGE3_PACKETS", "SEALED_INPUTS", cases=packets)
    raw = run_workers(solver, packets, binary, "STAGE3")
    seal = checkpoint("STAGE3_SEAL", "SEALED_BEFORE_EVALUATION",
                      cases={tag: dict(packet, **raw.get(tag, {})) for tag, packet in packets.items()})
    rows = {}
    for tag, case in cases.items():
        record = seal["cases"][tag]
        assert digest(case) == record["answer_sha256"]
        if tag not in raw or raw[tag]["returncode"]:
            rows[tag] = dict(status="UNRUN" if tag not in raw else "WORKER_ERROR")
            continue
        output = ROOT / verify(record["output"])["path"]
        stats, candidates = holes.unpack(output.read_text(), case["key"]["advance"])
        assert stats["holes"] == 8
        for candidate in candidates:
            key = candidate["key"]
            assert legal(key) and key["advance"] == case["key"]["advance"]
            assert support(key) == candidate["width"]
            assert all(g < 0 or g == k for g, k in zip(decks[tag], key["physical"], strict=True))
            text = trace(key, case["glyphs"])
            replay(key, text, case["glyphs"])
        row = dict(**stats, status="CAPPED" if stats["cpu_s"] >= 600 else "KEYLESS_PRELUDE",
                   read=False, hole_slots=record["hole_slots"])
        if stats["awake_cap"] and stats["cpu_s"] < 600:
            row["status"] = "AWAKE_DEADLINE"
        if candidates:
            correct, differences = archived.agreement(text, case["plain"])
            path = folder / f"{tag}-selected.json"
            write(path, dict(key=key, plaintext=text))
            row.update(status="READ" if correct >= MIN_CORRECT else "LEGAL_KEY",
                       read=correct >= MIN_CORRECT, correct_chars=correct, replayed_bodies=9,
                       certified_differences=differences, recovered_size=support(key),
                       selected=pin(path), cpu_to_first_legal_s=candidates[0]["time"])
        rows[tag] = row
    checkpoint("STAGE3", "HOLES", reader=actual, lane1_retained_binary=lane1_pin,
               archived_freeze=pin(freeze_path), archived_binary=reference, rows=rows,
               cpu_budget_s=600, reads=sum(r.get("read", False) for r in rows.values()))


def diagnostic():
    pilot = read(OUT / "STAGE1.json")
    panel = read(OUT / "STAGE2.json")
    if panel is None:
        assert pilot["status"] == "UNPOWERED"
        panel = checkpoint("STAGE2", "GATED_OFF", reason="Pilot produced zero reads.")
    if remaining() < 2700:
        checkpoint("STAGE3", "SKIPPED", reason="Fewer than 45 measured awake minutes remained.")
        return
    if panel["status"] == "INCOMPLETE":
        checkpoint("STAGE3", "SKIPPED", reason="Stage 2 ended without a complete gate verdict.")
        return
    begin("STAGE3")
    if panel["status"] == "PASS":
        hole_comparison(panel)
        return
    selection = diagnosis_of_cap(panel, pilot)
    if selection is None:
        checkpoint("STAGE3", "SKIPPED", reason="Neither cohort contained an eligible capped size-12 plant.")
        return
    fixed_comparison(selection)


if __name__ == "__main__":
    interruptible()
    diagnostic()

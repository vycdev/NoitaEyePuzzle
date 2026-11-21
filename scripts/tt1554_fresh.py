"""Generate fresh practice inputs and run the frozen TIETRIM360 comparison."""
from collections import Counter
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch
import random
import shutil
import sys

import tt1554_run as run
from tt1554_run import OUT, WORK, PLANTS, CLOSEOUT, END, GEOMETRY, CORE, GIB, PREFIXES, PYTHON
from tt1554_run import awake, checked, checkpoint, git_pin, pin, public_branches, read, verify, write
from sc1409_replay_io import native_input, text_hash

SCRIPT = Path(__file__).relative_to(Path.cwd())
CAP = 1200
READERS = [29*x//27 for x in range(27)]
CONSTRUCTION = Path("results/copytie29_1544_20261121/INPUTS.json")


def build_pipeline():
    sandbox = WORK / "replay"
    for name in (Path("scripts/eg1279_priors.py"), GEOMETRY):
        dest = sandbox / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            dest.symlink_to(name.absolute())
    common = Path("scripts/tk1310_common.py")
    shutil.copyfile(common, sandbox / common)
    native = sandbox / "generated" / "tk1310"
    native.mkdir(parents=True, exist_ok=True)
    builds = {}
    for name in ("detect", "oracle"):
        dest = native / f"{name}.dylib"
        builds[name] = dict(timing=checked(f"build-{name}", 90, lambda _: [
            "clang++", "-O3", "-std=c++17", "-dynamiclib", f"scripts/tk1310_{name}.cpp", "-o", dest]),
            binary=pin(dest))
    return builds


def blind_child(input_path, output, plant_id):
    sys.path.insert(0, str((WORK / "replay/scripts").resolve()))
    import tk1310_calibrate as frozen

    original_solve = frozen.Instance.solve
    captured = {}

    def save_repairs(instance, *args, **kwargs):
        result = original_solve(instance, *args, **kwargs)
        captured["repairs"] = result["optimal_sets"]
        return result

    with patch.object(frozen.Instance, "solve", save_repairs):
        status, partitions, windows = frozen.blind(read(input_path), int(plant_id))
    repairs = captured["repairs"]
    if partitions is not None:
        assert frozen.sha(repairs) == status["alternatives_sha256"]
    write(output, dict(status=status, windows=windows, repairs=repairs,
                       groups=partitions["b_intersection"] if partitions else None))


def build_practice(books):
    from cr1413_common import opening, recipe
    from cr1413_prepare import matched_null, source_corpus
    from cs1464_engine import prefix_packet
    from ct1544_run import known_mask
    from ds1484_packets import replay
    from lf1458_family import make_context
    from sc1409_replay_io import Case, parse

    geo = read(GEOMETRY)
    contract, branches, contract_pin = public_branches()
    assert run.window_shape(contract["original_windows"]) == run.window_shape(geo["S3"]["windows"])
    assert contract["background"] == geo["S3"]["fixed_background"]
    s3 = geo["S3"]
    env = recipe()
    ring = make_context(READERS)
    core = read(CORE / "TIE_CORE.json")["classes"]
    core_pairs = run.allpairs(core)
    assert len(core_pairs) == 641
    background = {tuple(c) for edge in s3["fixed_background"] for c in edge}
    expected_export = read(CONSTRUCTION)["exporter"]
    export = Path(expected_export["path"])
    if not export.is_file():
        export = Path.home() / "code/NoitaEyePuzzle" / export
    exporter = verify(dict(expected_export, path=str(export)))
    rows = {}
    for idx, tag in enumerate(PLANTS):
        seeds = {kind: 15540000000 + 100000*j + idx
                 for j, kind in enumerate(("text", "key", "branch", "shuffle"))}
        branch = random.Random(seeds["branch"]).randrange(len(branches))
        holes = set(map(tuple, branches[branch]))
        retained = [pair for pair in run.support(s3["windows"]) if not holes.intersection(pair)]
        branch_layout = dict(geo, S3=dict(s3, edit_cells=branches[branch],
                                         retained_copy_equalities=retained))
        env["geometry"] = lambda: branch_layout
        text, trace = env["source"](source_corpus(books[tag]), seeds["text"], "P")
        assert not run.wrong_pairs(core_pairs, text)
        key, retries = ring["keygen"](seeds["key"], 29)
        key["plaintext"] = text
        ct = ring["encrypt"](text, key, 29)
        assert opening(ct, geo["opening_pairs"], env["lcp"])
        assert all(x != y for row in ct for x, y in zip(row, row[1:]))
        crib = known_mask(text, PREFIXES)
        lang = tag[:2]
        case = Case(29, 27, {}, {0: list(range(29))}, ct, crib,
                    str(WORK / "assets" / f"lm_{lang}.bin"), str(WORK / "assets" / f"S_{lang}.bin"))
        assert case.readers == READERS and len(replay(case.packet(), key)) == 1027
        assert sum(x is not None for row in crib for x in row) == 360
        shuffled, shuffle_checks = matched_null(ct, [[-1 if x is None else x for x in row] for row in crib],
                                                 background, seeds["shuffle"])
        assert opening(shuffled, geo["opening_pairs"], env["lcp"])
        for b, (before, after) in enumerate(zip(ct, shuffled, strict=True)):
            assert Counter(before) == Counter(after)
            assert all(before[t] == after[t] for t, x in enumerate(crib[b])
                       if x is not None or (b, t) in background)
        packet, prefix, root = (WORK / "inputs" / f"{tag}{ext}" for ext in (".txt", ".prefix.txt", ".root.json"))
        null_packet = WORK / "inputs" / f"{tag}-shuffle.txt"
        answer = WORK / "answers" / f"{tag}.json"
        native_input(case, packet, CAP)
        null = replace(case, ciphertext=shuffled)
        native_input(null, null_packet, CAP)
        prefix_packet(case, prefix, 90)
        null_prefix = WORK / "inputs" / f"{tag}-shuffle.prefix.txt"
        prefix_packet(null, null_prefix, 90)
        assert prefix.read_bytes() == null_prefix.read_bytes()
        assert parse(packet) == case and parse(null_packet) == null
        timing = checked(f"{tag}-root", 95, lambda _: [export, prefix, root, "root"])
        result = read(root)
        assert result["status"] == "ROOT_COMPLETE" and result["root_consistent"]
        write(answer, key)
        answer.chmod(0o600)
        rows[tag] = dict(source=books[tag]["id"], seeds=seeds, branch_index=branch, edited_cells=branches[branch],
                         provenance=trace, row_rejections=retries, root_timing=timing, root=pin(root),
                         packet=pin(packet), prefix=pin(prefix), answer=pin(answer), null_packet=pin(null_packet),
                         ciphertext_sha256=text_hash(ct), null_ciphertext_sha256=text_hash(shuffled),
                         shuffle_checks=shuffle_checks, prefix_packets_identical=True)
    assert len({row["ciphertext_sha256"] for row in rows.values()}) == 4
    write(OUT / "COHORT.json", dict(plants=rows, exporter=exporter, branch_contract=contract_pin,
                                  branches=940, readers=READERS, prefixes=PREFIXES))
    return rows


def derive_fresh(label, packet, k, idx):
    geo = read(GEOMETRY)
    case = run.local_case(packet)
    cipher = WORK / "inputs" / f"{label}.cipher.json"
    raw_path = WORK / "outputs" / f"{label}.blind.json"
    write(cipher, case.ciphertext)
    timing = checked(f"{label}-blind", 200, lambda _: [
        PYTHON, "-B", SCRIPT, "blind", cipher, raw_path, 1554000 + idx])
    raw = read(raw_path)
    row = dict(pipeline=raw["status"], raw=pin(raw_path), timing=timing, ciphertext_sha256=text_hash(case.ciphertext))
    if raw["groups"] is None:
        return row
    trimmed = run.trimmed_core(geo, raw["windows"], raw["repairs"], k)
    pairs = run.allpairs(trimmed)
    assert pairs <= run.allpairs(raw["groups"])
    bg = run.allpairs(run.partition(geo["lengths"], [tuple(map(tuple, e)) for e in geo["S3"]["fixed_background"]]))
    assert len(bg) == 257 and bg <= pairs
    ties = WORK / "ties" / f"{label}.json"
    write(ties, dict(body_order=geo["body_order"], lengths=geo["lengths"], trim_k=k,
                     ciphertext_sha256=row["ciphertext_sha256"], enumeration=raw["status"]["enumeration"],
                     nonsingleton_classes=[g for g in trimmed if len(g)>1]))
    row.update(run.score(trimmed, case.crib), trimmed_tie_file=pin(ties), pairs_above_background=len(pairs-bg),
               all_classes_sha256=run.canonical(trimmed), untrimmed_pairs=len(run.allpairs(raw["groups"])))
    return row


def stage2():
    decision = read(OUT / "STAGE1.json")
    assert decision["status"] == "FROZEN"
    k = decision["chosen_k"]
    committed = [git_pin(p, "origin/main") for p in (
        OUT / "PLAN.md", OUT / "STAGE1.json", SCRIPT, run.SCRIPT, "scripts/tt1554_sources.py")]
    checkpoint("STAGE2_START", status="RUNNING", frozen_k=k, committed=committed)
    builds = build_pipeline()
    source_receipt = OUT / "SOURCE_RESERVATION.json"
    if source_receipt.is_file():
        source_time = read(WORK / "outputs/sources.timing.json")
        assert source_time["returncode"] == 0 and source_time["reaped"] and not source_time["watchdog"]
    else:
        source_time = checked("sources", 420, lambda _: [PYTHON, "-B", SCRIPT, "sources"])
    books = read(source_receipt)["books"]
    for book in books.values():
        verify(book["raw"])
        verify(book["body"])
    plants = build_practice(books)
    rows, nulls = {}, {}
    for idx, (tag, spec) in enumerate(plants.items()):
        packet, root, key_path = (verify(spec[key])["path"] for key in ("packet", "root", "answer"))
        row = derive_fresh(tag, packet, k, idx)
        null = derive_fresh(f"{tag}-shuffle", verify(spec["null_packet"])["path"], k, idx+4)
        # Record both derivations by hash before the evaluator reads the letters.
        seal = checkpoint(f"{tag.upper()}_TIES", status="SEALED_FOR_EVALUATION", plant=row, shuffle=null)
        if "trimmed_tie_file" in row:
            key = read(key_path)
            trimmed = read(verify(row["trimmed_tie_file"])["path"])["nonsingleton_classes"]
            untrimmed = read(verify(row["raw"])["path"])["groups"]
            row.update(wrong_pairs=len(run.wrong_pairs(run.allpairs(trimmed), key["plaintext"])),
                       untrimmed_wrong_pairs=len(run.wrong_pairs(run.allpairs(untrimmed), key["plaintext"])))
            grid = WORK / "outputs" / f"{tag}-fresh-grid.json"
            result = WORK / "outputs" / f"{tag}-fresh-keyed.json"
            write(grid, {str(k):trimmed})
            row["key_timing"] = checked(f"{tag}-fresh-keyed", 240, lambda _: [
                PYTHON, "-B", run.SCRIPT, "keyed", packet, root, key_path, grid, result])
            row["planted_key"] = read(result)["key_checks"][str(k)]
            assert (row["planted_key"] == "SAT") == (row["wrong_pairs"] == 0)
        rows[tag], nulls[tag] = row, null
        checkpoint(f"{tag.upper()}_QUALITY", status="COMPLETE", plant=row, shuffle=null,
                   tie_seal_utc=seal["utc"])
    sat = sum(row.get("planted_key") == "SAT" for row in rows.values())
    total = sum(row.get("wrong_pairs", 0) for row in rows.values())
    verdict = "TRIM-CLEAN" if sat == 4 and total == 0 else "TRIM-LEAKY" if sat >= 3 else "TRIM-FAILS"
    complete = all("planted_key" in row for row in rows.values())
    nulls_clean = all(row.get("pairs_above_background") == 0 for row in nulls.values())
    checkpoint("STAGE2", status="COMPLETE" if complete else "UNRESOLVED_MINIMUM",
               verdict=verdict, frozen_k=k, sat=sat, wrong_pairs_measured=total, nulls_clean=nulls_clean,
               plants=rows, shuffles=nulls, pipeline_builds=builds, sources=source_time)


def solve_child(packet, root, output, stop, launched, ties):
    import ct1544_worker as frozen
    with patch.object(frozen, "load_case", run.local_case):
        frozen.solve(packet, root, output, float(stop), float(launched), ties)


def score_decoder(label, spec, tie, shuffle):
    import ag1539_grade as grade
    from ct1544_worker import matches
    from ds1484_packets import replay

    packet = verify(spec["null_packet"] if shuffle else spec["packet"])["path"]
    root = verify(spec["root"])["path"]
    ties = verify(tie["trimmed_tie_file"])["path"]
    output = WORK / "outputs" / f"{label}.json"
    timing = run.child(label, CAP, lambda t: [
        PYTHON, "-B", SCRIPT, "solve", packet, root, output, t+CAP-.8, t, ties])
    grade.WORK, grade.OUT, grade.SHUFFLE = WORK, OUT, "en0-shuffle"
    with (patch.object(grade, "load_case", run.local_case),
          patch.object(grade, "packet", lambda _: Path(packet)),
          patch.object(grade, "answer", lambda _: Path(verify(spec["answer"])["path"]))):
        selected = grade.select(label, label, grade.EAGER, timing)
        stats, pool, chosen = selected
        groups = read(ties)["nonsingleton_classes"]
        assert all(matches(entry["witness"]["plaintext"], groups) for entry in pool)
        if output.exists():
            raw = read(output)
            stats.update(initial_cnf=raw["initial_cnf"], root_fixed=raw["root_fixed"],
                         tie_clauses=raw["initial_families"].get("copy_ties", {}).get("clauses", 0))
        grade.seal(label.upper(), {label:selected})
        result = grade.grade(selected)
        if chosen and not shuffle:
            case = run.local_case(packet)
            truth = replay(case.packet(), read(spec["answer"]["path"]))
            picked = replay(case.packet(), chosen["witness"])
            differences = [i for i,(a,b) in enumerate(zip(truth,picked,strict=True)) if a!=b]
            assert picked == chosen["flat"] and result["C1_correct"] == 1027-len(differences)
            result.update(residual_positions=differences, certified_equivalent=True, exact_messages=9)
        if shuffle:
            result["shuffle_silent"] = bool(result["solver_snapshot"] and result["shuffle_silent"])
    checkpoint(f"{label.upper()}_DECODE", **result)
    return result


def stage3():
    quality = read(OUT / "STAGE2.json")
    cohort = read(OUT / "COHORT.json")["plants"]
    for record in read(OUT / "PINS.json")["verified"]:
        verify(record)
    checkpoint("STAGE3_START", status="RUNNING", frozen_k=quality["frozen_k"])
    runs, skipped = {}, {}
    # Preserve the four plants in order, dropping the shuffle and then FI0 if time runs short.
    for label in (*PLANTS, "en0-shuffle"):
        shuffle = label.endswith("-shuffle")
        tag = label.removesuffix("-shuffle")
        tie = quality["shuffles" if shuffle else "plants"][tag]
        if "trimmed_tie_file" not in tie:
            skipped[label] = "Frozen 1310 search did not resolve the minimum"
        elif awake()+CAP >= END-CLOSEOUT-60:
            skipped[label] = "Insufficient awake time for the full 1,200 seconds"
        elif shutil.disk_usage(WORK).free < 6*GIB:
            skipped[label] = "Free disk below 6 GiB"
        else:
            runs[label] = score_decoder(label, cohort[tag], tie, shuffle)
    reads = sum(row["hit"] for label, row in runs.items() if label in PLANTS)
    wrong = sum(row["wrong_pick"] for row in runs.values())
    silent = runs.get("en0-shuffle", {}).get("shuffle_silent")
    evaluated = sum(runs.get(tag, {}).get("evaluable", False) for tag in PLANTS)
    checkpoint("STAGE3", status="COMPLETE" if evaluated == 4 and silent else "CONTROL_OR_RUN_UNCONFIRMED",
               reads=reads, wrong_picks=wrong, evaluated=evaluated,
               shuffle_silent=silent, archived_reads=dict(oracle=3, untied=1, untrimmed_blind=0),
               runs=runs, skipped=skipped, gate_credit=0)


def main():
    action, *args = sys.argv[1:]
    if action == "sources":
        from tt1554_sources import reserve
        reserve(PLANTS)
        return
    {"stage2": stage2, "stage3": stage3, "blind": blind_child, "solve": solve_child}[action](*args)


if __name__ == "__main__":
    main()

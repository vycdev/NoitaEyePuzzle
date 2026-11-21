"""Fresh practice quality, frozen recovery, and the public Eye size measurement."""
from collections import Counter
from dataclasses import replace
from pathlib import Path
import random
import shutil
import sys
from unittest.mock import patch

import cr1558_common as common
from cr1558_common import (CAP, CLOSEOUT, CONSTRUCTION, CONTRACT, CORE, END, GEOMETRY, GIB, OUT,
                           PLANTS, PREFIXES, READERS, REPAIR_LIMIT, TRIMMED, WORK, awake,
                           canonical, checkpoint, child, git_pin, invoke, local_case, pin,
                           read, verify, write)
from cr1558_rules import Evidence, TRIM, direct_supports, pairs, partition, score
from cr1558_run import CODE, keyed
from sc1409_replay_io import native_input, text_hash


def public_contract():
    frozen = next(row for row in read(CORE / "PINS.json")["contracts"] if row["path"] == str(CONTRACT))
    return read(verify(frozen)["path"])["selections"]["S3"], frozen


def build_pipeline():
    sandbox = WORK / "replay"
    for name in (Path("scripts/eg1279_priors.py"), Path("scripts/tk1310_common.py"), GEOMETRY):
        dest = sandbox / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(name, dest)
    native = sandbox / "generated/tk1310"
    native.mkdir(parents=True, exist_ok=True)
    builds = {}
    for name in ("detect", "oracle"):
        source, dest = f"scripts/tk1310_{name}.cpp", native / f"{name}.dylib"
        timing = child(f"build-{name}", 90, [
            "clang++", "-O3", "-std=c++17", "-dynamiclib", source, "-o", dest])
        builds[name] = dict(timing=timing, binary=pin(dest))
    return builds


def blind_child(input_path, output, plant_id):
    sys.path.insert(0, str((WORK / "replay/scripts").resolve()))
    import tk1310_calibrate as frozen

    original_solve = frozen.Instance.solve
    captured = {}

    def deterministic_solve(instance, *, cap, enumerate_cap, verify_each):
        assert (cap, enumerate_cap, verify_each) == (20, REPAIR_LIMIT, False)
        fitted = original_solve(instance, cap=float("inf"), enumerate_cap=REPAIR_LIMIT,
                                verify_each=verify_each)
        captured.update(fitted)
        return fitted

    with patch.object(frozen.Instance, "solve", deterministic_solve):
        status, partitions, windows = frozen.blind(read(input_path), int(plant_id))
    repairs = captured["optimal_sets"]
    assert partitions is not None and repairs and captured["minimum"] is not None
    assert canonical(repairs) == status["alternatives_sha256"]
    assert captured["enumeration"] == "COMPLETE" or len(repairs) == REPAIR_LIMIT
    assert all(len(edits) == captured["minimum"] for edits in repairs)
    assert len({tuple(map(tuple, branch)) for branch in repairs}) == len(repairs)
    write(output, dict(status=status, windows=windows, repairs=repairs, groups=partitions["b_intersection"],
                       iterations=captured["iterations"], cuts=captured["cuts"]))


def local_export():
    spec = read(CONSTRUCTION)["exporter"]
    destination = WORK / "assets/root_export"
    if not destination.exists():
        source = Path(spec["path"])
        if not source.is_file():
            source = Path.home() / "code/NoitaEyePuzzle" / source
        shutil.copyfile(source, destination)
        destination.chmod(0o700)
    return verify(dict(spec, path=str(destination)))


def build_practice(books):
    from cr1413_common import opening, recipe
    from cr1413_prepare import matched_null, source_corpus
    from cs1464_engine import prefix_packet
    from ct1544_run import known_mask
    from ds1484_packets import replay
    from lf1458_family import make_context
    from sc1409_replay_io import Case, parse

    destination = OUT / "COHORT.json"
    if destination.is_file():
        return read(destination)["plants"]
    geometry = read(GEOMETRY)
    public, receipt = public_contract()
    branches = public["optimal_edit_sets"]
    assert len(branches) == 940
    layout = geometry["S3"]
    env, ring = recipe(), make_context(READERS)
    background = {tuple(c) for edge in layout["fixed_background"] for c in edge}
    exporter = local_export()
    rows = {}
    for idx, tag in enumerate(PLANTS):
        seeds = {kind: 15580000000 + 100000 * j + idx
                 for j, kind in enumerate(("text", "key", "branch", "shuffle"))}
        branch = random.Random(seeds["branch"]).randrange(len(branches))
        holes = set(map(tuple, branches[branch]))
        retained = [p for p in direct_supports(layout["windows"]) if not holes.intersection(p)]
        branch_layout = dict(geometry, S3=dict(layout, edit_cells=branches[branch],
                                               retained_copy_equalities=retained))
        env["geometry"] = lambda: branch_layout
        text, trace = env["source"](source_corpus(books[tag]), seeds["text"], "P")
        key, retries = ring["keygen"](seeds["key"], 29)
        key["plaintext"] = text
        cipher = ring["encrypt"](text, key, 29)
        assert opening(cipher, geometry["opening_pairs"], env["lcp"])
        assert all(x != y for body in cipher for x, y in zip(body, body[1:]))
        crib = known_mask(text, PREFIXES)
        language = tag[:2]
        case = Case(29, 27, {}, {0: list(range(29))}, cipher, crib,
                    str(WORK / "assets" / f"lm_{language}.bin"), str(WORK / "assets" / f"S_{language}.bin"))
        assert case.readers == READERS and len(replay(case.packet(), key)) == 1027
        assert sum(x is not None for row in crib for x in row) == 360
        shuffled, checks = matched_null(cipher, [[-1 if x is None else x for x in row] for row in crib],
                                        background, seeds["shuffle"])
        assert opening(shuffled, geometry["opening_pairs"], env["lcp"])
        for b, (before, after) in enumerate(zip(cipher, shuffled, strict=True)):
            assert Counter(before) == Counter(after)
            assert all(x != y for x, y in zip(after, after[1:]))
            assert all(before[t] == after[t] for t, x in enumerate(crib[b])
                       if x is not None or (b, t) in background)
        packet, prefix, root = (WORK / "inputs" / f"{tag}{ext}" for ext in (".txt", ".prefix.txt", ".root.json"))
        null_packet, null_prefix = (WORK / "inputs" / f"{tag}-shuffle{ext}" for ext in (".txt", ".prefix.txt"))
        answer = WORK / "answers" / f"{tag}.json"
        null = replace(case, ciphertext=shuffled)
        native_input(case, packet, CAP)
        native_input(null, null_packet, CAP)
        prefix_packet(case, prefix, 90)
        prefix_packet(null, null_prefix, 90)
        assert prefix.read_bytes() == null_prefix.read_bytes()
        assert parse(packet) == case and parse(null_packet) == null
        timing = child(f"{tag}-root", 95, [exporter["path"], prefix, root, "root"])
        result = read(root)
        assert result["status"] == "ROOT_COMPLETE" and result["root_consistent"]
        write(answer, key)
        answer.chmod(0o600)
        rows[tag] = dict(source=books[tag]["id"], seeds=seeds, branch_index=branch, edited_cells=branches[branch],
                         provenance=trace, row_rejections=retries, root_timing=timing, root=pin(root),
                         packet=pin(packet), prefix=pin(prefix), answer=pin(answer), null_packet=pin(null_packet),
                         ciphertext_sha256=text_hash(cipher), null_ciphertext_sha256=text_hash(shuffled),
                         shuffle_checks=checks, prefix_packets_identical=True)
    assert len({row["ciphertext_sha256"] for row in rows.values()}) == 4
    write(destination, dict(plants=rows, exporter=exporter, branch_contract=receipt,
                            branches=940, readers=READERS, prefixes=PREFIXES))
    return rows


def derive(label, packet, rule, idx, geometry):
    case = local_case(verify(packet)["path"])
    cipher = WORK / "inputs" / f"{label}.cipher.json"
    path = WORK / "outputs" / f"{label}.blind.json"
    write(cipher, case.ciphertext)
    timing = invoke(f"{label}-blind", 600, "blind", cipher, path, 1558000 + idx, checked=False)
    if timing["watchdog"] or timing["returncode"]:
        return dict(status="INCOMPLETE", timing=timing,
                    error=(WORK / "tmp" / f"{label}-blind.log").read_text()[-2500:]), {}
    raw = read(path)
    evidence = Evidence(geometry, raw["windows"], raw["repairs"])
    repair_file = WORK / "repairs" / f"{label}.json"
    write(repair_file, dict(windows=raw["windows"], repairs=raw["repairs"],
                            repairs_sha256=raw["status"]["alternatives_sha256"]))
    assert canonical(raw["repairs"]) == raw["status"]["alternatives_sha256"]
    parts = {arm: evidence.groups(variant) for arm, variant in
             (("untrimmed", "untrimmed"), ("trimmed", "C0"), ("filtered", rule))}
    assert parts["untrimmed"] == [list(map(tuple, g)) for g in raw["groups"]]
    bg = pairs(partition(geometry["lengths"], evidence.background))
    assert len(bg) == 257 and bg <= pairs(parts["filtered"]) <= pairs(parts["trimmed"]) <= pairs(parts["untrimmed"])
    c_sha = text_hash(case.ciphertext)
    files, results = {}, {}
    for arm, groups in parts.items():
        tie_file = WORK / "ties" / f"{label}-{arm}.json"
        write(tie_file, dict(body_order=geometry["body_order"], lengths=geometry["lengths"],
                             arm=arm, rule={"untrimmed": None, "trimmed": "C0", "filtered": rule}[arm],
                             ciphertext_sha256=c_sha, enumeration=raw["status"]["enumeration"],
                             repairs_sha256=raw["status"]["alternatives_sha256"],
                             nonsingleton_classes=[group for group in groups if len(group) > 1]))
        files[arm] = pin(tie_file)
        results[arm] = dict(score(groups, case.crib), pairs_above_background=len(pairs(groups)-bg))
    return dict(status="COMPLETE", pipeline=raw["status"], iterations=raw["iterations"], cuts=raw["cuts"],
                repair_file=pin(repair_file), raw=pin(path), timing=timing, ciphertext_sha256=c_sha,
                tie_files=files, arms=results), parts


def stage2():
    decision = read(OUT / "STAGE1.json")
    assert decision["status"] == "FROZEN"
    rule = decision["rule"]
    committed = [git_pin(path, "origin/main") for path in (*CODE, OUT / "PLAN.md", OUT / "STAGE1.json")]
    checkpoint("STAGE2_START", status="RUNNING", rule=rule, committed=committed)
    builds = build_pipeline()
    sources = invoke("sources", 600, "sources")
    books = read(OUT / "SOURCE_RESERVATION.json")["books"]
    for book in books.values():
        for item in [book["raw"], book["body"], *book["chapter_captures"]]:
            verify(item)
    cohort = build_practice(books)
    geometry = read(GEOMETRY)
    rows, nulls = {}, {}
    for idx, tag in enumerate(PLANTS):
        spec = cohort[tag]
        row, parts = derive(tag, spec["packet"], rule, idx, geometry)
        null, _ = derive(f"{tag}-shuffle", spec["null_packet"], rule, idx + 4, geometry)
        seal = checkpoint(f"{tag.upper()}_TIES", status="SEALED_FOR_EVALUATION", plant=row, shuffle=null)
        if parts:
            text = read(verify(spec["answer"])["path"])["plaintext"]
            case = local_case(spec["packet"]["path"])
            checks, timing = keyed(f"{tag}-fresh", spec, parts)
            for arm, groups in parts.items():
                row["arms"][arm].update(score(groups, case.crib, text), planted_key=checks[arm])
                assert (checks[arm] == "SAT") == (row["arms"][arm]["wrong_pairs"] == 0)
            row["key_timing"] = timing
            row["implied_lost"] = row["arms"]["trimmed"]["implied"] - row["arms"]["filtered"]["implied"]
        rows[tag], nulls[tag] = row, null
        checkpoint(f"{tag.upper()}_QUALITY", status=row["status"], plant=row, shuffle=null, tie_seal_utc=seal["utc"])
    sat = sum(r.get("arms", {}).get("filtered", {}).get("planted_key") == "SAT" for r in rows.values())
    complete = all(r["status"] == "COMPLETE" for r in (*rows.values(), *nulls.values()))
    nulls_clean = all(r.get("arms", {}).get("filtered", {}).get("pairs_above_background") == 0
                      for r in nulls.values())
    verdict = "CORROB-CLEAN" if sat == 4 else "CORROB-LEAKY" if sat == 3 else "CORROB-FAILS"
    checkpoint("STAGE2", status="COMPLETE" if complete else "INCOMPLETE", verdict=verdict, rule=rule,
               planted_keys_sat=sat, nulls_clean=nulls_clean, plants=rows, shuffles=nulls,
               pipeline_builds=builds, sources=sources,
               implied_lost=sum(r.get("implied_lost", 0) for r in rows.values()))


def solve_child(packet, root, output, stop, launched, ties):
    import ct1544_worker as frozen

    with patch.object(frozen, "load_case", local_case):
        frozen.solve(packet, root, output, float(stop), float(launched), ties)


def score_decoder(label, spec, tie, shuffle):
    import ag1539_grade as grade
    from ct1544_worker import matches
    from ds1484_packets import replay

    packet = verify(spec["null_packet" if shuffle else "packet"])["path"]
    root, ties = verify(spec["root"])["path"], verify(tie)["path"]
    output = WORK / "outputs" / f"{label}.json"
    timing = child(label, CAP, lambda t: [
        common.PY, "-B", common.SCRIPT, "solve", packet, root, output, t + CAP - .8, t, ties],
        checked=False)
    grade.WORK, grade.OUT, grade.SHUFFLE = WORK, OUT, "en0-shuffle"
    with (patch.object(grade, "load_case", local_case),
          patch.object(grade, "packet", lambda _: Path(packet)),
          patch.object(grade, "answer", lambda _: Path(verify(spec["answer"])["path"]))):
        selected = grade.select(label, label, grade.EAGER, timing)
        stats, pool, chosen = selected
        groups = read(ties)["nonsingleton_classes"]
        assert all(matches(entry["witness"]["plaintext"], groups) for entry in pool)
        if output.is_file():
            raw = read(output)
            stats.update(initial_cnf=raw["initial_cnf"], root_fixed=raw["root_fixed"],
                         tie_clauses=raw["initial_families"].get("copy_ties", {}).get("clauses", 0))
        grade.seal(label.upper(), {label: selected})
        result = grade.grade(selected)
        result["evaluable"] = bool(result["evaluable"] and result["solver_snapshot"])
        if chosen and not shuffle:
            case = local_case(packet)
            truth = replay(case.packet(), read(verify(spec["answer"])["path"]))
            picked = replay(case.packet(), chosen["witness"])
            residuals = [i for i, (a, b) in enumerate(zip(truth, picked, strict=True)) if a != b]
            assert picked == chosen["flat"] and result["C1_correct"] == 1027-len(residuals)
            result.update(residual_positions=residuals, certified_equivalent=True, exact_messages=9)
        if shuffle:
            result["shuffle_silent"] = result["evaluable"] and result["shuffle_silent"]
        result["tie_file"] = tie
    checkpoint(f"{label.upper()}_DECODE", **result)
    return result


def stage3():
    quality = read(OUT / "STAGE2.json")
    cohort = read(OUT / "COHORT.json")["plants"]
    for item in read(OUT / "PINS.json")["verified"]:
        verify(item)
    checkpoint("STAGE3_START", status="RUNNING", rule=quality["rule"])
    runs, skipped = {}, {}
    order = ([("filtered", tag) for tag in PLANTS] + [("filtered", "en0-shuffle")] +
             [("trimmed", tag) for tag in PLANTS])
    for arm, label in order:
        shuffle = label.endswith("-shuffle")
        tag = label.removesuffix("-shuffle")
        leaf = label if arm == "filtered" else f"{label}-trim"
        source = quality["shuffles" if shuffle else "plants"][tag]
        if "tie_files" not in source:
            skipped[leaf] = "The deterministic repair list did not finish"
            continue
        files = source["tie_files"]
        if arm == "trimmed" and (read(files["trimmed"]["path"])["nonsingleton_classes"] ==
                                  read(files["filtered"]["path"])["nonsingleton_classes"]):
            skipped[leaf] = "Same ties as the filtered run"
        elif awake() + CAP >= END - CLOSEOUT - 120:
            skipped[leaf] = "Insufficient awake time for the full 1,200 seconds"
        elif shutil.disk_usage(WORK).free < 6 * GIB:
            skipped[leaf] = "Free disk below 6 GiB"
        else:
            prior = OUT / f"{leaf.upper()}_DECODE.json"
            runs[leaf] = read(prior) if prior.is_file() else score_decoder(leaf, cohort[tag], files[arm], shuffle)
    filtered = [v for key, v in runs.items() if key in PLANTS]
    trimmed = [v for key, v in runs.items() if key.endswith("-trim")]
    shuffle = runs.get("en0-shuffle", {}).get("shuffle_silent")
    report = lambda rows: dict(evaluable=sum(r["evaluable"] for r in rows),
                               reads=sum(r["hit"] for r in rows), wrong_picks=sum(r["wrong_pick"] for r in rows))
    checkpoint("STAGE3", status="COMPLETE" if sum(r["evaluable"] for r in filtered) == 4 and shuffle else "PARTIAL",
               filtered=report(filtered), trim_controls=report(trimmed), historical_trim_only=dict(reads=3, cases=4,
               wrong_picks=0), shuffle_silent=shuffle, runs=runs, skipped=skipped, gate_credit=0)


def stage4():
    decision = read(OUT / "STAGE1.json")
    rule = decision["rule"]
    checkpoint("STAGE4_START", status="RUNNING", rule=rule)
    geometry = read(GEOMETRY)
    contract, receipt = public_contract()
    windows, repairs = contract["original_windows"], contract["optimal_edit_sets"]
    assert len(windows) == 18 and len(repairs) == 940 and contract["enumeration_status"] == "COMPLETE"
    assert len({tuple(sorted(map(tuple, p))) for p in repairs}) == 940
    assert canonical(sorted(map(sorted, repairs))) == read(CORE / "EYE_S3.json")["branch_list_canonical_sha256"]
    assert contract["background"] == geometry["S3"]["fixed_background"]
    assert windows == geometry["S3"]["windows"] or [
        tuple(w[k] for k in ("id", "i", "s", "j", "t", "n")) for w in windows] == [
        tuple(w[k] for k in ("id", "i", "s", "j", "t", "n")) for w in geometry["S3"]["windows"]]
    original = pairs(read(CORE / "TIE_CORE.json")["classes"])
    archived_trim = verify(read(TRIMMED / "STAGE4.json")["tie_file"])
    trimmed = pairs(read(archived_trim["path"])["nonsingleton_classes"])
    assert len(original) == 641 and len(trimmed) == 475 and trimmed <= original
    filtered = Evidence(geometry, windows, repairs).groups(rule)
    retained = pairs(filtered)
    assert retained <= trimmed
    stats = dict(pairs=len(retained), classes=len(filtered), tied_classes=sum(len(g) > 1 for g in filtered),
                 overlap_641=len(retained & original), overlap_475=len(retained & trimmed),
                 lost_from_641=len(original-retained), lost_from_475=len(trimmed-retained))
    tie_file = OUT / "EYE_CORROBORATED_TIES.json"
    write(tie_file, dict(body_order=geometry["body_order"], lengths=geometry["lengths"],
                         trim_k=TRIM, rule=rule, windows=18, repairs=940,
                         nonsingleton_classes=[g for g in filtered if len(g) > 1], **stats))
    checkpoint("STAGE4", status="COMPLETE", rule=rule, windows=18, repairs=940, **stats,
               public_contract=receipt, archived_trim=archived_trim, eye_tie_file=pin(tie_file),
               eye_solver_runs=0)


def main(action, args):
    if action == "sources":
        from cr1558_sources import reserve
        reserve(PLANTS)
    else:
        {"blind": blind_child, "solve": solve_child, "stage2": stage2,
         "stage3": stage3, "stage4": stage4}[action](*args)

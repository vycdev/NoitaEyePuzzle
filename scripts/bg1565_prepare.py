"""Freeze and seal the fresh synthetic cohort using the fixed Eye-geometry recipe."""
import argparse
from collections import Counter
from dataclasses import replace
import os
from pathlib import Path
import random
import secrets

from bg1565_pins import (CONTRACT, EASY, EXPORTER, GEOMETRY, PINS, REPAIR, canonical, checked_child,
                         derive, pushed)
from bg1565_runtime import (ARM, OUT, PLANTS, PREFIXES, PYTHON, READERS, ROOT, RULE, SHUFFLES, SOLVER,
                            WORK, copy_pin, local_pin, setup, stage, verify_local, write)
from cr1558_rules import direct_supports, pairs
from sc1409_replay_io import Case, native_input, parse, read, text_hash

PREFREEZE = OUT / "PREFREEZE.json"
COHORT = OUT / "COHORT.json"
PROTOCOL = OUT / "PROTOCOL.json"
SOURCES = OUT / "SOURCE_RESERVATION.json"
PLAN = OUT / "PLAN.md"
EVALUATOR = WORK / "evaluator"
SEEDS = EVALUATOR / "seeds.json"
INPUTS = SOLVER / "inputs"
OPENED = WORK / "opened"
REHEARSAL = WORK / "REHEARSAL.json"
ROOT_BATCHES = [[f"{label}-tied", f"{label}-untied"] for label in PLANTS]
BATCHES = [*ROOT_BATCHES, list(SHUFFLES[:2]), list(SHUFFLES[2:])]
CHECKS = dict(stage1="Each planted key must be SAT in both formulas with exactly nine replays",
              admissibility="One preregistered draw per root, without redraws or tie edits",
              primary="BLIND360", secondary="UNTIED360", common_tied_shuffles=True,
              paired="TIES-HELP or TIES-HURT for a one-arm hit; EVEN for equal hits; also tally pairs")
FRAMING = dict(law="L1249", cards=29, alphabet=27, readers=READERS, prefix_lengths=list(PREFIXES),
               lengths=[98, 102, 117, 101, 136, 123, 118, 119, 113],
               windows=18, branches=940, source="1554 P projected prose with one uniform 1310 S3 branch",
               null="1554 within-body suffix shuffle, preserving the nominal mask and fixed background",
               ties="Ciphertext-only 1558 deterministic minimum and up to 5000 listed repairs; "
                    "1554 closure intersection with distance >4 in every direct support")


def freeze():
    assert read(OUT / "STAGE0.json")["status"] == read(OUT / "SOURCE_AUDIT.json")["status"] == "PASS"
    assert not PREFREEZE.exists()
    EVALUATOR.mkdir(mode=0o700, parents=True, exist_ok=True)
    seeds = {label: {kind: secrets.randbits(128) for kind in ("text", "key", "branch", "shuffle")}
             for label in PLANTS}
    write(SEEDS, seeds)
    SEEDS.chmod(0o600)
    write(PREFREEZE, dict(arm=ARM, rule=RULE, checks=CHECKS, framing=FRAMING, batches=BATCHES,
                          sources=local_pin(SOURCES), pins=local_pin(PINS),
                          generator=local_pin(Path(__file__)), seeds_sha256=local_pin(SEEDS)["sha256"],
                          search_code=[local_pin(ROOT / "scripts" / script) for script in
                                       ("bg1565_worker.py", "bg1565_job.py", "bg1565_grade.py")],
                          blind_repair_seeds=dict(zip([*PLANTS, *SHUFFLES], range(1565000, 1565008), strict=True)),
                          timing_thresholds_awake=[1200, 3600, 7200]))


def supplied_check(packet, root, ties, answer, destination):
    from pysat.solvers import Cadical300

    from ct1544_worker import matches, tied_builder
    from ds1484_packets import replay
    from kn25_1493_checks import assumptions, extract
    import kn25_1493_eager as eager
    from nm1399_run import physical
    from sc1409_replay_sat import FALSE
    from sc1409_sat import SEED

    case, domains, key = parse(packet), read(root), read(answer)
    groups = read(ties)["nonsingleton_classes"]
    assert len(replay(case.packet(), key)) == 1027
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    results = {}
    for arm, constraints in (("untied", []), ("tied", groups)):
        with Cadical300() as solver:
            solver.configure({"seed": SEED})
            model = tied_builder(eager.build, constraints)(solver, case, domains, ARM["name"])
            given = assumptions(model, key)
            assert FALSE not in given and given
            sat = solver.solve(assumptions=given)
            assert sat == matches(key["plaintext"], constraints)
            if sat:
                recovered, _ = extract(model, solver, "eager")
                assert recovered == key
            results[arm] = dict(planted_key="SAT" if sat else "UNSAT",
                                assignments=len(given), cnf=model.formula.counts(),
                                tie_clauses=model.formula.family_counts().get("copy_ties", {}).get("clauses", 0),
                                conflicts=solver.accum_stats()["conflicts"])
    write(Path(destination), dict(arms=results, exact_messages=9, exact_letters=1027))


def cell(packet, root, tie_file, kind, label, cap):
    return dict(packet=packet, root=root, ties=tie_file, kind=kind, plant=label, cap=cap)


def build():
    from cr1413_common import opening, recipe
    from cr1413_prepare import matched_null, source_corpus
    from cs1464_engine import prefix_packet
    from ct1544_run import known_mask
    from lf1458_family import make_context

    stage("STAGE1_START", status="RUNNING")
    assert not COHORT.exists() and not INPUTS.exists()
    pushed(PREFREEZE.relative_to(ROOT))
    freeze_spec = read(PREFREEZE)
    assert freeze_spec["generator"] == local_pin(Path(__file__))
    assert freeze_spec["seeds_sha256"] == local_pin(SEEDS)["sha256"]
    assert freeze_spec["framing"] == FRAMING and freeze_spec["batches"] == BATCHES
    for record in freeze_spec["search_code"]:
        verify_local(record)
    books = read(verify_local(freeze_spec["sources"]))["books"]
    seeds = read(SEEDS)
    geo, contract = read(ROOT / GEOMETRY), read(ROOT / CONTRACT)["selections"]["S3"]
    layout = geo["S3"]
    branches = contract["optimal_edit_sets"]
    assert contract["enumeration_status"] == "COMPLETE" and contract["minimum_physical_edits"] == 2
    assert len(branches) == len({tuple(sorted(map(tuple, holes))) for holes in branches}) == FRAMING["branches"]
    assert geo["lengths"] == FRAMING["lengths"] and len(layout["windows"]) == FRAMING["windows"]
    window_fields = ("id", "i", "s", "j", "t", "n")
    shape = lambda windows: [tuple(w[k] for k in window_fields) for w in windows]
    assert shape(layout["windows"]) == shape(contract["original_windows"])
    assert layout["fixed_background"] == contract["background"]
    background = {tuple(c) for edge in layout["fixed_background"] for c in edge}
    env, ring = recipe(), make_context(READERS)
    INPUTS.mkdir(mode=0o700, parents=True)
    scratch = EVALUATOR / "preseal"
    scratch.mkdir(mode=0o700)
    cells, checks, provenance, answers = {}, {}, {}, {}
    for label in PLANTS:
        seed, book = seeds[label], books[label]
        branch_id = random.Random(seed["branch"]).randrange(len(branches))
        branch = branches[branch_id]
        holes = set(map(tuple, branch))
        retained = [pair for pair in direct_supports(layout["windows"]) if not holes.intersection(pair)]
        env["geometry"] = lambda: dict(geo, S3=dict(layout, edit_cells=branch,
                                                     retained_copy_equalities=retained))
        letters, trace = env["source"](source_corpus(book), seed["text"], "P")
        key, retries = ring["keygen"](seed["key"], 29)
        key["plaintext"] = letters
        ct = ring["encrypt"](letters, key, 29)
        assert list(map(len, ct)) == FRAMING["lengths"] and opening(ct, geo["opening_pairs"], env["lcp"])
        assert all(x != y for body in ct for x, y in zip(body, body[1:]))
        crib = known_mask(letters, PREFIXES)
        assert sum(x is not None for body in crib for x in body) == 360
        lang = label[:2]
        case = Case(29, 27, {}, {0: list(range(29))}, ct, crib,
                    f"assets/lm_{lang}.bin", f"assets/S_{lang}.bin")
        assert case.readers == READERS
        shuffled, shuffle_checks = matched_null(ct, [[-1 if x is None else x for x in r] for r in crib],
                                                background, seed["shuffle"])
        assert opening(shuffled, geo["opening_pairs"], env["lcp"])
        for b, (original, null) in enumerate(zip(ct, shuffled, strict=True)):
            assert Counter(original) == Counter(null)
            assert all(x != y for x, y in zip(null, null[1:]))
            assert all(original[t] == null[t] for t, x in enumerate(crib[b])
                       if x is not None or (b, t) in background)

        null_label = f"{label}-shuffle"
        packet, prefix, root, null_packet, null_prefix = (INPUTS / f"{label}{suffix}" for suffix in
            (".txt", ".prefix.txt", ".root.json", "-shuffle.txt", "-shuffle.prefix.txt"))
        null_case = replace(case, ciphertext=shuffled)
        native_input(case, packet, ARM["root_seconds"])
        native_input(null_case, null_packet, ARM["shuffle_seconds"])
        assert parse(packet) == case and parse(null_packet) == null_case
        prefix_packet(case, prefix, 90)
        prefix_packet(null_case, null_prefix, 90)
        assert prefix.read_bytes() == null_prefix.read_bytes()
        root_time = checked_child(f"{label}-root", 95, [EXPORTER, prefix, root, "root"], cwd=SOLVER)
        root_data = read(root)
        assert root_data["status"] == "ROOT_COMPLETE" and root_data["root_consistent"]

        ties, derived = derive(ct, label, freeze_spec["blind_repair_seeds"][label], INPUTS)
        null_ties, null_derived = derive(shuffled, null_label, freeze_spec["blind_repair_seeds"][null_label], INPUTS)
        answer = scratch / f"{label}.json"
        write(answer, key)
        answer.chmod(0o600)
        check = scratch / f"{label}-check.json"
        key_time = checked_child(f"{label}-known", 150, [PYTHON, "-B", Path(__file__), "check",
                                 packet, root, verify_local(derived["ties"]), answer, check], cwd=ROOT)
        formula = read(check)
        check.unlink()
        false_count = sum(letters[b][t] != letters[c][u] for (b, t), (c, u) in pairs(ties))
        assert (formula["arms"]["tied"]["planted_key"] == "SAT") == (false_count == 0)
        assert formula["arms"]["untied"]["planted_key"] == "SAT"
        cells[f"{label}-tied"] = cell(local_pin(packet), local_pin(root), derived["ties"], "root", label,
                                     ARM["root_seconds"])
        cells[f"{label}-untied"] = dict(cells[f"{label}-tied"], ties=None)
        cells[null_label] = cell(local_pin(null_packet), local_pin(root), null_derived["ties"], "shuffle",
                                label, ARM["shuffle_seconds"])
        public = dict(source=book["id"], root_tie_pairs=len(pairs(ties)),
                      shuffle_tie_pairs=len(pairs(null_ties)), root_derivation=derived,
                      shuffle_derivation=null_derived, named_prefix=360, identical_prefix_packets=True,
                      shuffle_bodies=shuffle_checks, root_export_timing=root_time, formula_timing=key_time,
                      formula=formula)
        checks[label] = public
        provenance[label] = dict(trace=trace, branch_id=branch_id, edits=branch, row_rejections=retries,
                                 false_tie_pairs=false_count)
        print(label, "blind ties", public["root_tie_pairs"], "shuffle ties", public["shuffle_tie_pairs"], flush=True)

    assert len({r["root_derivation"]["ciphertext_sha256"] for r in checks.values()}) == len(PLANTS)
    for label in PLANTS:
        source, target = scratch / f"{label}.json", EVALUATOR / f"{label}.json"
        assert not target.exists()
        source.rename(target)
        answers[label] = local_pin(target)["sha256"]
    scratch.rmdir()
    draws = EVALUATOR / "draws.json"
    write(draws, provenance)
    draws.chmod(0o600)
    write(COHORT, dict(prefreeze=local_pin(PREFREEZE), batches=BATCHES, cells=cells,
                       answers_sha256=answers, provenance_sha256=local_pin(draws)["sha256"],
                       roots=checks, sealed_before_recovery=True))
    qualified = all(r["formula"]["arms"]["tied"]["planted_key"] == "SAT" for r in checks.values())
    stage("STAGE1", status="PASS" if qualified else "INELIGIBLE", cohort=local_pin(COHORT),
          unknown_key_searches=0, supplied_key_tied_sat=sum(
              r["formula"]["arms"]["tied"]["planted_key"] == "SAT" for r in checks.values()),
          supplied_key_untied_sat=4, key_replays=4, answers_in_git=0)


def practice_inputs(tied_only=False):
    """Export only the specifically authorized opened 1558 / 1561 practice material."""
    from cr1558_rules import Evidence

    history = read(ROOT / REPAIR / "COHORT.json")["plants"]["en0"]
    easy = read(ROOT / EASY / "STAGE1.json")
    assert easy["status"] == "COMPLETE" and easy["runs"]["en0"]["C1_correct"] >= RULE["min_correct"]
    OPENED.mkdir(mode=0o700, parents=True, exist_ok=True)
    case = parse(verify_local(history["packet"]))
    null = parse(verify_local(history["null_packet"]))
    case.lm, case.source_model = "assets/lm_en.bin", "assets/S_en.bin"
    null.lm, null.source_model = case.lm, case.source_model
    assert sum(x is not None for body in case.crib for x in body) == 360
    packet = OPENED / "en0.txt"
    null_packet = OPENED / "en0-shuffle.txt"
    native_input(case, packet, 600)
    native_input(null, null_packet, 60)
    root = copy_pin(history["root"], verify_local(history["root"]), OPENED / "en0.root.json")
    answer = copy_pin(history["answer"], verify_local(history["answer"]), OPENED / "en0.answer.json")
    geo = read(ROOT / GEOMETRY)
    published = read(ROOT / REPAIR / "STAGE2.json")
    rows = {}
    for label, ref, path in (("opened-tied", published["plants"]["en0"], packet),
                             ("opened-shuffle", published["shuffles"]["en0"], null_packet)):
        raw = read(verify_local(ref["repair_file"]))
        assert canonical(raw["repairs"]) == raw["repairs_sha256"]
        groups = Evidence(geo, raw["windows"], raw["repairs"]).groups("C0")
        ties_path = OPENED / f"{label}-trim4.json"
        write(ties_path, dict(nonsingleton_classes=[g for g in groups if len(g) > 1]))
        assert read(verify_local(ref["tie_files"]["trimmed"]))["nonsingleton_classes"] == read(ties_path)["nonsingleton_classes"]
        rows[label] = cell(local_pin(path), root, local_pin(ties_path),
                           "shuffle" if label == "opened-shuffle" else "root", "opened",
                           60 if label == "opened-shuffle" else 600)
    if not tied_only:
        rows["opened-untied"] = dict(rows["opened-tied"], ties=None)
    batches = [["opened-tied"] + ([] if tied_only else ["opened-untied"]), ["opened-shuffle"]]
    write(REHEARSAL, dict(cells=rows, batches=batches, answer=answer,
                         answers_sha256={"opened": answer["sha256"]}))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("freeze", "build", "check", "practice"))
    cli.add_argument("paths", nargs="*")
    args = cli.parse_args()
    setup()
    actions = {"freeze": freeze, "build": build, "check": supplied_check, "practice": practice_inputs}
    actions[args.action](*args.paths)


if __name__ == "__main__":
    main()

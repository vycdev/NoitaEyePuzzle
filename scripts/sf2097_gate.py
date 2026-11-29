"""Freeze and conditionally seal synthetic gate P31 after a successful pilot."""
from hashlib import sha256
from itertools import pairwise
from random import Random
from secrets import token_hex
import shutil
from statistics import mean
import subprocess

import cd2089_run as generator
from cd1917_intake import encode
from cd2089_banks import GEOMETRY, digest
from dr2012_model import MIN_CORRECT
from el1774_model import paired_moves
from ft1578_runtime import ROOT, free_disk, pin, read, verify, write
from pn2020_sheets import source_closure
from sf2097_cases import GATE_BOOKS, SOURCE_TRIES, books, check, draw, packet_at
from sf2097_run import OUT, PORTFOLIO_CAP, RESERVE, SCREEN_CAP, SIZES, WORK, begin, checkpoint, time_left
from sf2097_search import TERMINAL, portfolio, score, screen

PROTOCOL = OUT / "P31_FREEZE.json"
PACKETS = OUT / "P31_PACKETS.json"
EVALUATOR = WORK / "p31/evaluator"
SOLVER = WORK / "p31/solver"
MIN_REMAINING = 75 * 60
PLANTS = list(GATE_BOOKS)
CONTROLS = ["W4", "shuffle"]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=30)


def freeze_gate():
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    if time_left() < MIN_REMAINING:
        checkpoint("P31", status="GATED_AWAKE", sealed=0, ran=False, required_to_start=MIN_REMAINING)
        return
    begin("STAGE3")
    if PROTOCOL.exists():
        return
    profile = read(OUT / "STAGE1.json")
    plan = read(ROOT / verify(profile["plan"])["path"])
    if profile["filter_pass"]:
        first_tier = "One range-encoded sp2097-v1 call at 30 CPU seconds."
        per_crib_cap = SCREEN_CAP
        mean_cost = mean(row["cpu_s"] for row in profile["range_runs"].values())
        cost_basis = "Mean CPU on 40 recorded-bank wrong cribs across EN1 and EN2."
    else:
        first_tier = "Nine exact js2005-v1 calls at 30 CPU seconds per size."
        per_crib_cap = SCREEN_CAP * len(SIZES)
        mean_cost = mean(sum(row["cpu_s"] for row in cases["sizes"].values())
                         for cases in profile["exact"].values())
        cost_basis = "Mean CPU across six true cribs for all nine exact-size calls combined."
    sources = sorted(set(source_closure(("sf2097_gate", "sf2097_worker", "sb2005_worker"))) |
                     set((ROOT / "scripts").glob("sf2097_*.py")))
    EVALUATOR.mkdir(exist_ok=True, parents=True, mode=0o700)
    secret = EVALUATOR / "seed.json"
    if not secret.exists():
        write(secret, {"root": token_hex(16)})
        secret.chmod(0o600)
    write(PROTOCOL, dict(
        id="P31", scope="Synthetic Separator sheets. Zero Eye access in step 2097.",
        sources=[pin(path) for path in sources],
        geometry=pin(GEOMETRY), profile=pin(OUT / "STAGE1.json"), pilot=pin(OUT / "STAGE2.json"),
        binaries=read(OUT / "STAGE0_REPLAY.json")["builds"],
        backend=read(OUT / "STAGE0_REPLAY.json")["backend"],
        books=books(GATE_BOOKS),
        draw_rule="One independent uniform draw from 8 through 16 for each held-out book.",
        lexical_generation_retries=SOURCE_TRIES, seed_commitment=pin(secret)["sha256"],
        plant_order=PLANTS, control_order=CONTROLS, pattern_cells=30, body_lengths=generator.LENGTHS,
        size_range=list(SIZES), screen_cpu=SCREEN_CAP, cap=PORTFOLIO_CAP,
        slice_rule=plan["portfolio_slice"], order_rule=plan["portfolio_order"],
        use_refutation=profile["price_pass"], workers=1,
        control_recipe={"W4": "As in step 2020 Panel A, encode the first English source under W4 "
                              "with the same starting deck, reader bank, true crib and body lengths. "
                              "Draw W4 rows satisfying the universal no-double rule.",
                        "shuffle": "Step 2089 30-cell tree-preserving zero-double glyph shuffle "
                                   "on the first Finnish sheet."},
        pass_rule=dict(minimum_reads=3, minimum_correct=MIN_CORRECT, total_characters=1027,
                       exact_reencrypted_bodies=9, controls="All sizes proved keyless for both."),
        grading="One shared crib-anchored letter bijection, then maximum agreement over unnamed "
                "letters. Every differing cell is listed and both texts are replayed under their "
                "respective legal keys. The exact same ciphertext must result.",
        selection="First legal key in the frozen ascending-size round order. Ending a capped solve "
                  "with no proof leaves existence unresolved and earns no gate credit.",
        eye_plan=dict(recorded_order=pin(generator.WORK / "BANK_PATTERNS.json"), patterns=8240,
                      first_tier=first_tier, first_tier_max_cpu_s=8240*per_crib_cap,
                      illustrative_first_tier_estimate_cpu_s=round(8240*mean_cost, 3),
                      estimate_basis=cost_basis, historical_order="Step 2089 saved bank order",
                      shortlist_method=pin(ROOT / "results/cribshortlist_2093_20261129/STAGE1.json"),
                      second_tier="Run this frozen portfolio in saved order on first-tier survivors. "
                                  "Charge and reuse exact-size screens if performed in tier one. "
                                  "With the range screen, tier two starts its own exact-size screen."),
    ))
    checkpoint("P31", status="FREEZE_AWAITING_COMMIT", protocol=pin(PROTOCOL), sealed=0, ran=False)


def seal(plan, revision):
    from cd2089_banks import pattern, tree_ok

    secret = EVALUATOR / "seed.json"
    assert pin(secret)["sha256"] == plan["seed_commitment"]
    root = read(secret)["root"]
    rng = Random(generator.seed(root, "sizes"))
    sizes = {label: rng.choice(range(8, 17)) for label in plan["plant_order"]}
    answer_outputs = {}
    all_inputs = {}
    first, finnish = PLANTS[:2]
    for label in PLANTS:
        check()
        case = draw(root, label, plan["books"][label], sizes[label])
        all_inputs[label] = case["glyphs"], pattern(case["plaintext"])
        answer_outputs[label] = case
    first_case = answer_outputs[first]
    assert first_case["key"]["advance"] == 1
    sites = first_case["key"]["sites"]
    _, _, rows, _, rejected = paired_moves("W4", sites, sites, generator.seed(root, "W4"), check)
    w4 = encode(sites, first_case["key"]["physical"], rows, first_case["plaintext"])
    geometry = read(GEOMETRY)
    assert tree_ok(w4, geometry) and w4 != first_case["glyphs"]
    assert all(a != b for body in w4 for a, b in pairwise(body))
    all_inputs["W4"] = w4, all_inputs[first][1]
    all_inputs["shuffle"] = (generator.shuffle(answer_outputs[finnish]["glyphs"], root, "shuffle", geometry),
                             all_inputs[finnish][1])
    cases = {}
    for label, (glyphs, opening) in all_inputs.items():
        opaque = sha256(f"{root}/{label}".encode()).hexdigest()[:18]
        cases[opaque] = dict(input=packet_at(SOLVER / "inputs" / f"{opaque}.json", glyphs, opening),
                             case_commitment=digest(answer_outputs.get(label, [glyphs, opening])))
    write(EVALUATOR / "answers.json", dict(answers=list(answer_outputs.values()),
                                           roles=list(all_inputs), order=list(cases),
                                           w4=dict(rows=rows, rejected=rejected)))
    receipt = dict(status="SEALED", freeze_revision=revision, cases=cases, order=list(cases),
                   answer_commitment=pin(EVALUATOR / "answers.json")["sha256"])
    write(PACKETS, receipt)
    return receipt


def run_gate():
    path = str(PROTOCOL.relative_to(ROOT))
    assert PROTOCOL.read_bytes() == git("show", f"HEAD:{path}"), "Commit the protocol before draws"
    plan = read(PROTOCOL)
    revision = git("log", "-1", "--format=%H", "--", path).decode().strip()
    for item in [*plan["sources"], *plan["binaries"], plan["backend"], plan["geometry"]]:
        verify(item)
    stage = read(PACKETS) or seal(plan, revision)
    for item in stage["cases"].values():
        verify(item["input"])
    maximum = len(stage["cases"]) * plan["cap"]
    if time_left() - RESERVE <= maximum:
        checkpoint("P31", status="SEALED_AWAITING_RUN", sealed=4, controls_sealed=2, ran=False,
                   protocol=pin(PROTOCOL), packets=pin(PACKETS), minimum_cpu_s=maximum, workers=1)
        return

    scripts = SOLVER / "scripts"
    scripts.mkdir(exist_ok=True)
    for item in plan["sources"]:
        source = ROOT / item["path"]
        target = scripts / source.name
        free_disk()
        shutil.copyfile(source, target)
        verify(item, target)
    checkpoint("P31_START", status="RUNNING", packets=pin(PACKETS), worst_case_cpu=maximum)
    rows = {}
    for opaque in stage["order"]:
        check()
        source = stage["cases"][opaque]["input"]
        directory = SOLVER / "race" / opaque
        initial = screen(directory / "screen", source, scripts, stop_on_key=True)
        bounded = len(initial) == len(SIZES) or any(row["status"] == "KEY" for row in initial.values())
        if not bounded or any(row["status"] not in TERMINAL for row in initial.values()):
            break
        rows[opaque] = portfolio(directory, source, initial, plan["use_refutation"], scripts)
        if rows[opaque]["status"] not in TERMINAL:
            break
    sealed = OUT / "P31_OUTPUTS.json"
    write(sealed, dict(rows=rows, packets=pin(PACKETS), status="SEALED_BEFORE_ANSWER_GRADING"))
    if len(rows) != len(stage["cases"]) or any(row["status"] not in TERMINAL for row in rows.values()):
        checkpoint("P31", status="INCOMPLETE", sealed=4, ran=True, outputs=pin(sealed),
                   cpu_s=sum(row["cpu_s"] for row in rows.values()))
        return
    answers = EVALUATOR / "answers.json"
    assert pin(answers)["sha256"] == stage["answer_commitment"]
    vault = read(answers)
    assert vault["order"] == stage["order"]
    graded = {}
    for opaque, role in zip(vault["order"], vault["roles"], strict=True):
        index = PLANTS.index(role) if role in PLANTS else None
        planted = vault["answers"][index] if index is not None else None
        if planted:
            assert digest(planted) == stage["cases"][opaque]["case_commitment"]
        graded[role] = score(rows[opaque], planted)
    reads = sum(graded[role]["read"] for role in PLANTS)
    control_proofs = sum(graded[role]["status"] == "KEYLESS" for role in CONTROLS)
    checkpoint("P31", status="PASS" if reads >= 3 and control_proofs == 2 else "FAIL",
               sealed=4, ran=True, reads=reads, control_proofs=control_proofs, graded=graded,
               outputs=pin(sealed), cpu_s=sum(row["cpu_s"] for row in rows.values()))

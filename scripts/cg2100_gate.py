"""Freeze, seal, run and grade the synthetic-only P31 puzzle gate."""
from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
from itertools import pairwise
from math import ceil
from random import Random
from secrets import token_hex
import shutil
from threading import Event
from urllib.request import urlopen
from unittest.mock import patch

import cd2089_run as generator
from cd1917_intake import encode
from cd2089_banks import DEPTH, GEOMETRY, digest, pattern, tree_ok
from dr2012_model import CELLS, LENGTHS, MIN_CORRECT, replay, support, trace
from el1774_model import paired_moves
from ft1578_runtime import ROOT, free_disk, pin, read, verify, write
import sf2097_cases as practice_cases
import sf2097_search as search
from cg2100_runtime import (ARCHIVE, BUILD, OUT, OUTPUTS, PACKETS, PLAN, PORTFOLIO_CAP, RESERVE,
                            SCREEN_CAP, SIZES, SOLVER, VAULT, WORK, begin, check, checkpoint, git,
                            initialize, intake, run_case, sources, time_left)
from cg2100_cost import COST, calculate

WORKERS = 2
WALL_CPU_FRACTION = .85
BOOKS = {"EN1": (37102, "EN"), "FI1": (73025, "FI"), "EN2": (39217, "EN"), "FI2": (76081, "FI")}
FALLBACKS = {"FI1": (44423, "FI"), "FI2": (60532, "FI")}
CONTROLS = ("W4", "glyph-shuffle", "tree-shuffle")
HOLDOUT = (
    *practice_cases.HOLDOUT_PINS,
    "results/cribshortlist_2093_20261129/STAGE0_CORRECTNESS.json",
    "results/cribshortlist_2093_20261129/STAGE2.json",
    "results/sizefreecrib_2097_20261129/PROFILE_PLAN_INITIAL.json",
    "results/sizefreecrib_2097_20261129/PROFILE_PLAN.json",
)
SEED = VAULT / "seed.json"
ANSWERS = VAULT / "answers.json"


def published(path):
    relative = str(path.relative_to(ROOT))
    assert path.read_bytes() == git("show", f"origin/main:{relative}"), f"Publish {relative} first"
    revision = git("log", "-1", "--format=%H", "origin/main", "--", relative).decode().strip()
    assert revision
    return revision


def save_private(path, value):
    VAULT.mkdir(exist_ok=True, parents=True, mode=0o700)
    write(path, value)
    path.chmod(0o600)


def fetch_books():
    from nj1775_run import parse_body

    directory = WORK / "books"
    directory.mkdir(exist_ok=True)
    prior = [(ROOT / path).read_text() for path in HOLDOUT]
    books = []
    for entries in (BOOKS, FALLBACKS):
        group = {}
        for label, (number, language) in entries.items():
            check()
            assert all(f'"id": {number}' not in text and f"pg{number}." not in text for text in prior)
            path = directory / f"pg{number}.txt"
            cache = path.with_suffix(".download.json")
            saved = read(cache)
            catalog = f"https://www.gutenberg.org/ebooks/{number}"
            if saved is None:
                digits = "/".join(str(number)[:-1])
                mirror = f"https://mirrors.xmission.com/gutenberg/{digits}/{number}/{number}"
                urls = (f"{mirror}-0.txt", f"{mirror}.txt", f"{catalog}.txt.utf-8")
                errors = []
                for url in urls:
                    try:
                        check()
                        with urlopen(url, timeout=20) as reply:
                            data = reply.read(2_000_001)
                        if not 30_000 <= len(data) <= 2_000_000:
                            raise ValueError("Unexpected Project Gutenberg text size")
                        _, plain = parse_body(data.decode("utf-8-sig"))
                        if len(plain) < 20_000:
                            raise ValueError("Missing Project Gutenberg body")
                    except (OSError, ValueError) as exc:
                        errors.append(f"{url}: {exc}")
                        continue
                    path.write_bytes(data)
                    saved = dict(file=pin(path), url=url)
                    write(cache, saved)
                    break
                if saved is None:
                    raise RuntimeError("\n".join(errors))
            verify(saved["file"], path)
            group[label] = dict(saved, id=number, language=language, catalog=catalog,
                                lex_limit=12 if language == "EN" else 16)
        books.append(group)
    return books


def freeze():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    if PLAN.exists():
        raise FileExistsError(PLAN)
    begin("STAGE1")
    builds = read(OUT / "STAGE0_BUILD.json")
    old_plan = read(ROOT / verify(builds["portfolio"])["path"])
    assert old_plan["use_refutation"] is False
    assert len(LENGTHS) == 9 and MIN_CORRECT == 1007
    books, fallback = fetch_books()
    cost = calculate()
    if not SEED.exists():
        save_private(SEED, {"root": token_hex(32)})
    write(PLAN, dict(
        id="P31", step=2100, scope="Synthetic Noita puzzle sheets only", source=sources(),
        build=builds["binaries"], backend=builds["backend"], geometry=pin(GEOMETRY),
        historical_portfolio=builds["portfolio"], eye_plan=cost, stage0=pin(OUT / "STAGE0.json"),
        source_exclusions=[pin(ROOT / path) for path in HOLDOUT], books=books, generation_fallbacks=fallback,
        roles=dict(plants=list(BOOKS), controls=list(CONTROLS)), body_lengths=LENGTHS, opening_cells=DEPTH,
        seed_sha256=pin(SEED)["sha256"], source_roots_per_book=practice_cases.SOURCE_TRIES,
        draw="Four independent uniform sizes 8–16 from the committed seed's sizes stream. "
             "Use the frozen 2097 generator and its lexical retries. For each Finnish plant, try its assigned "
             "fallback book only if the primary exhausts those retries. Keep the original size and key seeds.",
        seal="Hash all seven opaque solver inputs and the separate evaluator file before solving. "
             "Seal every solver output before reading that evaluator file. The solver staging path has code "
             "and inputs only. Both staging paths share the local account.",
        control_recipes=dict(
            W4="Use EN1's text, reader bank, opening and reset deck with universal zero-double W4 rows, "
               "as in the 2097 gate draft.",
            glyph_shuffle="Shuffle each EN2 glyph body within its own histogram and reject adjacent equals.",
            tree_shuffle="Keep FI1's first 30 glyphs in every body and shuffle each suffix within its own "
                         "histogram, rejecting adjacent equals.",
        ),
        portfolio=dict(sizes=list(SIZES), exact_screen_cpu_per_size=SCREEN_CAP, cpu_per_sheet=PORTFOLIO_CAP,
                       workers=WORKERS, slices=old_plan["slices"], order=old_plan["orders"],
                       use_refutation=old_plan["use_refutation"],
                       selection="Stop each case on its first legally replaying key. "
                                 "Run all seven cases regardless of the other cases' outputs.",
                       cap="Charge actual reaped child CPU, including the exact-size screen. End at "
                           "proof, first key, or the 2,400 CPU-second portfolio ceiling."),
        stage2_start_rule=dict(worst_cpu_s=7 * PORTFOLIO_CAP,
                               worst_serial_case_slots=ceil(7 / WORKERS),
                               assumed_minimum_cpu_fraction=WALL_CPU_FRACTION, closeout_reserve_s=RESERVE),
        pass_rule=dict(minimum_reads=3, plants=4, minimum_correct=MIN_CORRECT, characters=CELLS,
                       reencrypted_bodies=9, controls=3,
                       control_requirement="Every control must be proved keyless for every size 8–16. "
                                           "A control cap without a key leaves keylessness unresolved and fails P31.",
                       grade="Use one crib-anchored letter bijection with space fixed and the frozen 2097 "
                             "maximum-agreement rule for unnamed letters. Certify every residual position by "
                             "legal nine-body re-encryption of both texts to exactly the sealed glyphs."),
    ))
    checkpoint("STAGE1", status="FROZEN_AWAITING_PUBLICATION", protocol=pin(PLAN), eye_plan=pin(COST))


def verify_plan():
    revision = published(PLAN)
    plan = read(PLAN)
    refs = [*plan["source"], *plan["build"], plan["backend"], plan["geometry"],
            plan["historical_portfolio"], plan["eye_plan"], plan["stage0"]]
    for item in refs:
        verify(item)
    return plan, revision


def draw_sizes(root, labels):
    rng = Random(generator.seed(root, "sizes"))
    return {label: rng.choice(SIZES) for label in labels}


def draw_controls(answers, root, geometry):
    parent = answers["EN1"]
    sites = parent["key"]["sites"]
    _, _, rows, _, rejections = paired_moves("W4", sites, sites, generator.seed(root, "W4"), check)
    w4 = encode(sites, parent["key"]["physical"], rows, parent["plaintext"])
    assert w4 != parent["glyphs"] and tree_ok(w4, geometry)
    full = practice_cases.full_shuffle(answers["EN2"]["glyphs"], root, "glyph-shuffle")
    tree_parent = answers["FI1"]["glyphs"]
    tree = generator.shuffle(tree_parent, root, "tree-shuffle", geometry)
    assert all(a[:DEPTH] == b[:DEPTH] for a, b in zip(tree, tree_parent, strict=True))
    for changed, original in ((full, answers["EN2"]["glyphs"]), (tree, tree_parent)):
        assert all(Counter(a) == Counter(b) for a, b in zip(changed, original, strict=True))
    return {"W4": (w4, "EN1"), "glyph-shuffle": (full, "EN2"), "tree-shuffle": (tree, "FI1")}, dict(
        rows=rows, row_rejections=rejections)


def geometry_audit(glyphs):
    return list(map(len, glyphs)) == LENGTHS and all(a != b for body in glyphs for a, b in pairwise(body))


def seal():
    begin("STAGE2_SEAL")
    plan, revision = verify_plan()
    if PACKETS.exists():
        raise FileExistsError(PACKETS)
    assert pin(SEED)["sha256"] == plan["seed_sha256"]
    root = read(SEED)["root"]
    labels = plan["roles"]["plants"]
    sizes = draw_sizes(root, labels)
    answers = {}
    with patch.object(practice_cases, "time_left", time_left):
        for label in labels:
            check()
            alternates = [plan["generation_fallbacks"][label]] if label in plan["generation_fallbacks"] else []
            answers[label] = practice_cases.draw(root, label, plan["books"][label], sizes[label], alternates)
    geometry = read(GEOMETRY)
    controls, w4 = draw_controls(answers, root, geometry)
    inputs = {label: (value["glyphs"], label) for label, value in answers.items()} | controls
    order = list(inputs)
    Random(generator.seed(root, "opaque-order")).shuffle(order)
    records, identities = {}, {}
    for label in order:
        glyphs, parent = inputs[label]
        opening = pattern(answers[parent]["plaintext"])
        assert geometry_audit(glyphs) and all(len(body) == DEPTH for body in opening)
        opaque = sha256(f"{root}/{label}".encode()).hexdigest()[:20]
        identities[opaque] = label
        records[opaque] = practice_cases.packet_at(SOLVER / "inputs" / f"{opaque}.json", glyphs, opening)
    assert len(records) == 7
    save_private(ANSWERS, dict(identities=identities, answers=answers, w4=w4))
    write(PACKETS, dict(status="SEALED_BEFORE_SOLVING", protocol=pin(PLAN), freeze_revision=revision,
                        packets=records, opaque_order=list(records), evaluator_sha256=pin(ANSWERS)["sha256"]))
    checkpoint("STAGE2_SEAL", status="SEALED_AWAITING_PUBLICATION", freeze_revision=revision,
               plants=4, controls=3, packets=pin(PACKETS))


def stage_workers(plan):
    from pn2020_sheets import source_closure

    scripts = SOLVER / "scripts"
    scripts.mkdir(exist_ok=True)
    by_path = {item["path"]: item for item in plan["source"]}
    for src in source_closure(("sb2005_worker", "sf2097_worker")):
        dest = scripts / src.name
        shutil.copyfile(src, dest)
        verify(by_path[str(src.relative_to(ROOT))], dest)
    return scripts


def run():
    begin("STAGE2_RUN")
    plan, revision = verify_plan()
    packets_revision = published(PACKETS)
    manifest = read(PACKETS)
    assert manifest["freeze_revision"] == revision and manifest["protocol"] == pin(PLAN)
    assert len(manifest["opaque_order"]) == len(manifest["packets"]) == 7
    for item in manifest["packets"].values():
        packet = read(ROOT / verify(item)["path"])
        assert set(packet) == {"n", "width", "reader_count", "ciphertext", "pattern"} and packet["width"] == 0
    worst_cpu = len(manifest["packets"]) * PORTFOLIO_CAP
    ideal_wall = ceil(len(manifest["packets"]) / WORKERS) * PORTFOLIO_CAP
    minimum_wall = ceil(ideal_wall / WALL_CPU_FRACTION) + RESERVE
    if time_left() < minimum_wall:
        checkpoint("STAGE2", status="SEALED_AWAITING_RUN", worst_cpu_s=worst_cpu,
                   minimum_remaining_awake_s=minimum_wall, packets_revision=packets_revision)
        return
    scripts = stage_workers(plan)
    checkpoint("STAGE2_LAUNCH", status="RUNNING", packets_revision=packets_revision, worst_cpu_s=worst_cpu,
               ideal_case_slot_wall_s=ideal_wall, minimum_remaining_awake_s=minimum_wall, workers=WORKERS)
    stop = Event()

    def child_clock():
        return 0 if stop.is_set() else time_left()

    rows = {}
    ordered = manifest["opaque_order"]
    with patch.multiple(search, BUILD=BUILD, time_left=child_clock):
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            pending = {pool.submit(run_case, SOLVER / "runs" / opaque, manifest["packets"][opaque],
                                   plan["portfolio"]["use_refutation"], scripts): opaque for opaque in ordered}
            try:
                for future in as_completed(pending):
                    opaque = pending[future]
                    rows[opaque] = future.result()
                    write(WORK / "PROGRESS.json", rows)
                    print(f"Done {len(rows)}/7 {opaque} {rows[opaque]['status']} {rows[opaque]['cpu_s']} CPU s", flush=True)
            except BaseException:
                stop.set()
                for future in pending:
                    future.cancel()
                raise
    complete = all(row["status"] in search.TERMINAL for row in rows.values())
    write(OUTPUTS, dict(status="SEALED_BEFORE_ANSWER_GRADING" if complete else "INCOMPLETE",
                        freeze_revision=revision, packets=pin(PACKETS), packets_revision=packets_revision,
                        rows=rows, cpu_s=round(sum(row["cpu_s"] for row in rows.values()), 6)))
    checkpoint("STAGE2_RUN", status="OUTPUTS_SEALED" if complete else "INCOMPLETE",
               outputs=pin(OUTPUTS), cpu_s=read(OUTPUTS)["cpu_s"])


def proved_sizes(row):
    path = ROOT / verify(row["journal"])["path"]
    journal = read(path)
    return sorted({event["width"] for event in [*journal["identity"]["screen"], *journal["events"]]
                   if event["status"] == "KEYLESS"})


def grade():
    begin("STAGE2_GRADE")
    plan, revision = verify_plan()
    output_revision = published(OUTPUTS)
    manifest, outputs = read(PACKETS), read(OUTPUTS)
    assert outputs["status"] == "SEALED_BEFORE_ANSWER_GRADING" and len(outputs["rows"]) == 7
    assert outputs["freeze_revision"] == revision and outputs["packets"] == pin(PACKETS)
    assert outputs["packets_revision"] == published(PACKETS)
    assert pin(ANSWERS)["sha256"] == manifest["evaluator_sha256"]
    assert pin(SEED)["sha256"] == plan["seed_sha256"]
    vault = read(ANSWERS)
    root = read(SEED)["root"]
    answers, identities = vault["answers"], vault["identities"]
    control_inputs, w4 = draw_controls(answers, root, read(GEOMETRY))
    assert w4 == vault["w4"]
    sizes = draw_sizes(root, plan["roles"]["plants"])
    graded = {}
    for opaque in manifest["opaque_order"]:
        check()
        role = identities[opaque]
        truth = answers.get(role)
        row = outputs["rows"][opaque]
        assert row["status"] in search.TERMINAL and row["interrupted_charge"] == 0
        packet = read(ROOT / verify(manifest["packets"][opaque])["path"])
        reencrypted = 0
        if truth:
            assert truth["size"] == sizes[role] == support(truth["key"])
            assert packet["ciphertext"] == truth["glyphs"]
            assert packet["pattern"] == pattern(truth["plaintext"])
            assert replay(truth["key"], truth["plaintext"], packet["ciphertext"]) == LENGTHS
        else:
            glyphs, parent = control_inputs[role]
            assert packet["ciphertext"] == glyphs and packet["pattern"] == pattern(answers[parent]["plaintext"])
        assert geometry_audit(packet["ciphertext"])
        search.score(row, truth)
        if row.get("certified_key"):
            cert = read(ROOT / verify(row["certified_key"])["path"])
            assert support(cert["key"]) in SIZES
            assert replay(cert["key"], cert["plaintext"], packet["ciphertext"]) == LENGTHS
            assert trace(cert["key"], packet["ciphertext"]) == cert["plaintext"]
            residual = [[b, j] for b, (p, q) in enumerate(zip(cert["plaintext"], truth["plaintext"], strict=True))
                        for j, (a, c) in enumerate(zip(p, q, strict=True)) if a != c]
            assert residual == row["differences"] and row["correct"] == CELLS - len(residual)
            reencrypted = len(LENGTHS)
        wrong_cpu = None if not truth else round(sum(cost for size, cost in row["spent_by_size"].items()
                                                      if int(size) != sizes[role]), 6)
        proofs = proved_sizes(row)
        assert (row["status"] == "KEYLESS") == (proofs == list(SIZES))
        graded[role] = {**row, "opaque": opaque, "planted_size": sizes.get(role), "wrong_size_cpu_s": wrong_cpu,
                        "proven_keyless_sizes": proofs, "reencrypted_bodies": reencrypted,
                        "certified_residuals": len(row["differences"]) if row["differences"] is not None else None,
                        "source_book": truth["source"]["book"] if truth else None}
    reads = sum(graded[role]["read"] for role in BOOKS)
    keyless = sum(graded[role]["status"] == "KEYLESS" for role in CONTROLS)
    checkpoint("STAGE2", status="PASS" if reads >= 3 and keyless == 3 else "FAIL",
               reads=reads, controls_proved_keyless=keyless,
               controls_with_keys=sum(graded[role]["key"] is not None for role in CONTROLS),
               planted=len(BOOKS), controls=len(CONTROLS), results=graded, outputs=pin(OUTPUTS),
               outputs_revision=output_revision, freeze_revision=revision,
               eye_run_authorized=reads >= 3 and keyless == 3, eye_runs=0, cpu_s=outputs["cpu_s"])


def diagnose():
    stage = read(OUT / "STAGE2.json")
    assert stage["status"] in {"PASS", "FAIL"}
    if time_left() < 1800:
        checkpoint("STAGE3", status="SKIPPED_AWAKE", required_remaining_awake_s=1800)
        return
    begin("STAGE3")
    d3 = read(ARCHIVE / "STAGE2.json")["true"]["D3"]
    misses = {role: stage["results"][role] for role in BOOKS if not stage["results"][role]["read"]}
    rows = {}
    for role, row in {"2097-D3": d3, **misses}.items():
        proved = proved_sizes(row)
        rows[role] = dict(status=row["status"], total_cpu_s=row["cpu_s"], planted_size=row["planted_size"],
                          cpu_by_size=row["spent_by_size"], proved_keyless=proved,
                          sizes_alive=[m for m in SIZES if m not in proved], journal=row["journal"])
    checkpoint("STAGE3", status="REPORTED", diagnostics=rows, new_solver_calls=0)


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("intake", "freeze", "seal", "run", "grade", "diagnose"))
    args = parser.parse_args()
    initialize()
    try:
        globals()[args.stage]()
    except (Exception, KeyboardInterrupt) as exc:
        checkpoint(f"{args.stage.upper()}_ERROR", status="ERROR", error_type=type(exc).__name__, error=str(exc))
        raise


if __name__ == "__main__":
    main()

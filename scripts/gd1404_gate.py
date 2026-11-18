"""Freeze and seal fresh synthetic puzzle inputs for the GUARD38 long job."""
import ast
import collections
import copy
import hashlib
import random
import re
import secrets
import subprocess
import sys
import unicodedata

from gd1404_calibrate import LENGTHS, PREFIX, committed
from gd1404_clock import GEN, OUT, ROOT, clock, load, pin, read, verify, write
from gd1404_sources import reserve

GATE_BOOKS = (
    (77496, "en", "Pretty creatures", "William Alexander Gerhardie", "1927", ()),
    (75867, "en", "The pride o' the morning", "Agnes Giberne", "1915", ("Pride o' the morning",)),
    (77649, "fi", "Aamusta iltaan", "Reino Rauanheimo", "1930", ("Aamusta iltaan: Romaani",)),
    (77107, "fi", "Onnen unelma", "Martti Wuori", "1916", ("Onnen unelma: Romaani",)),
)
CASES = ("en0", "en1", "fi0", "fi1", "null_en0")
GEOMETRY = "results/eyegeom_1279_20261110/EYE_GEOMETRY.json"
RULE_SELECTION = "results/guard38_1404_20261118/SELECTION.json"
BUILDER_META = "results/bankrebuild_1388_20261117/FROZEN_BUILDER_PINS.json"
BUILDER_ASSETS = "results/bankrebuild_1388_20261117/DEPENDENCIES.json"
BEAM_SETTINGS = "results/bankport3_1400_20261118/PORTFOLIO_FREEZE.json"
BEAM_PINS = "results/bankport3_1400_20261118/PINS.json"
GENERATOR = (
    "scripts/tq1283_common.py", "scripts/tq1283_model.py", "scripts/fg1389_run.py",
    "scripts/lb1370_run.py", GEOMETRY,
)
RUNTIME = (
    "scripts/bp1400_build.py", "scripts/bp1400_run.py", "scripts/rb1388_run.py",
    "scripts/rb1388_pipeline.py", "scripts/tt1298_child.py", "scripts/tq1283_child.py",
    "scripts/tq1283_common.py", "scripts/rx1254_soft.py", "scripts/nh1266_soft.py",
    "scripts/ln1350_run.py", "scripts/lb1370_run.py", "scripts/ng1381_run.py",
    "scripts/fb1385_run.py", "scripts/mc1383_run.py",
    "scripts/gd1404_clock.py", "scripts/gd1404_guard.py", "scripts/gd1404_job.py",
)
REBUILD = (
    "scripts/tt1298_search.cpp", "scripts/b2_1358_banks.cpp", "scripts/rp1348_names.cpp",
    "scripts/fb1385_refill.cpp", "scripts/fb1385_support.h", "scripts/bf1396_refill.cpp",
)
EVALUATOR = GEN / "evaluator"
ENTROPY = EVALUATOR / "draw.entropy"
POOL_CAPS = (1200, 1200, 1200, 600, 600, 600)
WORKER_TIMEOUTS = dict(pool_margin=15, expand_each=180, root=75,
                       repair_waves=14, repair_wave=75, pair_repair_each=315,
                       parity_probe_worker=1200, parity_probe_watchdog_allowance=3050,
                       decode_parallel=1200)


def from_origin(path, stage):
    clock(f"Verify origin freeze {path.name}", stage)
    actual = subprocess.check_output(["git", "show", f"origin/main:{path.relative_to(ROOT)}"],
                                     cwd=ROOT, timeout=30)
    assert hashlib.sha256(actual).hexdigest() == pin(path)["sha256"], path
    return committed(path)


def sources():
    assert load(ROOT / RULE_SELECTION)["status"] == "FROZEN"
    clock("Stage 3 begin", 3, begin=True)
    selection_commit = from_origin(ROOT / RULE_SELECTION, 3)
    assert load(OUT / "STAGE2.json")["status"] == "PASS"
    reserve(GATE_BOOKS, 3, "FRESH_SOURCES.json", (OUT / "CALIBRATION_SOURCES.json",))
    print(selection_commit)


def assets():
    frozen = load(ROOT / BUILDER_ASSETS)
    rows = list(frozen["pins"])
    current = load(ROOT / BEAM_PINS)["beams"]["wider"]["binary"]
    rows.append(current)
    for spec in rows:
        verify(spec)
    return rows


def freeze():
    assert not (OUT / "GENERATION_FREEZE.json").exists()
    selection = load(ROOT / RULE_SELECTION)
    assert selection["status"] == "FROZEN" and selection["rule"] == "worst_message"
    assert list(POOL_CAPS) == load(ROOT / BUILDER_META)["pool_budgets"]
    beams = load(ROOT / BEAM_SETTINGS)
    assert beams["widths"] == {"original": 20000, "wider": 60000}
    assert beams["wall_cap_each_seconds"] == 1200
    EVALUATOR.mkdir(mode=0o700, parents=True, exist_ok=True)
    if not ENTROPY.exists():
        with ENTROPY.open("xb") as stream:
            stream.write(secrets.token_bytes(32))
        ENTROPY.chmod(0o600)
    assert len(ENTROPY.read_bytes()) == 32
    all_seeds = {tag: [140_400_000 + 100 * i + j for j in range(6)]
                 for i, tag in enumerate(CASES)}
    known = list(PREFIX[385])
    assert sum(known) == 385 and sum(LENGTHS) == 1027
    write(OUT / "GENERATION_FREEZE.json", dict(
        model="L1249, 29 cards, unknown names, supplied readers, 27 letters",
        framing=dict(cards=29, lengths=LENGTHS, known_prefixes=known, known_characters=sum(known)),
        cases=list(CASES), null_matched_to="en0",
        null_recipe="Frozen 1389 independent suffix shuffle per message. Preserve supplied "
                    "prefixes and suffix multisets, change each suffix, disallow adjacent repeats.",
        source_generation="Frozen 1283 generator with the published geometry manifest. "
                          "Domain-separated SHA-256 of evaluator entropy yields per-case "
                          "source and key seeds and an independent matched-null seed.",
        draw_commitment=dict(bytes=32, sha256=pin(ENTROPY)["sha256"]),
        fresh_sources=pin(OUT / "FRESH_SOURCES.json"),
        source_exclusions=pin(OUT / "CALIBRATION_SOURCES.json"),
        generator=pin(ROOT / "scripts/gd1404_gate.py"),
        generator_dependencies=[pin(ROOT / p) for p in GENERATOR],
        builder=pin(ROOT / BUILDER_META), builder_dependency_receipt=pin(ROOT / BUILDER_ASSETS),
        portfolio=pin(ROOT / BEAM_SETTINGS), portfolio_binary_receipt=pin(ROOT / BEAM_PINS),
        static_runtime=[pin(ROOT / p) for p in RUNTIME],
        static_runtime_assets=assets(), binary_build_sources=[pin(ROOT / p) for p in REBUILD],
        pool_seeds=all_seeds, pool_awake_caps=POOL_CAPS,
        expand_recipe="Six nested key-prefix unions, distance 2 and degree 1 via BANK2.",
        condition_recipe="Frozen 1388 root, conditional single-row or paired expansion and "
                         "1,200 worker-second parity probing.",
        beam_wall_caps=1200, beam_widths=beams["widths"], workers=2,
        native_worker_timeout_plan=WORKER_TIMEOUTS,
        long_job_awake_plan=dict(normal_seconds=28800, hard_seconds=61200,
                                 reserve_for_grade_and_closeout=1800),
        pick="Exact 1403 R0 on the verified 1400 union. Apply the frozen worst-message "
             "guard only to its selected text. Guard failure means abstention.",
        selection=pin(ROOT / RULE_SELECTION), thresholds=selection["thresholds"],
        grading="At least three of four plants with >=1007/1027 and exactly matching nine "
                "ciphertexts under independently checked legal selected and planted keys, "
                "and the matched null must abstain. Exact recoveries reported separately. "
                "Report which planted rows survived at grading, without feeding selection.",
        timeouts="A cap with complete evidence already recorded may count if its decision passes. "
                 "A missing null endpoint fails the clean-null requirement.",
        seals="Publish puzzle packets and opaque planted-answer digests before decoding. "
              "Publish all five selected-output receipts before evaluator answer access.",
        **clock("Stage 3 pre-generation checkpoint", 3)))


def take(path, names, namespace):
    tree = ast.parse(read(ROOT / path))
    selected = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))
                and node.name in names]
    assert {node.name for node in selected} == names
    exec(compile(ast.Module(body=selected, type_ignores=[]), path, "exec"), namespace)


def source_model():
    geo = load(ROOT / GEOMETRY)
    assert geo["lengths"] == list(LENGTHS)
    ctx = dict(ROOT=ROOT, ABC="abcdefghijklmnopqrstuvwxyz ", L=list(LENGTHS),
               NODES=[(depth, children) for depth, children in geo["opening_tree"]],
               random=random, re=re, unicodedata=unicodedata, read=load,
               collections=collections, copy=copy)
    take("scripts/tq1283_common.py", {"normalize", "readers", "inverse", "defect", "legal",
        "keygen", "encrypt", "decrypt", "certificate"}, ctx)
    take("scripts/tq1283_model.py", {"Union", "source"}, ctx)
    take("scripts/fg1389_run.py", {"match_null"}, ctx)
    take("scripts/lb1370_run.py", {"physical"}, ctx)
    return ctx


def seal():
    path = OUT / "GENERATION_FREEZE.json"
    commit = from_origin(path, 3)
    freeze = load(path)
    for spec in freeze["generator_dependencies"] + freeze["static_runtime"] + [
        freeze[f] for f in ("fresh_sources", "source_exclusions", "generator", "builder",
                            "builder_dependency_receipt", "portfolio", "portfolio_binary_receipt",
                            "selection", "thresholds")
    ]:
        verify(spec)
    preimage = ENTROPY.read_bytes()
    assert hashlib.sha256(preimage).hexdigest() == freeze["draw_commitment"]["sha256"]
    packets_dir = OUT / "packets"
    packets_dir.mkdir(exist_ok=True)
    assert not list(packets_dir.iterdir())
    assert not (OUT / "SEALED_INPUTS.json").exists()
    model = source_model()
    books = load(verify(freeze["fresh_sources"]))["books"]
    excluded = load(verify(freeze["source_exclusions"]))["books"]
    assert not {r["id"] for r in books} & {r["id"] for r in excluded}
    readers = model["readers"](29, 27)
    rows = []
    en0 = None

    def draw_seed(label):
        return int.from_bytes(hashlib.sha256(preimage + b":" + label.encode()).digest(), "big")

    for tag, book in zip(CASES[:4], books, strict=True):
        clock(f"Generate and independently replay {tag}", 3)
        pt, offsets = model["source"](read(verify(book["body"])), draw_seed(tag + ":source"))
        key, tries = model["keygen"](draw_seed(tag + ":key"), 29, 27, "L1249")
        ct = model["encrypt"](pt, key, 29)
        p = dict(n=29, a=27, readers=readers, language=book["language"], ciphertext=ct,
                 crib=[[x if j < count else None for j, x in enumerate(line)]
                       for line, count in zip(pt, PREFIX[385], strict=True)])
        assert model["certificate"](p, key, pt)
        assert model["decrypt"](ct, key, 29) == pt and model["physical"](pt, key, 29) == ct
        assert [len(line) for line in ct] == list(LENGTHS)
        assert all(x != y for line in ct for x, y in zip(line, line[1:]))
        answer = EVALUATOR / f"{tag}.json"
        assert not answer.exists()
        write(answer, dict(key=key, plaintext=pt, source_id=book["id"], draw_offsets=offsets,
                           key_attempts=tries))
        answer.chmod(0o600)
        packet = packets_dir / f"{tag}.json"
        write(packet, p)
        rows.append(dict(case=tag, language=book["language"], work=book["id"],
                         packet=pin(packet), answer_seal=pin(answer)))
        if tag == "en0":
            en0 = p

    null, attempts = model["match_null"](en0, draw_seed("null_en0:suffix"))
    packet = packets_dir / "null_en0.json"
    write(packet, null)
    rows.append(dict(case="null_en0", language="en", work=books[0]["id"],
                     packet=pin(packet), answer_seal=None, suffix_shuffle_attempts=attempts))
    write(OUT / "SEALED_INPUTS.json", dict(
        status="SEALED", rows=rows, generation_freeze=pin(path), generator_origin_commit=commit,
        roundtrip=dict(plants=4, messages=36, characters=4108),
        evaluation_answers_relative_to_packet_origin_only=True,
        solver_packet_fields=["n", "a", "readers", "language", "ciphertext", "crib"],
        decoding_started=False, **clock("Stage 3 input-seal checkpoint", 3)))


if __name__ == "__main__":
    {"sources": sources, "freeze": freeze, "seal": seal}[sys.argv[1]]()

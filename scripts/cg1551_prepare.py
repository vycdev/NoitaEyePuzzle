"""Build and check fresh branch-drawn practice puzzles before sealing their answers."""
import argparse
from collections import Counter
from dataclasses import replace
from pathlib import Path
import random
import secrets
import sys
import time

from cg1551_pins import BRANCHES, EXPORT, OLD, PINS, TIES, revision_bytes
from cg1551_runtime import (ARM, OUT, PLANTS, PREFIXES, PYTHON, ROOT, RULE, SHUFFLES, SOLVER, WORK,
                            Child, copy_pin, local_pin, remaining, setup, stage, verify_local)
from sc1409_replay_io import Case, native_input, parse, read, text_hash, write

PROTOCOL = OUT / "PROTOCOL.json"
RESERVATION = OUT / "SOURCE_RESERVATION.json"
COHORT = OUT / "COHORT.json"
EVALUATOR = WORK / "evaluator"
SEEDS = EVALUATOR / "seeds.json"
OPENED = WORK / "opened"
REHEARSAL = WORK / "rehearsal.json"
CONTROL = ROOT / "scripts/cg1551_plant_check.py"


def freeze_inputs():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    assert not PROTOCOL.exists()
    EVALUATOR.mkdir(mode=0o700, exist_ok=True)
    if not SEEDS.exists():
        write(SEEDS, {tag: {purpose: secrets.randbits(96) for purpose in
                           ("text", "key", "branch", "shuffle", "wrong_row")} for tag in PLANTS})
        SEEDS.chmod(0o600)
    write(PROTOCOL, dict(arm=ARM, rule=RULE, order=[*PLANTS, *SHUFFLES], prefixes=list(PREFIXES),
                         framing=dict(n=29, a=27, law="L1249", readers=[29*x//27 for x in range(27)],
                                      lengths=[98, 102, 117, 101, 136, 123, 118, 119, 113],
                                      tree_and_copy_windows="1279 P / 1413 S3",
                                      source="Full-copy projected prose, followed by the two edits of the drawn branch",
                                      null="1413 independent within-body shuffle, frozen nominal/core-implied positions "
                                           "and all 18 protected windows, with no adjacent equal ciphertext symbols"),
                         seeds_sha256=local_pin(SEEDS)["sha256"], pins=local_pin(PINS),
                         branch_order=local_pin(BRANCHES), source_reservation=local_pin(RESERVATION),
                         generator=local_pin(Path(__file__)), control=local_pin(CONTROL)))


def checked_child(label, cap, argv):
    if remaining() < cap + 1500:
        raise TimeoutError(f"Insufficient awake time for {label}")
    log = WORK / "tmp" / f"{label}.log"
    child = Child(cap, lambda _: argv, log, cwd=SOLVER)
    try:
        while not child.poll():
            time.sleep(.25)
        timing = child.receipt()
        if timing["returncode"] != 0 or timing["watchdog"]:
            raise RuntimeError(f"{label}: {timing}\n{log.read_text(errors='replace')[-3000:]}")
        return timing
    finally:
        child.stop("interrupted")


def prepare_case(label, case, cap):
    from cs1464_engine import prefix_packet

    directory = SOLVER / "inputs"
    directory.mkdir(exist_ok=True)
    packet = directory / f"{label}.txt"
    prefix = directory / f"{label}.root.txt"
    root = directory / f"{label}.root.json"
    native_input(case, packet, cap)
    assert parse(packet) == case
    prefix_packet(case, prefix, 90)
    timing = checked_child(f"root-{label}", 90, [EXPORT, prefix, root, "root"])
    data = read(root)
    assert data["status"] == "ROOT_COMPLETE" and data["root_consistent"]
    return dict(packet=local_pin(packet), root=local_pin(root), prefix=local_pin(prefix), cap=cap), timing


def draw_text(corpus, seed, branch, geometry, env):
    """Apply the 1547 projection to the selected 1310 repair, with fixed openings."""
    s3 = geometry["S3"]
    edits = set(map(tuple, branch))
    retained = []
    protected = set(edits)
    for w in s3["windows"]:
        for k in range(w["n"]):
            a, b = (w["i"], w["s"] + k), (w["j"], w["t"] + k)
            protected.update((a, b))
            if a not in edits and b not in edits:
                retained.append([list(a), list(b)])
    selected = dict(s3, edit_cells=branch, retained_copy_equalities=retained)
    env["geometry"] = lambda: dict(geometry, S3=selected)
    text, provenance = env["source"](corpus, seed, "P")
    classes = env["partition"](geometry["lengths"], s3["fixed_background"] + retained)
    protected.update(tuple(cell) for group in classes if len(group) > 1 for cell in group)
    return text, provenance, protected, len(classes)


def build():
    from cr1413_common import geometry, opening, recipe
    from cr1413_prepare import matched_null, source_corpus
    from ct1544_run import closure, known_mask
    from ct1544_worker import matches
    from ds1484_packets import replay
    from lf1458_family import make_context
    from nm1399_run import physical

    assert PROTOCOL.read_bytes() == revision_bytes("origin/main", PROTOCOL)
    assert not COHORT.exists()
    freeze = read(PROTOCOL)
    seeds = read(SEEDS)
    assert local_pin(SEEDS)["sha256"] == freeze["seeds_sha256"]
    books = read(verify_local(freeze["source_reservation"]))["books"]
    branches = read(verify_local(freeze["branch_order"]))["choices"]
    g, env = geometry(), recipe()
    core = read(TIES)["nonsingleton_classes"]
    readers = freeze["framing"]["readers"]
    ring = make_context(readers)
    cells, answers, private, public, timings = {}, {}, {}, {}, {}
    before_seal = EVALUATOR / "controls"
    before_seal.mkdir(mode=0o700, exist_ok=True)
    for label in PLANTS:
        seed, book = seeds[label], books[label]
        branch_id = random.Random(seed["branch"]).randrange(len(branches))
        branch = branches[branch_id]
        text, provenance, protected, classes = draw_text(source_corpus(book), seed["text"], branch, g, env)
        assert matches(text, core) and list(map(len, text)) == g["lengths"]
        key, retries = ring["keygen"](seed["key"], 29)
        assert set(key) == {"q", "T"}
        key["plaintext"] = text
        cipher = ring["encrypt"](text, key, 29)
        assert opening(cipher, g["opening_pairs"], env["lcp"])
        assert all(a != b for row in cipher for a, b in zip(row, row[1:]))
        crib = known_mask(text, PREFIXES)
        effective = closure(crib, core)
        nominal = sum(letter is not None for row in crib for letter in row)
        effective_count = sum(letter is not None for row in effective for letter in row)
        assert nominal == 360 and effective_count >= nominal
        lang = label[:2]
        case = Case(29, 27, {}, {0: list(range(29))}, cipher, crib,
                    f"assets/lm_{lang}.bin", f"assets/S_{lang}.bin")
        assert case.readers == readers
        assert len(replay(case.packet(), key)) == 1027
        physical(case.packet(), key, text, case.names, case.moves)
        root, timings[label] = prepare_case(label, case, ARM["root_seconds"])
        cells[label] = dict(root, kind="root")

        shuffled, checks = matched_null(cipher, [[-1 if x is None else x for x in row] for row in effective],
                                        protected, seed["shuffle"])
        assert opening(shuffled, g["opening_pairs"], env["lcp"])
        for b, (parent, null) in enumerate(zip(cipher, shuffled, strict=True)):
            eligible = [t for t, letter in enumerate(effective[b]) if letter is None and (b, t) not in protected]
            assert Counter(parent[t] for t in eligible) == Counter(null[t] for t in eligible)
            assert all(parent[t] == null[t] for t in set(range(len(parent))) - set(eligible))
            assert any(parent[t] != null[t] for t in eligible)
        null_label = f"{label}-shuffle"
        null, timings[null_label] = prepare_case(null_label, replace(case, ciphertext=shuffled),
                                                 ARM["shuffle_seconds"])
        cells[null_label] = dict(null, kind="shuffle")
        assert verify_local(root["prefix"]).read_bytes() == verify_local(null["prefix"]).read_bytes()
        assert read(verify_local(root["root"]))["root_domains"] == read(verify_local(null["root"]))["root_domains"]
        scratch_key = before_seal / f"{label}.json"
        write(scratch_key, key)
        scratch_key.chmod(0o600)
        receipt = WORK / "tmp" / f"{label}-check.json"
        timings[f"control-{label}"] = checked_child(f"control-{label}", 360, [
            PYTHON, "-B", CONTROL, receipt, verify_local(root["packet"]), verify_local(root["root"]),
            scratch_key, TIES, seed["wrong_row"]])
        result = read(receipt)
        assert result["planted_key"] == "SAT"
        private[label] = dict(provenance=provenance, key_rejections=retries)
        public[label] = dict(work=book["id"], title=book["title"], author=book["author"],
                             branch_seed=seed["branch"], branch_index=branch_id, edited_cells=branch,
                             branch_classes=classes, nominal=nominal, core_implied=effective_count - nominal,
                             ciphertext_sha256=text_hash(cipher), shuffle_ciphertext_sha256=text_hash(shuffled),
                             shuffle_by_body=checks, control=result)
        answers[label] = scratch_key
    assert len({row["ciphertext_sha256"] for row in public.values()}) == 4
    assert any(row["control"]["wrong_row_preserves_360"] for row in public.values())
    # Only the separate evaluator will read these files after the output seal.
    sealed = {}
    for label, scratch in answers.items():
        target = EVALUATOR / f"{label}.json"
        assert not target.exists()
        scratch.rename(target)
        sealed[label] = local_pin(target)["sha256"]
    before_seal.rmdir()
    write(EVALUATOR / "draws.json", private)
    (EVALUATOR / "draws.json").chmod(0o600)
    write(COHORT, dict(protocol=local_pin(PROTOCOL), order=[*PLANTS, *SHUFFLES], cells=cells,
                      answers_sha256=sealed, provenance_sha256=local_pin(EVALUATOR / "draws.json")["sha256"],
                      roots=public, sealed_before_recovery=True))
    stage("STAGE1", status="PASS", cohort=local_pin(COHORT), timings=timings,
          unknown_key_searches=0, matched_root_domains=4,
          legal_wrong_rows_preserving_360=sum(r["control"]["wrong_row_preserves_360"] for r in public.values()))


def rehearsal_inputs():
    """Keep only the published practice plant and shuffle in the checkout rehearsal."""
    old = read(OLD / "PINS.json")["files"]
    cells = {}
    for source, label, kind in (("en0-360", "opened-en0", "root"),
                                ("shuffle-360", "opened-shuffle", "shuffle")):
        specs = old[source]
        bits = {}
        for key, suffix in (("packet", "txt"), ("root", "root.json")):
            src = verify_local(specs[key]["local"])
            bits[key] = copy_pin(specs[key]["local"], src, OPENED / f"{label}.{suffix}")
        cells[label] = dict(bits, kind=kind, cap=600)
    spec = old["en0-answer"]["local"]
    answer = copy_pin(spec, verify_local(spec), OPENED / "opened-en0.answer.json")
    write(REHEARSAL, dict(order=list(cells), cells=cells, answers_sha256={"opened-en0": answer["sha256"]}))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("freeze", "build", "rehearsal"))
    args = cli.parse_args()
    setup()
    actions = {"freeze": freeze_inputs, "build": build, "rehearsal": rehearsal_inputs}
    actions[args.action]()

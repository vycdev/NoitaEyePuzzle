"""Freeze and seal the fresh synthetic pilot and, on a pass, the P38 panel."""

from collections import Counter
from hashlib import sha256
from itertools import pairwise
from random import Random
from secrets import token_hex
import subprocess
from unittest.mock import patch

import cd2089_run as generator
import cg2100_gate as old_gate
import sf2097_cases as practice
import wp2110_decide as archive
from dr2012_model import CELLS, LENGTHS, MIN_CORRECT, replay
from ec2122_common import OUT, ROOT, SIZES, WORK, awake, check, checkpoint
from ft1578_runtime import pin, read, verify, write
from pn2020_sheets import source_closure


PILOT = {"EN1": (78011, "EN"), "EN2": (78029, "EN"), "EN3": (78342, "EN"),
         "EN4": (78931, "EN"), "FI1": (77740, "FI")}
P38 = {"EN1": (77100, "EN"), "EN2": (78723, "EN"), "FI1": (78553, "FI"),
       "FI2": (77934, "FI")}
FALLBACK = {"pilot": {"EN1": (77088, "EN"), "EN2": (77078, "EN"), "FI1": (76763, "FI")},
            "P38": {"FI1": (77556, "FI"), "FI2": (77459, "FI")}}
GEOMETRY = ROOT / "results/windowmove_2068_20261129/GEOMETRY.json"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=90)


def committed(path):
    relative = str(path.relative_to(ROOT))
    revision = git("log", "-1", "--format=%H", "--", relative).decode().strip()
    assert revision and git("show", f"{revision}:{relative}") == path.read_bytes()
    return revision


def scoped_source_audit(candidates):
    # Only tracked corpus references, recipes, and named source manifests.
    # Skip pending work and avoid opening any packet or historical answer.
    numbers = "|".join(map(str, sorted({number for number, _ in candidates.values()})))
    pattern = rf'((pg|ebooks/)({numbers})\b|"id"[[:space:]]*:[[:space:]]*({numbers})\b|\b({numbers}), "(EN|FI)")'
    paths = ["scripts/*.py", "notes/*.md", "data/reference_texts/*",
             "results/*/P[0-9][0-9]_FREEZE.json", "results/*/PROFILE_PLAN.json",
             "results/*/PILOT_PLAN.json", "results/*/*BOOK*.json",
             ":!notes/pending/*", ":!scripts/ec2122_*", ":!notes/ENGLISHCRIB_20261130.md",
             ":!results/*_2121_*/*", ":!results/*_2111_*/*"]
    checked = subprocess.run(["git", "grep", "-l", "-E", pattern, "HEAD", "--", *paths],
                             cwd=ROOT, capture_output=True, timeout=90, check=False)
    if checked.returncode > 1:
        raise RuntimeError(checked.stderr.decode())
    return dict(revision=git("rev-parse", "HEAD").decode().strip(), search_paths=paths,
                matches=checked.stdout.decode().splitlines(), book_ids=sorted(
                    {number for number, _ in candidates.values()}))


def freeze(panel, deadline, solver_config):
    path = OUT / f"{panel.upper()}_PROTOCOL.json"
    assert not path.exists()
    candidate_books = PILOT if panel == "pilot" else P38
    alternatives = FALLBACK[panel]
    candidates = candidate_books | {label + "-alt": book for label, book in alternatives.items()}
    assert len({number for number, _ in candidates.values()}) == len(candidates)
    check(deadline)
    audit = scoped_source_audit(candidates)
    if audit["matches"]:
        raise ValueError(f"Corpus admission needs review: {audit['matches']}")
    check(deadline)
    with patch.object(archive, "remaining", lambda: deadline - awake() + 240):
        books = archive.fetch_books(WORK / panel / "books", candidates)
    sections = ("ec2122_packets", "ec2122_pilot", "ec2122_engine", "sf2097_cases",
                "wp2110_engine", "sb2005_worker", "sf2097_worker")
    sources = [pin(path) for path in source_closure(sections)]
    check(deadline)
    return checkpoint(f"{panel.upper()}_PROTOCOL", status="FROZEN_BEFORE_DRAW", engine="cs2122-v1",
                      panel=panel, books=books, book_order=list(candidate_books),
                      alternates={label: label + "-alt" for label in alternatives}, admission=audit,
                      sizes=SIZES, size_rule=("Uniform draws from 8 through 16 conditioned on 8 and 12 "
                                            "both appearing among the four English sheets." if panel == "pilot" else
                                            "Four independent uniform draws from 8 through 16."),
                      known_cells_per_body=30, bodies=LENGTHS, workers=2,
                      solver=solver_config, sources=sources, geometry=pin(GEOMETRY),
                      generator="Frozen 2097 public-book lexical and physical key draws. "
                                "Use the listed alternates only after exhausted lexical retries.",
                      grading={"minimum_correct": MIN_CORRECT, "characters": CELLS, "bodies": len(LENGTHS),
                               "read": "Print 98% or better after the frozen unused-letter naming gauge, "
                                       "with full legal re-encryption for the planted and recovered texts.",
                               "pilot_minimum_english": 3, "pilot_finnish_required": True,
                               "gate_total_reads": 3, "proofs": "Independent LRAT at all nine sizes.",
                               "output_rule": "Commit output hashes before evaluator release."})


def sizes_for(panel, root, labels):
    rng = Random(generator.seed(root, "sizes"))
    for _ in range(1000):
        sizes = {label: rng.choice(SIZES) for label in labels}
        if panel == "P38" or {8, 12} <= {n for label, n in sizes.items() if label.startswith("EN")}:
            return sizes
    raise RuntimeError("Pilot size condition exhausted its 1,000 draws")


def seal(panel, deadline):
    prefix = panel.upper()
    protocol_path = OUT / f"{prefix}_PROTOCOL.json"
    protocol = read(protocol_path)
    revision = committed(protocol_path)
    for spec in protocol["sources"] + list(protocol["solver"]["builds"]):
        verify(spec)
    manifest_path = OUT / f"{prefix}_PACKETS.json"
    assert not manifest_path.exists()
    directory = WORK / panel
    vault = directory / "evaluator"
    vault.mkdir(mode=0o700)
    root = token_hex(32)
    write(vault / "generation.json", dict(root=root, protocol=pin(protocol_path)))
    (vault / "generation.json").chmod(0o600)
    labels = protocol["book_order"]
    sizes = sizes_for(panel, root, labels)
    geometry = read(ROOT / verify(protocol["geometry"])["path"])
    with patch.object(practice, "time_left", lambda: deadline - awake() + practice.RESERVE), patch.object(
            old_gate, "check", lambda: check(deadline)), patch.object(generator, "check", lambda: check(deadline)):
        answers = {}
        for label in labels:
            fallback = protocol["alternates"].get(label)
            alternates = [protocol["books"][fallback]] if fallback else []
            answers[label] = practice.draw(root, label, protocol["books"][label], sizes[label], alternates)
        if panel == "pilot":
            body = answers["FI1"]["glyphs"]
            shuffled = generator.shuffle(body, root, "tree-shuffle", geometry)
            assert all(a[:30] == b[:30] and Counter(a) == Counter(b)
                       for a, b in zip(shuffled, body, strict=True))
            controls = {"tree-shuffle": (shuffled, "FI1")}
            w4 = None
        else:
            controls, w4 = old_gate.draw_controls(answers, root, geometry)
    cases = {label: (row["glyphs"], label) for label, row in answers.items()} | controls
    labels = list(cases)
    Random(generator.seed(root, "opaque-order")).shuffle(labels)
    packets, names = {}, {}
    for label in labels:
        check(deadline)
        glyphs, source = cases[label]
        text = answers[source]["plaintext"]
        assert replay(answers[source]["key"], text, answers[source]["glyphs"]) == LENGTHS
        assert list(map(len, glyphs)) == LENGTHS
        assert all(a != b for body in glyphs for a, b in pairwise(body))
        tag = sha256(f"{root}/{label}".encode()).hexdigest()[:20]
        packets[tag] = practice.packet_at(directory / "solver" / "inputs" / f"{tag}.json",
                                           glyphs, old_gate.pattern(text))
        names[tag] = label
    evaluator = vault / "answers.json"
    write(evaluator, dict(seed=root, identities=names, answers=answers, w4=w4))
    evaluator_spec = pin(evaluator)
    (vault / "generation.json").chmod(0)
    evaluator.chmod(0)
    checkpoint(f"{prefix}_PACKETS", status="SEALED_UNRUN", protocol=pin(protocol_path),
               protocol_commit=revision, packets=packets, opaque_order=list(packets),
               evaluator=evaluator_spec, evaluator_mode=oct(evaluator.stat().st_mode & 0o777),
               plants=len(answers), controls=len(controls), solver_calls=0)
    return manifest_path


def release(manifest, outputs_path):
    revision = committed(outputs_path)
    outputs = read(outputs_path)
    assert outputs["status"] in ("SEALED", "SEALED_PARTIAL")
    assert set(outputs["rows"]) == set(manifest["packets"])
    for spec in outputs["rows"].values():
        if "error" not in spec:
            verify(spec)
    evaluator = ROOT / manifest["evaluator"]["path"]
    assert evaluator.stat().st_mode & 0o777 == 0
    evaluator.chmod(0o600)
    return read(ROOT / verify(manifest["evaluator"])["path"]), revision

"""Generate fresh practice packets and verify exact supplied-key controls."""

from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
from random import Random
import shutil

from cl1466_engine import LayoutCase, load_case
from cr1413_common import opening, recipe
from cr1558_rules import direct_supports
from cs1464_engine import prefix_packet
from ds1484_packets import graph
from dt1568_prepare import CONTRACT, GEOMETRY, audit_root, make_context
from fm1577_common import encrypt
from h43_1607_packets import DOMAIN_FIELDS, shuffle_checks
from hp1668_runtime import (FREEZE, OUT, ROOT, TIMER, WORK, awake, begin, checkpoint, committed,
                            configure, layout, pin, read, run_child, verify, verify_frozen, write)
from hp1668_sources import LABELS, SHA_PATTERN, prior_metadata
from nj1606_common import check_packet, mask, protected_positions, replay, shuffle
from sc1409_replay_io import text_hash

CARDS = 37
ASSETS = WORK / "assets"
LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")


def dependencies():
    frozen = verify_frozen()
    source = ROOT / frozen["native_timer"]["path"]
    shutil.copyfile(source, TIMER)
    timer = verify(frozen["native_timer"], TIMER)
    prior = read(ROOT / "results/hidden43fi_1607_20261122/STAGE0.json")
    exporter = prior["history"]["exporter"]
    native = verify(exporter, LANE3 / exporter["path"])
    executable = ASSETS / "root_export"
    shutil.copy2(LANE3 / exporter["path"], executable)
    verify(exporter, executable)

    baseline = read(ROOT / "results/legalfirst29_1603_20261122/STAGE2.json")
    later = read(ROOT / "results/freshgate960_1605_20261122/PINS.json")
    comparison = {spec["path"]: spec for spec in later["files"]}
    selector = []
    for spec in baseline["c1"] + baseline["tables"]:
        assert spec == comparison[spec["path"]]
        original = ROOT / verify(spec)["path"]
        if spec in baseline["tables"]:
            target = ASSETS / original.name
            shutil.copyfile(original, target)
            selector.append(verify(spec, target))
        else:
            selector.append(spec)
    assert verify(prior["history"]["geometry"]) == pin(ROOT / GEOMETRY)
    return dict(frozen=frozen, bridge=timer, native_exporter=native, exporter=pin(executable),
                selector=selector, geometry=pin(ROOT / GEOMETRY),
                geometry_contract=pin(ROOT / CONTRACT))


def packet_for(label, corpus, geometry, branches):
    # Same P source and repaired S3 geometry as the step 1607 archive.
    offset = LABELS.index(label) * 100
    seeds = {name: 1668000000 + offset + j
             for j, name in enumerate(("text", "key", "branch", "shuffle"))}
    branch = Random(seeds["branch"]).randrange(len(branches))
    edits = branches[branch]
    keep = [pair for pair in direct_supports(geometry["S3"]["windows"])
            if not set(map(tuple, edits)).intersection(pair)]
    env = recipe()
    env["geometry"] = lambda: dict(geometry, S3=dict(geometry["S3"], edit_cells=edits,
                                                     retained_copy_equalities=keep))
    text, provenance = env["source"](corpus, seeds["text"], "P")
    readers = [CARDS * x // 27 for x in range(27)]
    ring = make_context(readers)
    key, retries = ring["keygen"](seeds["key"], CARDS)
    key["plaintext"] = text
    cipher = ring["encrypt"](text, key, CARDS)
    assert cipher == encrypt(text, key["q"], key["T"], readers)
    assert opening(cipher, geometry["opening_pairs"], env["lcp"])
    assert all(x != y for body in cipher for x, y in zip(body, body[1:]))
    case = LayoutCase(CARDS, 27, {}, {0: list(range(CARDS))}, cipher, text, "-", "-", readers)
    packet = asdict(case)
    for field in ("names", "moves"):
        packet[field] = list(packet[field].items())
    check_packet(packet, CARDS)
    return packet, key, dict(seeds=seeds, branch=branch, rejected_row_draws=sum(retries)-len(retries)), provenance


def domains(tag, path, key, language, exporter, end):
    case = load_case(path)
    case.lm = str(ASSETS / f"lm_{language}.bin")
    case.source_model = str(ASSETS / f"S_{language}.bin")
    prefix = WORK / "tmp" / f"{tag}.prefix.txt"
    export = WORK / "tmp" / f"{tag}.export.json"
    root = WORK / "inputs" / f"{tag}.root.json"
    prefix_packet(case, prefix, 90)
    run = run_child("nj1606_prepare.py", ("--export", exporter, prefix, export),
                    f"export-{tag}", min(90, end-awake()), WORK / "tmp")
    assert run["returncode"] == 0 and run["watchdog"] is None, run
    raw = read(export)
    reduced = {k: raw[k] for k in DOMAIN_FIELDS}
    cropped = load_case(path)
    from sp1665_search import prefix_case
    root_check = audit_root(reduced, prefix_case(cropped), key)
    write(root, reduced)
    return root, dict(prefix=pin(prefix), root_audit=root_check, timing=run)


def build():
    configure()
    end = begin("STAGE0_PACKETS")
    protocol = OUT / "PROTOCOL.json"
    commit = committed(protocol)
    spec = read(protocol)
    assert verify(spec["prior_freeze"]) == pin(FREEZE)
    assert verify(spec["sources"]) == pin(OUT / "SOURCES.json")
    for source in spec["harness"]:
        verify(source)
    pins = dependencies()
    source = read(OUT / "SOURCES.json")
    prior = prior_metadata(source["ref"])
    assert {path: digest for path, (_, digest) in prior.items()} == source["manifest_blobs"]
    old_hashes = {part for text, _ in prior.values() for part in SHA_PATTERN.findall(text)}
    geometry = read(ROOT / GEOMETRY)
    branches = read(ROOT / CONTRACT)["selections"]["S3"]["optimal_edit_sets"]
    assert len(branches) == 940
    protected = protected_positions()
    assert len(protected) == 185
    inputs, answers, controls = {}, {}, {}
    masks = layout()
    for label in LABELS:
        work = source["works"][label]
        assert work["normalized_body_sha256"] not in old_hashes
        body = ROOT / verify(work["body"])["path"]
        from dt1568_prepare import source_corpus
        corpus = source_corpus(dict(body=pin(body)))
        full, answer, draw, provenance = packet_for(label, corpus, geometry, branches)
        work_roundtrip = replay(full, answer, "L1249")
        pending = WORK / "evaluator" / f".{label}.preflight.json"
        answer_path = WORK / "evaluator" / f"{label}.answer.json"
        assert not answer_path.exists(), f"Preserve existing sealed answer for {label}"
        write(pending, answer | dict(source=work["id"], provenance=provenance))
        pending.chmod(0o600)
        for rung, cuts in masks.items():
            if label == "pilot-en" and rung != 960:
                continue
            assert sum(cuts) == rung and all(0 < c < len(b) for c, b in zip(cuts, full["crib"], strict=True))
            tag = f"{label}-{rung}"
            plant = mask(full, cuts)
            null, evidence = shuffle(plant, cuts, protected, draw["seeds"]["shuffle"])
            changed = shuffle_checks(plant, null, cuts, protected, evidence)
            packet_path = WORK / "inputs" / f"{tag}.packet.json"
            null_path = WORK / "inputs" / f"{tag}-shuffle.packet.json"
            write(packet_path, plant)
            write(null_path, null)
            check_packet(null, CARDS)
            assert graph(load_case(packet_path).packet()) == graph(load_case(null_path).packet())
            root, export = domains(tag, packet_path, answer, work["language"], ROOT / pins["exporter"]["path"], end)
            for candidate in (packet_path, null_path):
                assert pin(candidate)["sha256"] not in old_hashes
                assert text_hash(read(candidate)["ciphertext"]) not in old_hashes
            control = WORK / "tmp" / f"{tag}.control.json"
            timing = run_child("sp1665_checks.py", ("keyed", control, packet_path, root, pending),
                               f"keyed-{tag}", min(180, end-awake()), WORK / "tmp")
            raw = read(control)
            assert timing["returncode"] == 0 and timing["watchdog"] is None and raw["status"] == "PASS", timing
            assert raw["planted_prefix_sat"] and raw["changed_prefix_unsat"] and raw["physical"] == work_roundtrip
            controls[tag] = raw | dict(timing=timing, domain_export=export,
                                       shuffle_prefix_identical=True, shuffle_full_replay_uses_grading=False)
            inputs[tag] = dict(packet=pin(packet_path), root=pin(root), language=work["language"],
                               cards=CARDS, supplied=rung, source=work["id"], draw=draw)
            inputs[f"{tag}-shuffle"] = dict(packet=pin(null_path), root=pin(root), language=work["language"],
                                           cards=CARDS, supplied=rung,
                                           shuffle=dict(seed=draw["seeds"]["shuffle"], protected=len(protected),
                                                        changed=changed, messages=evidence))
            print(tag, "preflight PASS", flush=True)
        pending.rename(answer_path)
        answers[label] = pin(answer_path)
    manifest = OUT / "PACKETS.json"
    write(manifest, dict(protocol=pin(protocol), pre_generation_commit=commit, inputs=inputs, answers=answers,
                         masks=masks, mask_sha256={rung: sha256(bytes(cuts)).hexdigest() for rung, cuts in masks.items()},
                         ranked_source_audit=pin(OUT / "SOURCES.json"), dependencies=pins, protected=len(protected)))
    checkpoint("STAGE0", status="PASS", controls=controls, packet_commitment=pin(manifest),
               packet_count=len(inputs), distinct_source_works=len(answers), timed_searches=0)


if __name__ == "__main__":
    build()

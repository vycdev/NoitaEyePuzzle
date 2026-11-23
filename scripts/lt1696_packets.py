"""Recrop the four opened 1691 puzzle plants and make matched suffix shuffles."""

from pathlib import Path

from cl1466_engine import load_case
from cs1464_engine import prefix_packet
from ds1484_packets import graph
from dt1568_prepare import audit_root
from h43_1607_packets import DOMAIN_FIELDS, shuffle_checks
from nj1606_common import CUTS_960, check_packet, mask, protected_positions, replay, shuffle
from nj1606_prepare import cuts_for
from sp1665_search import prefix_case
from lt1696_runtime import (ARCHIVE, ASSETS, LABELS, LANE3, OLD, ROOT, TMP, answer_path, awake,
                           child, copy, inputs, pin, read, success, verify, write)

CUTS_899 = (86, 89, 103, 88, 119, 108, 103, 104, 99)
BASE = ROOT / "results/smoothseed37_1686_20261123/FREEZE.json"
ARCHIVE_INPUTS = OLD / "SEALED37_INPUTS.json"
ASSET_NAMES = ("S_en.bin", "S_fi.bin", "lm_en.bin", "lm_fi.bin",
               "native_round", "deadline.dylib", "root_export")


def assets():
    frozen = read(OLD / "FREEZE.json")
    inherited = read(OLD / "STAGE0.json")["inherited"]
    pins = {Path(spec["path"]).name: spec for spec in inherited
            if spec["path"].startswith("generated/smoothseed43_1691/assets/")}
    assert set(pins) == set(ASSET_NAMES)
    selected = [copy(LANE3 / pins[name]["path"], ASSETS / name, pins[name]) for name in ASSET_NAMES]
    checked = [verify(spec) for spec in frozen["dependencies"].values()
               if spec["path"].startswith("scripts/")]
    checked += [verify(spec) for spec in read(BASE)["scripts"]]
    return dict(assets=selected, inherited_scripts={row["path"]: row for row in checked})


def archived():
    manifest = read(ARCHIVE_INPUTS)
    decisions = read(OLD / "SEALED37_DECISIONS.json")
    assert manifest["cards"] == 37 and tuple(manifest["cuts"]) == CUTS_960
    assert decisions["status"] == "SEALED_BEFORE_ANSWERS"
    archived_pins = {}
    for label in LABELS:
        tag = f"37-{label}-960"
        assert tag in decisions["cases"] and f"{tag}-shuffle" in decisions["cases"]
        expected = dict(packet=manifest["inputs"][tag]["packet"],
                        answer=manifest["answer_commitments"][tag])
        archived_pins[label] = {}
        for field, spec in expected.items():
            target = ARCHIVE / Path(spec["path"]).name if field == "packet" else answer_path(tag)
            archived_pins[label][field] = copy(LANE3 / spec["path"], target, spec)
    return archived_pins


def export(packet_path, root, lang, answer, tag, end):
    case = load_case(packet_path)
    case.lm = str(ASSETS / f"lm_{lang}.bin")
    case.source_model = str(ASSETS / f"S_{lang}.bin")
    prefix = TMP / f"{tag}.prefix.txt"
    raw_export = TMP / f"{tag}.export.json"
    prefix_packet(case, prefix, 90)
    timing = child("nj1606_prepare.py", ("--export", ASSETS / "root_export", prefix, raw_export),
                   f"export-{tag}", min(100, end - awake()))
    success(timing)
    raw = read(raw_export)
    reduced = {k: raw[k] for k in DOMAIN_FIELDS}
    diagnostics = audit_root(reduced, prefix_case(case), answer)
    write(root, reduced)
    return diagnostics, timing


def build_pair(full, answer, tag, cuts, lang, shuffle_seed, end, matched):
    assert full["crib"] == answer["plaintext"]
    check_packet(full, 37)
    plant = mask(full, cuts)
    assert [sum(x is not None for x in body) for body in plant["crib"]] == list(cuts)
    physical = replay(plant, answer, "L1249")
    path, root = inputs(tag)
    write(path, plant)
    domains, timing = export(path, root, lang, answer, tag, end)
    rows = {tag: dict(packet=pin(path), root=pin(root), language=lang)}
    if matched:
        protected = protected_positions()
        assert len(protected) == 185
        null, evidence = shuffle(plant, cuts, protected, shuffle_seed)
        changed = shuffle_checks(plant, null, cuts, protected, evidence)
        check_packet(null, 37)
        null_path, null_root = inputs(f"{tag}-shuffle")
        write(null_path, null)
        assert graph(load_case(path).packet()) == graph(load_case(null_path).packet())
        null_root.unlink(missing_ok=True)
        null_root.hardlink_to(root)
        rows[f"{tag}-shuffle"] = dict(packet=pin(null_path), root=pin(null_root), language=lang,
                                      shuffle=dict(seed=shuffle_seed, protected=len(protected),
                                                   changed=changed, messages=evidence))
    return rows, dict(physical=physical, domains=domains, export_timing=timing)


def opened(archives, supplied, end, matched):
    assert cuts_for(899) == CUTS_899
    cuts = cuts_for(supplied)
    manifest = read(ARCHIVE_INPUTS)
    rows, answers, controls = {}, {}, {}
    for label, files in archives.items():
        old = f"37-{label}-960"
        packet, answer = [read(ROOT / verify(files[field])["path"]) for field in ("packet", "answer")]
        replay(packet, answer, "L1249")
        tag = f"37-{label}-{supplied}"
        seed = manifest["controls"][old]["draw"]["seeds"]["shuffle"]
        assert seed == manifest["inputs"][f"{old}-shuffle"]["shuffle"]["seed"]
        assert all(new <= old_cut for new, old_cut in zip(cuts, CUTS_960, strict=True))
        new, check = build_pair(dict(packet, crib=answer["plaintext"]), answer, tag, cuts,
                                label[:2], seed, end, matched)
        rows.update(new)
        answers[tag], controls[tag] = files["answer"], check
    return dict(inputs=rows, answers=answers, controls=controls, cuts=cuts, supplied=supplied)

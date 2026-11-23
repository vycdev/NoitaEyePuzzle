"""Build 780-letter synthetic packets and matched suffix shuffles."""

from cl1466_engine import load_case
from cs1464_engine import prefix_packet
from ds1484_packets import graph
from dt1568_prepare import audit_root
from h43_1607_packets import DOMAIN_FIELDS, shuffle_checks
from nj1606_common import check_packet, mask, protected_positions, replay, shuffle
from sp1665_search import prefix_case
from je1707_runtime import (ASSETS, OLD, OLD_WORK, TMP, awake,
                           child, copy, inputs, pin, read, success, write)

ASSET_NAMES = ("S_en.bin", "S_fi.bin", "lm_en.bin", "lm_fi.bin",
               "native_round", "deadline.dylib", "root_export")


def assets():
    frozen = read(OLD / "FREEZE.json")
    return [copy(OLD_WORK / "assets" / name, ASSETS / name,
                 frozen["dependencies"][f"generated/pinfallback780_37_1703/assets/{name}"])
            for name in (*ASSET_NAMES, "endings")]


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

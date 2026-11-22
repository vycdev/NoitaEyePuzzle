"""Verify prior receipts and prepare the exact step 1606 prefix inputs."""

from collections import Counter
import shutil

from cl1466_engine import load_case
from cs1464_engine import prefix_packet
from ds1484_packets import graph
from ft1578_runtime import Child
from h43_1607_run import OUT, WORK, capacity, reap
from nj1606_common import (CUTS_960, DECK, LENGTHS, OLD_OUT, OUT as PRIOR, ROOT, awake,
                           check_packet, mask, pin, protected_positions, read, replay,
                           shuffle, verify, write)
from nj1606_prepare import cuts_for

LANE1 = ROOT.parent / "NoitaEyePuzzle"
RUNGS = (960, 899, 800)
DOMAIN_FIELDS = ("status", "root_domains", "root_complete", "root_consistent")


def copy_pinned(spec, source, destination):
    verify(spec, source)
    shutil.copyfile(source, destination)
    return verify(spec, destination)


def historical_inputs():
    history = read(DECK / "STAGE0.json")
    grade_note = PRIOR / "grade_partial/43-fi-null.json"
    grade = read(grade_note)
    old_manifest = OLD_OUT / "INPUTS.json"
    old_null = read(old_manifest)["units"]["43-fi-null"]
    old_null_note = read(DECK / "NULL_INPUT.json")
    protect = protected_positions()
    assert len(protect) == grade["shuffle"]["protected_positions"] == 185
    assert grade["shuffle"]["unchanged_prefix_letters"] == 899
    assert grade["shuffle"]["seed"] == old_null_note["shuffle_seed"]
    assert old_null_note["changed_by_message"] == grade["shuffle"]["changed_by_message"]

    plants = {}
    for cards in (43, 37):
        legacy = history["plants"][f"{cards}-fi"]
        source = legacy["modes"]["full"]["files"]
        files = {label: verify(spec) for label, spec in
                 dict(source, answer=legacy["answer"]).items()}
        packet, answer = (read(ROOT / files[label]["path"]) for label in ("packet", "answer"))
        check_packet(packet, cards)
        assert packet["crib"] == answer["plaintext"]
        replay(packet, answer, "L1249")
        plants[str(cards)] = dict(files=files, shuffle_seed=legacy["seeds"]["shuffle"])
    plant43 = plants["43"]["files"]
    assert plant43["packet"] == grade["shuffle"]["root_plant"]
    assert plant43["answer"] == grade["shuffle"]["root_key"]
    assert plants["43"]["shuffle_seed"] == old_null_note["shuffle_seed"]
    archived_899 = history["plants"]["43-fi"]["modes"]["7_8"]["files"]
    assert grade["shuffle"]["construction"] == pin(DECK / "NULL_INPUT.json")
    for name, spec in (("root", archived_899["root"]), ("packet", old_null_note["packet"])):
        assert old_null[name]["sha256"] == grade["inputs"][name]["sha256"] == spec["sha256"]
        assert old_null[name]["bytes"] == grade["inputs"][name]["bytes"] == spec["bytes"]
        verify(spec)
    prior_masks = dict(cuts=history["partial_prefixes"], plant=verify(archived_899["packet"]),
                       shuffle=verify(old_null_note["packet"]), root=verify(archived_899["root"]),
                       shuffle_construction=old_null_note["changed_by_message"])
    return dict(plants=plants, previous_899=prior_masks, geometry=verify(history["geometry"]),
                reference_receipts=list(map(pin, (DECK / "STAGE0.json", grade_note, old_manifest))),
                exporter=verify(history["frozen"]["exporter"]))


def finnish_selection():
    early = LANE1 / "results/legalfirst29_1603_20261122/STAGE2.json"
    later = LANE1 / "results/freshgate960_1605_20261122/PINS.json"
    baseline = read(early)
    comparison = {spec["path"]: spec for spec in read(later)["files"]}
    assets = {}
    directory = WORK / "assets"
    directory.mkdir(exist_ok=True)
    for spec in baseline["tables"]:
        name = (ROOT / spec["path"]).name
        if name.endswith("_fi.bin"):
            assert spec == comparison[spec["path"]]
            assets[name] = copy_pinned(spec, LANE1 / spec["path"], directory / name)
    assert set(assets) == {"lm_fi.bin", "S_fi.bin"}
    for spec in baseline["c1"]:
        assert spec == comparison[spec["path"]]
        verify(spec)
    return dict(assets=assets, c1=baseline["c1"], source_receipts=list(map(pin, (early, later))))


def export_domains(packet_path, leaf, assets, exporter, deadline):
    case = load_case(packet_path)
    case.lm = str(ROOT / assets["lm_fi.bin"]["path"])
    case.source_model = str(ROOT / assets["S_fi.bin"]["path"])
    prefix = WORK / f"{leaf}.prefix.txt"
    prefix_packet(case, prefix, 90)
    output = WORK / f"{leaf}.export.json"
    reduced = WORK / f"{leaf}.root.json"
    sample = capacity(deadline)
    child = Child("nj1606_prepare.py", ["--export", ROOT / exporter["path"], prefix, output],
                  output.with_suffix(".log"), min(90, deadline - awake()))
    timing = reap(child)
    assert timing["returncode"] == 0 and timing["watchdog"] is None
    raw = read(output)
    assert raw["status"] == "ROOT_COMPLETE" and raw["root_complete"] and raw["root_consistent"]
    states, _, _ = graph(case.packet())
    assert len(raw["root_domains"]) == (states + case.a) * case.n
    write(reduced, {k: raw[k] for k in DOMAIN_FIELDS})
    return pin(reduced), dict(timing=timing, launch_resources=sample, prefix=pin(prefix), states=states)


def shuffle_checks(plant, null, cuts, protected, evidence):
    assert dict(plant, ciphertext=null["ciphertext"]) == null
    total = 0
    for m, (before, after) in enumerate(zip(plant["ciphertext"], null["ciphertext"], strict=True)):
        changed = [i for i, (a, b) in enumerate(zip(before, after, strict=True)) if a != b]
        eligible = {i for i in range(cuts[m], len(before)) if (m, i) not in protected}
        assert changed and set(changed) <= eligible
        assert Counter(before) == Counter(after)
        assert all(a != b for a, b in zip(after, after[1:]))
        assert len(eligible) == evidence[m]["eligible"] and len(changed) == evidence[m]["changed"]
        total += len(changed)
    return total


def build_packets(stage0, deadline):
    history = stage0["history"]
    old = history["previous_899"]
    assets = stage0["finnish_selection"]["assets"]
    protected = protected_positions()
    masks = {960: CUTS_960, 899: tuple(old["cuts"]), 800: cuts_for(800)}
    assert masks[899] == cuts_for(899)
    assert all(cuts[2] > 0 and all(0 < c < n for c, n in zip(cuts, LENGTHS, strict=True))
               and sum(cuts) == rung for rung, cuts in masks.items())
    units = {}
    for cards in (43, 37):
        source = history["plants"][str(cards)]
        full_path = ROOT / verify(source["files"]["packet"])["path"]
        full = read(full_path)
        answer = copy_pinned(source["files"]["answer"], ROOT / source["files"]["answer"]["path"],
                             WORK / f"{cards}-fi.key.json")
        for rung in (RUNGS if cards == 43 else (960,)):
            cuts = masks[rung]
            leaf = f"{cards}-fi-{rung}"
            plant = mask(full, cuts)
            seed = source["shuffle_seed"]
            if cards == 43:
                null, evidence = shuffle(plant, cuts, protected, seed)
                check_packet(null, cards)
                changed = shuffle_checks(plant, null, cuts, protected, evidence)
            if cards == 43 and rung == 899:
                assert plant == read(ROOT / old["plant"]["path"])
                assert null == read(ROOT / old["shuffle"]["path"])
                assert evidence == old["shuffle_construction"]
            packet = dict(plant, lm="-", source_model="-")
            packet_path = WORK / f"{leaf}.packet.json"
            write(packet_path, packet)
            check_packet(packet, cards)
            assert replay(packet, read(ROOT / answer["path"]), "L1249")["letters"] == 1027
            root, export = export_domains(packet_path, leaf, assets, history["exporter"], deadline)
            if cards == 43 and rung == 899:
                saved = read(ROOT / old["root"]["path"])
                assert read(ROOT / root["path"]) == {k: saved[k] for k in DOMAIN_FIELDS}
            units[leaf] = dict(packet=pin(packet_path), root=root, answer=answer, export=export)
            if cards == 43:
                null_path = WORK / f"{leaf}-shuffle.packet.json"
                write(null_path, dict(null, lm="-", source_model="-"))
                assert graph(load_case(null_path).packet()) == graph(load_case(packet_path).packet())
                units[f"{leaf}-shuffle"] = dict(packet=pin(null_path), root=root,
                                               shuffle=dict(seed=seed, protected=len(protected),
                                                            changed=changed, messages=evidence))
    return dict(inputs=units, masks=masks, protected=len(protected))

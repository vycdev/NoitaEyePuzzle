"""Public-source draws and separate evaluator packets for L1249 practice."""

from hashlib import sha256
from pathlib import Path
import os
import re
import secrets
import sys
from unittest.mock import patch

import ch1704_native
from cl1466_engine import load_case
from ds1484_packets import graph
from dt1568_prepare import audit_root, make_context
from ft1578_runtime import ROOT, pin, read, verify, write
from h43_1607_packets import DOMAIN_FIELDS, shuffle_checks
from nj1606_common import CUTS_960, LENGTHS, check_packet, mask, protected_positions, replay, shuffle
from sp1665_search import prefix_case

import px1695_packets as original
from hl1712_run import ARCHIVED, ASSETS, WORK

CARDS = 57
LABELS = {
    "controls": ("en-control0", "fi-control0", "en-control1", "fi-control1"),
    "opened": ("en-opened", "fi-opened"),
    "sealed": ("en0", "fi0", "en1", "fi1"),
}
DRAW_SEED = 1712000000
CATALOGUE = ROOT.with_name("NoitaEyePuzzle") / "generated/fg1605/sources"
SOURCE_RECEIPTS = (
    "multistart43_1705_20261123/FREEZE.json",
    "multistart43_1705_20261123/STAGE0.json",
    "multistart43_1705_20261123/SEALED_INPUTS.json",
    "rankfloor660_1706_20261123/FREEZE.json",
    "rankfloor660_1706_20261123/INPUTS.json",
    "jointend780_37_1707_20261123/FREEZE.json",
    "jointend780_37_1707_20261123/SEALED_INPUTS.json",
    "jointend780_37_1707_20261123/SEALED_SOURCES.json",
    "exacthit57_1708_20261123/FREEZE.json",
    "exacthit57_1708_20261123/PILOT_INPUTS.json",
    "sealed57_1709_20261123/FREEZE.json",
    "sealed57_1709_20261123/PUBLIC_SOURCE_RETRY.json",
    "sealed57_1709_20261123/SEALED_INPUTS.json",
    "shuffleproof43_1710_20261123/FREEZE.json",
    "shuffleproof43_1710_20261123/SEALED_INPUTS.json",
    "multipin750_37_1711_20261124/mp1711_FREEZE.json",
    "multipin750_37_1711_20261124/mp1711_SEALED_INPUTS.json",
    "multipin750_37_1711_20261124/mp1711_SEALED_SOURCES.json",
)


def tag(label):
    return f"57-{label}-960"


def source_selection(mode):
    """Use the 1710 edition audit with explicit receipts through step 1711."""
    prior = read(ARCHIVED / "FREEZE.json")
    paths = {ROOT / item["path"] for item in prior["source_inputs"]}
    paths.update(ROOT / "results" / name for name in SOURCE_RECEIPTS)
    assert all(path.is_file() for path in paths)
    if mode == "sealed":
        paths.add(WORK / "opened-evaluator/sources.json")
    # The step 1710 source receipt points to its graded synthetic public books,
    # while the public input seal exposes only the hash.
    old = read(ARCHIVED / "SEALED_INPUTS.json")["source_commitment"]
    paths.add(ROOT / verify(old)["path"])
    records = [(pin(path), path.read_text()) for path in sorted(paths)]
    for spec in prior["source_catalogue"]:
        verify(spec, CATALOGUE / Path(spec["path"]).name)
    original.WORK = WORK
    original.CATALOG = CATALOGUE
    original.LOCAL_BOOKS = ROOT / "generated/eg1279/books"
    original.prior_records = lambda: records
    out = WORK / f"{mode}-evaluator/sources.json"
    import ro1475_sources as public
    from collections import defaultdict
    from hp1668_sources import norm

    texts = [(spec["path"], data.casefold(), " " + norm(re.sub(
        r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m[1], 16)), data)) + " ")
        for spec, data in records]
    english, finnish = public.content, public.finnish_content
    prior_titles = []

    def screened(load, identity, markers, titles, row, label):
        names = {norm(title) for title in titles if len(norm(title)) >= 10}
        hits = [path for path, raw, normalized in texts
                if any(mark.casefold() in raw for mark in markers)
                or any(f" {name} " in normalized for name in names)]
        if hits:
            prior_titles.append(dict(id=identity, metadata_hits=hits))
            raise ValueError("Edition already appears in the pinned practice source receipts")
        return load(row, label)

    def english_candidate(row, label):
        number = row["id"]
        identity = f"PG:{number}"
        return screened(english, identity, (identity, f"pg{number}", f"pg-{number}", f"ebooks/{number}"),
                        (row["title"], row["subtitle"]), row, label)

    def finnish_candidate(row, label):
        identity = row["urn"]
        names = public.finnish_aliases(row, defaultdict(set))["title"]
        return screened(finnish, identity, (identity,), names, row, label)

    with patch.object(public, "content", english_candidate), patch.object(public, "finnish_content", finnish_candidate):
        original.select_sources(LABELS[mode], out)
    row = read(out)
    write(out, row | dict(excluded_before_extraction=prior_titles))
    out.chmod(0o600)
    return out


def roots(native, packet_path, root_path, answer):
    case = load_case(packet_path)
    raw = native.propagate(case, [], (), cap=90)
    assert raw is not None
    root = {field: raw[field] for field in DOMAIN_FIELDS}
    masks = audit_root(root, prefix_case(case), answer)
    write(root_path, root)
    return masks


def draw(mode, intake):
    import ro1475_sources as public

    # Use the environment proxy configuration without the macOS proxy-service helper.
    os.environ.setdefault("no_proxy", "localhost,127.0.0.1")
    vault = WORK / f"{mode}-evaluator"
    packets = WORK / f"{mode}-solver"
    for directory in (vault, packets, WORK / "sources"):
        directory.mkdir(exist_ok=True)
    vault.chmod(0o700)

    if mode == "controls":
        source = WORK / "opened-evaluator/sources.json"
    else:
        # The catalogue and public books are read-only outside this task's area.
        public.WORK = WORK
        source = source_selection(mode)
    works = read(source)["works"]
    geometry = read(ROOT / original.GEOMETRY)
    branches = read(ROOT / original.CONTRACT)["selections"]["S3"]["optimal_edit_sets"]
    assert tuple(geometry["lengths"]) == LENGTHS and len(branches) == 940
    assert sum(CUTS_960) == 960 and sum(LENGTHS) == 1027
    protected = protected_positions()
    assert len(protected) == 185

    ch1704_native.NATIVE_LIBRARY = ASSETS / "sp1710_root.dylib"
    native = ch1704_native.NativeRoot(vault / "prefix-export")
    original.LABELS = LABELS[mode]
    inputs, commitments, checks = {}, {}, {}
    for index, label in enumerate(LABELS[mode]):
        work = works[label[:2] + "-opened"] if mode == "controls" else works[label]
        original.SEED = (secrets.randbits(63) if mode == "sealed"
                         else DRAW_SEED + (0 if mode == "opened" else 10000))
        packet, answer, seeds, provenance = original.source_and_packet(label, work, CARDS, geometry, branches)
        plant = mask(packet, CUTS_960)
        physical = replay(plant, answer, "L1249")
        law = make_context(plant["sites"])
        assert law["decrypt"](plant["ciphertext"], answer, CARDS) == answer["plaintext"]
        assert law["encrypt"](answer["plaintext"], answer, CARDS) == plant["ciphertext"]

        case = tag(label)
        path, root = (packets / f"{case}.{field}.json" for field in ("packet", "root"))
        write(path, plant)
        masks = roots(native, path, root, answer)
        inputs[case] = dict(packet=pin(path), root=pin(root), language=work["language"])
        answer_path = vault / f"{case}.answer.json"
        assert not answer_path.exists()
        write(answer_path, answer | dict(draw=seeds, provenance=provenance, source=work["id"]))
        answer_path.chmod(0o600)
        commitments[case] = pin(answer_path)
        checks[case] = dict(physical=physical, root=masks, book=work["id"])

        if mode == "sealed" or mode == "opened" and index == 0 or mode == "controls" and index == 0:
            null, evidence = shuffle(plant, CUTS_960, protected, seeds["seeds"]["shuffle"])
            check_packet(null, CARDS)
            changed = shuffle_checks(plant, null, CUTS_960, protected, evidence)
            assert changed > 0
            null_path, null_root = (packets / f"{case}-shuffle.{field}.json" for field in ("packet", "root"))
            write(null_path, null)
            assert graph(load_case(path).packet()) == graph(load_case(null_path).packet())
            null_root.hardlink_to(root)
            inputs[f"{case}-shuffle"] = dict(packet=pin(null_path), root=pin(null_root),
                                               language=work["language"], shuffle_changed=changed)
            checks[case]["shuffle"] = evidence
    if mode != "sealed":
        from sc1409_replay_io import text_hash

        hashes = [text_hash(read(ROOT / entry["path"])["plaintext"]) for entry in commitments.values()]
        assert len(set(hashes)) == len(hashes)
        for case, digest in zip(commitments, hashes, strict=True):
            checks[case]["text_sha256"] = digest

    private = vault / "intake.json"
    write(private, dict(checks=checks, mode=mode, sources=pin(source)))
    private.chmod(0o600)
    write(intake, dict(mode=mode, inputs=inputs, commitments=commitments, source_commitment=pin(source),
                       evaluator_intake=pin(private), cuts=CUTS_960, cards=CARDS,
                       checks=None if mode == "sealed" else checks))


if __name__ == "__main__":
    mode, output = sys.argv[1:]
    draw(mode, Path(output))

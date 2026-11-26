"""Apply the five inherited Noita puzzle scores without changing their tests."""
from hashlib import sha256
from pathlib import Path

import numpy as np

import cf1856_run as countfield
import fd1850_run as forkdrift
import rr1769_run as residue
from cf1856_setup import prefix_lengths
from fd1848_stat import ClusterDesign
from gl1799_profile import count_profile
from sa1800_stat import placement, score as return_score
from vd1852_run import tail
from vd1852_setup import orders
from vd1852_stat import CollisionScan
from xe1872_runtime import OUT, read

FORK_OLD = "forkdrift2_1848_20261126"
FORK = "forkdrift3_1850_20261126"
VALUE = "valuedeck_1852_20261126"
RESIDUE = "resetres_1769_20261125"
COUNT = "countfield_1856_20261126"
RETURN = "siteanchor_1800_20261126"
GAP = "gaplayout_1799_20261126"
GLYPHS = "data/derived/messages.json"
WINDOW = 24
MEMBER = "front"
SCORE_IDS = ("forkdrift", "valuedeck", "residue", "return", "countfield")


def fork_design():
    protocol = read(f"{FORK}/PROTOCOL.json")
    archive = read(f"{FORK_OLD}/DEVELOPMENT.json")
    geometry = read(f"{FORK}/STAGE0.json")["geometry"]
    assert geometry == read(f"{FORK_OLD}/STAGE0.json")["geometry"]
    design = ClusterDesign(geometry)
    assert design.design_receipt == protocol["design"] == archive["design"]
    assert protocol["selected"] == archive["ranking"][0]["name"] == forkdrift.SELECTED
    return protocol, geometry, design


def value_design():
    protocol = read(f"{VALUE}/PROTOCOL.json")
    reference = read(f"{VALUE}/REFERENCE.json")
    frame = read(f"{VALUE}/STAGE0.json")["framing"]
    _, menu, inverse = orders()
    assert protocol["k"] == reference["k"] and protocol["references"] == len(reference["maxima"])
    return protocol, reference["maxima"], frame, menu, CollisionScan(inverse, frame["opening_pairs"])


def residue_design():
    frames = read(f"{RESIDUE}/PROTOCOL.json")["framing"]
    # The inherited protocol stores a frame receipt. The exact archived opening
    # pairs are also pinned by step 1761 and are used by the original runner.
    pairs = read("commtrim_1761_20261125/PROTOCOL.json")["framing"]["opening_pairs"]
    if "opening_pairs" in frames:
        assert frames["opening_pairs"] == pairs
    archived = read(f"{RESIDUE}/SCORES.json")
    refs = residue.cell_references(archived["reference"], residue.value)
    column = residue.WINDOWS.index(WINDOW)
    assert all(len(refs[name][column]) == residue.REFERENCE for name in residue.CELLS)
    return pairs, column, archived, refs


def residue_result(bodies, pairs, refs, column):
    occurrences = residue.occurrences(bodies, residue.geometry(pairs, WINDOW))
    counts = residue.measure(occurrences, (WINDOW,))[0]
    value = residue.value(counts)
    tails = {
        cell: residue.tail_counts(value, refs[cell][column])[1] / (residue.REFERENCE + 1)
        for cell in residue.in_cells(residue.NULL)
    } if value >= 0 else {}
    return dict(agreeing=counts[0], pairs=counts[1],
                score=float(value) if value >= 0 else None, tails=tails,
                flag=residue.detected(counts, refs, column))


def return_design():
    spec = read(f"{RETURN}/STATISTIC.json")["members"][MEMBER]
    archive = read(f"{GAP}/B4_CONTROLS.json")
    possible = archive["possible"]
    controls = {
        f"{row['language']}/{row['law']}": return_score(row["profiles"], possible, spec["signature"])
        for row in archive["cells"]
    }
    assert len(controls) == 4 and all(len(values) == 200 for values in controls.values())
    return spec, possible, controls


def return_result(bodies, spec, possible):
    profile = count_profile(bodies, 83)
    assert profile["possible"].tolist() == possible
    counts = profile["equal"].tolist()
    return counts, float(return_score(counts, possible, spec["signature"]))


def count_design():
    protocol = read(f"{COUNT}/PROTOCOL.json")
    catalogue = read(f"{COUNT}/MENU.json")
    reference = read(f"{COUNT}/STAGE1.json")
    rules = catalogue["distinct_templates"]
    assert len(rules) == 170 and countfield.DRAWS == reference["permutation_draws"]
    selectors = countfield.perm_indices(protocol)
    assert [sha256(index.tobytes()).hexdigest() for index in selectors] == reference["selector_sha256"]
    histogram = reference["book_max_histogram"]
    assert sum(histogram) == countfield.BOOK_DRAWS
    return rules, selectors, histogram


def score_eye(score_id, bodies, frames):
    if score_id == "forkdrift":
        protocol, geometry, design = fork_design()
        assert list(map(len, bodies)) == geometry["frame"]["lengths"]
        result = forkdrift.score(bodies, design)
        return dict(score=result["count"], critical_count=result["critical_count"],
                    tail=result["tail"], exceedances=result["exceedances"],
                    null_draws=sum(result["null_histogram"]), flag=result["tail"] <= protocol["alpha"])
    if score_id == "valuedeck":
        protocol, maxima, frame, _, scan = value_design()
        assert list(map(len, bodies)) == frame["lengths"]
        maximum = int(scan.scan(bodies, protocol["k"]).max())
        p = tail(maximum, maxima)
        assert (p <= protocol["alpha"]) == (maximum >= protocol["flag_min_collisions"])
        return dict(score=maximum, tail=p, cutoff=protocol["flag_min_collisions"],
                    null_draws=len(maxima), exceedances=sum(other >= maximum for other in maxima),
                    flag=p <= protocol["alpha"])
    if score_id == "residue":
        pairs, column, _, refs = residue_design()
        return residue_result(bodies, pairs, refs, column)
    if score_id == "return":
        spec, possible, controls = return_design()
        counts, result = return_result(bodies, spec, possible)
        frozen = read(OUT.relative_to("results") / "xe1872_return_bank.json")
        baseline = {cell: placement(result, values) for cell, values in controls.items()}
        member = {cell: placement(result, bank["scores"]) for cell, bank in frozen["cells"].items()}
        flags = {lang: all(baseline[f"{lang}/{law}"]["two_sided_p"] <= .05
                           for law in ("L1249", "W4")) for lang in ("en", "fi")}
        return dict(score=result, returns=sum(counts), opportunities=sum(possible),
                    baseline=baseline, member=member, flag_by_language=flags,
                    flag=any(flags.values()), original_range_comparison=(
                        all(row["inside"] for row in member.values())
                        and all(not row["inside"] for row in baseline.values())))
    if score_id == "countfield":
        rules, selectors, histogram = count_design()
        frame = read(f"{COUNT}/STAGE0.json")
        lengths, tree = list(map(len, bodies)), prefix_lengths(bodies)
        assert lengths == frame["lengths"] and frames == frame["frames"]
        assert tree == tuple(depth for _, _, depth in frame["pair_lcp"])
        packet = dict(label="Eye", lengths=lengths, frames=frames, pair_lcp=tree, planted_rule=None)
        result = countfield.evaluate(rules, selectors, histogram, packet)
        return dict(score=result["maximum"], tails=result["tests"], flag=result["flag"])
    raise ValueError(score_id)

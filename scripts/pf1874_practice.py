"""Freeze the design and prepare fully checked, matched public-text practice packets."""

import argparse
from hashlib import sha256
import re
import sys
from unittest.mock import patch

import numpy as np

import fd1848_sources as audit1848
import fd1850_sources as audit1850
from fd1847_setup import Practice, digest, git, has_trailer, make_packet, pin
from fd1848_stat import ALPHA, AUDIT_DRAWS, ClusterDesign, DRAWS
from ls1748_data import alphabet, encode
from pf1874_design import (BANDS, COUNT_CUTS, LANGS, PANEL, TIE_LAWS, LateDesign, agreement_power,
                           band_counts, distributions, position_sets, width_power)
from pf1874_runtime import OUT, WORK, check, checkpoint, cpu_limit, load, save
from pf1874_stage0 import BASE, F1850

ADV = "results/advcycle_1854_20261126/"
RESET = "results/resetfit_1869_20261126/STAGE0.json"
COMPATIBLE = {ADV + "STAGE0.json": "known_key_roundtrips",
              **{ADV + f"{name}.json": "records" for name in ("DEVELOPMENT", "REFERENCE", "PILOT")}}
TOKENS = audit1850.TOKENS


def geometry_and_design():
    geometry = load(F1850 + "STAGE0.json")["geometry"]
    original = ClusterDesign(geometry)
    assert original.design_receipt == load(OUT / "STAGE0.json")["design"]
    return geometry, original


def practice_seed(label):
    return int.from_bytes(sha256(f"POSTFORK1874/{label}".encode()).digest(), "big")


def metadata_paths():
    pattern = re.compile(r"results/[^/]+_(?:185[1-9]|186[0-9]|187[12])_20261126/"
                         r"(?:SOURCES|BOOKS|PROTOCOL|SOURCE_AUDIT|SOURCE_CHECK|FREEZE|"
                         r"STAGE0|STAGE1|MANIFEST)\.(?:json|md)")
    return [path for path in git("ls-tree", "-r", "--name-only", BASE, "--", "results").decode().splitlines()
            if pattern.fullmatch(path)
            and not re.search(r"copytiew4_1873|ctw1873_|menul_1870|ml1870_|private|answer|truth", path, re.I)]


def own_pins():
    paths = {str(p) for p in OUT.parent.parent.glob("scripts/pf1874_*.py")}
    return [pin(path) for path in sorted(paths)]


def design():
    checkpoint("design_start", 1)
    geometry, original = geometry_and_design()
    sets = position_sets(geometry, original)
    assert len(sets["old_cells"]) == original.design_receipt["possible_endpoints"]
    save("CELLS.json", dict(frame="First published glyph removed. All coordinates use zero-based body "
                                  "positions, with clocks measured after the first unequal glyph.",
                           message_names=geometry["names"], bands=BANDS, **sets))
    saved = load(F1850 + "STAGE0.json")
    corpora = saved["corpus_pins"]
    for row in corpora:
        assert pin(row["path"]) == row
    save("DESIGN.json", dict(
        status="PREREGISTERED_BEFORE_FRESH_PRACTICE", own_code=own_pins(), cells=pin(OUT / "CELLS.json"),
        python=sys.version.split()[0], numpy=np.__version__, workers=1,
        source=dict(panel=PANEL, languages=LANGS, seed="SHA-256 integer POSTFORK1874/fresh/<lang>/<index>/<purpose>",
                    method="1774/1850 tree, 18 copy windows, original public text bank, 27 separated readers, "
                           "universal no-double moves and 1850's trailer mask. Same source, readers and seeds "
                           "for a given language/index across laws. Exact 136-token duplicate checks and "
                           "full known-key round trip on every deck.",
                    corpus_pins=corpora, metadata_paths=metadata_paths()),
        A=dict(mask="Use 1848 eligible comparisons, clocks 25–48 only, removing both endpoints "
                    "when either could be credited by 1872. Body coordinates already omit the first glyph.",
               score="Distinct participating message positions", draws=DRAWS, alpha=ALPHA,
               independent_draw_recounts=AUDIT_DRAWS, null_plan=original.design_receipt,
               controls="At most 1/20 free flags per language; at least half found in one law/language arm",
               odds="h/f on a flag, (1-h)/(1-f) on a miss; f=max of both observed free rates, cap 1/20, "
                    "and the .01 tail level; ratios apply to the sampled priors",
               Eye="Skip new A reading. Step 1272 already published the 25–48 matches."),
        B=dict(bands=BANDS, count_cut_starts=COUNT_CUTS, statistic="Pair agreement counts among 1848-style "
               "eligible cells, keeping late comparisons even when an endpoint belongs to an early band.",
               likelihood="Laplace add-one histograms per band/law/language. Multiply the four band bin "
                          "probabilities within a language and average the two language likelihoods. "
                          "Band dependence is checked empirically by leave-matched-source-out confusion.",
               validation="Hold out a language and source index across all families per fold, train on "
                          "the remaining decks, predict by equal-language mixture with equal family priors; "
                          "top ties within 1e-12 log units count as misses. At least two families each "
                          "need >=40% uniquely correct across the two languages."),
        ties=dict(bands=BANDS, eligibility="All same-clock pairs after the first unequal glyph, "
                  "including masked copy-window endpoints. Reuse exact 1850 early narrow-law cell tallies. "
                  "Reuse 1847 early free counts, available under the copy mask only. Measure the "
                  "new 25–48 band on the matched fresh panel including free. Frames cannot occur "
                  "in these clocks even for synthetic decks with independent last labels.",
                  decision="Pool English and Finnish within a tested narrow law; qualifying band has "
                           "same-letter fraction >=.95 and at least 10 matches/deck.",
                  eye_positions="Filter step 1274's published complete match coordinates by qualifying "
                                "bands. Emit positions only, with no glyphs and no fresh Eye equality scan.")))
    checkpoint("design_frozen", 1, coordinates=sets["counts"], new_eye_scores=0)


def extend_source_audit(panel, geometry, protocol):
    archived = load(F1850 + "PILOT.json")
    before = len(panel.hashes)
    for row in archived["fresh_sources"]:
        panel.add(row, previous=True)
    after_1850 = len(panel.hashes)
    hist = {}
    for path, field in COMPATIBLE.items():
        pin(path, BASE)
        rows = [r for r in load(path)[field] if r["book"] in panel.corpora]
        for row in rows:
            corpus = panel.corpora[row["book"]]
            spans = audit1848.bounds(corpus, row["source_offsets"])
            panel.hashes.update(audit1848.fragment_hashes(corpus, spans))
            panel.span_index[row["book"]] = audit1848.coalesced([*panel.span_index[row["book"]], *spans])
        hist[path] = len(rows)
    for path in protocol["source"]["metadata_paths"]:
        check(1)
        panel.literal_tokens.update(token.lower() for token in TOKENS.findall(git("show", f"{BASE}:{path}")))
    panel.hashes.update(token.decode() for token in panel.literal_tokens if audit1850.HEX64.fullmatch(token))

    # One 1869 control used a different edition of the same title.
    from rf1869_horizon import source as read_1869_source, seed as seed1869
    pin(RESET, BASE)
    reset = load(RESET)
    shared = next(book for book in reset["control_sources"] if book["id"] == 1400)
    from pathlib import Path
    raw = Path(shared["raw"]["path"])
    assert pin(raw) == shared["raw"]
    spec, body = read_1869_source(raw, 1400, shared["title"], "en")
    assert spec["normalized_sha256"] == shared["normalized_sha256"]
    seed = seed1869("control/L1249/en/prose")
    corpus = encode(body, alphabet(83))
    with patch.object(audit1848.cz1759_packets, "encode", return_value=corpus):
        _, offsets = Practice(geometry["frame"], {1400: body}).source(spec, seed)
    panel.hashes.update(audit1848.fragment_hashes(corpus, audit1848.bounds(corpus, offsets)))
    panel.seeds.add(seed)
    panel.audited.update(blocked_before_1850=before, additional_1850_hashes=after_1850 - before,
                         additional_1850_draws=len(archived["fresh_sources"]), compatible_1854_receipts=hist,
                         reconstructed_1869_control_fragments=len(offsets),
                         later_literal_tokens=len(panel.literal_tokens),
                         final_blocked_hashes=len(panel.hashes),
                         final_hash_pool_sha256=digest(sorted(panel.hashes)))


def practice():
    checkpoint("practice_start", 1)
    protocol = load(OUT / "DESIGN.json")
    assert protocol["own_code"] == own_pins()
    assert pin(OUT / "CELLS.json") == protocol["cells"]
    geometry, old = geometry_and_design()
    cells = load(OUT / "CELLS.json")
    assert digest(position_sets(geometry, old)) == digest({k: cells[k] for k in ("A", "B", "ties", "old_cells", "counts")})
    assert all(p < min(geometry["frame"]["lengths"][a], geometry["frame"]["lengths"][b]) - 1
               for band in cells["ties"] for a, b, p, _ in band)
    late = LateDesign(old, cells["A"])
    tick = lambda: check(1)
    with patch.object(audit1850, "check", tick):
        panel = audit1850.SourcePanel(geometry)
    extend_source_audit(panel, geometry, protocol)
    records, packets = [], []
    with patch.object(audit1848, "seed", practice_seed), patch.object(audit1848, "check", tick):
        for lang in LANGS:
            for index in range(PANEL["C0nd"]):
                text, readers, provenance = audit1848.SourcePanel.draw(panel, "fresh", lang, index)
                seeds = provenance["seeds"]
                trailer = seeds["trailer"] if has_trailer(index) else None
                for law, size in PANEL.items():
                    if index >= size:
                        continue
                    tick()
                    glyphs, audit = make_packet(text, panel.model, readers, law, seeds["key"], trailer, tick)
                    panel.record_packet(provenance, audit)
                    records.append(dict(lang=lang, index=index, law=law, A_score=late.result(glyphs),
                                        B_counts=band_counts(glyphs, cells["B"]), **audit))
                    if law in TIE_LAWS:
                        packets.append(dict(lang=lang, index=index, law=law, text=text, glyphs=glyphs))
                    else:
                        packets.append(dict(lang=lang, index=index, law=law, glyphs=glyphs))
                if (index + 1) % 5 == 0:
                    print(f"{lang}/{index}: {len(records)} scored and round-tripped", flush=True)
    assert len(records) == len(packets) == 120
    fragments = [fragment for row in panel.receipts for fragment in row["fragments"]]
    assert len(fragments) == len(set(fragments)) == 560
    save("pf1874_practice_packets.json", packets, WORK)
    save("PRACTICE.json", dict(records=records, sources=panel.receipts, source_audit=panel.audited,
                              unique_fragments=len(fragments), duplicate_fragments=0,
                              partial_overlap_spans=sum(row["earlier_span_overlaps"] for row in panel.receipts),
                              round_trip_glyphs=sum(r["physical_round_trip"] for r in records),
                              independent_A_draw_recounts=len(records)*len(AUDIT_DRAWS),
                              packets=pin(WORK / "pf1874_practice_packets.json"),
                              regenerate="Set the documented one-thread environment and run "
                                         "~/eyeloop/venv/bin/python -B scripts/pf1874_practice.py practice "
                                         "in a clean scratch clone with this step's START, STAGE0, DESIGN "
                                         "and CELLS receipts and the four pinned public books. "
                                         "Use a fresh local awake anchor for reproduction."))
    b_power = width_power(records)
    a_power = agreement_power(records)
    save("FREEZE.json", dict(status="FROZEN_BEFORE_NEW_EYE_READING", design=pin(OUT / "DESIGN.json"),
                            cells=pin(OUT / "CELLS.json"), practice=pin(OUT / "PRACTICE.json"),
                            stage0=pin(OUT / "STAGE0.json"), own_code=own_pins(),
                            A=a_power, B=b_power, B_distributions=distributions(records),
                            planned_eye_reads=int(b_power["powered"])))
    checkpoint("practice_complete", 1, decks=len(records), A_powered=a_power["powered"],
               B_powered=b_power["powered"], new_eye_scores=0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("design", "practice"))
    args = parser.parse_args()
    cpu_limit()
    {"design": design, "practice": practice}[args.stage]()

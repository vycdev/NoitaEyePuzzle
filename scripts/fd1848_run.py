"""Develop, freeze, and conditionally open the Noita fork-agreement score."""

import argparse
from collections import Counter
from itertools import product
import sys

import numpy as np

from ef1845_run import windows as copy_windows
from fd1847_setup import CSV, MESSAGES, LAWS, LANGS
from fd1847_stat import error_counts
from fd1848_setup import (BASE, CODE, OUT, REL, Practice, archive, check, checkpoint, framing,
                          git, has_trailer, make_packet, pin, read, replay_packet, source_inputs, write)
from fd1848_sources import ATTEMPTS, SourcePanel
from fd1848_stat import ALPHA, AUDIT_DRAWS, BINS, CANDIDATES, DRAWS, K, ClusterDesign, bins, likelihood

NEW_FREE = 30
PILOT_FREE = 20
PILOT_WIDTH = 10
COPY_PATHS = ("results/overlap_1251_20261110/WINDOWS.json",
              "results/editcells_1267_20261110/REPAIRED_CONTRACT.json")


def sources(geometry, previous=None):
    specs, bodies = source_inputs()
    return SourcePanel(specs, bodies, Practice(geometry["frame"], bodies), previous)


def build(panel, cohort, lang, index, law, source, readers, provenance):
    seeds = provenance["seeds"]
    trailer = seeds["trailer"] if has_trailer(index) else None
    packet, meta = make_packet(source, panel.model, readers, law, seeds["key"], trailer, check)
    panel.record_packet(provenance, meta)
    return packet, dict(cohort=cohort, lang=lang, index=index, law=law, **meta)


def counts(records, candidate):
    result = {}
    for row in records:
        cell = result.setdefault(row["cohort"], {}).setdefault(row["law"], {}).setdefault(
            row["lang"], dict(flags=0, decks=0))
        cell["decks"] += 1
        scores = row["scores"].get(candidate)
        if scores is not None:
            cell["flags"] += scores["tail"] <= ALPHA
    return result


def choose(records):
    summary = {name: counts(records, name) for name in CANDIDATES}
    ranking = []
    for i, (name, result) in enumerate(summary.items()):
        new_rates = [result["new_free"]["C0nd"][lang]["flags"] / NEW_FREE for lang in LANGS]
        free_ok = all(result["new_free"]["C0nd"][lang]["flags"] <= 2 for lang in LANGS)
        small_ok = all(result["old_pilot"][law][lang]["flags"] >= 8
                       for law, lang in product(("L1249", "W4"), LANGS))
        distance = abs(sum(new_rates)/len(LANGS) - ALPHA)
        worst = max(abs(rate - ALPHA) for rate in new_rates)
        ranking.append(dict(name=name, eligible=free_ok and small_ok, pooled_distance=distance,
                            maximum_language_distance=worst, order=i))
    ranking.sort(key=lambda row: (not row["eligible"], row["pooled_distance"],
                                  row["maximum_language_distance"], row["order"]))
    return (ranking[0]["name"] if ranking[0]["eligible"] else None), summary, ranking


def development():
    pre = read(REL / "PREREGISTRATION.json")
    assert tuple(pre["candidate_order"]) == CANDIDATES and pre["draws"] == DRAWS
    stage0 = read(REL / "STAGE0.json")
    geometry = stage0["geometry"]
    old, dev, pilot = archive()
    panel = sources(geometry)
    d = ClusterDesign(geometry)
    records = []
    for cohort, cohort_rows, provenance in (
            ("old_development", dev["records"], dev["source_records"]),
            ("old_pilot", pilot["records"], pilot["fresh_source_records"])):
        by_case = {(r["lang"], r["index"]): r for r in provenance}
        for r in cohort_rows:
            check()
            lang, index, law = r["lang"], r["index"], r.get("law", "L1249")
            packet, meta = replay_packet(panel.model, panel.specs, by_case[lang, index], law)
            assert all(r[k] == value for k, value in meta.items())
            profile = d.profile(packet, geometry)["matches"]
            old_count = r["count"] if "count" in r else r["scores"][K-1][0]
            assert sum(profile[:K]) == old_count
            records.append(dict(cohort=cohort, lang=lang, index=index, law=law,
                                glyph_sha256=meta["glyph_sha256"], bins=bins(profile),
                                scores=d.evaluate(packet)))
    for lang, index in product(LANGS, range(NEW_FREE)):
        source, readers, prov = panel.draw("development", lang, index)
        packet, meta = build(panel, "new_free", lang, index, "C0nd", source, readers, prov)
        profile = d.profile(packet, geometry)["matches"]
        records.append(dict(meta, bins=bins(profile), scores=d.evaluate(packet)))
    selected, summary, ranking = choose(records)
    assert len(records) == 180 and len(panel.receipts) == 60
    write("DEVELOPMENT.json", dict(selected=selected, by_candidate=summary, ranking=ranking,
                                   design=d.design_receipt, archive_step=1847, records=records,
                                   source_audit=panel.audited, new_sources=panel.receipts,
                                   synthetic_packets=len(records), independent_draw_recounts=len(records)*4*3,
                                   fresh_packets_made=0, eye_score_opened=False))
    if not selected:
        checkpoint("stage1_complete", selection=None, disposition="no_eligible_null")
        print(summary)
        return
    protocol = dict(
        step=1848, status="FROZEN_BEFORE_FRESH_PRACTICE_AND_EYE_SCORE", base=BASE,
        candidate=selected, k=K, draws=DRAWS, alpha=ALPHA, design=d.design_receipt,
        statistic=pre["common"], selected_null=pre[selected],
        decision=pre["fresh"], width_likelihood=pre["likelihood"], bin_offsets=BINS,
        book_schedule="Use the 1844/1845 four editions and book index (i // 2) % 2.",
        source="Use 1847's projected source, non-adjacent 27-reader bank, 83-card move laws, "
               "and separate trailer labels at i mod 4 in {2,3} or i=9. Share source, readers "
               "and reset seed among laws for i=0..9. At i=10..19 generate only free decks.",
        seeds=f"Full SHA256 integer of FORKDRIFT1848/<cohort>/<language>/<index>/<purpose>. "
              f"Purpose readers, key, trailer or text/0 .. text/{ATTEMPTS-1}. "
              "Accept first source whose 14 exact 136-token hashes are unique within the draw "
              "and disjoint from all comparable archived, development and already selected spans. "
              "Record partial overlaps with earlier spans. Shared key seed between laws at one index.",
        candidates="For a flagged Eye score, export only matching pairs within K. List zero-based "
                   "body clock, offset, glyph and endpoint containment or distance-one adjacency to "
                   "original S3 and U windows. Use known-key label disagreements on fresh practice "
                   "matching pairs per law/language and bin as the false-match calibration. "
                   "Provide estimates for all and for flagged decks.",
        negative="A powered non-flag is a diagnostic against agreement strength in the tested narrow "
                 "priors. It licenses no universal family exclusion or hard clause.",
        versions=dict(python=sys.version.split()[0], numpy=np.__version__),
        inherited_pins=stage0["parent_receipts"] + stage0["base_input_pins"] + stage0["public_corpora_pins"],
        copy_metadata=[pin(path, BASE) for path in COPY_PATHS],
        own_pins=[pin(p) for p in (*CODE, *(REL / f"{p}.json" for p in
                                ("START", "STAGE0", "PREREGISTRATION", "DEVELOPMENT")))],
        audit_draws=AUDIT_DRAWS, hard_awake_seconds=7200, statistical_only=True)
    write("PROTOCOL.json", protocol)
    checkpoint("stage1_complete", selection=selected, fresh_packets_made=0, eye_scores=0)
    print({c: {key: val[key] for key in ("new_free", "old_pilot", "old_development")} for c, val in summary.items()})
    print("Frozen null:", selected)


def confirmed(revision):
    git("merge-base", "--is-ancestor", revision, "origin/main")
    pin(REL / "PROTOCOL.json", revision)
    proto = read(REL / "PROTOCOL.json")
    for record in proto["own_pins"]:
        assert pin(record["path"], revision) == record
    for record in proto["inherited_pins"] + proto["copy_metadata"]:
        if record["path"] not in (CSV, MESSAGES):
            assert pin(record["path"]) == record
    return proto


def pushed(revision):
    proto = confirmed(revision)
    checkpoint("stage1_pushed", revision=revision, selection=proto["candidate"])


def false_rates(records):
    fields = ("matches", "wrong", "unlabelled")
    scores = {}
    for lang, law in product(LANGS, LAWS):
        subset = [r for r in records if (r["lang"], r["law"]) == (lang, law)]
        strata = {}
        for label, selection in (("all", subset), ("flagged", [r for r in subset if r["flag"]])):
            per_bin = {}
            for b, (start, stop) in enumerate(BINS):
                matches, wrong = (sum(r[key][b] for r in selection) for key in ("bins", "false_bins"))
                per_bin[f"{start}-{stop}"] = dict(matches=matches, wrong=wrong,
                                                  rate=wrong/matches if matches else None)
            totals = {key: sum(r["truth"][key] for r in selection) for key in fields}
            assert totals["unlabelled"] == 0
            n = totals["matches"]
            strata[label] = dict(decks=len(selection), **totals,
                                 rate=totals["wrong"]/n if n else None, by_bin=per_bin)
        scores.setdefault(lang, {})[law] = strata
    return scores


def pilot(revision):
    checkpoint("stage2_start", freeze_revision=revision)
    proto = confirmed(revision)
    assert not (OUT / "PILOT.json").exists()
    geometry = read(REL / "STAGE0.json")["geometry"]
    panel = sources(geometry, read(REL / "DEVELOPMENT.json")["new_sources"])
    d = ClusterDesign(geometry)
    assert d.design_receipt == proto["design"]
    selected = proto["candidate"]
    records = []
    for lang, index in product(LANGS, range(PILOT_FREE)):
        source, readers, prov = panel.draw("fresh", lang, index)
        for law in LAWS if index < PILOT_WIDTH else ("C0nd",):
            packet, meta = build(panel, "fresh", lang, index, law, source, readers, prov)
            profile = d.profile(packet, geometry, source, frame_labels=meta["frame_labels"])
            result = d.evaluate(packet, (selected,))[selected]
            errors = error_counts(profile["pairs"], K)
            assert errors["matches"] == sum(profile["matches"][:K])
            assert errors["unlabelled"] == 0 and errors["wrong"] == sum(profile["false_matches"][:K])
            records.append(dict(meta, scores={selected: result}, flag=result["tail"] <= ALPHA,
                                bins=bins(profile["matches"]), false_bins=bins(profile["false_matches"]),
                                raw_profile=profile["matches"][:K], truth=errors))
    summary = counts(records, selected)["fresh"]
    assert len(records) == 120 and len(panel.receipts) == 40
    assert all(summary[law][lang]["decks"] == (20 if law == "C0nd" else 10)
               for law, lang in product(LAWS, LANGS))
    passed = (all(summary[law][lang]["flags"] >= 8 for law, lang in product(("L1249", "W4"), LANGS))
              and all(summary["C0nd"][lang]["flags"] <= 2 for lang in LANGS))
    write("PILOT.json", dict(freeze_revision=revision, selected=selected, passed=passed,
                            summary=summary, source_audit=panel.audited, sources=panel.receipts,
                            fragment_duplicates=0,
                            partial_span_overlap_count=sum(r["earlier_span_overlaps"] for r in panel.receipts),
                            round_trip_glyphs=sum(r["physical_round_trip"] for r in records),
                            independent_draw_recounts=len(records)*len(AUDIT_DRAWS),
                            records=records, practice_false_matches=false_rates(records), eye_score_opened=False))
    checkpoint("stage2_complete", passed=passed, summary=summary, eye_score_opened=False)
    print(dict(passed=passed, summary=summary))


def location(windows, body, p):
    matches = []
    for window in windows:
        for member, start in ((window["i"], window["s"]), (window["j"], window["t"])):
            if member != body:
                continue
            end = start + window["n"]
            if start - 1 <= p <= end:
                matches.append(dict(id=window["id"], inside=start <= p < end,
                                    start=start, end_exclusive=end,
                                    in_original_s3=window["id"] < 18))
    return matches


def eye(revision):
    checkpoint("stage3_start", freeze_revision=revision)
    assert not (OUT / "EYE_OPENED.json").exists() and not (OUT / "EYE.json").exists()
    proto = confirmed(revision)
    fresh = read(REL / "PILOT.json")
    assert fresh["freeze_revision"] == revision and fresh["passed"]
    assert fresh["selected"] == proto["candidate"]
    d = ClusterDesign(read(REL / "STAGE0.json")["geometry"])
    assert d.design_receipt == proto["design"]
    write("EYE_OPENED.json", dict(freeze_revision=revision, pilot=pin(REL / "PILOT.json")))
    packet, geometry = framing()
    assert geometry == read(REL / "STAGE0.json")["geometry"]
    result = d.evaluate(packet, (proto["candidate"],))[proto["candidate"]]
    flag = result["tail"] <= ALPHA
    profile = d.profile(packet, geometry, include_cells=flag)
    binned = bins(profile["matches"])
    windows = copy_windows() if flag else []
    candidates = []
    names = [name[0].upper() + name[-1] for name in geometry["names"]]
    if flag:
        for row in profile["pairs"]:
            a, b = row["pair"]
            candidates.extend(dict(messages=[names[a], names[b]], bodies=[a, b],
                                   position=p, offset=offset, glyph=g, fork=row["depth"],
                                   endpoint_windows=[location(windows, i, p) for i in (a, b)])
                              for p, g, offset in row["cells"] if offset <= K)
        assert len(candidates) == sum(binned)
    comparison = likelihood(fresh["records"], binned)
    write("EYE.json", dict(freeze_revision=revision, opened_count=1, selected=proto["candidate"],
                          score=result, flagged=flag, profiles=dict(raw_pair_bins=binned,
                          eligible_bins=bins(profile["possible"]), raw_pairs_by_offset=profile["matches"][:K]),
                          likelihood=comparison, candidates=candidates,
                          practice_false_matches=fresh["practice_false_matches"] if flag else None,
                          readable_text=False, puzzle_key_fitted=False))
    checkpoint("stage3_complete", score=result["count"], tail=result["tail"], flagged=flag,
               candidates=len(candidates))
    print(dict(count=result["count"], tail=result["tail"], bins=binned,
               ratios=comparison["likelihood_ratios_vs_free"], candidates=len(candidates)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("development", "pushed", "pilot", "eye"))
    parser.add_argument("revision", nargs="?")
    args = parser.parse_args()
    if args.stage == "development":
        development()
    else:
        args.revision or parser.error("provide the pushed freeze commit")
        {"pushed": pushed, "pilot": pilot, "eye": eye}[args.stage](args.revision)

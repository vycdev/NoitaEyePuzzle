"""Read archived early calibration and measure the new late practice band."""

from collections import Counter
from itertools import product
import argparse

from fd1847_setup import digest, pin
from pf1874_design import BANDS, LANGS, NARROW, TIE_LAWS, matched
from pf1874_eye import confirmed, published_matches
from pf1874_runtime import OUT, WORK, check, checkpoint, clock_log, cpu_limit, load, save
from pf1874_stage0 import F1847, F1850


def summarize(same, total, n, provenance):
    assert 0 <= same <= total and n > 0
    return dict(equal_letters=same, glyph_matches=total, decks=n,
                precision=same / total if total else None,
                matches_per_deck=total / n, provenance=provenance)


def early_calibration(cells):
    archival = load(F1850 + "PILOT.json")
    masked_free = load(F1847 + "PILOT.json")["records"]
    results = []
    comparables = []
    eligible = {tuple(row) for band in cells["B"][:3] for row in band}
    for lang, law in product(LANGS, TIE_LAWS):
        if law in NARROW:
            counts = archival["narrow_practice_calibration"][lang][law]["cells"]
            rows = {tuple(map(int, key.split("/"))): pair[0:2] for key, pair in counts.items()}
            assert sum(v[0] for v in rows.values()) == sum(
                v[0] for v in archival["narrow_practice_calibration"][lang][law]["bins"].values())
            n = archival["summary"][law][lang]["decks"]
            provenance = "1850, all eligible and masked pairs"
            for band, edges in zip(BANDS[:3], cells["ties"][:3], strict=True):
                same, total = 0, 0
                eligible_same, eligible_total = 0, 0
                for a, b, p, fork in edges:
                    hits, correct = rows.get((a, b, p), (0, 0))
                    same += correct
                    total += hits
                    if (a, b, p, fork) in eligible:
                        eligible_same += correct
                        eligible_total += hits
                results.append(dict(law=law, lang=lang, band=band, **summarize(same, total, n, provenance)))
                comparables.append(dict(law=law, lang=lang, band=band,
                                        **summarize(eligible_same, eligible_total, n, "1850, eligible only")))
        else:
            rows = [r for r in masked_free if (r["lang"], r["law"]) == (lang, law)]
            for band in BANDS[:3]:
                low, high = band[0] - 1, band[1]
                total = sum(sum(r["profile"][low:high]) for r in rows)
                wrong = sum(sum(r["false_profile"][low:high]) for r in rows)
                assert sum(sum(r["unknown_profile"][low:high]) for r in rows) == 0
                results.append(dict(law=law, lang=lang, band=band, **summarize(
                    total - wrong, total, len(rows), "1847, eligible copy-masked pairs only")))
    return results, comparables


def late_calibration(packets, cells):
    results = []
    edges = cells["ties"][-1]
    for lang, law in product(LANGS, TIE_LAWS):
        subset = [r for r in packets if (r["lang"], r["law"]) == (lang, law)]
        same, total = 0, 0
        for row in subset:
            check(3)
            hits = matched(edges, row["glyphs"])
            total += len(hits)
            same += sum(row["text"][a][p] == row["text"][b][p] for a, b, p, _ in hits)
        results.append(dict(law=law, lang=lang, band=BANDS[-1],
                            **summarize(same, total, len(subset), "1874, all eligible and masked pairs")))
    return results


def pooled(rows):
    result = []
    for law, band in product(TIE_LAWS, BANDS):
        group = [r for r in rows if (r["law"], r["band"]) == (law, band)]
        assert len(group) == len(LANGS)
        count = summarize(*(sum(r[k] for r in group) for k in ("equal_letters", "glyph_matches", "decks")),
                          group[0]["provenance"])
        result.append(dict(law=law, band=band, qualifies=law in NARROW and count["precision"] is not None
                           and count["precision"] >= .95 and count["matches_per_deck"] >= 10, **count))
    return result


def audit_packets(packets):
    archive = load(OUT / "PRACTICE.json")
    entries = {(r["lang"], r["index"], r["law"]): r for r in archive["records"]}
    source = {(r["lang"], r["index"]): r for r in archive["sources"]}
    assert len(entries) == len(packets)
    for row in packets:
        lang, index, law = row["lang"], row["index"], row["law"]
        assert digest(row["glyphs"]) == entries[lang, index, law]["glyph_sha256"]
        if "text" in row:
            assert digest(row["text"]) == source[lang, index]["source_sha256"]


def stage3(revision):
    confirmed(revision)
    checkpoint("ties_start", 3)
    assert load(OUT / "STAGE2.json")["freeze"] == revision
    cells = load(OUT / "CELLS.json")
    packet_path = WORK / "pf1874_practice_packets.json"
    assert pin(packet_path) == load(OUT / "PRACTICE.json")["packets"]
    packets = load(packet_path)
    audit_packets(packets)
    early, comparable = early_calibration(cells)
    samples = early + late_calibration(packets, cells)
    estimates = pooled(samples)
    qualified = [r for r in estimates if r["qualifies"]]
    candidates = []
    if qualified:
        matches = published_matches()
        names = cells["message_names"]
        by_band = {band: [r for r in qualified if r["band"] == band]
                   for band in BANDS if any(r["band"] == band for r in qualified)}
        for band, stats in by_band.items():
            edges = set(map(tuple, cells["ties"][BANDS.index(band)]))
            for a, b, p, fork in sorted(edges & matches):
                candidates.append(dict(cells=[[names[a], p], [names[b], p]], clock=p-fork,
                                       band=band, practice=stats))
        save("EYE_TIES.json", dict(
            status="EXPLORATORY_CANDIDATE_SUPPLY", freeze=revision, pairs=candidates,
            position_convention="Zero-based body coordinates after removing the leading frame glyph.",
            scope="Published step 1274 coordinates filtered by the archived/current calibrated rule. "
                  "Test as optional equality preferences on synthetic solver inputs. The practice "
                  "precision is model-dependent and the pairs can share endpoints."))
    save("STAGE3.json", dict(by_language=samples, pooled=estimates, early_masked_narrow_comparison=comparable,
                             earlier_calibration=load(OUT / "STAGE0.json")["ledger"]["archived_ties"],
                             qualified=qualified, eye_list_written=bool(qualified),
                             eye_candidate_pairs=len(candidates),
                             candidate_pairs_by_band=dict(Counter(f"{r['band'][0]}–{r['band'][1]}" for r in candidates)),
                             new_eye_glyph_reads=0))
    checkpoint("ties_complete", 3, candidate_pairs=len(candidates), new_eye_glyph_reads=0)


def closeout():
    checkpoint("closeout_start", 3)
    terminal_events = ("replay_complete", "design_frozen", "practice_complete", "eye_complete", "ties_complete")
    stages = [r for r in clock_log() if r["event"] in terminal_events]
    cpu = sum(r["this_invocation_cpu_seconds"] for r in stages)
    assert cpu < 8000
    packet = pin(WORK / "pf1874_practice_packets.json")
    assert packet["bytes"] < 1024**3
    save("CLOSEOUT.json", dict(research_cpu_seconds=round(cpu, 3),
                               cpu_scope="Python research invocations and their reaped children.",
                               stage_cpu_seconds={r["event"]: r["this_invocation_cpu_seconds"] for r in stages},
                               work_packets_retained=packet, work_packet_limit_bytes=1024**3,
                               reason="Compact synthetic packets allow independent add-one bin and tie recounts.",
                               readable_text=False, eye_fit=False, eye_decode=False))
    checkpoint("closeout_complete", 3, measured_research_cpu_seconds=round(cpu, 3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("freeze", nargs="?")
    args = parser.parse_args()
    cpu_limit()
    stage3(args.freeze) if args.freeze else closeout()

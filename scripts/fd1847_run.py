"""Freeze, power-check, and conditionally open the Noita post-fork agreement score."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import mean
import sys

import numpy as np
from scipy.stats import beta

from el1774_model import Practice
from ls1748_data import alphabet, encode
from nj1775_model import bank

from fd1847_setup import (CODE, CSV, LAWS, LANGS, MESSAGES, OUT, REL, awake, book_for, check,
                          checkpoint, digest, framing, git, has_trailer, history_audit,
                          make_packet, pin, read, seed, source_inputs, stage, write)
from fd1847_stat import ALPHA, DRAWS, MAX_K, ShiftDesign, aligned, error_counts

PER_CELL = 10
ATTEMPTS = 32
SHIFT_SEED = seed("shifted-alignments")


class PracticePanel:
    def __init__(self, geometry, history=None):
        self.specs, bodies = source_inputs()
        self.corpora = {book: encode(body, alphabet(83)) for book, body in bodies.items()}
        self.model = Practice(geometry["frame"], bodies)
        self.old_seeds, self.old_fragments, self.old_intervals, self.audit = history_audit(self.corpora)
        self.prior_key_hashes = set()
        self.source_records = []
        self.seeds_used = set()
        self.fragments_used = set()
        self.glyph_hashes = set()
        for record in history or []:
            self.seeds_used.update(record["seeds"].values())
            self.fragments_used.update(bytes.fromhex(value) for value in record["fragments"])
            self.prior_key_hashes.update(record.get("key_sha256s", []))

    def prepared(self, group, lang, index, deadline):
        book = book_for(self.specs, lang, index)
        corpus = self.corpora[book["id"]]
        start = len(corpus) // 4
        tag = f"{group}/{lang}/{index}"
        seeds = {purpose: seed(f"{tag}/{purpose}") for purpose in ("readers", "key", "trailer")}
        for attempt in range(ATTEMPTS):
            check(deadline)
            source_seed = seed(f"{tag}/text/{attempt}")
            assert source_seed not in self.seeds_used | self.old_seeds
            source, offsets = self.model.source(book, source_seed)
            slices = [(start+o, start+o+136) for o in offsets]
            fragments = [sha256(corpus[a:b]).digest() for a, b in slices]
            if len(set(fragments)) == len(fragments) and not (
                    set(fragments) & (self.fragments_used | self.old_fragments)):
                break
        else:
            raise RuntimeError(f"No unique source fragments within fixed seed budget for {tag}")
        seeds["text"] = source_seed
        assert not (set(seeds.values()) & (self.seeds_used | self.old_seeds))
        self.seeds_used.update(seeds.values())
        self.fragments_used.update(fragments)
        past = self.old_intervals[book["id"]]
        overlaps = sum(any(c < b and a < d for c, d in past) for a, b in slices)
        provenance = dict(lang=lang, index=index, book=book["id"], seeds=seeds, offset=offsets,
                          fragments=[f.hex() for f in fragments], text_attempt=attempt,
                          fragments_overlapping_prior_spans=overlaps,
                          key_sha256s=[], source_sha256=digest(source))
        self.source_records.append(provenance)
        return source, bank("no-adjacent", seeds["readers"]), provenance

    def packet(self, source, readers, provenance, law, deadline):
        seeds = provenance["seeds"]
        trailer = seeds["trailer"] if has_trailer(provenance["index"]) else None
        packet, meta = make_packet(source, self.model, readers, law, seeds["key"], trailer,
                                   lambda: check(deadline))
        assert meta["key_sha256"] not in self.prior_key_hashes
        assert meta["glyph_sha256"] not in self.glyph_hashes
        self.prior_key_hashes.add(meta["key_sha256"])
        self.glyph_hashes.add(meta["glyph_sha256"])
        provenance["key_sha256s"].append(meta["key_sha256"])
        return packet, meta


def design_info(design):
    option_counts = [len(options) for options in design.options]
    return dict(opportunities=design.opportunities, options_per_pair=option_counts,
                number_of_draws=DRAWS, selected_shift_plan_sha256=digest([
                    [opts, [int(x) for x in draws]]
                    for opts, draws in zip(design.options, design.shifts, strict=True)]))


def freeze():
    deadline = stage(1)
    framing_record = read(REL / "STAGE0.json")
    geometry = framing_record["geometry"]
    panel = PracticePanel(geometry)
    designs = [ShiftDesign(geometry, k, SHIFT_SEED) for k in range(1, MAX_K + 1)]
    development, power = [], {lang: [0] * MAX_K for lang in LANGS}
    for lang, index in product(LANGS, range(PER_CELL)):
        source, readers, provenance = panel.prepared("development", lang, index, deadline)
        packet, meta = panel.packet(source, readers, provenance, "L1249", deadline)
        profile = aligned(packet, geometry, source)["matches"]
        scores = []
        for design, count in zip(designs, np.cumsum(profile).tolist(), strict=True):
            score = design.score(packet, count, audit=index == 0)
            power[lang][design.k-1] += score["tail"] <= ALPHA
            scores.append([score["count"], score["exceedances"], score["critical_count"]])
        development.append(dict(lang=lang, index=index, scores=scores, **meta))
        check(deadline)
    total_power = [a+b for a, b in zip(*(power[lang] for lang in LANGS), strict=True)]
    k = total_power.index(max(total_power)) + 1
    selected = designs[k-1]
    write("DEVELOPMENT.json", dict(flags_by_k=power, total_flags_by_k=total_power,
                                  selected_k=k, source_records=panel.source_records,
                                  older_audit=panel.audit, records=development,
                                  score_columns=["count", "shift_exceedances", "critical_count"],
                                  eye_score_opened=False, fresh_packets_made=0,
                                  age_scope="Only exact 136-token reuse excluded. Interval overlap is recorded."))
    protocol = dict(
        step=1847, status="FROZEN_BEFORE_FRESH_PRACTICE_AND_EYE_SCORE", duplicate=False,
        workers=1, fresh_decks_per_language_and_law=PER_CELL,
        versions=dict(python=sys.version.split()[0], numpy=np.__version__),
        budget=read(REL / "START.json")["caps_seconds"], k=k, alpha=ALPHA,
        geometry=geometry,
        statistic="Unweighted count across all 36 pairs, positions d+1 through d+K inclusive in 0-based "
                  "body coordinates; omit endpoints inside either of the 18 known copy windows. "
                  "Retain dependent pair cells without deduplicating. Offsets 1..30 and fork strata "
                  "are descriptive; complete post-fork candidate inventory allowed only on a pass.",
        selection="Among K=1..30 use smallest K maximizing pooled 1% L1249 flags in 10 development "
                  "decks per language. No weights, Eye values or fresh seeds used for the choice.",
        shifts=dict(seed=SHIFT_SEED, design=design_info(selected), support=list(range(-30, 0)) + list(range(1, 31)),
                    rule="On each pair, choose uniformly among allowed (moving member, cyclic signed shift) "
                         "combinations, independently across pairs. Rotate only the moving member's strict "
                         "post-fork tail, so no opening/fork cells enter. On the fixed member scan d+1..d+K. "
                         "Mask both original endpoints. Keep the first N eligible comparisons, N the "
                         "nominal pair exposure; discard a shift if it has fewer. Null counts use those "
                         "same 36 pair exposures and the unchanged within-message glyph sequences. "
                         "Finite Monte Carlo upper tail (1 + number of shifted counts >= aligned count)/10000.",
                    limitation="This is a conditional alignment reference, with independent pair shifts "
                               "despite shared messages. Matched free decks check resulting flag rates."),
        fresh=dict(seed_rule="Full unsigned SHA256('FORKDRIFT1847/fresh/<en|fi>/<0..9>/<purpose>'). "
                             "Purpose readers/key/trailer or text/0 through text/31. Use first text seed "
                             "whose exact 136-token source fragment hashes are all distinct from each other, "
                             "earlier receipts, development and earlier fresh cases.",
                   languages=LANGS, laws=LAWS, book_schedule="(index // 2) % 2 as in 1844 and 1845",
                   source="Shared source, non-adjacent 27-reader bank and reset seed across the five laws "
                          "within each language/index; independent draws across index. Exact 1842 projected "
                          "source/tree. Use archived 1844/1845 independent trailing labels at indices 2,3,6,7,9.",
                   widths="1774/1775 builders. L1249 archived even row constraint; W4/W6/W8 exact support "
                          "for nonzero letters and identity for letter 0; C0nd full free permutations. "
                          "For all laws condition every row on universal no-adjacent-equal glyphs.",
                   checks="Known-keys round-trip all 1,027 source glyphs, check emitted first-fork indices and "
                          "all 18 planted copy shapes, then verify the retained prefix again on trailer decks. "
                          "Exactly 100 fresh packets. No Eye score until the complete receipt is sealed.",
                   fragment_audit="Named 1840/1842/1844/1845 PILOTs and published seeds plus available, pinned "
                                  "1774 synthetic provenance. Compare exact 136-token hashes and report interval "
                                  "overlap. Book reuse is intentional. No unseen-source independence claim."),
        gate="In both languages L1249 and W4 need at least 8 of 10 flags; C0nd allows at most 1 of 10. "
             "W6 and W8 descriptive. A packet flags at shifted tail <= .01. No Eye score if any required "
             "fresh cell fails. If powered, exactly one Eye score; same .01 cutoff.",
        likelihood="For the exact Eye integer count, estimate the mass at that count per law by averaging "
                   "language-specific Jeffreys-smoothed binomial proportions (hits+0.5)/(10+1). Divide masses. "
                   "Intervals divide simultaneous 95% conservative mass bounds from 10 two-sided "
                   "Clopper–Pearson binomial intervals at alpha=.05/10, averaged across languages. "
                   "Report any unbounded endpoint and unsmoothed hits. No recovery or probability over keys.",
        candidates="If Eye passes, list every unmasked aligned equal-glyph cell after the forks, with a tag for "
                   "primary d+1..d+K or later descriptive cells. Give false-cell rates per law/language "
                   "for both intervals, excluding independent trailer labels from truth denominators. "
                   "Candidate equalities are retractable. No clause hardening or key fit.",
        inputs=framing_record["input_pins"] + framing_record["sources"],
        own_pins=[pin(p) for p in (*CODE, REL / "START.json", REL / "STAGE0.json", REL / "DEVELOPMENT.json")],
        writes=[str(REL), *CODE, "notes/FORKDRIFT_20261126.md", "notes/EYE_FACTS.md",
                "notes/pending/step1847_IDEAS_ROWS.md"])
    write("PROTOCOL.json", protocol)
    checkpoint("stage1_frozen", deadline, k=k, development_flags={lang: power[lang][k-1] for lang in LANGS})
    print(f"Frozen K={k}, development flags {[power[lang][k-1] for lang in LANGS]}")


def confirm(revision, *, eye=False):
    git("merge-base", "--is-ancestor", revision, "origin/main")
    pin(REL / "PROTOCOL.json", revision)
    protocol = read(REL / "PROTOCOL.json")
    for record in protocol["own_pins"]:
        assert pin(record["path"], revision) == record
    for record in protocol["inputs"]:
        if eye or record["path"] not in (CSV, MESSAGES):
            assert pin(record["path"]) == record
    return protocol


def note_pushed(revision):
    protocol = confirm(revision)
    rows = [__import__("json").loads(line) for line in (OUT / "CLOCK.jsonl").read_text().splitlines()]
    deadline = next(row["deadline_awake"] for row in rows if row["event"] == "stage1_start")
    checkpoint("stage1_pushed", deadline, revision=revision, k=protocol["k"])


def collapse_errors(records):
    summary = {key: sum(row[key] for row in records) for key in ("matches", "unlabelled", "wrong")}
    calibrated = summary["matches"] - summary["unlabelled"]
    summary["labelled"] = calibrated
    summary["false_rate"] = summary["wrong"] / calibrated if calibrated else None
    return summary


def pilot(revision):
    assert not (OUT / "PILOT.json").exists()
    deadline = stage(2)
    protocol = confirm(revision)
    geometry, k = protocol["geometry"], protocol["k"]
    panel = PracticePanel(geometry, read(REL / "DEVELOPMENT.json")["source_records"])
    design = ShiftDesign(geometry, k, SHIFT_SEED)
    assert design_info(design) == protocol["shifts"]["design"]
    records = []
    for lang, index in product(LANGS, range(PER_CELL)):
        source, readers, provenance = panel.prepared("fresh", lang, index, deadline)
        for law in LAWS:
            packet, meta = panel.packet(source, readers, provenance, law, deadline)
            trusted = [len(row) - bool(meta["frame_labels"]) for row in source]
            profile = aligned(packet, geometry, source, trusted_last=trusted)
            count = sum(profile["matches"][:k])
            score = design.score(packet, count, audit=True)
            primary = error_counts(profile["pairs"], k)
            assert primary["matches"] == count and primary["unlabelled"] == 0
            full = error_counts(profile["pairs"], 1027)
            late = {key: full[key] - primary[key] for key in full}
            records.append(dict(lang=lang, index=index, law=law, **meta, **score,
                                flags=score["tail"] <= ALPHA, profile=profile["matches"],
                                false_profile=profile["false_matches"],
                                unknown_profile=profile["unknown_matches"],
                                primary_errors=primary, later_errors=late))
    summary = {}
    for law in LAWS:
        summary[law] = {}
        for lang in LANGS:
            rows = [r for r in records if (r["law"], r["lang"]) == (law, lang)]
            assert len(rows) == PER_CELL
            summary[law][lang] = dict(
                flags=sum(r["flags"] for r in rows), match_counts=[r["count"] for r in rows],
                profile=[sum(col) for col in zip(*(r["profile"] for r in rows), strict=True)],
                null_mean=mean(r["null_mean"] for r in rows),
                primary_errors=collapse_errors([r["primary_errors"] for r in rows]),
                later_errors=collapse_errors([r["later_errors"] for r in rows]))
    pass_power = all(summary[law][lang]["flags"] >= 8 for law, lang in
                     product(("L1249", "W4"), LANGS)) and all(
                         summary["C0nd"][lang]["flags"] <= 1 for lang in LANGS)
    totals = dict(packets=len(records), round_trip_characters=sum(r["physical_round_trip"] for r in records),
                  synthetic_trailer_glyphs=sum(r["frame_labels"] for r in records),
                  independent_null_recounts=4*len(records))
    write("PILOT.json", dict(k=k, gate_passed=pass_power, disposition="EYE_ALLOWED" if pass_power else "STOP",
                             records=records, by_law_and_language=summary, **totals,
                             shift_design=protocol["shifts"]["design"],
                             old_provenance=panel.audit, fresh_source_records=panel.source_records,
                             no_exact_old_or_development_source_fragment_reuse=True,
                             eye_score_opened=False, freeze_revision=revision))
    checkpoint("stage2_complete", deadline, gate_passed=pass_power, **totals)
    print(f"K={k}, fresh flags {[(law, [summary[law][l]['flags'] for l in LANGS]) for law in LAWS]}")
    print("Eye gate", "PASS" if pass_power else "STOP")


def count_likelihood(fresh, count):
    masses = {}
    tail_prob = .05 / (2 * len(LANGS) * len(LAWS))
    for law in LAWS:
        strata = {}
        for lang in LANGS:
            values = fresh["by_law_and_language"][law][lang]["match_counts"]
            n = len(values)
            hits = values.count(count)
            lower = 0.0 if hits == 0 else float(beta.ppf(tail_prob, hits, n-hits+1))
            upper = 1.0 if hits == n else float(beta.ppf(1-tail_prob, hits+1, n-hits))
            strata[lang] = dict(hits=hits, n=n, less=sum(v < count for v in values),
                                greater=sum(v > count for v in values),
                                estimate=(hits+0.5)/(n+1), interval=[lower, upper])
        masses[law] = dict(strata=strata, estimate=mean(r["estimate"] for r in strata.values()),
                           interval=[mean(r["interval"][i] for r in strata.values()) for i in (0, 1)])
    ratios = {}
    for a, b in [*combinations(LAWS, 2), *((a, "L1249") for a in LAWS[1:])]:
        u, v = masses[a], masses[b]
        low_u, high_u = u["interval"]
        low_v, high_v = v["interval"]
        ratios[f"{a}/{b}"] = dict(estimate=u["estimate"]/v["estimate"],
                                  interval=[low_u/high_v, high_u/low_v if low_v else None])
    return dict(masses=masses, ratios=ratios, null_upper_endpoint_means_unbounded=True)


def eye(revision):
    assert not (OUT / "EYE.json").exists()
    deadline = stage(3)
    fresh = read(REL / "PILOT.json")
    assert fresh["gate_passed"] and fresh["freeze_revision"] == revision
    assert not (OUT / "fd1847_eye_started.json").exists()
    protocol = confirm(revision, eye=True)
    write("fd1847_eye_started.json", dict(freeze_revision=revision,
                                          power_receipt=pin(REL / "PILOT.json")))
    packet, geometry = framing()
    assert geometry == protocol["geometry"]
    k = protocol["k"]
    profile = aligned(packet, geometry, include_cells=True)
    design = ShiftDesign(geometry, k, SHIFT_SEED)
    assert design_info(design) == protocol["shifts"]["design"]
    score = design.score(packet, sum(profile["matches"][:k]), audit=True)
    passed = score["tail"] <= ALPHA
    names = [name[0].upper() + name[-1] for name in geometry["names"]]
    pair_rows, candidates, by_fork = [], [], {}
    for row in profile["pairs"]:
        d = row["depth"]
        pair = [names[i] for i in row["pair"]]
        pair_rows.append(dict(pair=pair, fork=d, eligible=sum(o <= k for o in row["opportunities"]),
                              count=sum(o <= k for o in row["match_offsets"])))
        fork = by_fork.setdefault(str(d), dict(matches=[0]*MAX_K, possible=[0]*MAX_K))
        for name, key in (("matches", "match_offsets"), ("possible", "opportunities")):
            for o in row[key]:
                if o <= MAX_K:
                    fork[name][o-1] += 1
        if passed:
            candidates.extend(dict(pair=pair, position=p, glyph=glyph, offset=o, in_primary=o <= k)
                              for p, glyph, o in row["cells"])
    assert sum(row["eligible"] for row in pair_rows) == design.opportunities
    assert sum(row["count"] for row in pair_rows) == score["count"]
    score.update(eligible=design.opportunities, excess=score["count"]-score["null_mean"],
                 smallest_detectable_excess=score["critical_count"]-score["null_mean"],
                 additional_matches_needed=max(0, score["critical_count"]-score["count"]))
    write("EYE.json", dict(k=k, decision="PASS" if passed else "MISS", **score, counts_by_pair=pair_rows,
                           matches_by_offset=profile["matches"], eligible_by_offset=profile["possible"],
                           matches_by_fork=by_fork, width=count_likelihood(fresh, score["count"]),
                           primary_candidate_count=sum(r["in_primary"] for r in candidates),
                           total_candidate_count=len(candidates), candidate_cells=candidates,
                           readable_eye_text=False, key_fit=False, freeze_revision=revision))
    checkpoint("stage3_complete", deadline, score=score["count"], tail=score["tail"], passed=passed)
    print(dict(k=k, passed=passed, count=score["count"], tail=score["tail"], candidates=len(candidates)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "pushed", "pilot", "eye"))
    parser.add_argument("revision", nargs="?")
    args = parser.parse_args()
    if args.stage == "freeze":
        freeze()
    else:
        if not args.revision:
            parser.error("a pushed freeze revision is required")
        {"pushed": note_pushed, "pilot": pilot, "eye": eye}[args.stage](args.revision)

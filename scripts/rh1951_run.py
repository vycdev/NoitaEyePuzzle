"""Freeze and grade the corrected Noita return-tie practice gate."""

from collections import Counter, defaultdict
from hashlib import sha256
import json
import subprocess
import sys

import rt1948_run as old
from ft1578_runtime import free_disk, pin, read, verify, write
from rh1951_intake import frozen_rule
from rh1951_runtime import HISTORY, ROOT, WORK, begin, checkpoint, git, receipt, remaining, setup
from rh1951_sources import FreshSources


N = 48
BOOTSTRAPS = 10_000
BOOTSTRAP_SEED = old.seed1944("rh1951/cluster-bootstrap")
SHUFFLE_SEED = old.seed1944("rh1951/scripture-shuffle")
CAP_LAWS = ("L1249", "W4", "Separator16", "Separator32")
PRECISION, LOWER, COVERAGE, CONTROL_CAP, MIN_CONTROL = .99, .97, .05, .01, 20


def specs(books):
    rows = []
    for recipe in old.RECIPES:
        for index in range(N):
            book_index = index % 4
            book = books[recipe][book_index]
            label = f"rh1951/holdout/{recipe}/{index:03d}"
            rows.append(dict(label=label, recipe=recipe, index=index, book=str(book["id"]),
                             language=book["language"][:2].upper(),
                             q_eighths=None if recipe == "1944-P" else
                             old.QS[(index // 4 + book_index) % len(old.QS)],
                             source_seed=old.seed1944(f"text/{label}"),
                             bank_seed=old.seed1944(f"bank/{label}"),
                             replacement_seed=old.seed1944(f"replacement/{label}"),
                             move_seeds={law: old.seed1944(f"moves/{label}/{law}") for law in old.LAWS}))
    return rows


def seeds(rows):
    return [value for row in rows
            for value in (row["source_seed"], row["bank_seed"], row["replacement_seed"],
                          *row["move_seeds"].values())]


def freeze():
    assert read(receipt("STAGE0"))["status"] == "PASS"
    sources = read(receipt("SOURCES"))
    assert sources["status"] == "AUDITED"
    assert not receipt("PROTOCOL").exists()
    _, digest = frozen_rule()
    fresh = specs(sources["books"])
    archived = read(HISTORY / "rt1948_SEEDS.json")
    intake = read(HISTORY / "rt1948_INTAKE_SEEDS.json")["specs"]
    old_seeds = set(seeds(archived["development"] + archived["holdout"] + intake))
    new_seeds = seeds(fresh) + [BOOTSTRAP_SEED, SHUFFLE_SEED]
    assert not (set(new_seeds) & old_seeds)
    assert len(set(new_seeds)) == len(new_seeds)
    write(receipt("SEEDS"), dict(holdout=fresh, bootstrap=BOOTSTRAP_SEED,
                                 shuffle=SHUFFLE_SEED, unique_new_seeds=len(new_seeds),
                                 compared_1948_seeds=len(old_seeds)))
    legacy = read(HISTORY / "rt1948_PROTOCOL.json")
    fields = ("recipes", "related_pairs", "replacement_pairs", "replacement", "relation",
              "template_rates_eighths", "coordinate_system", "filters")
    scripts = ["runtime", "intake", "sources", "run", "eye", "downstream", "scripture"]
    protocol = dict(
        correction="Gate corrected after 1948. That frozen holdout failed its 1% acceptance cap. "
                   "All 15 Shared2-875 replacement accepts were true letter ties.",
        rule=digest, rule_predicate=[["return_length", ">=", 5]], configurations=list(old.LAWS),
        inherited={key: legacy[key] for key in fields},
        cohorts="96 independent decks per law. Twelve decks per book within each recipe. Share the "
                "source and reader-bank draw across configurations, as in 1948. Use eight fresh books.",
        counts="Keep all post-fork equal cells. Count true and false accepted cells by deck and arm.",
        gate=dict(precision=PRECISION, wilson_two_sided_95_lower=LOWER,
                  deck_bootstrap_two_sided_95_lower=LOWER, coverage=COVERAGE,
                  false_fraction_max=CONTROL_CAP, fewer_than=MIN_CONTROL, small_arm_false_max=0,
                  legacy_cap=CONTROL_CAP, legacy_cap_decides_for=CAP_LAWS,
                  denominator_coverage="all related post-fork equal cells",
                  denominator_false_fraction="accepted control cells per arm",
                  denominator_legacy="all post-fork equal cells per control arm",
                  empty_control="Pass the zero-false clause and report 0/0. An undefined legacy "
                                "acceptance fails where the old cap decides."),
        bootstrap=dict(replicates=BOOTSTRAPS, seed=BOOTSTRAP_SEED,
                       method="Resample whole decks with replacement within each of the eight recipe×book "
                              "strata, keeping 12 decks per stratum. Use the same index schedule across "
                              "laws. Take the 2.5th percentile (linear) of total correct / total accepted. "
                              "Use zero for a replicate with no related accept."),
        eye=dict(authorization="One deterministic read/application only if all six practice laws pass.",
                 ciphertext_path="data/derived/trigrams.csv", pair_groups="1948 related and unrelated",
                 shifts=[*range(-6, 0), *range(1, 7)], shifted_anchor="Require both clocks beyond the aligned "
                 "fork. Treat a leading shifted equal run as an opening until its first disagreement.",
                 contradictions="Test sorted edges cumulatively against hard forks, revised supply, "
                 "the 1933 trim, their union and revised supply with soft ties. Withhold new fork "
                 "contradictions and failures of the frozen 1886 chart on a chart-consistent baseline. "
                 "Report contradictions already present in any baseline.",
                 no_recovery_gate_credit=True),
        crib="Reuse the frozen 1891 curves and ordering. Verify the hard baseline, then add released "
             "edges in a conditional projection. Report a second projection with the 148 revised window "
             "edges if that union is consistent.",
        scripture=dict(shuffles=1000, seed=SHUFFLE_SEED,
                       matched_null="Sample distinct valid aligned post-fork clocks uniformly without "
                       "replacement within each released pair, preserving exactly its edge count.",
                       scope="Use the pinned candidates explicitly carried in the 1875/1877 outputs. "
                       "Report a rank-sample comparison separately if the reproducible 1875 arrays exist. "
                       "Partial texts remain unresolved at a tie when either endpoint is absent.",
                       practice="Use each planted deck's own accepted related edges and report whether "
                       "the complete known text survives all. Count empty sets separately."),
        intake=pin(receipt("STAGE0")), sources=pin(receipt("SOURCES")), seeds=pin(receipt("SEEDS")),
        archived_holdout=pin(HISTORY / "rt1948_STAGE1.json"),
        scripts=[pin(ROOT / f"scripts/rh1951_{name}.py") for name in scripts])
    write(receipt("PROTOCOL"), protocol)
    write(receipt("PROTOCOL_SHA256"), pin(receipt("PROTOCOL")))
    checkpoint("STAGE1_FREEZE", "FROZEN_BEFORE_DRAW", protocol=pin(receipt("PROTOCOL")), eye_glyph_reads=0)


def published():
    digest = read(receipt("PROTOCOL_SHA256"))
    verify(digest)
    protocol = read(receipt("PROTOCOL"))
    revision = git("rev-parse", "origin/main").decode().strip()
    pins = (digest, protocol["seeds"], protocol["sources"], protocol["intake"], *protocol["scripts"])
    for spec in pins:
        verify(spec)
        old.assert_pin(spec, git("show", f"{revision}:{spec['path']}"))
    digest_path = receipt("PROTOCOL_SHA256")
    assert git("show", f"{revision}:{digest_path.relative_to(ROOT)}") == digest_path.read_bytes()
    return protocol, revision


def deck_counts(sources, spec, rule):
    joined = {}
    text = sources.draw(spec)
    replacement = sources.replacement(spec, text)
    for law in old.LAWS:
        remaining()
        key = old.practice_key(law, spec["bank_seed"], spec["move_seeds"][law])
        counts = {kind: [0, 0, 0] for kind in old.KINDS}
        false_related = []
        for is_replacement, plaintext in enumerate((text, replacement)):
            ciphertext = old.roundtrip(plaintext, key)
            assert old.prefix_lengths(ciphertext) == sources.pairs
            for kind, cell, agrees in old.groups_for(sources, plaintext, ciphertext, is_replacement):
                counts[kind][0] += 1
                if old.matches(cell.context, rule):
                    counts[kind][1 if agrees else 2] += 1
                    if kind == "related" and not agrees:
                        false_related.append([*cell.pair, cell.clock])
        joined[law] = {"counts": counts, "false_related": false_related}
    text_hash = old.digest(text)
    return dict(label=spec["label"], recipe=spec["recipe"], book=spec["book"],
                text_sha256=text_hash, replacement_sha256=old.digest(replacement), laws=joined)


def shard(index):
    inputs = read(receipt("SOURCES"))["books"]
    source = FreshSources(inputs)
    rows = read(receipt("SEEDS"))["holdout"]
    assert rows == specs(inputs)
    rule = read(receipt("PROTOCOL"))["rule_predicate"]
    return [deck_counts(source, spec, rule) for spec in rows[index::2]]


def bootstrap(rows, strata):
    import numpy as np

    rng = np.random.default_rng(BOOTSTRAP_SEED)
    draws = np.concatenate([rng.choice(group, size=(BOOTSTRAPS, len(group)), replace=True)
                            for group in strata], axis=1)
    values = np.asarray(rows, dtype=np.int64)[draws].sum(axis=1)
    accepted = values[:, 1] + values[:, 2]
    precision = np.divide(values[:, 1], accepted, out=np.zeros(BOOTSTRAPS), where=accepted > 0)
    return float(np.quantile(precision, .025, method="linear"))


def summarize(rows):
    archived = read(HISTORY / "rt1948_STAGE1.json")["scores"]
    strata = defaultdict(list)
    for index, row in enumerate(rows):
        strata[row["recipe"], row["book"]].append(index)
    assert sorted(map(len, strata.values())) == [12] * 8
    scores, failures = {}, {}
    for law in old.LAWS:
        failed, report = [], {}
        for kind in old.KINDS:
            counts = [row["laws"][law]["counts"][kind] for row in rows]
            equal, true, false = map(sum, zip(*counts, strict=True))
            accepted = true + false
            acceptance = accepted / equal if equal else None
            record = dict(equal_cells=equal, accepted=accepted, accepted_true=true,
                          accepted_false=false, acceptance=acceptance,
                          accepted_decks=sum(t + f > 0 for _, t, f in counts),
                          false_decks=sum(f > 0 for _, _, f in counts))
            if kind == "related":
                record.update(precision=true / accepted if accepted else 0,
                              wilson95_lower=old.lower_wilson(true, accepted),
                              cluster95_lower=bootstrap(counts, strata.values()), coverage=acceptance)
                for metric, limit in (("precision", PRECISION), ("wilson95_lower", LOWER),
                                      ("cluster95_lower", LOWER), ("coverage", COVERAGE)):
                    if (record[metric] or 0) < limit:
                        failed.append(metric)
            else:
                rate = false / accepted if accepted else None
                false_ok = false == 0 if accepted < MIN_CONTROL else rate <= CONTROL_CAP
                old_ok = acceptance is not None and acceptance <= CONTROL_CAP
                record.update(false_rate=rate, false_gate_pass=false_ok, legacy_cap_pass=old_ok,
                              legacy_cap_decisive=law in CAP_LAWS,
                              historical_1948_accepted=archived[law][kind]["accepted"],
                              historical_1948_equal=archived[law][kind]["equal_cells"],
                              historical_1948_acceptance=archived[law][kind]["acceptance"])
                if not false_ok:
                    failed.append(kind + ":false_ties")
                if law in CAP_LAWS and not old_ok:
                    failed.append(kind + ":legacy_acceptance")
            report[kind] = record
        scores[law] = report
        if failed:
            failures[law] = failed
    return scores, failures


def holdout():
    begin("STAGE2")
    assert not receipt("STAGE2").exists() and not receipt("DRAW_START").exists()
    _, revision = published()
    checkpoint("STAGE1", "PUSH_VERIFIED", origin_revision=revision, protocol=pin(receipt("PROTOCOL")))
    checkpoint("DRAW_START", "RUNNING", protocol_origin_revision=revision, eye_glyph_reads=0)
    free = free_disk()
    path = WORK / "rh1951_shard1.json"
    with subprocess.Popen([sys.executable, "-B", __file__, "shard"], cwd=ROOT) as child:
        try:
            first = shard(0)
            assert child.wait(timeout=remaining()) == 0
        finally:
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait()
    second = read(path)
    rows = [row for couple in zip(first, second, strict=True) for row in couple]
    assert len(rows) == 96 == len({row["text_sha256"] for row in rows})
    assert len(rows) == len({row["replacement_sha256"] for row in rows})
    assert [row["label"] for row in rows] == [spec["label"] for spec in read(receipt("SEEDS"))["holdout"]]
    # Keep one compact, independently regradable record per deck and law.
    receipt("DECKS").write_text(json.dumps(rows, separators=(",", ":")) + "\n")
    scores, failures = summarize(rows)
    checkpoint("STAGE2", "GATE_FAILED" if failures else "PASS", scores=scores, gate_failures=failures,
               decks=pin(receipt("DECKS")), workers=2, free_bytes_before_worker=free,
               eye_glyph_reads=0, gate_label="gate corrected after 1948")
    if failures:
        write(receipt("TIES"), dict(status="SEALED_AFTER_FAILED_GATE", accepted=[], released=[]))
        checkpoint("STOP", "GATE_FAILED", gate_failures=failures, eye_glyph_reads=0,
                   crib_translation="sealed", scripture_candidates_screened=0,
                   no_readable_plaintext=True)


if __name__ == "__main__":
    setup()
    action = sys.argv[1]
    if action == "shard":
        write(WORK / "rh1951_shard1.json", shard(1))
    else:
        {"freeze": freeze, "holdout": holdout}[action]()

"""Stage, freeze, and run the Noita return-gap comparison."""

from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha1
import json
from pathlib import Path
from random import Random
from shutil import disk_usage
from subprocess import check_output
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time

import numpy as np

from rg1970_measure import (FORMS, GAPS, MAX_GAP, auc, candidates, counts, exposures,
                           mask, n1_template, reference, residuals, score, truth_ranking)
from rg1970_practice import (ARMS, CORPUS_RECEIPT, EYE, EYE_PIN, FRAME, INDEPENDENT, LAWS,
                            N, PLANTS, ROOT, WINDOWS, Practice, parse, prefix_lengths, seed, sha)

OUT = Path("results/returngeom_1970_20261128")
FACT144 = "results/softties_1933_20261127/EYE.json"
OLD_WINDOWS = "results/overlap_1251_20261110/WINDOWS.json"
EXTRA_TIES = "results/extraties_1246_20261110/OVERLAP_REPLAY1246.json"
EDIT_CELLS = "results/editcells_1267_20261110/HANDOFF.json"
CODE = tuple(f"scripts/rg1970_{part}.py" for part in ("run", "practice", "measure"))
DEPENDENCIES = tuple(f"scripts/{name}.py" for name in (
    "mk1961_practice", "nc1957_run", "nc1957_model", "nc1957_decks", "nc1957_geometry",
    "cz1759_model", "cz1760_packets", "el1774_model", "ra1941_model", "fm1577_common",
    "nj1775_model", "eg1279_generator", "cr1413_common"))
PINNED = (*CODE, *DEPENDENCIES, FRAME, WINDOWS, FACT144, CORPUS_RECEIPT, EYE_PIN,
          OLD_WINDOWS, EXTRA_TIES, EDIT_CELLS)
DEV_N = 40
FRESH_N = 80
CAL_N = 80
HANDOFF_N = 5


def read(path):
    return json.loads((ROOT / path).read_text())


def receipt(name):
    return read(OUT / f"{name}.json")


def save(name, **fields):
    path = ROOT / OUT / f"{name}.json"
    assert not path.exists(), path
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(fields, indent=2, sort_keys=True, allow_nan=False) + "\n")
    tmp.replace(path)


def elapsed():
    return clock_gettime(CLOCK_UPTIME_RAW) - receipt("START")["start_awake"]


def tick():
    if elapsed() >= 9000:
        raise TimeoutError("9,000-second awake cap reached")


def checkpoint(name, **fields):
    save(name, time_utc=datetime.now(timezone.utc).isoformat(), awake_seconds=elapsed(),
         cpu_seconds=process_time(), **fields)
    print(name, fields.get("status"), flush=True)


def begin(stage):
    tick()
    free = disk_usage(ROOT).free
    assert free >= 6 * 2**30
    checkpoint(stage + "_START", status="START", free_bytes=free, eye_input_reads=0)


def git(*args):
    return check_output(["git", *args], cwd=ROOT, timeout=45).decode().strip()


def committed(name):
    path = OUT / f"{name}.json"
    assert git("rev-parse", f"HEAD:{path}") == git("hash-object", str(path))


def assert_exact_rename(cipher, index, e, gap, form, template, random_seed):
    labels = Random(random_seed).sample(range(N), N)
    renamed = [[labels[g] for g in body] for body in cipher]
    before, after = counts(cipher, index), counts(renamed, index)
    np.testing.assert_array_equal(before, after)
    assert score(residuals(before, e, gap, form, template)) == score(
        residuals(after, e, gap, form, template))


def verify_count(cipher, practice, index, gap):
    a, b = reference(cipher, practice.frame, gap)
    np.testing.assert_array_equal(counts(cipher, index)[:, :gap], a)
    np.testing.assert_array_equal(exposures(index)[:, :gap], b)


def stage0():
    begin("STAGE0")
    practice = Practice()
    archived = read(FACT144)["eye"]["windows"]
    assert list(map(tuple, archived)) == list(practice.frame.windows)
    old = read(OLD_WINDOWS)
    s3 = [tuple(row[k] for k in ("i", "s", "j", "t", "n"))
          for row in old["windows"][:18]]
    assert sorted(s3) == list(practice.frame.windows)
    assert set(map(tuple, read(EXTRA_TIES)["original_windows"])) <= set(s3)
    assert read(EDIT_CELLS)["rows"][0]["full_counts"]["distinct_asserted_pairs"] == 365
    index = mask(practice.frame)
    e = exposures(index)
    assert e.min() > 0
    replay = {}
    for case, arm in enumerate(ARMS):
        tick()
        lang = ("en", "fi")[case % 2]
        source_seed, key_seed = seed(f"intake/{lang}/source"), seed(f"intake/{arm}")
        text = practice.prose(lang, source_seed)
        cipher, keys = practice.packet(arm, text, key_seed, replay=True)
        verify_count(cipher, practice, index, MAX_GAP)
        assert_exact_rename(cipher, index, e, MAX_GAP, "rate", None, seed(f"rename/intake/{arm}"))
        replay[arm] = dict(language=lang, source_seed=source_seed, key_seed=key_seed,
                           body_cells=sum(map(len, cipher)), distinct_keys=len(keys),
                           round_trip=bool(keys), generator_reference=not keys,
                           second_counter_exact=True, renamed_score_exact=True)
    checkpoint("STAGE0", status="PASS", eye_input_reads=0,
               prior_public_information={
                   "used": "Exact nine lengths, 36 opening depths, 18 untrimmed copy coordinates, "
                           "previous published pooled returns and no adjacent doubles",
                   "unexamined": "Mean cross-body correlation of exposure-adjusted, masked "
                                 "within-body return-gap rates against matched independent keys",
                   "novelty_search": {
                       "files": ["notes/IDEAS.md", "data/research-map.json", "notes/EYE_FACTS.md",
                                 "results/retspec_1248_20261110/HISTORY.md"],
                       "nearby_steps": [106, 730, 735, 873, 886, 1048, 1248, 1319, 1323, 1328],
                       "result": "No exact prior in the checked ledgers. Earlier spectra or "
                                 "spacing tests use pooled gaps, and cross-body return onset "
                                 "compares aligned glyph labels."},
                   "archive_note": "Fact 106 covers digit neighbours. Exact opening coordinates "
                                   "come from the step 1761/1961 framing receipts. The 18 "
                                   "untrimmed coordinates match fact 144 and step 1267 uses the "
                                   "historical S3 constraints on those candidate windows."},
               known_key_controls=replay, expected_shape=practice.frame.lengths,
               sources=practice.source_pins)


def cases(phase, n, arms):
    rows = []
    for i in range(n):
        lang = ("en", "fi")[i % 2]
        rows.append(dict(language=lang, source_seed=seed(f"{phase}/source/{i}"),
                         key_seeds={arm: seed(f"{phase}/key/{arm}/{i}") for arm in arms}))
    return rows


def collect(practice, rows, index, arms, diagnostic_index=None):
    hit_arrays = {arm: [] for arm in arms}
    diagnostic = {arm: [] for arm in arms}
    for item in rows:
        tick()
        text = practice.prose(item["language"], item["source_seed"])
        for arm in arms:
            cipher, _ = practice.packet(arm, text, item["key_seeds"][arm])
            hit_arrays[arm].append(counts(cipher, index))
            if diagnostic_index is not None:
                diagnostic[arm].append(counts(cipher, diagnostic_index))
    return hit_arrays, diagnostic


def quantile(values, percent):
    return float(np.quantile(values, percent, method="inverted_cdf"))


def exceed(scores, cutoff):
    n = len(scores)
    hits = sum(s > cutoff for s in scores)
    return dict(flagged=hits, n=n, rate=hits / n)


def pool(scores):
    return [s for arm in INDEPENDENT for s in scores[arm]]


def compare(scores):
    mixed = pool(scores)
    return {law: {baseline: auc(scores[plant], null)
                  for baseline, null in (("N1_pooled", mixed),
                                         ("N1_matched", scores[independent]), ("N2", scores["N2"]))}
            for law, plant, independent in zip(LAWS, PLANTS, INDEPENDENT, strict=True)}


def stage1():
    assert receipt("STAGE0")["status"] == "PASS"
    begin("STAGE1")
    practice = Practice()
    index = mask(practice.frame)
    e = exposures(index)
    dev_cases = cases("development", DEV_N, ARMS)
    diagnostic_index = mask(practice.frame, diagnostic=True)
    dev, diagnostic = collect(practice, dev_cases, index, ARMS, diagnostic_index)
    n1_stack = np.asarray([dev[arm] for arm in INDEPENDENT])
    template = n1_template(np.concatenate(n1_stack), e)
    diagnostic_template = n1_template(
        np.concatenate([diagnostic[arm] for arm in INDEPENDENT]), exposures(diagnostic_index))
    loo = [n1_template(np.delete(n1_stack, i, axis=1).reshape(-1, *e.shape), e)
           for i in range(DEV_N)]

    options = []
    all_dev_scores = {}
    for gap in GAPS:
        for form in FORMS:
            scores = {arm: [score(residuals(hits, e, gap, form, leftout))
                            for hits, leftout in zip(values, loo, strict=True)]
                      for arm, values in dev.items()}
            cutoff = quantile(pool(scores), .95)
            rate_n2 = exceed(scores["N2"], cutoff)
            options.append(dict(G=gap, form=form, auc=compare(scores),
                                development_N1_q95=cutoff, N2_flags=rate_n2))
            all_dev_scores[(gap, form)] = scores
    best = max(options, key=lambda r: (r["N2_flags"]["rate"] <= .10,
                                       r["auc"]["Separator16"]["N1_pooled"],
                                       r["auc"]["Separator16"]["N1_matched"]))
    gap, form = best["G"], best["form"]

    cutoff_cases = cases("cutoff", CAL_N, INDEPENDENT)
    calibration, _ = collect(practice, cutoff_cases, index, INDEPENDENT)
    calibration_scores = score_collection(calibration, e, gap, form, template)
    cutoff = quantile(pool(calibration_scores), .95)
    for arm in ARMS:
        item = dev_cases[0]
        text = practice.prose(item["language"], item["source_seed"])
        cipher, _ = practice.packet(arm, text, item["key_seeds"][arm])
        assert_exact_rename(cipher, index, e, gap, form, template, seed(f"rename/frozen/{arm}"))

    checkpoint("STAGE1", status="PASS", development_options=options,
               chosen_scores=all_dev_scores[(gap, form)], chosen=dict(G=gap, form=form),
               cutoff_reference_scores=calibration_scores, N1_q95=cutoff,
               glyph_renaming_checks=len(ARMS), eye_input_reads=0)
    freeze = read(EYE_PIN)["eye"]
    assert freeze["path"] == EYE
    assert git("rev-parse", f"{freeze['prior_commit']}:{EYE}") == freeze["frozen_blob"]
    save("RULE", status="FROZEN_BEFORE_STAGE2", G=gap, form=form,
         eye_pin=freeze, dependencies={path: sha(path) for path in PINNED},
         frame=dict(lengths=practice.frame.lengths, forks=practice.frame.forks,
                    opening_tree=practice.tree, copy_windows=practice.frame.windows),
         sources=practice.source_pins,
         mask="Before counting within-body pairs, keep every shared opening cell only in its "
              "lowest-index body. Exclude any pair with a discarded endpoint, both endpoints "
              "inside the shared opening, or both endpoints inside the same copy-window span. "
              "Use identical zero-based coordinates for all sheets and the Eye. Count all "
              "eligible opportunities, and every equal-glyph pair, including nonconsecutive "
              "returns. Retain lag 1 in audits and omit it from T.",
         statistic="Arithmetic mean of 36 Pearson correlations, one for each body pair. "
                   "Compute hit count / eligible opportunities per gap, optionally subtract "
                   "the fixed equal-law N1 development mean rate and/or multiply each "
                   "value by sqrt(exposure) when named weighted. Center each row across "
                   "lag 2..G. Constant rows have zero correlation.",
         selection="40 development sheets per arm on paired sources, each centered option uses "
                   "the N1 development template leaving out the matched source index. "
                   "Prefer options with <=10% N2 flags at dev pooled-N1 q95, then maximize "
                   "Separator16-vs-pooled-N1 AUC, then same-law AUC, then first in "
                   "the committed menu order.",
         n1_development_template=template.tolist(),
         diagnostic_n1_template=diagnostic_template.tolist(),
         N1_q95=cutoff,
         arm_definitions={
            "source": "Step 1961 frame and bank, with step 1759/1761 tree-source prose "
                      "projection, middle halves of public PG1400 and PG11940, and literal "
                      "copies tied by published coordinates. No ciphertext-based rejection.",
            "Separator16": "Random 27-site non-adjacent reader bank; one 16-site derangement "
                           "on space only. Emit, advance, apply the optional move.",
            "W4": "Random 27-site non-adjacent bank; rank zero identity, each other rank "
                  "exact four-site random derangement, as in the step 1262 move prior.",
            "L1249": "Random 27-site non-adjacent bank; rank zero identity, other rows drawn "
                     "uniformly from identity, three-cycles and two disjoint swaps, "
                     "as in the step 1262 move prior.",
            "key_conditioning": "Reject bad update rows until every reader pair prohibits "
                                "adjacent equal glyphs. Reset order independently uniform per key.",
            "shared": "One key and reset for the nine bodies.",
            "N1": "Nine independent keys from the corresponding shared law. Pooled N1 gives "
                  "the three laws equal weight. Ages and masks remain identical.",
            "N2": "Independent uniform start per body and uniform choice other than previous "
                  "glyph at every step. This implements the requested direct no-doubles "
                  "sequence; step 1248 C0nd used a shared random action-table law."},
         quantiles="Nearest rank, ceil(n*p). The fixed N1 cutoff uses a separate pre-freeze "
                   "calibration sample and strict exceedance. Eye placement uses "
                   "100*(strictly lower + 0.5*equal)/n on fresh evaluation scores.",
         gate="Fresh Separator16 vs equal-law pooled N1 AUC >= .85, plus pooled N1 and N2 "
              "strict cutoff exceedance <= .10. Report same-law and N2 AUCs and per-law N1 "
              "false alarms as scope checks. AUC uses half credit for ties.",
         eye_rule="Strictly above calibration N1 q95 yields EXPLORATORY. Otherwise, at or "
                  "below fresh N1 median and strictly below fresh Separator16 q05 yields "
                  "LACKS_SIGNAL under the sampled prior. Other scores are UNRESOLVED.",
         handoff="Use gaps with positive residual in at least 5 of 9 bodies. Order by "
                 "support descending, mean residual descending, gap ascending. Five fresh "
                 "Separator16 sheets compare ranking AUC with chance .5, against the top "
                 "quartile of ordered reader-pair multiplicities and separately against "
                 "the top quartile of source endpoint compatible rates. Include ties at "
                 "the top-quartile boundary.",
         prespecified_failure_diagnostic="If underpowered, compare fresh same-form primary "
                                        "AUC against dropping only the copy-window mask; "
                                        "fixed development template uses the same alternative mask.",
         counts=dict(development=DEV_N, fresh_per_arm=FRESH_N,
                     cutoff_per_N1_law=CAL_N, handoff_validation=HANDOFF_N),
         seeds=dict(development=dev_cases, cutoff=cutoff_cases,
                    fresh=cases("fresh", FRESH_N, ARMS),
                    handoff=cases("handoff", HANDOFF_N, (PLANTS[0],)),
                    eye_renaming=seed("rename/eye")))


def verify_rule():
    committed("RULE")
    rule = receipt("RULE")
    for path, digest in rule["dependencies"].items():
        assert sha(path) == digest, path
    return rule


def score_collection(hit_arrays, e, gap, form, template):
    return {arm: [score(residuals(hits, e, gap, form, template)) for hits in cases]
            for arm, cases in hit_arrays.items()}


def stage2():
    rule = verify_rule()
    begin("STAGE2")
    practice = Practice()
    index = mask(practice.frame)
    diagnostic_index = mask(practice.frame, diagnostic=True)
    e, e_diagnostic = exposures(index), exposures(diagnostic_index)
    fresh = rule["seeds"]["fresh"]
    split = len(fresh) // 2
    with ThreadPoolExecutor(max_workers=1) as pool_worker:
        second = pool_worker.submit(collect, practice, fresh[split:], index, ARMS, diagnostic_index)
        first_hits, first_diag = collect(practice, fresh[:split], index, ARMS, diagnostic_index)
        second_hits, second_diag = second.result()
    gap, form = rule["G"], rule["form"]
    scores = score_collection({a: first_hits[a] + second_hits[a] for a in ARMS}, e,
                              gap, form, rule["n1_development_template"])
    cutoff = rule["N1_q95"]
    test_auc = compare(scores)
    false_alarm = {arm: exceed(scores[arm], cutoff) for arm in (*INDEPENDENT, "N2")}
    false_alarm["N1_pooled"] = exceed(pool(scores), cutoff)
    passed = (test_auc["Separator16"]["N1_pooled"] >= .85 and
              all(false_alarm[arm]["rate"] <= .10 for arm in ("N1_pooled", "N2")))
    diagnostics = {}
    if not passed:
        unmasked = score_collection({a: first_diag[a] + second_diag[a] for a in ARMS},
                                    e_diagnostic, gap, form, rule["diagnostic_n1_template"])
        diagnostics = dict(opening_only_auc=compare(unmasked),
                           primary_exposures=e[:, :gap].sum(axis=1).tolist(),
                           opening_only_exposures=e_diagnostic[:, :gap].sum(axis=1).tolist())
    distributions = {arm: dict(n=len(values), min=min(values), q05=quantile(values, .05),
                               median=quantile(values, .50), q95=quantile(values, .95),
                               max=max(values))
                     for arm, values in {**scores, "N1_pooled": pool(scores)}.items()}
    checkpoint("STAGE2", status="PASS" if passed else "POWER_STOP", eye_input_reads=0,
               rule_sha256=sha(OUT / "RULE.json"), auc=test_auc, false_alarm=false_alarm,
               n2_vs_n1_auc=auc(scores["N2"], pool(scores)),
               shared_flag_rates={arm: exceed(scores[arm], cutoff) for arm in PLANTS},
               N1_q95=cutoff, scores=scores, distributions=distributions, diagnostics=diagnostics,
               total_workers=2)


def percentile(value, values):
    return 100 * sum((s < value) + .5 * (s == value) for s in values) / len(values)


def validate_handoff(practice, rule, index, e):
    checks = []
    gap, form = rule["G"], rule["form"]
    for case in rule["seeds"]["handoff"]:
        tick()
        text = practice.prose(case["language"], case["source_seed"])
        cipher, keys = practice.packet(PLANTS[0], text, case["key_seeds"][PLANTS[0]], replay=True)
        res = residuals(counts(cipher, index), e, gap, form, rule["n1_development_template"])
        checks.append(dict(language=case["language"],
                           **truth_ranking(text, keys[0][2], index, gap, res)))
    metrics = ("bank_multiplicity_auc", "eligible_plaintext_auc")
    return dict(cases=checks, above_chance={m: sum(r[m] is not None and r[m] > .5
                                                 for r in checks) for m in metrics},
                mean_auc={m: float(np.mean([r[m] for r in checks if r[m] is not None]))
                          if any(r[m] is not None for r in checks) else None for m in metrics})


def stage3():
    rule = verify_rule()
    committed("STAGE2")
    pilot = receipt("STAGE2")
    assert pilot["status"] == "PASS"
    assert pilot["rule_sha256"] == sha(OUT / "RULE.json")
    begin("STAGE3")
    practice = Practice()
    index = mask(practice.frame)
    e = exposures(index)
    gap, form = rule["G"], rule["form"]
    template = rule["n1_development_template"]
    assert not (ROOT / OUT / "STAGE3.json").exists()
    checkpoint("EYE_ACCESS", status="ONE_FROZEN_READ", path=EYE, source=rule["eye_pin"],
               rule_sha256=pilot["rule_sha256"], pilot_sha256=sha(OUT / "STAGE2.json"))
    payload = (ROOT / EYE).read_bytes()
    assert sha1(f"blob {len(payload)}\0".encode() + payload).hexdigest() == rule["eye_pin"]["frozen_blob"]
    cipher = parse(payload, practice.frame)
    assert prefix_lengths(cipher) == practice.forks
    assert all(a != b for row in cipher for a, b in zip(row, row[1:]))
    hits = counts(cipher, index)
    verify_count(cipher, practice, index, gap)
    labels = Random(rule["seeds"]["eye_renaming"]).sample(range(N), N)
    np.testing.assert_array_equal(hits, counts([[labels[g] for g in body] for body in cipher], index))
    res = residuals(hits, e, gap, form, template)
    value = score(res)
    comparisons = {**pilot["scores"], "N1_pooled": pool(pilot["scores"])}
    dist = pilot["distributions"]
    verdict, handoff_size = "UNRESOLVED", 0
    if value > rule["N1_q95"]:
        verdict = "EXPLORATORY"
        handoff = candidates(res, True)
        handoff_size = len(handoff)
        save("SITEDIFF_HANDOFF", candidates=handoff, validation=validate_handoff(practice, rule, index, e),
             notes="The advance and letter identities are unknown. Gaps are candidate differences "
                   "in advance units modulo 83. An intervening move can create a return at an "
                   "unrelated gap. Candidates may be used as soft preferences.",
             body_order=["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"],
             support_indices="Zero-based body indices", rule_sha256=pilot["rule_sha256"])
    elif value <= dist["N1_pooled"]["median"] and value < dist[PLANTS[0]]["q05"]:
        verdict = "LACKS_SIGNAL"
    checkpoint("STAGE3", status=verdict, T=value, eye_input_reads=1,
               score_evaluations=1, independent_counter_exact=True, renamed_vectors_exact=True,
               hits=hits[:, :gap].tolist(), exposures=e[:, :gap].tolist(),
               percentiles={arm: percentile(value, values) for arm, values in comparisons.items()},
               decision_bounds=dict(N1_q95=rule["N1_q95"], N1_median=dist["N1_pooled"]["median"],
                                    Separator16_q05=dist[PLANTS[0]]["q05"]),
               handoff_size=handoff_size, readable_text=False)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "stage1", "stage2", "stage3"))
    stage = parser.parse_args().stage
    {"stage0": stage0, "stage1": stage1, "stage2": stage2, "stage3": stage3}[stage]()


if __name__ == "__main__":
    main()

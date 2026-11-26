"""Freeze and run the control-gated Noita practice-deck audit."""

from collections import Counter
from hashlib import sha256
import json
from random import Random
import sys
from unittest.mock import patch

from pf1835_runtime import OUT, ROOT, WORK, begin, check, git, pin, read, receipt, write
from pf1835_decks import (CELLS, FRAME_PATH, SOURCE_PATH, books, cache_source_encoding,
                          ensemble_draw, frame, panel_draw, seed, setup)
from pf1835_stats import (ALPHA, COMPONENTS, FAMILIES, N, REPLAY_INPUTS, Reference,
                          measure, verify_archive)

FIT = 320
CAL = 320
CONTROL = 10
POWER_MIN = 8
ALARM_MAX = 1
ENGINE = {"L1249": "fs1817", "W4": "wr1784"}
POSITIVES = {"floor-L1249": ("L1249", "floor"), "non-adjacent-free": ("C0nd", "no-adjacent")}
CHANGES = ("template-q75", "W8")


def cell_name(law, language):
    return f"{law}/{language}"


def native_features(features):
    # Preserve exact binary64 values in the replayable reference files.
    return [[float(x) for x in family] for family in features]


def freeze():
    assert receipt("STAGE0")["status"] == "PASS"
    tick = lambda: check(1)
    archive = verify_archive()
    model = setup(tick)
    audits = []
    with cache_source_encoding(model):
        for law, lang in CELLS:
            for ordinal in range(4):
                tick()
                label = f"stage1/audit/{law}/{lang}/{ordinal}"
                packet, _, _ = panel_draw(model, books()[lang][ordinal % 2], ENGINE[law], label)
                cipher = packet["ciphertext"]
                glyph_map = Random(seed(label + "/relabel")).sample(range(N), N)
                relabel = [[glyph_map[glyph] for glyph in row] for row in cipher]
                original = native_features(measure(cipher, verify=True))
                renamed = native_features(measure(relabel, verify=True))
                assert original == renamed
                audits.append(dict(law=law, language=lang, case=ordinal, all_families_equal=True))
    write("STAGE1", status="VERIFIED_BEFORE_DRAW", prior_receipts=archive, relabels=audits,
          scored_families=len(FAMILIES), components=sum(map(len, COMPONENTS)), raw_eye_reads=0)
    own_code = tuple(f"scripts/pf1835_{name}.py" for name in
                     ("decks", "precheck", "run", "runtime", "stats"))
    upstream = tuple(f"scripts/{name}.py" for name in (
        "as1834_sources", "as1834_model", "as1834_estimator", "cz1759_packets", "cz1759_model",
        "cz1760_packets", "eg1279_generator", "el1774_model", "nj1775_model", "nj1775_run",
        "fm1577_common", "lr1776_data", "lw1780_data", "lw1780_layout", "wr1784_checks",
        "rn1770_audit", "rn1770_measure", "rr1769_measure", "ls1748_data", "do1782_stats",
        "gl1799_profile", "pg1781_stats", "fs1833_frame", "cr1413_common", "jp1746_model"))
    inputs = (FRAME_PATH, SOURCE_PATH, *REPLAY_INPUTS.values())
    tick()
    write("FREEZE", status="FROZEN_BEFORE_REFERENCE_AND_EYE", workers=1, alpha=ALPHA,
          protocol=pin(OUT / "PROTOCOL.md"), first_stage_receipts=[pin(OUT / f"STAGE{k}.json") for k in (0, 1)],
          code=[pin(path) for path in (*own_code, *upstream)], inputs=[pin(path) for path in inputs],
          input_eye=receipt("STAGE0")["eye_csv"], cells=[cell_name(*cell) for cell in CELLS],
          families=dict(zip(FAMILIES, COMPONENTS, strict=True)),
          reference=dict(fit=FIT, calibration=CAL, controls=CONTROL, minimum_positive=POWER_MIN,
                         maximum_negative=ALARM_MAX, panels=ENGINE, positives=POSITIVES),
          changes=dict(arms=CHANGES, fit=50, calibration=50), python=sys.version,
          raw_eye_reads=0)


def verify_freeze():
    frozen = receipt("FREEZE")
    rev = git("log", "-1", "--format=%H", "--", str(OUT.relative_to(ROOT) / "FREEZE.json"))
    assert rev and git("merge-base", rev, "origin/main") == rev
    for spec in [frozen["protocol"], *frozen["first_stage_receipts"],
                 *frozen["code"], *frozen["inputs"]]:
        assert pin(spec["path"]) == spec
    return rev


def save_rows(name, rows):
    path = WORK / f"{name}.jsonl"
    with path.open("x", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n")
    return pin(path)


def load_references():
    return {key: fit_reference(rows) for key, spec in receipt("STAGE2")["references"].items()
            for rows in [checked_rows(spec["scores"])]}


def checked_rows(spec):
    assert pin(spec["path"]) == spec
    return [json.loads(line) for line in (ROOT / spec["path"]).read_text().splitlines()]


def fit_reference(rows, fit=FIT):
    features = [row["values"] for row in rows]
    return Reference(features[:fit], features[fit:])


def panel_rows(model, law, lang, phase, n, tick):
    rows = []
    for ordinal in range(n):
        tick()
        label = f"stage2/{phase}/{law}/{lang}/{ordinal}"
        book = books()[lang][ordinal % 2]
        packet, _, details = panel_draw(model, book, ENGINE[law], label)
        cipher = packet["ciphertext"]
        row = dict(ordinal=ordinal, attempts=details["attempts"], book=book["id"],
                   sha256=sha256(bytes(g for body in cipher for g in body)).hexdigest(),
                   values=native_features(measure(cipher)))
        rows.append(row)
    return rows


def controls_against(rows, targets):
    grades = []
    for row in rows:
        comparisons = {tag: model.compare(row["values"]) for tag, model in targets.items()}
        grades.append(row | dict(
            p_joint={tag: result["p_joint"] for tag, result in comparisons.items()},
            flags={tag: [name for name, score in result["families"].items() if score["flag"]]
                   for tag, result in comparisons.items()},
            rejected_by_all=all(result["flagged"] for result in comparisons.values())))
    return dict(flagged=sum(row["rejected_by_all"] for row in grades), decks=len(grades),
                rows=grades)


def stage2():
    tick = begin(2)
    freeze_rev = verify_freeze()
    model = setup(tick, restore=True)
    references, calibrators, negatives, positives = {}, {}, {}, {}
    with cache_source_encoding(model):
        for law, lang in CELLS:
            key = cell_name(law, lang)
            rows = panel_rows(model, law, lang, "fit", FIT, tick)
            rows += panel_rows(model, law, lang, "cal", CAL, tick)
            assert len({row["sha256"] for row in rows}) == FIT + CAL
            calibrators[key] = fit_reference(rows)
            references[key] = dict(scores=save_rows(f"reference-{law}-{lang}", rows),
                                   fit=FIT, calibration=CAL,
                                   books=dict(Counter(row["book"] for row in rows)),
                                   key_draws=sum(row["attempts"] for row in rows),
                                   all_zero_doubles=all(row["values"][0] == [0.0] for row in rows),
                                   max_t_95pct=float(sorted(calibrators[key].max_t)[int(.95 * CAL)]))
            print(f"{key}: scored {FIT + CAL} natural-zero decks", flush=True)
        for law, lang in CELLS:
            key = cell_name(law, lang)
            rows = panel_rows(model, law, lang, "heldout", CONTROL, tick)
            negatives[key] = controls_against(rows, {key: calibrators[key]})
        for kind, (law, layout) in POSITIVES.items():
            for lang in books():
                targets = {cell_name(family, lang): calibrators[cell_name(family, lang)]
                           for family in ENGINE}
                rows = []
                for ordinal in range(CONTROL):
                    tick()
                    cipher, metadata = ensemble_draw(model, law, lang, f"stage2/{kind}", ordinal,
                                                    tick, layout=layout)
                    rows.append(dict(ordinal=ordinal, **metadata, values=native_features(measure(cipher))))
                positives[cell_name(kind, lang)] = controls_against(rows, targets)
    power = all(result["flagged"] >= POWER_MIN for result in positives.values())
    false_alarm = all(result["flagged"] <= ALARM_MAX for result in negatives.values())
    assert all(row["all_zero_doubles"] for row in references.values())
    tick()
    write("STAGE2", status="PASS" if power and false_alarm else "STOP_CONTROLS",
          freeze_revision=freeze_rev, references=references, pos=positives, neg=negatives,
          power_pass=power, false_alarm_pass=false_alarm, raw_eye_reads=0)


def stage3():
    tick = begin(3)
    control = receipt("STAGE2")
    if control["status"] != "PASS":
        write("STAGE3", status="SKIPPED_CONTROLS", raw_eye_reads=0,
              power_pass=control["power_pass"], false_alarm_pass=control["false_alarm_pass"])
        return
    freeze_rev = verify_freeze()
    assert freeze_rev == control["freeze_revision"] and not (OUT / "STAGE3.json").exists()
    reference = load_references()
    csv_spec = receipt("FREEZE")["input_eye"]
    from fs1833_frame import SOURCE, load_frames

    assert str(SOURCE.relative_to(ROOT)) == csv_spec["path"]
    tick()
    with (WORK / "eye-once").open("x", encoding="utf-8") as guard:
        guard.write(freeze_rev + "\n")
    cipher, last, checksum = load_frames()
    assert checksum == csv_spec["sha256"] and list(last) == csv_spec["last"] and last[2] == 34
    assert [sha256(bytes(body)).hexdigest() for body in cipher] == csv_spec["body_sha256"]
    features = native_features(measure(cipher, verify=True))
    historical = receipt("STAGE1")["prior_receipts"]
    for index, key in enumerate(("doubles", "flatness", "empty_domains")):
        assert features[index] == [historical["basic"][key]]
    for index, key in ((4, "postdiv"), (6, "lags_82_84"), (8, "raw_g234")):
        assert features[index] == historical[key]
    assert features[3][0] == historical["return_total"]
    assert features[3][2:85] == historical["return_residues"]
    assert features[7][0] >= historical["historical_cross_offset_lower_bound"]
    cells = {tag: fitted.compare(features, detail=True) for tag, fitted in reference.items()}
    shared_flags = [name for name in FAMILIES
                    if all(row["families"][name]["flag"] for row in cells.values())
                    and len({row["families"][name]["direction"] for row in cells.values()}) == 1]
    tick()
    write("STAGE3", status="SCORED_ONCE", raw_eye_reads=1, csv_sha256=checksum,
          values=dict(zip(FAMILIES, features, strict=True)), cells=cells,
          joint_compatible=any(not row["flagged"] for row in cells.values()),
          same_direction_flags_all_four=shared_flags,
          flagged_anywhere=any(row["flagged"] for row in cells.values()))


def stage4():
    tick = begin(4)
    eye = receipt("STAGE3")
    if not eye.get("flagged_anywhere"):
        write("STAGE4", status="SKIPPED", reason=eye["status"], raw_eye_reads=0,
              handoff="Keep the current panels.")
        return
    verify_freeze()
    model = setup(tick, restore=True)
    eye_vector = [eye["values"][name] for name in FAMILIES]
    target_columns = {tag: [name for name in FAMILIES if row["families"][name]["flag"]]
                      for tag, row in eye["cells"].items()}
    tree_source = model.recipe["tree_source"]
    outcomes = {}
    with cache_source_encoding(model):
        for variant in CHANGES:
            outcomes[variant] = {}
            for law, lang in CELLS:
                rows = []
                change = (lambda corpus, source_seed, _: tree_source(corpus, source_seed, "T"))                     if variant == "template-q75" else tree_source
                new_law = "W8" if variant == "W8" else law
                with patch.dict(model.recipe, tree_source=change):
                    for ordinal in range(100):
                        cipher, meta = ensemble_draw(model, new_law, lang, f"stage4/{variant}/{law}",
                                                     ordinal, tick)
                        rows.append(dict(ordinal=ordinal, **meta, values=native_features(measure(cipher))))
                key = cell_name(law, lang)
                compared = fit_reference(rows, fit=50).compare(eye_vector, detail=True)
                original_flags = target_columns[key]
                new_flags = [name for name, row in compared["families"].items() if row["flag"]]
                outcomes[variant][key] = dict(p_joint=compared["p_joint"], flags=new_flags,
                                              resolved=sorted(set(original_flags) - set(new_flags)),
                                              introduced=sorted(set(new_flags) - set(original_flags)),
                                              scores=save_rows(f"variant-{variant}-{law}-{lang}", rows))
    compatible = [variant for variant, cells in outcomes.items()
                  if all(not cell["flags"] for cell in cells.values())]
    handoff = (f"Use {compatible[0]} in the next practice panel." if compatible
               else "Keep the current panels.")
    tick()
    write("STAGE4", status="COMPLETE", raw_eye_reads=0, studies=outcomes, compatible=compatible,
          handoff=handoff)


if __name__ == "__main__":
    commands = {"freeze": freeze, "reference": stage2, "eye": stage3, "changes": stage4}
    commands[sys.argv[1]]()

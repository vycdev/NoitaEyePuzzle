"""Recount each archived rehearsal and compute the owner's flag and miss ratios."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from pathlib import Path
from time import process_time

import ef1844_run
from xe1872_runtime import read, write
from xe1872_scoring import COUNT, FORK, FORK_OLD, RESIDUE, RETURN, VALUE, WINDOW, residue, residue_design

LANGS = ("en", "fi")
ODDS = "For an arm with hit rate h, let f be the largest of the observed control rate, the control cap as a rate (cap / number of controls) and the nominal tail level. The flag ratio is h/f and the miss ratio is (1−h)/(1−f), in favour of the planted family against the control family."


def tally(rows, group, flag):
    cells = defaultdict(lambda: [0, 0])
    for row in rows:
        cell = cells[group(row)]
        cell[0] += bool(flag(row))
        cell[1] += 1
    return dict(cells)


def control(counts, cap):
    return {key: dict(flags=flags, trials=n, cap=cap) for key, (flags, n) in counts.items()}


def qualification(alpha, plants, controls):
    assert controls and all(0 <= c["cap"] <= c["trials"] for c in controls.values())
    controls_pass = all(c["flags"] <= c["cap"] for c in controls.values())
    f = max([alpha] + [max(c["flags"], c["cap"]) / c["trials"] for c in controls.values()])
    arms = []
    for name, (hits, n) in plants.items():
        assert 0 <= hits <= n and n > 0
        h = hits / n
        passed = controls_pass and 2 * hits >= n
        arms.append(dict(arm=name, hits=hits, trials=n, h=h, f=f,
                         qualifies=passed, flag_ratio=h / f if passed else None,
                         miss_ratio=(1 - h) / (1 - f) if passed else None))
    return dict(alpha=alpha, controls=controls, controls_pass=controls_pass, arms=arms)


def fork_qualification():
    dev = read(f"{FORK_OLD}/DEVELOPMENT.json")
    fresh = read(f"{FORK}/PILOT.json")
    protocol = read(f"{FORK}/PROTOCOL.json")
    selected = protocol["selected"]
    old = tally(dev["records"], lambda r: (r["cohort"], r["law"], r["lang"]),
                lambda r: r["scores"][selected]["tail"] <= protocol["alpha"])
    new = tally(fresh["records"], lambda r: (r["law"], r["lang"]),
                lambda r: r["score"]["tail"] <= protocol["alpha"])
    for (cohort, law, lang), counts in old.items():
        assert list(dev["by_candidate"][selected][cohort][law][lang][key]
                    for key in ("flags", "decks")) == counts
    for (law, lang), counts in new.items():
        assert list(fresh["summary"][law][lang][key] for key in ("flags", "decks")) == counts
    older = qualification(protocol["alpha"], {
        f"{law}/{lang}": counts for (cohort, law, lang), counts in old.items()
        if cohort == "old_pilot" and law != "C0nd"
    }, control({f"new free/{lang}": old["new_free", "C0nd", lang] for lang in LANGS}, 2))
    older["diagnostics"] = {
        f"{cohort}/{law}/{lang}": counts for (cohort, law, lang), counts in old.items()
        if cohort == "old_development" or (cohort == "old_pilot" and law == "C0nd")}
    newer = qualification(protocol["alpha"], {
        f"{law}/{lang}": counts for (law, lang), counts in new.items() if law != "C0nd"
    }, control({f"free/{lang}": new["C0nd", lang] for lang in LANGS},
               protocol["decision"]["C0nd_max_flags_each"]))
    return {1848: older, 1850: newer}


def value_qualification():
    protocol = read(f"{VALUE}/PROTOCOL.json")
    pilot = read(f"{VALUE}/PILOT.json")
    counts = tally(pilot["records"], lambda r: f"{r['law'] if r['order'] is not None else 'random'}/{r['language']}",
                   lambda r: r["score"][str(protocol["k"])]["maximum"] >= protocol["flag_min_collisions"])
    assert all(counts[key] == [row["flags"], row["n"]] for key, row in pilot["summary"].items())
    return qualification(protocol["alpha"],
                         {key: value for key, value in counts.items() if not key.startswith("random/")},
                         control({key: value for key, value in counts.items() if key.startswith("random/")},
                                 protocol["pass_bars"]["random_flags_max"]))


def residue_qualification():
    _, column, archive, refs = residue_design()
    grade = read(f"{RESIDUE}/STAGE2.json")["grades"][str(WINDOW)]
    counts = {}
    for cell, rows in archive["pilot"].items():
        flags = [residue.detected(row[column], refs, column) for row in rows]
        assert flags == grade["calls"][cell]
        counts[cell] = [sum(flags), len(flags)]
    display = {f"{law}/{lang}": counts[f"{lang}/{law}"] for law in residue.LAWS for lang in LANGS}
    return qualification(float(residue.ALPHA_PER_WINDOW),
                         {key: value for key, value in display.items() if key.split("/")[0] in residue.POSITIVE},
                         control({key: value for key, value in display.items()
                                  if key.split("/")[0] in residue.NULL}, 1))


def return_qualification():
    pilot = read(f"{RETURN}/STAGE2.json")
    rows = [row for row in pilot["cases"] if row["member"] == "front"]
    alpha = .05

    def alarm(row, kind, reduce):
        return reduce(item["two_sided_p"] <= alpha for item in row[kind]["comparisons"].values())

    plants = tally(rows, lambda r: f"front/{r['language']}", lambda r: alarm(r, "plant", all))
    shuffles = tally(rows, lambda r: f"shuffle/{r['language']}", lambda r: alarm(r, "null", any))
    result = qualification(alpha, plants, control(shuffles, 1))
    result["plant_hits_by_reference"] = {}
    result["shuffle_alarms_by_reference"] = {}
    for lang in LANGS:
        decision = pilot["decision"]["front"]["cells"][lang]
        assert plants[f"front/{lang}"] == [decision["plants_reject_both"], decision["pairs"]]
        assert shuffles[f"shuffle/{lang}"] == [decision["nulls_reject_either"], decision["pairs"]]
        for kind, key in (("plant", "plant_hits_by_reference"), ("null", "shuffle_alarms_by_reference")):
            for law in ("L1249", "W4"):
                result[key][f"{lang}/{law}"] = sum(r[kind]["comparisons"][law]["two_sided_p"] <= alpha
                                                  for r in rows if r["language"] == lang)
    return result


def count_qualification():
    pilot = read(f"{COUNT}/PILOT.json")
    counts = tally(pilot["records"], lambda r: r["label"].split("/")[0],
                   lambda r: all(ref["p"] <= .05 for ref in r["tests"].values()))
    assert all(counts[k] == [v["flags"], v["count"]] for k, v in pilot["pilot_counts"].items())
    result = qualification(.05, {key: value for key, value in counts.items() if key != "clean"},
                           control({"clean/pooled": counts["clean"]}, 1))
    result["per_language_counts_diagnostic"] = tally(
        pilot["records"], lambda r: f"{r['label'].split('/')[0]}/{r['language']}", lambda r: r["flag"])
    return result


def archived_qualification():
    panel = read("editneigh2_1842_20261126/PILOT.json")["panels"]["c_other_s3"]
    plant = tally(panel["records"], lambda r: r["tag"].split("/")[0],
                  lambda r: r["arms"]["m4"]["copy"]["flag"])
    null = tally(panel["records"], lambda r: r["tag"].split("/")[0],
                 lambda r: r["arms"]["m0"]["copy"]["flag"])
    cfg = read("editneigh2_1842_20261126/PROTOCOL.json")["acceptance"]
    assert all(plant[lang] == [panel["power"][lang]["m4"]["flags"], 10] for lang in LANGS)
    copy = qualification(float(Fraction(cfg["max_each_tail"])),
                         {f"four misreads/{lang}": values for lang, values in plant.items()},
                         control(null, cfg["max_m0_flags_each_language"]))
    closing = read("endfield2_1845_20261126/PILOT.json")
    cfg = read("endfield2_1845_20261126/PROTOCOL.json")
    alpha = cfg["eye"]["max_tail_if_two_pass"]
    assert sum(arm["pass_power"] for arm in closing["results"].values()) == 2
    plants, controls = {}, {}
    for size in (4, 9):
        arm = f"{size}/{closing['results']['A']['target']}"
        for lang in LANGS:
            rows = [row for row in closing["records"] if row["tag"].startswith(lang + "/")]

            def flags(label):
                return sum(ef1844_run.flagged(row["arms"][label],
                                             ef1844_run.thresholds(closing["records"], excluding=row["tag"]),
                                             {"max_shifted_tail": alpha}) for row in rows)

            plants[f"{size} messages/{lang}"] = [flags(arm), len(rows)]
            controls[lang] = [flags("0/0"), len(rows)]
    closing_result = qualification(alpha, plants, control(controls, cfg["power"]["maximum_zero"]))
    closing_result["practice_alpha"] = cfg["power"]["shifted_tail"]
    closing_result["practice_at_declared_alpha"] = closing["results"]["A"]["flags"]
    later = read("countfield2_1859_20261126/cf1859_pilot.json")["decisions"]
    cfg = read("countfield2_1859_20261126/cf1859_protocol.json")["tail"]
    count = {}
    for name in ("A", "B"):
        counts = tally(later[name], lambda r: r["cohort"], lambda r: r["flag"])
        count[name] = qualification(cfg["alpha"], {f"{name}/pooled": counts["plant"]},
                                    control({"clean/pooled": counts["clean"]}, 1))
    return {1840: copy, 1844: closing_result, 1859: count}


def closed_counts():
    closed = {}
    for step, folder in ((1781, "pairgap_1781_20261125"), (1782, "divoff_1782_20261125")):
        pilot = read(f"{folder}/STAGE1.json")
        if step == 1781:
            rule = pilot["rule"]
            feature = rule["feature"]
            accepts = lambda value: ((value >= rule["cutoff"]) if rule["higher_is_small"]
                                     else (value <= rule["cutoff"]))
            expected = pilot["holdout_correct"]
            null_expected = {key: r["null_called_small"] for key, r in pilot["ranges"]["holdout"].items()}
            cap = None
        else:
            rule = pilot["selected"]
            feature = f"J{rule['horizon']}_pm{rule['radius']}"
            accepts = lambda value: value <= rule["small_at_most"]
            expected = pilot["heldout"]["correct"]
            null_expected = pilot["heldout"]["null_small"]
            cap = 8
        with (Path("results") / folder / "HOLDOUT.csv").open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        group = lambda r: f"{r['law']}/{r['language']}"
        hits = tally(rows, group, lambda r: accepts(int(r[feature])))
        nulls = tally(rows, group, lambda r: accepts(int(r[f"null_{feature}"])))
        assert {key: n - h if key.startswith("C0nd/") else h for key, (h, n) in hits.items()} == expected
        assert {key: h for key, (h, _) in nulls.items()} == null_expected
        closed[step] = dict(rule=rule, nominal_tail=None, relabel_controls=control(nulls, cap),
                            lit=hits)
    archive = read("forkdrift_1847_20261126/PILOT.json")
    counts = tally(archive["records"], lambda r: f"{r['law']}/{r['lang']}", lambda r: r["tail"] <= .01)
    closed[1847] = qualification(.01, {k: v for k, v in counts.items() if not k.startswith("C0nd")},
                                 control({k: v for k, v in counts.items() if k.startswith("C0nd")}, 1))
    cfg = read("advcycle_1854_20261126/PROTOCOL_V2.json")
    rows = read("advcycle_1854_20261126/PILOT.json")["table"]
    counts = {f"{law}/{lang}": [v["flags"], v["n"]] for lang, cells in rows.items() for law, v in cells.items()}
    closed[1854] = qualification(float(Fraction(cfg["primary_reference"]["flag_alpha"])),
                                 {k: v for k, v in counts.items() if not k.startswith("free")},
                                 control({k: v for k, v in counts.items() if k.startswith("free")},
                                         cfg["gate"]["free_max_each_language"]))
    data = read("firstreturn_1803_20261126/STAGE2.json")
    closed[1803] = dict(cutoff=read("firstreturn_1803_20261126/FREEZE.json")["threshold"],
                        trials_per_cell=10, control_cap=1, decisions=data["decisions"])
    for shape, cells in data["decisions"].items():
        for lang, row in cells.items():
            cases = [case for case in data["cases"] if case["language"] == lang]
            assert len(cases) == 10
            assert all(sum(case["alarms"][kind] for case in cases) == count
                       for kind, count in row["alarms"].items())
    closed[1826] = {}
    cfg = read("firstorder_1826_20261126/FREEZE.json")
    for mode, file in (("whole", "PILOT"), ("early20", "VARIANT")):
        data = read(f"firstorder_1826_20261126/{file}.json")
        counts = tally(data["rows"], lambda r: f"{r['arm']}/{r['law']}/{r['language']}",
                       lambda r: Fraction(r["numerator"], r["denominator"]) > Fraction(cfg["cutoffs"][mode]))
        closed[1826][mode] = qualification(.01,
                                           {k: v for k, v in counts.items() if k.startswith("COMMON")},
                                           control({k: v for k, v in counts.items() if k.startswith("INDEPENDENT")}, 1))
    return closed


def original_archived_counts():
    copy = read("editneigh_1840_20261126/PILOT.json")["summary"]
    closing = read("endfield_1844_20261126/PILOT.json")["flags"]
    return {
        1840: {lang: {name: {arm: [copy[lang][name][arm][field] for field in ("flags", "total")]
                            for arm in ("m0", "m4")} for name in ("a_strict_s3", "c_other_s3")}
               for lang in LANGS},
        1844: {lang: {arm: [closing[lang][arm], 10] for arm in ("0/0", "4/10", "9/10")}
               for lang in LANGS},
    }


if __name__ == "__main__":
    candidates = {**fork_qualification(), 1852: value_qualification(), 1769: residue_qualification(),
                  1800: return_qualification(), 1856: count_qualification()}
    for step, result in candidates.items():
        assert any(arm["qualifies"] for arm in result["arms"]), step
    write("qualification", dict(candidates=candidates, closed=closed_counts(), odds_formula=ODDS,
                                archived=archived_qualification(),
                                archived_original_rehearsals=original_archived_counts(),
                                cpu_seconds=process_time()))

"""Replay the published synthetic archives and calibrate the pooled selector."""
from collections import Counter
import json

from lb1510_run import OUT, ROOT, checkpoint, environment, headroom, pin, read, verify
from lo1505_archive import views
from lo1505_common import LanguageScore, agreement, language, same
from lo1505_plants import roundtrip
from lo1505_run import both, run_language, signature, summary

PRIOR = ROOT / "results/langoff_1505_20261120"
PROOF = ROOT / "results/proofblind_1507_20261120"
MINIMUM = 1007


def archive():
    expected = read(PRIOR / "STAGE1.json")
    identities = {}
    for view in views():
        headroom(180)
        ident = signature(view)
        canonical = identities.setdefault(ident, view.label)
        old = expected["cases"][view.label]
        same(canonical, old["counted_as"], f"{view.label} archive identity")
        if canonical != view.label:
            continue
        truth = view.truth
        arms = {"shuffle" if truth is None else "full": view.arms}
        if truth is not None:
            arms["truth_removed"] = {
                engine: [row for row in pool if agreement(row, truth) < MINIMUM]
                for engine, pool in view.arms.items()
            }
        yield view, truth, arms, old


def tally(totals, kind, pick):
    if kind == "truth_removed":
        totals["truth_removed_picks"] += "text_sha256" in pick
    elif kind == "shuffle":
        totals["shuffle_picks"] += "text_sha256" in pick
    else:
        correct = pick["correct"]
        totals["abstain" if correct is None else "correct" if correct >= MINIMUM else "wrong"] += 1


def stage0():
    headroom(300)
    checkpoint("STAGE0_START", status="RUNNING")
    replay_pins = []
    for spec in read(PRIOR / "FREEZE.json")["code"]:
        verify(spec)
        replay_pins.append(spec)
    for spec in read(PROOF / "STAGE0.json")["assets"]:
        verify(spec)
        replay_pins.append(spec)
    old = read(PRIOR / "STAGE1.json")
    measured = roundtrip()
    same(json.loads(json.dumps(measured)), read(PROOF / "STAGE0.json")["roundtrip"], "1507 fold and round trip")
    counts = Counter()
    totals = {name: Counter() for name in ("supplied", "a_both")}
    for view, truth, arms_by_kind, expected in archive():
        scorers = {lang: LanguageScore(view.case, lang) for lang in ("en", "fi")}
        for kind, arms in arms_by_kind.items():
            choices = run_language(view, arms, scorers)[1]
            picks = {"supplied": choices[language(view.case)], "a_both": both(choices)}
            for name, (row, rule) in picks.items():
                result = summary(row, rule, truth)
                same(result, expected[kind][name], f"{view.label}/{kind}/{name}")
                tally(totals[name], kind, result)
            counts[kind] += 1
        if (counts["full"] + counts["shuffle"]) % 10 == 0:
            print("Replay", dict(counts), flush=True)
    same(dict(counts), {"full": 63, "truth_removed": 63, "shuffle": 7}, "archive counts")
    totals = {name: {key: counts[key] for key in old["totals"][name]}
              for name, counts in totals.items()}
    same(totals, {name: old["totals"][name] for name in totals}, "archive totals")
    checkpoint("STAGE0", status="PASS", counts=counts, totals=totals, roundtrip=measured,
               archive=pin(PRIOR / "STAGE1.json"), replay_pins=replay_pins)


def archive_union(baseline, m):
    if baseline["rule"] == "disagreement":
        return {"rule": "disagreement", "correct": None}
    if "text_sha256" not in baseline:
        return m if m is not None else baseline
    if m is not None and m["text_sha256"] != baseline["text_sha256"]:
        return {"rule": "disagreement", "correct": None}
    return baseline


def stage1():
    from lb1510_select import GRID, accept, leader
    from lb1510_sources import train

    environment()
    headroom(6000)
    same(read(OUT / "STAGE0.json")["status"], "PASS", "correctness checkpoint")
    checkpoint("STAGE1_START", status="TRAINING_AND_CALIBRATING", cutoff_grid=GRID)
    training = train()
    checkpoint("TRAINING", status="ALIAS_CHECKED", **training)
    model = verify(training["table"])
    records, caches = {}, {}
    for view, truth, arms_by_kind, expected in archive():
        observations = {}
        for kind, arms in arms_by_kind.items():
            top = leader(view.case, arms, model, caches.setdefault(view.packet, {}))
            observations[kind] = dict(a=expected[kind]["a_both"],
                                      m=summary(top, "M", truth) if top else None)
        records[view.label] = observations
        if len(records) % 10 == 0:
            print(f"Pooled scoring {len(records)} archive views", flush=True)

    def evaluate(cutoff, keep=False):
        m_counts, u_counts = Counter(), Counter()
        new_removed, removed, picks = [], [], {}
        for label, views_by_kind in records.items():
            if keep:
                picks[label] = {}
            for kind, row in views_by_kind.items():
                selected = accept(row["m"], cutoff)
                u = archive_union(row["a"], selected)
                tally(m_counts, kind, selected or {"correct": None})
                tally(u_counts, kind, u)
                if kind == "truth_removed" and "text_sha256" in u:
                    result = dict(view=label, correct=u["correct"], text_sha256=u["text_sha256"],
                                  c1_only=selected is None and u == row["a"])
                    removed.append(result)
                    if label != "1495/portfolio/pilot_en1" or u["correct"] != 1006 or not result["c1_only"]:
                        new_removed.append(result)
                if keep:
                    picks[label][kind] = dict(row, u=u, m_accepts=selected is not None)
        keys = ("correct", "wrong", "abstain", "truth_removed_picks", "shuffle_picks")
        report = dict(cutoff=cutoff, M={key: m_counts[key] for key in keys},
                      U={key: u_counts[key] for key in keys}, truth_removed=removed,
                      new_truth_removed=new_removed)
        if keep:
            report["cases"] = picks
        return report

    grid = []
    for cutoff in GRID:
        item = evaluate(cutoff)
        grid.append({key: item[key] for key in ("cutoff", "M", "U")})
        if not any(item["M"][key] for key in ("wrong", "truth_removed_picks", "shuffle_picks")):
            break
    else:
        raise AssertionError("The zero cutoff must be silent for a smoothed probability table")
    selected = evaluate(grid[-1]["cutoff"], keep=True)
    qualified = not (selected["U"]["wrong"] or selected["U"]["shuffle_picks"] or selected["new_truth_removed"])
    checkpoint("STAGE1", status="QUALIFIED" if qualified else "FALLBACK_A",
               primary="U" if qualified else "A", **selected, tried_grid=grid)

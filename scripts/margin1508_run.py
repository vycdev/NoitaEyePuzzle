"""Replay and test the score-margin fallback on opened synthetic puzzle archives."""
from collections import Counter
from dataclasses import replace
from functools import cache
from pathlib import Path
import re
import shutil

import ag1502_common as agreement
from ag1502_select import choose, distance, first_choice
import hy1497_run as hybrid
import hy1497_watch as watch
from hy1497_io import pin, read, verify, write
import lo1505_archive as archived
import lo1505_common as language
import pf1474_select as c1
import pin1503_common as pinned
from pin1503_select import agreed, enumerate_pool

OUT = Path("results/margin38_1508_20261120")
WORK = OUT / "generated" / "margin1508"
LANGOFF = Path("results/langoff_1505_20261120")
GRID = (0.0, 0.005, 0.01, 0.02, 0.04, 0.08, 0.16, 0.32)
LAST_CALIBRATION_STEP = 1493
MINIMUM = 1007
SEPARATION = 20
SUFFIX_CONTROL = "1495/portfolio/pilot_en1/truth_removed"
EXCLUDED = ("pb1507", "proofblind_1507", "ro25b_1506", "readersoff25b_1506", "longjob", "long-job", "scratch")
ARCHIVE_ROOTS = (language.ROOT, language.LANE2, language.ROOT.with_name("NoitaEyePuzzle-lane3"))
RELOCATED = {}


def remaining():
    return read(OUT / "START.json")["start_awake_s"] + 14400 - watch.awake()


def setup():
    watch.WORK = hybrid.WORK = WORK
    watch.OUT = hybrid.OUT = OUT
    watch.remaining = hybrid.remaining = remaining
    watch.setup()
    c1.ASSETS = (Path.cwd() / "generated/lf1458/assets").resolve()
    language.locate = archived.locate = archive_locate


def allowed(path, roots):
    return (any(path.is_relative_to(root) for root in roots)
            and not any(forbidden in part.lower() for part in path.parts for forbidden in EXCLUDED))


@cache
def archive_pin(path):
    return pin(path)


def archive_locate(item, *bases):
    """Resolve only an exact archive pin, including its earlier lane location."""
    path = Path(item["path"])
    if path.is_absolute():
        base = next((root for root in ARCHIVE_ROOTS if path.is_relative_to(root)), None)
        if base is None:
            raise ValueError(f"Unexpected archive location: {path}")
        relative = path.relative_to(base)
        candidates = [path]
    else:
        relative = path
        candidates = [base / relative for base in bases or (language.ROOT,)]
    for candidate in dict.fromkeys((*candidates, *(root / relative for root in ARCHIVE_ROOTS))):
        candidate = candidate.resolve()
        if not allowed(candidate, ARCHIVE_ROOTS):
            raise ValueError(f"Path outside the step's archive scope: {candidate}")
        if candidate.is_file() and language.same_pin(archive_pin(candidate), item):
            if candidate not in candidates:
                RELOCATED[item["path"]] = str(candidate)
            return candidate
    raise FileNotFoundError(f"No exact archive read for {path}")


def checkpoint(name, **fields):
    elapsed = 14400 - remaining()
    row = dict(utc=watch.utc(), awake_seconds=round(elapsed, 3), remaining_seconds=round(remaining(), 3),
               free_bytes=shutil.disk_usage(WORK).free, **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), f"{elapsed:.1f}s", flush=True)
    return row


def stage(name, minimum=0):
    row = checkpoint(name, status="START", required_awake_seconds=minimum)
    if remaining() < minimum or row["free_bytes"] < 6 * watch.GIB:
        raise RuntimeError(f"{name}: insufficient awake time or disk space")


def source_step(label):
    parts = label.split("/")
    value = parts[2] if parts[:2] == ["1502", "calibration"] else parts[0]
    return max(map(int, re.findall(r"\d{4}", value)))


def identity(view, arms):
    if view.watchdog:
        ordered = tuple((arm, arm in view.watchdog, tuple(r["text_sha256"] for r in rows))
                        for arm, rows in arms.items())
    else:
        ordered = tuple(row["text_sha256"] for row in language.merge(arms))
    return archived.json_hash((view.case.packet(), ordered))


def margin_pair(ordered):
    if not ordered:
        return None, None, None
    leader = ordered[0]
    for row in ordered[1:]:
        delta = distance(leader["flat"], row["flat"])
        if delta > SEPARATION:
            return leader, row, delta
    return leader, None, None


def margin_check():
    def row(flat, score, rank):
        return dict(flat=bytes(flat), S=score, rank=rank)
    leader = row([0] * 40, 0.5, 1)
    near = row([1] * 20 + [0] * 20, 0.49, 2)
    far = row([1] * 21 + [0] * 19, 0.375, 3)
    lower = row([1] * 40, 0.0, 4)
    assert margin_pair([]) == (None, None, None)
    assert margin_pair([leader, near]) == (leader, None, None)
    assert margin_pair([leader, near, far, lower]) == (leader, far, 21)
    assert fire(leader["S"] - far["S"], 0.125)
    assert not fire(leader["S"] - far["S"], 0.12500001)


def fire(gap, cutoff):
    return gap is not None and gap >= cutoff


def verified(item):
    full = Path(item["path"]).resolve()
    if not allowed(full, (Path.cwd(),)):
        raise ValueError(f"Path outside the step's local archival scope: {item['path']}")
    return Path(verify(item)["path"])


def development_pools(saved):
    entries = read(pinned.AG / "DEV_INPUTS.json")
    earlier = read(pinned.AG / "AG1502DEV_SEAL.json")["cases"]
    for label, entry in entries.items():
        seals = dict(H59=entry["H59"], H14=entry.get("H14") or earlier[label])
        template, arms, stats = agreement.pool_for(entry["clause"], seals)
        solved = saved["resolves"][label]
        pins = read(verified(solved["pins"]))
        assert pins == agreed(template.case, arms, "whole-minus-six")
        more = enumerate_pool(template, solved)
        yield label, entry, template, arms, more, pins, stats


def replay_dev():
    source = pinned.OUT / "DEV_PICKS.json"
    assert agreement.commit_bytes("e0aeacb3f", source) == source.read_bytes()
    saved = read(source)
    results = {}
    for label, _, template, arms, more, _, _ in development_pools(saved):
        primary = first_choice(template, (*arms, more))
        row, rule = choose("shared", arms, primary)
        observed = agreement.selected_record(template, row, rule, WORK / "replay" / label)
        expected = saved["cases"][label]
        if row:
            actual = observed["selected"]["witness"]
            original = expected["selected"]["witness"]
            assert actual["path"] != original["path"]
            assert Path(actual["path"]).read_bytes() == verified(original).read_bytes()
            observed["selected"]["witness"] = original
        assert observed == expected, label
        results[label] = dict(C1=primary[1], rule=rule,
                              selected_sha256=row["text_sha256"] if row else None,
                              matches_saved_decision=True)
    return checkpoint("REPLAY", status="PASS", cases=results, source=pin(source))


def published_views():
    old = read(LANGOFF / "STAGE1.json")["cases"]
    views = {}
    fingerprints = {}
    for view in archived.views():
        key = identity(view, view.arms)
        expected = old[view.label]["counted_as"]
        assert fingerprints.setdefault(key, view.label) == expected, view.label
        views[view.label] = view
    assert views.keys() == old.keys()
    selected = [views[k] for k in views if old[k]["counted_as"] == k]
    assert sum(v.answer is not None for v in selected) == 63 and len(selected) == 70
    return selected, views, old


def remove_truth(arms, truth):
    return {name: [row for row in rows if language.agreement(row, truth) < MINIMUM]
            for name, rows in arms.items()}


def pinned_views(previous):
    safety = read(pinned.OUT / "STAGE0.json")["cases"]
    pilot = read(pinned.OUT / "PILOT.json")
    for tag, record in [(pilot["case"], pilot), *safety.items()]:
        is_pilot = record is pilot
        parent = previous["1502/calibration/" + tag]
        assert bool(parent.answer) != bool(record.get("shuffle"))
        raw = parent.arms
        if parent.answer and not is_pilot:
            raw = remove_truth(raw, parent.truth)
        old = record["grade"] if is_pilot else record
        assert (list(map(len, raw.values())) or [0]) == old["original_counts"], tag
        solver = record["solver"]
        extra = []
        if solver.get("output"):
            raw_solve = read(verified(solver["output"]))
            pins = read(verified(solver["pins"]))
            extra = language.decoded(parent.case, language.eligible(raw_solve, solver["timing"]["budget_seconds"]))
            for row in extra:
                assert all(row["witness"]["plaintext"][m][i] == ch for m, i, ch in pins)
        assert len(extra) == old["ressolve_texts"]
        yield replace(parent, label=f"1503/{'pilot' if is_pilot else 'archive'}/{tag}",
                      arms=raw | {"pinned": extra}, watchdog=(), published=old), extra


def measure(view, arms, truth, scorer, expected=None):
    admitted = archived.admission(view, scorer, arms)
    scored = scorer.scores(language.merge(admitted))
    pool = c1.Pool(view.packet, scorer.case, scored, {})
    ordered = c1.ranked(pool)
    primary, rule = c1.choose_c1(pool, ordered)
    outcome = language.summary(primary, rule, truth)
    if expected is not None:
        for field in ("rule", "correct", "text_sha256", "S", "old4"):
            assert outcome.get(field) == expected.get(field), (view.label, field, outcome, expected)
    leader, rival, delta = (None, None, None) if primary else margin_pair(ordered)
    return dict(certificates=len(scored), primary=outcome,
                leader=language.summary(leader, "leader", truth) if leader else None,
                rival=language.summary(rival, "rival", truth) if rival else None, rival_distance=delta,
                gap=leader["S"] - rival["S"] if rival else None)


def counts(rows, cutoff):
    total = Counter(dict(full=0, truth_removed=0, shuffle=0, C1_correct=0, C1_wrong=0,
                         correct_added=0, wrong_added=0, wrong=0, wrong_full=0,
                         wrong_truth_removed=0, shuffle_returns=0))
    for label, row in rows.items():
        kind = label.rsplit("/", 1)[1]
        total[kind] += 1
        primary = row["primary"]
        added = fire(row["gap"], cutoff)
        primary_wrong = "text_sha256" in primary and (primary["correct"] or 0) < MINIMUM
        added_wrong = added and (row["leader"]["correct"] or 0) < MINIMUM
        bad = primary_wrong or added_wrong
        total["C1_correct"] += (primary["correct"] or 0) >= MINIMUM
        total["C1_wrong"] += primary_wrong
        total["correct_added"] += added and not added_wrong
        total["wrong_added"] += added_wrong
        total["wrong"] += bad
        if kind == "shuffle":
            total["shuffle_returns"] += bad
        else:
            total[f"wrong_{kind}"] += bad
    return dict(total)


def archive_partition(views, earlier, old, *, calibration):
    results, represented = {}, {}
    pending = []
    for view in views:
        in_partition = (source_step(view.label) <= LAST_CALIBRATION_STEP) == calibration
        if calibration and not in_partition:
            continue
        truth = view.truth
        variants = {"full" if truth else "shuffle": view.arms}
        if truth is not None:
            variants["truth_removed"] = remove_truth(view.arms, truth)
        for kind, arms in variants.items():
            label = f"{view.label}/{kind}"
            represented.setdefault(identity(view, arms), label)
            if in_partition:
                pending.append((view, kind, arms, truth, old[view.label][kind]["supplied"]))
    extras = {}
    if not calibration:
        for view, extra in pinned_views(earlier):
            truth = view.truth
            variants = {"full" if truth else "shuffle": view.arms}
            if truth:
                variants["truth_removed"] = remove_truth(view.arms, truth)
            for kind, arms in variants.items():
                label = f"{view.label}/{kind}"
                previous = represented.setdefault(identity(view, arms), label)
                extras[label] = dict(counted_as=previous, pinned_certificates=len(extra))
                if previous == label:
                    pending.append((view, kind, arms, truth, None))
    for view, kind, arms, truth, expected in pending:
        if remaining() < 180:
            raise RuntimeError("Awake time limit during archive scoring")
        label = f"{view.label}/{kind}"
        results[label] = measure(view, arms, truth, language.LanguageScore(view.case, c1.language(view.case)),
                                 expected)
    return results, extras


def calibrate():
    replay_path = OUT / "REPLAY.json"
    stage("ARCHIVE_RESUME_START" if replay_path.is_file() else "STAGE0_START", 180)
    frozen_path = pinned.OUT / "FREEZE.json"
    assert agreement.commit_bytes("14c89a98b", frozen_path) == frozen_path.read_bytes()
    pinned.verify_freeze()
    for item in (read(LANGOFF / "FREEZE.json")["stage0"], *read(LANGOFF / "FREEZE.json")["code"]):
        verified(item)
    margin_check()
    if replay_path.is_file():
        replay = read(replay_path)
        assert replay["status"] == "PASS"
        verified(replay["source"])
    else:
        replay_dev()
    views, earlier, old = published_views()
    calibration, _ = archive_partition(views, earlier, old, calibration=True)
    grid = {cutoff: counts(calibration, cutoff) for cutoff in GRID}
    safe = [cutoff for cutoff, row in grid.items() if not row["wrong"]]
    cutoff = max(safe, key=lambda m: (grid[m]["correct_added"], m), default=None)
    checkpoint("CALIBRATION", status="SELECTED" if cutoff is not None else "NO_SAFE_THRESHOLD",
               units="nats per hidden letter", grid=grid, cutoff=cutoff,
               latest_calibration_source_step=LAST_CALIBRATION_STEP, cases=calibration)
    if cutoff is None:
        return checkpoint("STAGE0", status="NO_SAFE_THRESHOLD", cutoff=None)
    stage("HOLDOUT_START", 180)
    held, extras = archive_partition(views, earlier, old, calibration=False)
    total = counts(held, cutoff)
    named = held[SUFFIX_CONTROL]
    assert named["primary"]["correct"] == 1006
    added = grid[cutoff]["correct_added"] + total["correct_added"]
    passed = not total["wrong"] and added > 0
    checkpoint("HOLDOUT", status="PASS" if passed else "FAIL", cutoff=cutoff, totals=total,
               named_control=SUFFIX_CONTROL, cases=held, pinned_archive_views=extras)
    return checkpoint("STAGE0", status="QUALIFIED" if passed else "FAIL", cutoff=cutoff,
                      correct_added=added, holdout=total, calibration=grid[cutoff],
                      relocated_archive_pins=RELOCATED)


if __name__ == "__main__":
    setup()
    calibrate()

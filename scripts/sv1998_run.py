"""Intake, development freeze, held-out pilot and gated single Eye reading."""

import argparse
from collections import Counter
from datetime import datetime, timezone
from functools import cache
from itertools import product
import json
from pathlib import Path
from shutil import disk_usage
from statistics import median
from subprocess import check_output
import sys
from time import CLOCK_UPTIME_RAW, clock_gettime

import numpy as np

from ft1578_runtime import ROOT, pin, verify
from sz1996_practice import BOOK_PROTOCOL, BOOKS, GEOMETRY, LANGUAGES, book_specs, corpora, digest, geometry, read
from sv1998_practice import Sheets
from sv1998_stat import DEPTHS, N, ORDER_PATH, Screen, cutoff, grade, leaders, orders, tail_counts
from vd1852_stat import trie_pairs

OUT = Path("results/sepvalue_1998_20261128")
ARCHIVE = Path("results/valuedeck_1852_20261126/STAGE0.json")
SCHEDULES = Path("results/opensched_1967_20261128/HANDOFF.json")
EYES = Path("data/derived/messages.json")
LAWS = ("W4", "L1249")
PILOT_SIZES = {8: 5, 16: 10, 32: 5}
DEVELOPMENT = dict(ordered=20, random=60)
REFERENCE_PER_LANGUAGE = 180
RANDOM_PER_LANGUAGE = 20
GATE = dict(detect16_at_least=8, null_flags_at_most=1, null_total=30)


def git(*args):
    return check_output(["git", "-c", "pack.threads=1", *map(str, args)],
                        timeout=50, text=True, cwd=ROOT).strip()


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


@cache
def start():
    return read(OUT / "START.json")


def check():
    elapsed = clock_gettime(CLOCK_UPTIME_RAW) - start()["start_awake"]
    if elapsed >= start()["limit_awake_seconds"]:
        raise TimeoutError("Reached the 9,000-second awake time limit")
    return round(elapsed, 3)


def checkpoint(stage, event, **details):
    row = dict(stage=stage, event=event, utc=utc(), awake_seconds=check(), **details)
    with (OUT / "CLOCK.jsonl").open("a") as stream:
        print(json.dumps(row, sort_keys=True), file=stream)
    print(row, flush=True)


def save(name, data):
    path = OUT / f"{name}.json"
    assert not path.exists(), path
    tmp = OUT / "generated" / f"{name}.tmp"
    tmp.parent.mkdir(exist_ok=True)
    with tmp.open("x") as stream:
        json.dump(data, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")
    tmp.replace(path)


def intake():
    checkpoint(0, "start", free_bytes=disk_usage(".").free)
    assert disk_usage(".").free >= 6 * (1 << 30)
    old = read(ARCHIVE)
    archive = old["framing"]
    layout = geometry()
    frame = layout["frame"]
    for key in ("lengths", "opening_pairs", "opening_tree"):
        assert archive[key] == frame[key]
    for key in ("names", "headers", "body_sha256"):
        assert archive[key] == layout[key]
    assert archive["directions"] == layout["physical_directions"] == 3 * (1027 + 9)
    assert sum(frame["lengths"]) == 1027
    _, menu, _, rev = orders()
    assert menu[0].tolist() == list(range(N)) and old["numeric_order_id"] == 0
    assert len(menu) * (N - 1) == old["hypotheses"] == 59040
    assert len(rev) // 2 == old["distinct_affine_order_groups"] == 360
    assert all(trie_pairs(frame["opening_pairs"], int(k)).shape[1] == v
               for k, v in old["prefix_pair_counts"].items())
    needed = ("VALUEDECK", "SPACESIZE", "POSTFORKLAW")
    assert all(term in Path("notes/EYE_FACTS.md").read_text() for term in needed)
    screen = Screen()
    data = Sheets("intake", check)
    rows, tested = [], 0
    for lang, (size, index) in product(LANGUAGES, ((8, 0), (16, 0), (16, 1), (32, 0))):
        label = f"intake/{lang}/{size}/{index}"
        glyphs, row, _ = data.draw(label, lang, size, ordered=True, audit=True)
        k = 32 if lang == "en" else 24
        if index == 0 and size == 16:
            tested += screen.audit(glyphs, k, screen.score(glyphs, (k,))[k])
        rows.append(row)
    save("STAGE0", dict(
        status="passed", body_glyphs=1027, round_trips=len(rows),
        glyphs_replayed=1027 * len(rows), hypotheses=59040, orders=720, numeric_order=0,
        distinct_reversal_classes=29520, historical_1852_prefix_pair_counts=old["prefix_pair_counts"],
        masked_pair_counts=screen.exposures, direct_score_audits=tested, rotation="(site + m) mod 83",
        archive_framing=archive, historical_receipt_checked=True, physical_framing="synthetic only",
        raw_eye_reads=0, records=rows, intake_input_pins=[pin(ROOT / p) for p in (ARCHIVE, GEOMETRY, ORDER_PATH)],
    ))
    checkpoint(0, "complete", round_trips=len(rows), hypotheses=59040, raw_eye_reads=0)


def development():
    checkpoint(1, "development_start")
    assert read(OUT / "STAGE0.json")["status"] == "passed"
    screen = Screen()
    data = Sheets("development", check)
    rows = {"ordered": [], "random": [], "shuffle": []}
    for lang, kind in product(LANGUAGES, ("ordered", "random")):
        for index in range(DEVELOPMENT[kind]):
            label = f"development/{lang}/{kind}/{index}"
            glyphs, info, _ = data.draw(label, lang, 16, ordered=kind == "ordered")
            scores = screen.score(glyphs, DEPTHS)
            rows[kind].append(dict(language=lang, index=index, **{
                str(k): grade(scores[k], info["order"], info["advance"], 0) for k in DEPTHS
            }))
            if kind == "ordered":
                shuffled, _ = data.shuffle(label, glyphs)
                maxima = screen.score(shuffled, DEPTHS)
                rows["shuffle"].append(dict(language=lang, index=index, **{
                    str(k): int(maxima[k].max()) for k in DEPTHS
                }))
    trials = {}
    for k in DEPTHS:
        key = str(k)
        random_maxima = [r[key]["maximum"] for r in rows["random"]]
        threshold = cutoff(random_maxima)
        scores = {}
        for lang in LANGUAGES:
            plants = [r[key] for r in rows["ordered"] if r["language"] == lang]
            shuffles = [r[key] for r in rows["shuffle"] if r["language"] == lang]
            scores[lang] = dict(
                detections=sum(r["planted_rank"] == 1 and r["maximum"] >= threshold for r in plants),
                rank_one=sum(r["planted_rank"] == 1 for r in plants),
                random_flags=sum(r[key]["maximum"] >= threshold for r in rows["random"] if r["language"] == lang),
                shuffle_flags=sum(v >= threshold for v in shuffles),
                median_relative_margin=(median(r["planted_score"] for r in plants) - threshold) / threshold,
            )
        values = list(scores.values())
        objective = [min(r["detections"] for r in values), -max(r["shuffle_flags"] for r in values),
                     sum(r["detections"] for r in values), -sum(r["shuffle_flags"] for r in values),
                     min(r["median_relative_margin"] for r in values), -k]
        trials[k] = dict(temporary_cutoff=threshold, by_language=scores, objective=objective)
    chosen = max(trials, key=lambda k: trials[k]["objective"])
    save("DEVELOPMENT", dict(selected_k=chosen, rows=trials, depths=DEPTHS, n=DEVELOPMENT,
                             shuffles_per_language=DEVELOPMENT["ordered"]))
    checkpoint(1, "depth_selected", k=chosen, result=trials[chosen])
    refs = {lang: [] for lang in LANGUAGES}
    for lang, index in product(LANGUAGES, range(REFERENCE_PER_LANGUAGE)):
        label = f"reference/{lang}/{index}"
        glyphs, _, _ = data.draw(label, lang, 16, ordered=False)
        refs[lang].append(int(screen.score(glyphs, (chosen,))[chosen].max()))
    maxima = refs["en"] + refs["fi"]
    threshold = cutoff(maxima)
    save("REFERENCE", dict(k=chosen, alpha=0.01, cutoff=threshold, by_language=refs,
                           histogram=Counter(maxima), tail_at_cutoff=tail_counts(threshold, maxima),
                           tail_below_cutoff=tail_counts(threshold - 1, maxima)))
    checkpoint(1, "calibration_complete", k=chosen, cutoff=threshold, references=len(maxima))


def freeze():
    checkpoint(1, "freeze_start")
    from sv1998_eye import toy_audit

    reference = read(OUT / "REFERENCE.json")
    schedule_audit = toy_audit(check)
    code = {Path(m.__file__).resolve() for m in tuple(sys.modules.values())
            if getattr(m, "__file__", None) and Path(m.__file__).resolve().is_relative_to(ROOT / "scripts")}
    code.add(ROOT / "scripts/eg1279_generator.py")
    specs = book_specs()
    sources = {label: dict(book=spec["id"], pins=[spec["raw"], spec["source_pin"]])
               for label, spec in specs.items() if label in ("en0", "en1", "fi0", "fi1")}
    for label in BOOKS["development"].values():
        pins = sources[label]["pins"]
        verify(next(record for record in pins if (ROOT / record["path"]).is_file()))
    archive_pins = (ARCHIVE, GEOMETRY, ORDER_PATH, BOOK_PROTOCOL,
                    OUT / "STAGE0.json", OUT / "DEVELOPMENT.json", OUT / "REFERENCE.json", OUT / "START.json")
    save("PROTOCOL", dict(
        version="sv1998-v1", runtime=dict(python=sys.version, numpy=np.__version__, workers=1),
        input_pins=[pin(ROOT / p) for p in archive_pins], code_pins=[pin(path) for path in sorted(code)],
        sources=sources, split=BOOKS,
        generator=("Step 1996 middle-half edited A27 corpora with step 1988 frame/tree and literal copies. "
                   "Step 1993 separated bank and exact-size space derangement. Reject a space row permitting "
                   "any adjacent double for that bank. Draw a uniform nonzero advance and conjugate all "
                   "positions by it. The reset is an independent uniform geometric order or random permutation."),
        seeds=("sv1998-v1 SHA-256 big-endian integer with labels shown in scripts. The source uses inherited "
               "pl1988-v1 seeds. Intake, development, reference and pilot have disjoint label prefixes. "
               "Stage 1 shares one source pool for development and calibration with duplicate fragments rejected."),
        statistic=("For each of all 720 archived q orders and m=1..82, count within-body equal "
                   "(q[glyph]-m*t) mod 83 pairs in the first K body cells. Exclude pairs with either end in "
                   "a copy mask. Deduplicate by later opening-tree node and the earlier clock. "
                   "The overall score is the maximum across all 59,040 hypotheses."),
        depth_selection=("Lexicographically maximize the worse-language detections, minimize the worse-language "
                         "shuffle flags, maximize pooled detections, minimize pooled shuffle flags, maximize "
                         "worse-language median relative plant margin over cutoff, then prefer shorter K. "
                         "Use development only and then disjoint reference seeds for calibration."),
        k=reference["k"], cutoff=reference["cutoff"], reference_n=2 * REFERENCE_PER_LANGUAGE,
        null_tail="Inclusive plus-one tail (1 + # maxima >= observed)/(1 + 360), flag at most .01.",
        pilot=dict(ordered_per_language=PILOT_SIZES, random16_per_language=RANDOM_PER_LANGUAGE,
                   shuffles_per_language=10, each_ordered_control_per_language=10, gate=GATE,
                   tied_rank=("Competition rank one, including the exact reversal (reverse order, 83-m). "
                              "Report both flag and rank-one detection for W4 and L1249."),
                   controls=("Shuffle each ordered size-16 parent per body, conditioning on zero doubles and "
                             "the exact per-body histogram. Keep the opening through its deepest fork glyph. "
                             "W4 and L1249 use the same source, order, advance and reader bank as their parent, "
                             "with separate conditioned move draws."),
                   grading="Seal glyph-only maxima and order/m rank-one sets before comparing to practice keys."),
        eye=dict(path=str(EYES), blob=git("ls-tree", "HEAD", EYES).split()[2],
                 schedule_path=str(SCHEDULES), schedule_blob=git("ls-tree", "HEAD", SCHEDULES).split()[2],
                 schedule_audit=schedule_audit,
                 reads=1, authorized_by="Both language-specific Stage 2 bars and owner note 0",
                 previous_information="Published nine-body lengths, opening tree and copy masks; no fresh rank score.",
                 unexamined="One masked collision maximum for the development-selected depth under Separator16.",
                 replay="Rebuild trigrams from rows, validate the archived 1852 body digest and strip one frame glyph.",
                 reporting=("Five raw hypotheses, sorted by score descending then order ID and m ascending. "
                            "For each top tie class if flagged, test initial word/site patterns and intersection with "
                            "1967 schedules at K12/18/24. One shared space site, at most 26 ordinary sites and "
                            "no cyclically adjacent reader sites in advance units until the first space. "
                            "Use 1967 relaxed schedule constraints thereafter. No move or reader map fitted.")),
        awake_limit_seconds=9000,
    ))
    checkpoint(1, "frozen_locally", pilot_drawn=False)


def published():
    checkpoint(1, "publication_check")
    revision = git("log", "-1", "--format=%H", "--", OUT / "PROTOCOL.json")
    git("fetch", "--no-tags", "origin", "main")
    git("merge-base", "--is-ancestor", revision, "FETCH_HEAD")
    assert json.loads(git("show", f"{revision}:{OUT / 'PROTOCOL.json'}")) == read(OUT / "PROTOCOL.json")
    save("ORIGIN_FREEZE", dict(revision=revision, origin_main=git("rev-parse", "FETCH_HEAD"),
                               before_pilot_draw=True, utc=utc(), awake_seconds=check()))
    checkpoint(1, "complete", revision=revision, pilot_drawn=False)


def verified():
    protocol = read(OUT / "PROTOCOL.json")
    publication = read(OUT / "ORIGIN_FREEZE.json")
    git("merge-base", "--is-ancestor", publication["revision"], publication["origin_main"])
    assert json.loads(git("show", f"{publication['revision']}:{OUT / 'PROTOCOL.json'}")) == protocol
    for spec in protocol["input_pins"] + protocol["code_pins"]:
        verify(spec)
    for label in BOOKS["pilot"].values():
        verify(next(spec for spec in protocol["sources"][label]["pins"] if (ROOT / spec["path"]).is_file()))
    return protocol, publication["revision"]


def pilot_draws():
    data = Sheets("pilot", check)
    for lang in LANGUAGES:
        for size, count in PILOT_SIZES.items():
            for index in range(count):
                label = f"pilot/{lang}/ordered/{size}/{index}"
                glyphs, info, parent = data.draw(label, lang, size, ordered=True, audit=(index == 0))
                yield f"{label}/Separator{size}", f"Separator{size}", glyphs, info
                if size == 16:
                    for law in LAWS:
                        control, meta = data.control(label, law, parent)
                        yield f"{label}/{law}", law, control, dict(info, **meta, glyph_sha256=digest(control))
                    shuffled, meta = data.shuffle(label, glyphs)
                    yield f"{label}/shuffle", "shuffle", shuffled, dict(info, **meta, glyph_sha256=digest(shuffled))
        for index in range(RANDOM_PER_LANGUAGE):
            label = f"pilot/{lang}/random/16/{index}"
            glyphs, info, _ = data.draw(label, lang, 16, ordered=False, audit=(index == 0))
            yield label, "random", glyphs, info


def pilot():
    checkpoint(2, "start")
    protocol, revision = verified()
    ref = read(OUT / "REFERENCE.json")
    maxima = ref["by_language"]["en"] + ref["by_language"]["fi"]
    k, threshold = protocol["k"], protocol["cutoff"]
    screen = Screen()
    packets, answers = {}, {}
    for tag, arm, glyphs, meta in pilot_draws():
        packets[tag], answers[tag] = glyphs, dict(meta, arm=arm)
    assert len(packets) == 140
    checkpoint(2, "draws_complete", sheets=len(packets), freeze=revision)
    sealed = {}
    for tag, glyphs in packets.items():
        check()
        scores = screen.score(glyphs, (k,))[k]
        maximum = int(scores.max())
        tied = [(int(order), int(index)+1) for order, index in np.argwhere(scores == maximum)]
        tail = tail_counts(maximum, maxima)
        flag = tail[0] * 100 <= tail[1]
        assert flag == (maximum >= threshold)
        sealed[tag] = dict(maximum=maximum, rank_one=tied, tail=tail, flag=flag)
    save("PILOT_SCORES", dict(freeze=revision, k=k, scores=sealed))
    checkpoint(2, "scores_sealed", sheets=len(sealed), seal=pin(ROOT / OUT / "PILOT_SCORES.json")["sha256"])
    locked = read(OUT / "PILOT_SCORES.json")["scores"]
    cohort = ("Separator8", "Separator16", "Separator32", "random", "shuffle", *LAWS)
    results = {lang: {arm: dict(n=0, flags=0, rank_one=0, detected=0) for arm in cohort} for lang in LANGUAGES}
    details = {}
    for tag, info in answers.items():
        row = locked[tag]
        cell = results[info["language"]][info["arm"]]
        # Null tags have no planted hypothesis for the purpose of the gate.
        correct = (info["arm"] not in ("random", "shuffle")
                   and [info["order"], info["advance"]] in row["rank_one"])
        cell["n"] += 1
        cell["flags"] += row["flag"]
        cell["rank_one"] += correct
        cell["detected"] += correct and row["flag"]
        details[tag] = dict(info, planted_rank_one=correct, flag=row["flag"], detected=correct and row["flag"])
    gate = {}
    for lang, rows in results.items():
        assert [rows[arm]["n"] for arm in cohort] == [5, 10, 5, 20, 10, 10, 10]
        null_flags = rows["random"]["flags"] + rows["shuffle"]["flags"]
        detected = rows["Separator16"]["detected"]
        gate[lang] = dict(ordered_detections=detected, null_flags=null_flags,
                          passed=detected >= GATE["detect16_at_least"] and null_flags <= GATE["null_flags_at_most"])
    passed = all(row["passed"] for row in gate.values())
    save("STAGE2", dict(freeze=revision, k=k, cutoff=threshold, summary=results, gate=gate, passed=passed,
                        seal=pin(ROOT / OUT / "PILOT_SCORES.json"), records=details, raw_eye_reads=0,
                        known_key_round_trips=120, roundtrip_glyphs=120 * 1027))
    checkpoint(2, "complete", passed=passed, gate=gate, raw_eye_reads=0)
    if not passed:
        save("STAGE3", dict(status="closed_by_practice_gate", raw_eye_reads=0, readable_text=False))
        checkpoint(3, "skipped", reason="held-out practice gate", raw_eye_reads=0)


def eye():
    from sv1998_eye import checked_json, opening_checks, replay

    checkpoint(3, "start")
    protocol, revision = verified()
    pilot_result = read(OUT / "STAGE2.json")
    assert pilot_result["passed"] and pilot_result["freeze"] == revision
    verify(pilot_result["seal"])
    assert not (OUT / "STAGE3.json").exists()
    save("EYE_ACCESS", dict(freeze=revision, access_limit=1, read_start_utc=utc(), path=str(EYES)))
    archive = read(OUT / "STAGE0.json")["archive_framing"]
    glyphs = replay(EYES.read_bytes(), protocol["eye"]["blob"], archive)
    k = protocol["k"]
    scores = Screen().score(glyphs, (k,))[k]
    top = leaders(scores)
    maximum = top[0]["score"]
    refs = read(OUT / "REFERENCE.json")["by_language"]
    tail = tail_counts(maximum, refs["en"] + refs["fi"])
    flag = tail[0] * 100 <= tail[1]
    assert flag == (maximum >= protocol["cutoff"])
    result = dict(freeze=revision, status="exploratory", body_glyphs=sum(map(len, glyphs)),
                  raw_eye_reads=1, maximum=maximum, tail=tail, flag=flag, top_five=top,
                  maximum_ties=int((scores == maximum).sum()), readable_text=False)
    save("EYE_SCORE", result)
    checks = []
    if flag:
        reversals = orders()[3]
        handoff = checked_json(SCHEDULES.read_bytes(), protocol["eye"]["schedule_blob"])
        for h in leaders(scores, result["maximum_ties"]):
            if h["order"] < reversals[h["order"]]:
                checks.append(opening_checks(glyphs, h, handoff, check))
    save("STAGE3", dict(**result, opening_checks=checks))
    checkpoint(3, "complete", maximum=maximum, tail=tail, flag=flag, raw_eye_reads=1)


def main():
    actions = dict(intake=intake, development=development, freeze=freeze, published=published,
                   pilot=pilot, eye=eye)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=actions)
    actions[parser.parse_args().stage]()


if __name__ == "__main__":
    main()

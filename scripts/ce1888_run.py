"""Replay the release, gate flank persistence on practice, then score once."""

import argparse
from collections import Counter
from datetime import datetime, timezone
from fractions import Fraction
import json
import shutil
from statistics import median
import subprocess
import time
from unittest.mock import patch

import es1884_rebuild
from cc1886_chart import Chart, edge_of
from es1884_build import committed_rows, cpu
from es1884_load import (LENGTHS, ROOT, digest, labels_for, letter_records, load_eye, pin, read)
from fs1883_sources import ALPHABET, encode, rng

from ce1888_practice import (KEY_ATTEMPTS, LANGUAGES, LAWS, SEED, SHUFFLE_ATTEMPTS, SOURCE_ATTEMPTS,
                            books_for, case, make_key, with_key)
from ce1888_score import (BANDS, agrees, chart_for, charts_for, observations, probe_side,
                         release_cells, tally, trimmed_windows)


OUT = ROOT / "results/chartedge_1888_20261127"
WORK = OUT / "generated"
PARENT = ROOT / "results/eyesupply_1884_20261127/EYE_SUPPLY.json"
REVISED = ROOT / "results/chartcheck_1886_20261127/EYE_SUPPLY_R.json"
GLYPHS = ROOT / "data/derived/trigrams.csv"
PARENT_COMMIT = "38e4522b5"
PILOT_N = 10
MAIN_N = 40
AUC_BAR = 0.8
SMALL = ("L1249", "W4")
START = read(OUT / "START.json")
CLOCK = OUT / "CLOCK.jsonl"
PRIOR_CPU = sum(r.get("command_cpu_seconds", 0) for r in
                map(json.loads, CLOCK.read_text().splitlines())) if CLOCK.exists() else 0.


def write(name, values, *, compact=False):
    path = OUT / name
    tmp = WORK / f"{name}.tmp"
    tmp.write_text(json.dumps(values, sort_keys=True, indent=None if compact else 2,
                              separators=(",", ":") if compact else None, allow_nan=False) + "\n")
    tmp.replace(path)


def timing():
    return dict(utc=datetime.now(timezone.utc).isoformat(),
                awake_seconds=round(time.clock_gettime(time.CLOCK_UPTIME_RAW) - START["awake_start"], 4),
                cpu_seconds=round(PRIOR_CPU + cpu(), 5), free_bytes=shutil.disk_usage(ROOT).free)


def check():
    stamp = timing()
    if stamp["awake_seconds"] >= START["awake_cap_seconds"]:
        raise TimeoutError("9,000 awake-second limit reached")
    if stamp["cpu_seconds"] >= START["cpu_cap_seconds"]:
        raise TimeoutError("4,000 CPU-second limit reached")
    if stamp["free_bytes"] < 6 * 2**30:
        raise RuntimeError("Free disk below 6 GiB")
    return stamp


def checkpoint(event, **fields):
    record = dict(event=event, **timing(), **fields)
    with CLOCK.open("a") as stream:
        stream.write(json.dumps(record, sort_keys=True) + "\n")
    print(json.dumps(record, sort_keys=True), flush=True)


def detectors():
    with patch.object(es1884_rebuild, "WORK", WORK):
        return es1884_rebuild.Detectors()


def read_glyphs():
    raw = GLYPHS.read_bytes()
    return committed_rows(raw)[1], pin(GLYPHS, raw)


def oracle_states(text, key):
    """Push each physical slot independently of the encoder's pull implementation."""
    reset, moves, _ = key
    pushes = []
    for move in moves:
        destination = [None] * len(reset)
        for new_slot, predecessor in enumerate(move):
            destination[(predecessor + 1) % len(reset)] = new_slot
        pushes.append(destination)
    result = []
    for body in text:
        state = reset[:]
        states = []
        for h in body:
            states.append(state)
            next_state = [None] * len(state)
            for card, dst in zip(state, pushes[ALPHABET.index(h)], strict=True):
                next_state[dst] = card
            state = next_state
        result.append(states)
    return result


def physical_controls(windows):
    # A fresh arrow before a collision can locate the anchor, without joining the score chart.
    rows = [[0, 1, 2, 0, 0], [3, 4, 5, 2, 3]]
    window = dict(i=0, j=1, s=0, t=0, n=2)
    chart = chart_for(rows, window, set())
    assert probe_side(rows, window, chart, 1, set()) == 3
    assert probe_side(rows, window, chart, -1, set()) is None
    assert agrees(chart, 0, 3) and not agrees(chart, 2, 5)
    assert chart_for(rows, dict(window, n=4), set()) is None

    results = {}
    for law in LAWS:
        equal = different = runs = 0
        for k in range(8):
            check()
            label = f"{SEED}/physical/{law}/{k}"
            generator = rng(f"{label}/source")
            text = ["".join(generator.choices(ALPHABET, k=n)) for n in LENGTHS]
            if k < 4:
                for w in windows:
                    i, s, j, t, n = (w[axis] for axis in ("i", "s", "j", "t", "n"))
                    text[j] = text[j][:t] + text[i][s:s + n] + text[j][t + n:]
            key = make_key(law, label)
            rows = with_key(text, key)
            if law != "W6":
                assert rows == encode(text, law, label)
            states = oracle_states(text, key)
            readers = key[2]
            assert all(rows[i][p] == deck[readers[ALPHABET.index(text[i][p])]]
                       for i, body in enumerate(states) for p, deck in enumerate(body))
            for w in windows:
                i, j, d = w["i"], w["j"], w["t"] - w["s"]
                previous = None
                for p in range(max(0, -d), min(LENGTHS[i], LENGTHS[j] - d)):
                    q = p + d
                    full = dict(zip(states[i][p], states[j][q], strict=True))
                    same = text[i][p] == text[j][q]
                    assert agrees(full, rows[i][p], rows[j][q]) == same, (law, i, p, j, q)
                    if previous is not None:
                        assert full == previous
                        runs += 1
                    equal += same
                    different += not same
                    previous = full if same else None
        results[law] = dict(decks=8, agreeing_positions=equal, differing_positions=different,
                            equal_letter_chart_carry_checks=runs)
    return results


def stage0():
    old = load_eye(PARENT, verify_receipts=True)
    bundle = load_eye(REVISED, verify_receipts=True)
    assert bundle["header"]["chart_release"]["released_record"]["id"] == "es1884-0587"
    drop = bundle["header"]["chart_release"]["released_record"]
    assert [r for r in old["constraints"] if r["id"] != drop["id"]] == bundle["constraints"]
    assert drop in old["constraints"] and old["windows"] == bundle["windows"]
    for path in (PARENT, REVISED, GLYPHS):
        assert not subprocess.run(["git", "diff", "--quiet", PARENT_COMMIT, "--", str(path)]).returncode
    rows, glyph_pin = read_glyphs()
    assert glyph_pin == bundle["header"]["receipts"]["glyphs"]
    native = detectors()
    archived = [tuple(w[k] for k in es1884_rebuild.WINDOW_FIELDS) for w in bundle["windows"]]
    assert native.scan(rows) == sorted(archived) and len(archived) == 18
    prior_edges = [edge_of(r) for r in old["constraints"] if r["class"] == "window"]
    edges = [edge_of(r) for r in bundle["constraints"] if r["class"] == "window"]
    checker = Chart(rows, native)
    assert [list(p) for p in checker.pairs] == bundle["header"]["opening_pairs"]
    assert not checker.passes(prior_edges) and checker.passes(edges)
    assert charts_for(rows, trimmed_windows(bundle), release_cells(bundle)) is not None
    classes = len(set(labels_for(letter_records(bundle))))
    assert classes == 918 and len(edges) == 148
    write("STAGE0.json", dict(
        origin_commit=PARENT_COMMIT, windows_replayed=len(archived), original_chart_passes=False,
        released=drop["id"], released_cells=drop["cells"], revised_edges=len(edges),
        revised_chart_passes=True, hard_letter_classes=classes, glyph_source=glyph_pin,
        physical=physical_controls(trimmed_windows(bundle)),
        ledger=dict(paths=["notes/IDEAS.md", "notes/EYE_FACTS.md", "notes/pending/",
                           "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md",
                           "notes/PASSAGE_CONTEXT_INDEPENDENT_REBUILD_20261029.md"],
                    prior_calibrated_rate=False, atlas="Both side directions, first forward or inverse conflict. The earlier atlas did not calibrate persistence with practice move laws.")))


def pins():
    paths = [
        "scripts/ce1888_score.py", "scripts/ce1888_practice.py", "scripts/ce1888_run.py",
        "scripts/cc1886_chart.py", "scripts/cc1886_run.py", "scripts/eg1279_detect.cpp",
        "scripts/es1884_practice.py", "scripts/es1884_load.py", "scripts/fs1883_sources.py",
        "scripts/el1774_model.py", "scripts/fm1577_common.py", "scripts/nj1775_model.py",
        "results/treescan_1875_20261126/generated/ts1875_pg3361.txt",
        "results/treescan_1875_20261126/generated/ts1875_pg49600.txt",
    ]
    return [pin(p) for p in paths] + [pin(REVISED)]


def prepare():
    path = OUT / "PILOT_PROTOCOL.json"
    if path.exists():
        raise RuntimeError(f"Pilot protocol already frozen at {path}")
    write("PILOT_PROTOCOL.json", dict(
        seeds=SEED, languages=LANGUAGES, laws=LAWS, cases_per_arm=PILOT_N, books={"English": 3361, "Finnish": 49600},
        cap=dict(keys=KEY_ATTEMPTS, sources=SOURCE_ATTEMPTS, shuffles=SHUFFLE_ATTEMPTS),
        geometry="All 18 exact 9-trimmed coordinate windows. The 1886 natural copied passage with 1–3 consecutive substitutions is retained, and raw-window source equalities are projected except at edited E5 cells. Accept only injective trimmed charts and the archived 1886 blind split hit. Geometry only selection; first admitted key.",
        frame="Zero-based glyphs after stripping the header. Windows and mask use the 9-glyph trim.",
        anchor="On each side, walk adjacent-outward with a temporary bijection until the first forward or inverse collision. Freeze the trimmed chart for all scoring. Boundary-only sides have no anchor.",
        mask="Skip the released tie's endpoints in chart construction, anchor walking and tests. Omit both endpoints of pairs if either is in any trimmed window, or outside its body. Offset 1 is the first position after the collision.",
        statistic="For each nonempty side, own-chart match fraction minus mean fraction applying charts disjoint in both message IDs. Undefined arrows count as misses. Average the side differences equally across all 18 windows. A case with no eligible side scores zero.",
        primary_offsets=[1, BANDS["primary"]], fallback_offsets=[1, BANDS["variant"]],
        pilot_rule="One untouched set of 10 decks per arm. Tie-half AUC with high score favoring the small law. Require all four ordered L1249/free and W4/free comparisons in both languages to meet the bar. Use 1–6 on the same held-out decks only after 1–12 fails. Stop on two failures.",
        held_out_auc_bar=AUC_BAR, inputs=pins()))


def verify_pins(protocol):
    assert all(pin(r["path"]) == r for r in protocol["inputs"])


def auc(positive, negative):
    pairs = [(p, n) for p in positive for n in negative]
    return sum((int(p > n) + Fraction(p == n, 2) for p, n in pairs), Fraction()) / len(pairs)


def anchor_counts(sides):
    counts = Counter()
    for row in sides:
        delta = row["exterior_from_raw"]
        counts["no_conflict"] += delta is None
        counts["before_raw_edge"] += delta is not None and delta < 0
        counts["at_raw_edge"] += delta == 0
        counts["past_raw_edge"] += delta is not None and delta > 0
    return dict(counts)


def collect(phase, selected=None, cutoff=None):
    bundle = load_eye(REVISED)
    raw, windows, released = bundle["windows"], trimmed_windows(bundle), release_cells(bundle)
    opening = [tuple(pair) for pair in bundle["header"]["opening_pairs"]]
    books = books_for(opening, phase)
    native = detectors()
    n = PILOT_N if phase == "pilot" else MAIN_N
    tags = BANDS if selected is None else {selected: BANDS[selected]}
    arms = {}
    for lang in LANGUAGES:
        for law in LAWS:
            arm = f"{lang}/{law}"
            items = []
            for k in range(n):
                label = f"{SEED}/{phase}/{arm}/{k}"
                natural, shuffle, metadata = case(books[lang], opening, raw, windows, released, native,
                                                  label, law, k, phase == "main", check)
                item = dict(metadata)
                for name, deck in (("natural", natural), ("shuffle", shuffle)):
                    if deck is None:
                        continue
                    sides = observations(deck["rows"], windows, released, deck["charts"])
                    item[name] = {tag: tally(sides, band, deck["text"]) for tag, band in tags.items()}
                    item[name]["anchor_counts"] = anchor_counts(sides)
                    item[name]["glyph_sha256"] = digest(deck["rows"])
                items.append(item)
            arms[arm] = items
            fields = dict(arm=arm, cases=len(items), key_attempts=sum(r["attempts"]["keys"] for r in items),
                          maximum_source_index=max(r["source"] for r in items))
            if phase == "main":
                report = dict(cases=items, summary=summarize(items, selected, cutoff))
                write(f"MAIN_{lang.upper()}_{law.upper()}.json", report, compact=True)
            else:
                write("PILOT_CASES.json", arms, compact=True)
            checkpoint(f"{phase}_arm", **fields)
    return arms


def score_values(items, tag, kind="natural"):
    return [r[kind][tag]["score"] for r in items]


def pilot():
    if any((OUT / p).exists() for p in ("PILOT.json", "PILOT_CASES.json")):
        raise RuntimeError("Pilot already exists; preserve the frozen outputs")
    verify_pins(read(OUT / "PILOT_PROTOCOL.json"))
    arms = collect("pilot")
    rounds = {}
    selected = None
    for tag in BANDS:
        rates = {}
        for lang in LANGUAGES:
            for law in SMALL:
                rates[f"{lang}/{law}"] = float(auc(score_values(arms[f"{lang}/{law}"], tag),
                                                   score_values(arms[f"{lang}/free"], tag)))
        rounds[tag] = rates
        if min(rates.values()) >= AUC_BAR:
            selected = tag
            break
    cutoff = max(s for lang in LANGUAGES for s in score_values(arms[f"{lang}/free"], selected)) if selected else None
    write("PILOT.json", dict(aucs=rounds, selected=selected, proposed_cutoff=cutoff,
                            bar=AUC_BAR, samples_per_arm=PILOT_N, cases=pin(OUT / "PILOT_CASES.json"),
                            eye_score_computed=False))
    print(json.dumps(dict(aucs=rounds, selected=selected, proposed_cutoff=cutoff)), flush=True)


def freeze():
    if (OUT / "PROTOCOL.json").exists():
        raise RuntimeError("Main protocol already frozen")
    prior = read(OUT / "PILOT_PROTOCOL.json")
    verify_pins(prior)
    p = read(OUT / "PILOT.json")
    assert p["selected"] is not None and p["cases"] == pin(OUT / "PILOT_CASES.json")
    write("PROTOCOL.json", dict(
        inputs=prior["inputs"], pilot_protocol=pin(OUT / "PILOT_PROTOCOL.json"), pilot=pin(OUT / "PILOT.json"),
        selected=p["selected"], test_offsets=[1, BANDS[p["selected"]]], cutoff=p["proposed_cutoff"],
        cutoff_rule="Strictly above the maximum score in the two pilot free arms.",
        sample_size_per_arm=MAIN_N, seeds=f"{SEED}/main",
        matched_shuffle="Same reset and move rows, copy-class geometry, row multisets, openings and edits. Shuffle all unfixed copy classes with identical body-multiplicity signatures. Accept only injective trimmed charts and a blind split from the archived rule. If no paired shuffle is admitted within the cap, continue the key/source sequence.",
        interpretation="One exploratory Eye score, after synthetic calibration. If inside both pooled natural ranges for L1249/W4 and free, the test cannot tell. Report transfer conditional on the practice recipes. W6 remains a separate comparison.",
        odds="Likelihood ratio for the observed hit or miss at the cutoff, equal priors over language and law within a side, with Jeffreys counts (hits + 0.5)/(n + 1) per arm. Printable as an odds multiplier, not an unconditional posterior.",
        supply="Only if the Eye score strictly exceeds the maximum natural free score. Deduplicate actual mapped cell pairs, retain all window/offset provenance and list practice match precision per offset."))


def require_pushed():
    protocol = read(OUT / "PROTOCOL.json")
    verify_pins(protocol)
    for key in ("pilot", "pilot_protocol"):
        assert pin(protocol[key]["path"]) == protocol[key]
    relative = (OUT / "PROTOCOL.json").relative_to(ROOT)
    committed = subprocess.check_output(["git", "show", f"origin/main:{relative}"])
    assert committed == (OUT / "PROTOCOL.json").read_bytes()
    return protocol


def summarize(items, tag, cutoff):
    result = {}
    for name in ("natural", "shuffle"):
        scores = sorted(score_values(items, tag, name))
        x = [r[name][tag] for r in items]
        precision = [[sum(t["precision"][o][k] for t in x) for k in (0, 1)]
                     for o in range(BANDS[tag])]
        hits = sum(s > cutoff for s in scores)
        anchors = Counter()
        for r in items:
            anchors.update(r[name]["anchor_counts"])
        result[name] = dict(n=len(scores), hits=hits, rate=hits / len(scores), scores=scores,
                            minimum=min(scores), median=median(scores), maximum=max(scores),
                            median_positions=median(t["positions"] for t in x),
                            median_sides=median(t["sides"] for t in x),
                            anchor_counts=dict(anchors), precision=precision)
    return result


def main_calibration():
    if (OUT / "MAIN.json").exists():
        raise RuntimeError("Main calibration already exists")
    protocol = require_pushed()
    selected, cutoff = protocol["selected"], protocol["cutoff"]
    arms = collect("main", selected, cutoff)
    write("MAIN.json", dict(cutoff=cutoff, selected=selected, protocol=pin(OUT / "PROTOCOL.json"),
                            by_arm={k: summarize(v, selected, cutoff) for k, v in arms.items()}))


def range_for(summaries, laws):
    selected = [v["natural"] for k, v in summaries.items() if k.split("/")[1] in laws]
    return [min(v["minimum"] for v in selected), max(v["maximum"] for v in selected)]


def likelihood(summaries, laws, hit):
    selected = [v["natural"] for k, v in summaries.items() if k.split("/")[1] in laws]
    probs = [(v["hits"] + 0.5) / (v["n"] + 1) for v in selected]
    return sum(p if hit else 1 - p for p in probs) / len(probs)


def eye():
    if (OUT / "EYE.json").exists():
        raise RuntimeError("Single Eye reading already recorded")
    protocol = require_pushed()
    main = read(OUT / "MAIN.json")
    assert main["protocol"] == pin(OUT / "PROTOCOL.json")
    bundle = load_eye(REVISED)
    windows, released = trimmed_windows(bundle), release_cells(bundle)
    rows, source = read_glyphs()
    assert source == bundle["header"]["receipts"]["glyphs"]
    charts = charts_for(rows, windows, released)
    assert charts is not None
    sides = observations(rows, windows, released, charts)
    measured = tally(sides, BANDS[protocol["selected"]])
    score = measured["score"]
    arms = main["by_arm"]
    ranges = {k: range_for(arms, laws) for k, laws in
              (("small", SMALL), ("W6", ("W6",)), ("free", ("free",)))}
    inside = {k: x <= score <= y for k, (x, y) in ranges.items()}
    hit = score > protocol["cutoff"]
    candidates = defaultdict(list)
    grade = score > ranges["free"][1]
    if grade:
        for side in sides:
            for t in side["tests"]:
                if t["mapped"] and t["offset"] <= BANDS[protocol["selected"]]:
                    candidates[t["cells"]].append(dict(window=side["window"], side=side["direction"],
                                                       offset=t["offset"]))
    write("EYE.json", dict(scope="EXPLORATORY", source=source, measured=measured, natural_ranges=ranges,
                          inside_ranges=inside, cutoff=protocol["cutoff"], hit=hit,
                          small_vs_free_odds_multiplier=likelihood(arms, SMALL, hit) / likelihood(arms, ("free",), hit),
                          w6_vs_free_odds_multiplier=likelihood(arms, ("W6",), hit) / likelihood(arms, ("free",), hit),
                          anchor_counts=anchor_counts(sides), stage3_eligible=grade,
                          candidates=[dict(cells=c, evidence=v) for c, v in sorted(candidates.items())],
                          cannot_tell=inside["small"] and inside["free"], readable_text=False))
    print(json.dumps(dict(score=score, inside=inside, hit=hit, stage3=grade)), flush=True)


def supply():
    eye_receipt = read(OUT / "EYE.json")
    if not eye_receipt["stage3_eligible"]:
        write("STAGE3.json", dict(status="skipped", reason="Eye score did not exceed the natural free range"))
        return
    bundle = load_eye(REVISED)
    main = read(OUT / "MAIN.json")
    source = pin(OUT / "EYE.json")
    bundle["header"]["receipts"]["flank"] = source
    hard = letter_records(bundle)
    original_classes = len(set(labels_for(hard)))
    current = {edge_of(r) for r in bundle["constraints"] if r["relation"] == "letter_equal"}
    bands = BANDS[main["selected"]]
    precision = {}
    for k in range(bands):
        rows = {arm: v["natural"]["precision"][k] for arm, v in main["by_arm"].items()}
        correct, total = map(sum, zip(*[r for arm, r in rows.items() if arm.split("/")[1] in SMALL]))
        precision[str(k + 1)] = dict(small_counts=[correct, total],
                                     small_precision=correct / total if total else None, per_arm=rows)
    records = []
    for item in eye_receipt["candidates"]:
        edge = edge_of(item)
        if edge in current:
            continue
        details = item["evidence"]
        records.append(dict(id=f"ce1888-{len(records) + 1:04}", **{"class": "soft"},
                            kind="soft-equal", relation="letter_equal", treatment="soft",
                            source="flank", receipt_sha256=source["sha256"], source_step=1888,
                            cells=item["cells"], window_ids=sorted({p["window"] for p in details}),
                            evidence=details))
    merged = original_classes - len(set(labels_for([*hard, *records])))
    bundle["constraints"] = records
    bundle["header"]["flank_calibration"] = dict(view="Optional flank ties only", precision_by_offset=precision,
                                                starting_hard_classes=original_classes, merged_classes=merged,
                                                conditional_on=pin(OUT / "MAIN.json"))
    write("FLANK_TIES.json", bundle, compact=True)
    loaded = load_eye(OUT / "FLANK_TIES.json", verify_receipts=True)
    assert len(letter_records(loaded, "soft")) == len(records)
    assert len(set(labels_for([*hard, *letter_records(loaded, "soft")]))) == original_classes - merged
    write("STAGE3.json", dict(status="complete", unique_chart_matches=len(eye_receipt["candidates"]),
                             new_ties=len(records), merged_classes=merged, resulting_classes=original_classes - merged,
                             bundle=pin(OUT / "FLANK_TIES.json")))


def main():
    commands = dict(stage0=stage0, prepare=prepare, pilot=pilot, freeze=freeze,
                    main=main_calibration, eye=eye, supply=supply)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=commands)
    args = parser.parse_args()
    check()
    checkpoint(f"{args.stage}_start")
    status = "failed"
    try:
        commands[args.stage]()
        status = "complete"
    finally:
        checkpoint(f"{args.stage}_checkpoint", status=status, command_cpu_seconds=round(cpu(), 5))


if __name__ == "__main__":
    main()

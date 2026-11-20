"""Run the Noita readability replay, calibration and published-floor audit."""
from collections import Counter, defaultdict
from functools import cache
from hashlib import sha256
from itertools import accumulate
import json
import math
import os
from pathlib import Path
from random import Random
import signal
import sys
import time

# The frozen source helpers import several historical modules. Restore these
# paths after imports so this run's temporary files stay in its own directory.
import sf1526_archive as arc
import sf1526_floor as floor
import sf1526_references as refs
import sf1526_sources as sources

WORK, OUT, ASSETS = arc.WORK, arc.OUT, arc.C1_ASSETS
START = OUT / "START.json"
NAMED = {"1516-fresh/en0", "1523-fresh/en1", "1523-fresh/fi1"}
RUNG = {name: tuple(round(n * numerator / denominator) for n in arc.LENGTHS)
        for name, (numerator, denominator) in (("2/5", (2, 5)), ("7/18", (7, 18)))}
MARGIN = 0.015
DRAW_SEED = 1526097

os.environ.update(TMPDIR=str(WORK / "tmp"), TMP=str(WORK / "tmp"), TEMP=str(WORK / "tmp"),
                  XDG_CACHE_HOME=str(WORK / "cache"))


def write(path, value):
    text = arc.encoded(value)
    tmp = path.with_suffix(".tmp")
    tmp.write_bytes(text)
    tmp.replace(path)


def file_pin(path):
    raw = path.read_bytes()
    path = path.relative_to(arc.ROOT) if path.is_relative_to(arc.ROOT) else path
    return dict(path=str(path), bytes=len(raw), sha256=sha256(raw).hexdigest())


def headroom():
    start = arc.read(START)
    elapsed = time.clock_gettime(time.CLOCK_UPTIME_RAW) - start["clock_start"]
    if not 0 <= elapsed < start["limit_seconds"]:
        raise TimeoutError(f"Step 1526 awake deadline exceeded at {elapsed:.1f}s")
    return elapsed


def checkpoint(name, **fields):
    value = dict(utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                 awake_seconds=headroom(), **fields)
    write(OUT / f"{name}.json", value)
    return value


def archive():
    with_readers = refs.withheld_opened()
    two = refs.floor_opened(arc.TWO)
    panels = (
        (lambda: arc.pool30("FRESH"), refs.thirty_opened()),
        (lambda: arc.pool_pins("DEV", with_readers), with_readers),
        (lambda: arc.pool_pins("FRESH", {}), None),
        (lambda: arc.pool_floor(arc.SEVEN, "DEV"), two),
        (lambda: arc.pool_floor(arc.SEVEN, "FRESH"), refs.floor_opened(arc.SEVEN)),
        (lambda: arc.pool30("PILOT"), {}),
        (lambda: arc.pool30("DEV"), {}),
        (lambda: arc.pool_floor(arc.SEVEN, "PILOT"), two),
        (lambda: arc.pool_pins("PILOT_EN1", with_readers), with_readers),
        (lambda: arc.pool_floor(arc.TWO, "FRESH"), two),
        (arc.pool_readers, with_readers),
    )
    for load, references in panels:
        headroom()
        cases = load()
        if references is None:
            refs.fresh_withheld(cases)
        for case in cases:
            if references and case.reference is None:
                case.reference = references.get(case.label)
            yield case


def variant_changes(variants):
    first = variants[0]
    others = [{i: x for i, (x, y) in enumerate(zip(data, first, strict=True)) if x != y}
              for data in variants]
    return first, others


def count_function(case):
    if case.reference is not None:
        @cache
        def count(text):
            return (sum(x == y for x, y in zip(text, case.reference, strict=True)),)
    elif case.variants:
        baseline, changes = variant_changes(case.variants)

        @cache
        def count(text):
            original = sum(x == y for x, y in zip(text, baseline, strict=True))
            return tuple(original + sum((text[i] == new) - (text[i] == baseline[i])
                                        for i, new in variant.items()) for variant in changes)
    else:
        def count(text):
            if not case.null:
                raise RuntimeError(f"Opened reference unavailable for {case.id}")
            return ()
    return count


def range_json(values):
    return None if not values else [min(values), max(values)]


def quality_data(flat, case):
    mean, worst = floor.c1_quality(arc.split(flat), case.template.case, ASSETS, case.language)
    old_guard = arc.read(floor.GUARDS)["cutoffs"]["worst_message"][case.language]
    return dict(mean4=mean, worst4=worst, fails_global=mean < arc.FLOOR, fails_worst=worst < old_guard)


def quality_bounds(scores):
    return {name: range_json([s[name] for s in scores]) for name in scores[0]}


def diagnose(case, pool, row, count):
    if case.null or not pool or row is not None:
        return None
    best = max(max(count(r["flat"])) for r in pool)
    if best < 1007:
        return None
    actual = (case.reference,) if case.reference is not None else case.variants
    chosen = []
    for index in range(len(actual)):
        r = min(pool, key=lambda r: (-count(r["flat"])[index], -r["S"], r["rank"]))
        chosen.append(r)
    by_digest = {r["text_sha256"]: r for r in chosen}
    return dict(best_correct=range_json([count(r["flat"])[i] for i, r in enumerate(chosen)]),
                best=quality_bounds([quality_data(r["flat"], case) for r in by_digest.values()]),
                best_digests=list(by_digest), planted=quality_bounds([quality_data(text, case) for text in actual]),
                planted_references=len(actual))


def parity(case, pool, row, rule):
    guards = arc.read(floor.GUARDS)["cutoffs"]["worst_message"]
    def reproduce_guard(entry):
        q = quality_data(entry["flat"], case)
        assert math.isclose(q["mean4"], entry["old4"], abs_tol=1e-10, rel_tol=0)
        return q["worst4"] - guards[case.language]

    replayed, route = floor.select(pool, case.fallback, lambda item: item["old4"] >= arc.FLOOR,
                                   old_guard=reproduce_guard)
    assert (replayed is None) == (row is None) and rule == route, case.id
    if row is not None:
        assert replayed["text_sha256"] == row["text_sha256"] and replayed["rank"] == row["rank"], case.id


def position_groups(prefix):
    start = 0
    for m, (known, size) in enumerate(zip(prefix, arc.LENGTHS, strict=True)):
        for i in range(known, size):
            yield start + i, f"{m}:{10 * (i - known) // (size - known)}"
        start += size


def add_profile(row, reference, bins, positions, shifts):
    for i, (a, b) in enumerate(zip(reference, row["flat"], strict=True)):
        if a != b and a is not None:
            positions[bins[i]] += 1
            shifts[(b - a) % 27] += 1


def selection_data(row, count):
    if row is None:
        return None
    scores = count(row["flat"])
    return dict(correct=range_json(scores), text_sha256=row["text_sha256"],
                layout=row.get("layout"), rank=row["rank"], exact_messages=9,
                residuals_certified=range_json([1027 - n for n in scores]))


def verify_round_trip(case, row):
    from hy1497_packets import replay as other_replay
    packet = case.template.case.packet()
    assert arc.replay(packet, row["witness"]) == other_replay(packet, row["witness"]) == row["flat"]
    return dict(case=case.id, text_sha256=row["text_sha256"], exact_messages=len(packet["ciphertext"]),
                characters=len(row["flat"]), two_replays=True)


def stage0(*, rebuild=False):
    checkpoint("ARCHIVE_REBUILD_START" if rebuild else "STAGE0_START", status="RUNNING")
    # Step 1521 uses its predecessor freeze for development and publishes
    # those dependencies with the fresh plan.
    plan = arc.receipt(arc.PINS, "FRESH_PLAN")
    selector_pins = {"pf1474_select.py", "lf1458_grade.py", "ag1502_select.py",
                     "GUARD_THRESHOLDS.json", "lb1394_common.py"}
    for pin in plan["dependencies"]:
        if Path(pin["path"]).name in selector_pins:
            arc.checked(pin)
    controls = defaultdict(lambda: dict(positions=Counter(), shifts=Counter(), rows=0))
    decisions, diagnoses, audit = {}, {}, {}
    negative_path = WORK / "archive_negatives.jsonl"
    with negative_path.open("w") as negatives:
        for case in archive():
            headroom()
            selected, route = case.original_pick()
            decisions[case.id] = arc.reproduce(case, selected, route)
            pool = case.united()
            count = count_function(case)
            parity(case, pool, selected, route)
            if selected and not audit and case.panel == "1516-fresh":
                audit = verify_round_trip(case, selected)
            diagnosis = diagnose(case, pool, selected, count)
            if diagnosis:
                diagnoses[case.id] = diagnosis
            reference = case.reference
            if case.variants:
                baseline, changes = variant_changes(case.variants)
                variable = set().union(*(v.keys() for v in changes))
                reference = [v if i not in variable else None for i, v in enumerate(baseline)]
            stats = Counter()
            if pool or case.raw:
                prefix, _ = floor.framing(case.template.case)
                assert prefix in RUNG.values(), case.id
                positions = dict(position_groups(prefix))
                profile = controls[case.language]
                # Keep distinct archived certificates within each case even
                # when an excluded raw arm duplicates an admitted entry.
                rows = {row["flat"]: row for row in (*case.raw, *pool)}
                for row in rows.values():
                    correct = count(row["flat"])
                    kind = None
                    if case.null:
                        kind = "archived_shuffle"
                    elif max(correct) < 980:
                        kind = "certified_wrong"
                    elif min(correct) < 980 <= max(correct):
                        stats["ambiguous_980"] += 1
                    if kind:
                        stats[kind] += 1
                        negatives.write(json.dumps([case.id, case.language, prefix, kind, row["flat"].hex()],
                                                   separators=(",", ":")) + "\n")
                    if reference is not None and min(correct) >= 1007 and max(correct) < 1027:
                        add_profile(row, reference, positions, profile["positions"], profile["shifts"])
                        profile["rows"] += 1
            decisions[case.id].update(selection=selection_data(selected, count), raw_excluded=len(case.raw),
                                      control_counts=dict(stats),
                                      compatible_references=len(case.variants) or int(case.reference is not None))
            print("REPLAY", case.id, route, len(pool), dict(stats), flush=True)
    assert audit and NAMED <= diagnoses.keys()
    assert all(info["rows"] > 0 for info in controls.values())
    write(WORK / "residual_profile.json", controls)
    profile = file_pin(WORK / "residual_profile.json")
    calibration_pool = file_pin(negative_path)
    if rebuild:
        original = arc.read(OUT / "STAGE0.json")
        assert (decisions, diagnoses) == (original["decisions"], original["diagnostics"])
        assert profile == original["residual_profile"] and calibration_pool == original["calibration_pool"]
        checkpoint("ARCHIVE_REBUILD", status="PASS", pool=calibration_pool, residual_profile=profile)
        return
    checkpoint("STAGE0", status="PASS", decisions=decisions, diagnostics=diagnoses,
               known_key=audit, c1_floor=arc.FLOOR, c1_worst=arc.read(floor.GUARDS)["cutoffs"]["worst_message"],
               c1_adapter_checks=len(decisions), residual_profile=profile,
               calibration_pool=calibration_pool, no_solver_calls=True)


def watchdog_diagnostic():
    """Recheck the one excluded archived arm that contains legal texts."""
    headroom()
    arc.configured()
    directory, label = arc.TWO, "fresh_fi1"
    seal = arc.receipt(directory, "FRESH_SEAL")
    entry = arc.entry_at(arc.receipt(directory, "FRESH_ROOTS")["cases"][label], arc.LANE2)
    outputs = seal["cases"][label]
    admitted = seal["union_inputs"][label]
    original = seal["watchdog_checks"][label]["eager"]
    assert not original["admitted"]
    rows = arc.raw_floor(entry, outputs, arc.LANE2, admitted)
    assert len(rows) == original["eligible_certificates"]
    template, _ = arc.floor_archive.solution_pool(entry, {})
    reference = refs.floor_opened(directory)["fi1"]
    case = arc.Case("1498-fresh-watchdog", "fi1-eager", template, (rows,), {}, "floor",
                    reference=reference)
    selected, rule = case.original_pick()
    assert selected is None and rule == original["rule"]
    result = diagnose(case, case.united(), selected, count_function(case))
    expected = arc.receipt(directory, "FRESH_GRADE")["cases"][label]["arms"]["eager"]["best_correct"]
    assert result["best_correct"] == [expected, expected]
    checkpoint("STAGE0_ARM_CHECK", status="PASS", pool=case.id, certificates=len(rows),
               rule=rule, diagnostics=result)


def corrupt(clean, prefix, profile, count, rng):
    text = bytearray(clean)
    locations = list(position_groups(prefix))
    weight = [1 + profile["positions"].get(group, 0) for _, group in locations]
    shifts = list(range(1, 27))
    shift_weights = [1 + profile["shifts"].get(str(shift), 0) for shift in shifts]
    for _ in range(count):
        index = rng.choices(range(len(locations)), weights=weight)[0]
        position, _ = locations.pop(index)
        weight.pop(index)
        text[position] = (text[position] + rng.choices(shifts, weights=shift_weights)[0]) % 27
    return bytes(text)


def synthetic_controls(reservation):
    profile = arc.read(WORK / "residual_profile.json")
    rng = Random(DRAW_SEED)
    for book in reservation["books"]:
        headroom()
        language = book["case"][:2]
        prose = arc.normalize(arc.checked(book["body"]).read_text()).translate(arc.ENCODE).encode()
        words = prose.split(bytes((26,)))
        for prefix in RUNG.values():
            lines = []
            for size in arc.LENGTHS:
                start = rng.randrange(len(prose) - size + 1)
                lines.append(prose[start:start + size])
            clean = b"".join(lines)
            yield (language, prefix, "clean", clean)
            for n in (11, 15, 20):
                yield (language, prefix, f"residual_{n}", corrupt(clean, prefix, profile[language], n, rng))
            for _ in range(4):
                salad, shuffle = [], []
                for known, line in zip(prefix, lines, strict=True):
                    remaining = len(line) - known
                    parts, size = [], 0
                    while size < remaining:
                        word = rng.choice(words)
                        size += len(word) + bool(parts)
                        parts.append(word)
                    salad.append(line[:known] + bytes((26,)).join(parts)[:remaining])
                    shuffled = list(line[known:])
                    rng.shuffle(shuffled)
                    shuffle.append(line[:known] + bytes(shuffled))
                for name, control in (("word_salad", salad), ("shuffled_suffix", shuffle)):
                    assert tuple(map(len, control)) == arc.LENGTHS
                    yield (language, prefix, name, b"".join(control))


def quantiles(values):
    if not values:
        return None
    data = sorted(values)
    return {f"p{p:02}": data[round((len(data) - 1) * p / 100)] for p in (0, 5, 10, 50, 90, 95, 100)}


def calibrate(rows):
    winners, menu = {}, {}
    for language in ("en", "fi"):
        categories = rows[language]
        positives = [key for key in categories if key == "clean" or key.startswith("residual_")]
        negatives = [key for key in categories if key not in positives]
        total = sum(len(categories[key]) for key in positives)
        for key in ("certified_wrong", "word_salad", "shuffled_suffix"):
            assert len(categories[key]) >= total, (language, key, len(categories[key]), total)
        scored = {}
        for column, metric in enumerate(floor.FEATURES):
            good = [r[column] for key in positives for r in categories[key]]
            bad = [r[column] for key in negatives for r in categories[key]]
            threshold = math.nextafter(max(bad) + MARGIN, math.inf)
            yes = [score for score in good if score >= threshold]
            assert not any(score >= threshold for score in bad)
            scored[metric] = dict(score=metric, threshold=threshold, accepted=len(yes), positives=total,
                                  fraction=len(yes) / total, negatives=len(bad), negatives_accepted=0,
                                  highest_negative=max(bad), lowest_accepted=min(yes, default=None),
                                  achieved_margin=min(yes) - max(bad) if yes else None,
                                  positives_at_or_below_highest_negative=sum(s <= max(bad) for s in good),
                                  accepted_by_kind={key: sum(row[column] >= threshold for row in categories[key])
                                                    for key in positives},
                                  distributions={key: quantiles([r[column] for r in values])
                                                 for key, values in categories.items()})
        winners[language] = max(scored.values(), key=lambda row: row["accepted"])
        menu[language] = scored
    return winners, menu


def stage1(*, recheck=False, sources_only=False):
    assert arc.read(OUT / "STAGE0.json")["status"] == "PASS"
    stage = "STAGE1_RECHECK" if recheck else "STAGE1"
    plan = OUT / "CALIBRATION_PLAN.md"
    source_receipt = OUT / ("HELDOUT_SOURCES_RECHECK.json" if recheck else "HELDOUT_SOURCES.json")
    checkpoint(stage + "_START", status="RUNNING", plan=file_pin(plan))
    if source_receipt.exists():
        reservation = arc.read(source_receipt)
    else:
        previous = arc.read(OUT / "HELDOUT_SOURCES.json")["books"] if recheck else ()
        reservation = sources.reserve(headroom, previous)
        write(source_receipt, reservation)
    if sources_only:
        return
    if recheck:
        assert arc.read(OUT / "ARCHIVE_REBUILD.json")["status"] == "PASS"
    rows = defaultdict(lambda: defaultdict(list))
    unique = defaultdict(set)
    cache_by_text = {}

    def add(language, prefix, kind, text):
        ident = (language, prefix, sha256(text).digest())
        unique[language, kind].add(ident)
        if ident not in cache_by_text:
            cache_by_text[ident] = floor.features(text, prefix, arc.LENGTHS, ASSETS, language)
        rows[language][kind].append(cache_by_text[ident])

    with (WORK / "archive_negatives.jsonl").open() as stream:
        for i, line in enumerate(stream):
            if i % 200 == 0:
                headroom()
            _, lang, prefix, kind, text = json.loads(line)
            add(lang, tuple(prefix), kind, bytes.fromhex(text))
    for lang, prefix, kind, text in synthetic_controls(reservation):
        add(lang, prefix, kind, text)
    for language in ("en", "fi"):
        rows[language]["archived_shuffle"]
    winners, menu = calibrate(rows)
    verdict = "PASS" if all(row["fraction"] >= .9 for row in winners.values()) else "FAIL"
    checkpoint(stage, status=verdict, winners=winners, menu=menu,
               nominal_margin=MARGIN, draw_seed=DRAW_SEED, framing=RUNG,
               counts={language: {key: len(values) for key, values in classes.items()}
                       for language, classes in rows.items()},
               c1_global_diagnostic={lang: {key: sum(row[0] >= arc.FLOOR for row in values)
                                            for key, values in classes.items()}
                                     for lang, classes in rows.items()},
               unique_counts={language: {key: len(unique[language, key]) for key in classes}
                              for language, classes in rows.items()},
               heldout=file_pin(source_receipt), archived=file_pin(WORK / "archive_negatives.jsonl"),
               residual_profile=file_pin(WORK / "residual_profile.json"))
    if verdict == "PASS":
        configs = {lang: {field: row[field] for field in ("score", "threshold")} for lang, row in winners.items()}
        checkpoint("C2_FREEZE", status="FROZEN", config=configs, calibration=file_pin(OUT / f"{stage}.json"),
                   assets=[file_pin(ASSETS / f"{model}_{lang}.bin")
                           for lang in ("en", "fi") for model in ("lm", "S")],
                   code=[file_pin(Path(__file__).parent.resolve() / name) for name in (
                       "sf1526_run.py", "sf1526_floor.py", "sf1526_archive.py",
                       "sf1526_references.py", "sf1526_sources.py", "lf1458_grade.py", "ag1502_select.py",
                       "lb1394_common.py", "lr1434_score.py")])


def stage2():
    freeze = OUT / "C2_FREEZE.json"
    data = arc.read(freeze)
    assert arc.read(arc.checked(data["calibration"]))["status"] == "PASS"
    assert sources.git("show", f"origin/main:{freeze.relative_to(arc.ROOT)}").encode() == freeze.read_bytes()
    for pin in data["code"] + data["assets"] + [data["calibration"]]:
        arc.checked(pin)
    checkpoint("STAGE2_START", status="RUNNING", freeze=file_pin(freeze))
    results = {}
    for case in archive():
        pool = case.united()
        count = count_function(case)
        left, c1_route = case.original_pick()

        @cache
        def permitted(text):
            info = data["config"][case.language]
            prefix, sizes = floor.framing(case.template.case)
            return floor.features(text, prefix, sizes, ASSETS, case.language)[floor.FEATURES.index(info["score"])] >= info["threshold"]

        def select(rows, fallback):
            return floor.select(rows, fallback, lambda row: permitted(row["flat"]))

        def keep(row):
            return max(count(row["flat"])) < 980

        right, c2_route = select(pool, case.fallback)
        removed = None
        removed_total = 0
        if not case.null and pool:
            filtered = tuple([row for row in stream if keep(row)] for stream in case.streams)
            filtered_union = case.united(filtered)
            fallback = tuple([row for row in stream if keep(row)] for stream in case.fallback)
            removed, _ = select(filtered_union, fallback)
            removed_total = len(filtered_union)
        old = selection_data(left, count)
        new = selection_data(right, count)
        wrong = bool(new and (case.null or new["correct"][0] < 1007))
        lost = bool(old and old["correct"] and old["correct"][0] >= 1007
                    and (new is None or new["correct"][0] < 1007))
        assert not (new and new["correct"] and new["correct"][0] != new["correct"][1]), (
            case.id, "C2 selected a text with an ambiguous exact grade", new)
        shuffle_accepts = sum(permitted(row["flat"]) for row in (*pool, *case.raw)) if case.null else None
        results[case.id] = dict(C1=old, C2=new, C1_rule=c1_route, C2_rule=c2_route,
                                truth_removed=selection_data(removed, count), removed_distinct=removed_total,
                                shuffle_accepts=shuffle_accepts, wrong=wrong, lost_correct=lost,
                                distinct=len(pool))
        print("REGRADE", case.id, c1_route, c2_route, old and old["correct"],
              new and new["correct"], bool(removed), flush=True)
    wrong = sum(row["wrong"] + bool(row["truth_removed"]) for row in results.values())
    silent = all(not row["shuffle_accepts"] for row in results.values())
    lost = [label for label, row in results.items() if row["lost_correct"]]
    rescued = sorted(label for label in NAMED if results[label]["C2"] and not results[label]["wrong"])
    status = "FAIL" if wrong or not silent or lost else "PASS" if len(rescued) >= 2 else "PARTIAL"
    checkpoint("STAGE2", status=status, results=results, wrong_picks=wrong,
               shuffle_silent=silent, lost_correct=lost, rescued=rescued, development_only=True)


if __name__ == "__main__":
    action, = sys.argv[1:]
    def timed_out(signum, frame):
        raise TimeoutError("Step 1526 exhausted its three-hour awake deadline")

    signal.signal(signal.SIGALRM, timed_out)
    signal.setitimer(signal.ITIMER_REAL, arc.read(START)["limit_seconds"] - headroom())
    {"stage0": stage0, "watchdogs": watchdog_diagnostic, "stage1": stage1, "stage2": stage2,
     "rebuild": lambda: stage0(rebuild=True),
     "reserve-recheck": lambda: stage1(recheck=True, sources_only=True),
     "recheck": lambda: stage1(recheck=True)}[action]()

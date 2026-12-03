"""Run the frozen W099 paired crib screen and its three control arms."""

import random
import time
from collections import Counter, defaultdict
from dataclasses import asdict

from model import (
    HERE, NOTE, ROOT, W012, WINDOWS, Index, chart, digest_text, tagged, verse_menu,
    write_receipt,
)
from audit import audit_body, audit_menu, audit_overlap, brute_scan

CASES = 24
DRAW_CAP = 10_000
ARMS = ("copy", "independent_tags", "matched_sources", "displaced")
AUDIT_CASES = (1, 7, 13, 19)


def sources_from(pool, rng):
    sources = []
    for attempt in range(1, DRAW_CAP + 1):
        source = rng.choice(pool)
        if all(not source.overlaps(other) and source.text != other.text for other in sources):
            sources.append(source)
            if len(sources) == CASES:
                return sources, attempt
    raise RuntimeError("Frozen disjoint-source draw cap reached")


def carrier_pair(pool, rng):
    for attempt in range(1, DRAW_CAP + 1):
        left, right = rng.choices(pool, k=2)
        if left.text[14:16] != right.text[14:16] and left.text[16:] != right.text[16:]:
            return (left, right), attempt
    raise RuntimeError("Frozen carrier pair cap reached")


def matched_sources(source, richness, pools, rng):
    left_pool, right_pool = (pool[count] for pool, count in zip(pools, richness))
    for attempt in range(1, DRAW_CAP + 1):
        left, right = rng.choice(left_pool), rng.choice(right_pool)
        if (len({source.text, left.text, right.text}) == 3 and not left.overlaps(right)):
            return (left, right), attempt
    raise RuntimeError("Frozen matched source pair cap reached")


def record_windows(sources, carriers, charts, random_tag_rng=None, shift=0):
    windows = []
    window_types = []
    for side, (source, carrier, cipherchart) in enumerate(zip(sources, carriers, charts)):
        text = carrier.text[:16] + source.text + carrier.text[16:]
        random_tags = None
        if random_tag_rng is None:
            types = tagged(text)
        else:
            random_tags = [random_tag_rng.randrange(3) for _ in text]
            types = tuple(zip(text, random_tags))
        cipher = tuple(cipherchart[item] for item in types)
        audit_body(text, cipher, cipherchart, random_tags)
        base = 16 + (shift if side == 1 else 0)
        span = slice(base + WINDOWS[side].start, base + WINDOWS[side].stop)
        windows.append(cipher[span])
        window_types.append(types[span])
        if random_tags is None:
            local = WINDOWS[side]
            local = slice(local.start + base - 16, local.stop + base - 16)
            assert window_types[-1] == tagged(source.text)[local]
    return tuple(windows), audit_overlap(windows, window_types)


def selection(index, windows, overlap, truth, audit):
    (left, right), joint = index.query(windows)
    if audit:
        direct, direct_joint = brute_scan(index.strings, windows)
        assert direct == (set(left), set(right)) and direct_joint == set(joint)
    assert overlap or not joint
    return {
        "widths": [len(window) for window in windows],
        "richness": [len(set(window)) for window in windows],
        "adjacent_doubles": [
            sum(a == b for a, b in zip(window, window[1:])) for window in windows
        ],
        "overlap_agrees": overlap,
        "window_counts": [len(left), len(right)],
        "window_original_singleton": [len(c) == 1 and c[0] == truth for c in (left, right)],
        "joint_count": len(joint),
        "original_retained": truth in joint,
        "joint_digest": digest_text("\n".join(sorted(joint))),
        "singleton": joint[0] if len(joint) == 1 else None,
        "glyphs": windows,
        "brute_checked": audit,
    }


def tally(rows, arm):
    counts = Counter()
    richness = defaultdict(Counter)
    for row in rows:
        case = row["arms"][arm]
        counts["cases"] += 1
        counts["overlap_agrees"] += case["overlap_agrees"]
        counts["original_retained"] += case["original_retained"]
        counts["joint_singletons"] += case["joint_count"] == 1
        counts["original_singletons"] += case["joint_count"] == 1 and case["original_retained"]
        counts["empty"] += case["joint_count"] == 0
        counts["no_adjacent_doubles"] += sum(case["adjacent_doubles"]) == 0
        counts["left_original_singletons"] += case["window_original_singleton"][0]
        counts["right_original_singletons"] += case["window_original_singleton"][1]
        counts["new_original_singleton"] += (
            case["joint_count"] == 1 and case["original_retained"]
            and not any(case["window_original_singleton"])
        )
        key = "/".join(str(n) for n in case["richness"])
        richness[key]["cases"] += 1
        richness[key]["original_retained"] += case["original_retained"]
        richness[key]["joint_singletons"] += case["joint_count"] == 1
    counts["wrong_original_singletons"] = counts["joint_singletons"] - counts["original_singletons"]
    return {**counts, "richness": richness}


def edition(language, inputs):
    path = W012.CORPORA[language]
    placements, alphabet = verse_menu(language, path, inputs)
    independent, independent_alphabet = audit_menu(language, ROOT / path)
    assert placements == independent and set(alphabet) == independent_alphabet
    index = Index(placements)
    sources = [r for r in placements if r.rune >= 26 and r.word == 0]
    carriers = [r for r in placements if r.rune <= 25]
    pools = defaultdict(list), defaultdict(list)
    for row in placements:
        for pool, richness in zip(pools, index.richness[row.text]):
            pool[richness].append(row)

    seed_offset = 100 if language == "FI" else 0
    seeds = dict(zip(("source", "carrier", "chart", "tags", "matched"),
                     range(99001 + seed_offset, 99006 + seed_offset)))
    streams = {key: random.Random(seed) for key, seed in seeds.items()}
    roster, source_attempts = sources_from(sources, streams["source"])
    rows = []
    for case, source in enumerate(roster, 1):
        truth = source.text
        bodies = (source, source)
        contexts, carrier_attempt = carrier_pair(carriers, streams["carrier"])
        charts = tuple(chart(alphabet, streams["chart"]) for _ in range(2))
        replacements, matched_attempt = matched_sources(
            source, index.richness[truth], pools, streams["matched"],
        )
        observations = {
            "copy": record_windows(bodies, contexts, charts),
            "independent_tags": record_windows(bodies, contexts, charts, streams["tags"]),
            "matched_sources": record_windows(replacements, contexts, charts),
            "displaced": record_windows(bodies, contexts, charts, shift=1),
        }
        cases = {
            arm: selection(index, *observations[arm], truth, case in AUDIT_CASES)
            for arm in ARMS
        }
        assert cases["copy"]["overlap_agrees"]
        assert cases["copy"]["richness"] == cases["matched_sources"]["richness"]
        assert cases["copy"]["original_retained"]
        cases["matched_sources"]["replacement_singleton"] = any(
            entry.text == cases["matched_sources"]["singleton"] for entry in replacements
        )
        rows.append({
            "case": case,
            "source": asdict(source),
            "carriers": [asdict(r) for r in contexts],
            "matched_sources": [asdict(r) for r in replacements],
            "carrier_attempt": carrier_attempt,
            "matched_attempt": matched_attempt,
            "arms": cases,
        })

    totals = {arm: tally(rows, arm) for arm in ARMS}
    plant = totals["copy"]
    return {
        "seeds": seeds,
        "alphabet": "".join(alphabet),
        "legal_chart_size": 3 * len(alphabet),
        "verse_placements": len(placements),
        "candidate_strings": len(index.strings),
        "joint_partitions": len(index.joint),
        "source_pool_size": len(sources),
        "carrier_pool_size": len(carriers),
        "matched_role_pool_sizes": [dict((k, len(v)) for k, v in pool.items()) for pool in pools],
        "source_attempts": source_attempts,
        "brute_checked_queries": len(AUDIT_CASES) * len(ARMS),
        "totals": totals,
        "qualified": (
            plant["original_retained"] >= 18 and plant["original_singletons"] >= 12
            and all(totals[arm]["joint_singletons"] <= 2 for arm in ARMS[1:])
        ),
        "cases": rows,
    }


def main():
    utc = W012.utc()
    start = time.perf_counter()
    frozen = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running")[1]
    frozen = frozen.split("## What was run")[0].split("### Follow-up")[0].strip()
    inputs = {}
    editions = {language: edition(language, inputs) for language in ("EN", "FI")}
    receipt = {
        "start": utc,
        "finish": W012.utc(),
        "seconds": time.perf_counter() - start,
        "test_sha256": digest_text(frozen),
        "script_hashes": {path.name: digest_text(path.read_text(encoding="utf-8"))
                          for path in (HERE / "model.py", HERE / "audit.py", HERE / "paired.py")},
        "inputs": inputs,
        "editions": editions,
        "qualified": all(receipt["qualified"] for receipt in editions.values()),
    }
    write_receipt("primary.json", receipt)
    for language, data in editions.items():
        print(language, data["qualified"], {
            arm: [totals[arm_key] for arm_key in ("overlap_agrees", "joint_singletons")]
            for arm, totals in data["totals"].items()
        }, flush=True)


if __name__ == "__main__":
    main()

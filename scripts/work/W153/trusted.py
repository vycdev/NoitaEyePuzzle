"""Prospectively compare leading and trailing trusted IDs on fresh repair packets."""

import argparse
import hashlib
from itertools import combinations
from time import perf_counter

from allocation import exists
from screen import (
    ARMS, AUDIT, BOOKS, GENERATED, RESULTS, cpu_seconds, digest, dump, independent_menu,
    key_for, load, make_plant, packet, physical_replay, read_book, rng_for,
)
from sensitivity import RECOUNT, SENSITIVITY, check_cpu, physical_certificate, remaining_cpu, run_engine


PUBLIC = GENERATED / "trusted.public.json"
ANSWERS = GENERATED / "trusted.answers.json"
FORECASTS = GENERATED / "trusted.forecasts.json"
SEAL = GENERATED / "trusted.seal.json"
ANCHORS = {"none": (), "leading": (0, 1), "trailing": (18, 19)}


def new_sources(edition, occupied):
    used = [(row["rune"], row["index"])
            for case, pair in occupied if case.startswith(edition) for row in pair]
    runes = read_book(edition)
    remaining = [(rune, start) for rune, data in runes.items() for start in range(len(data) - 31)
                 if all(rune != r or abs(start - i) >= 32 for r, i in used)]
    rng = rng_for("trusted", edition, "source")
    for _ in range(32):
        rune, start = rng.choice(remaining)
        used.append((rune, start))
        remaining = [(r, i) for r, i in remaining if r != rune or abs(start - i) >= 32]
        excerpt = runes[rune][start:start + 32]
        yield {"rune": rune, "index": start, "line": excerpt[0][1], "last_line": excerpt[-1][1],
               "actions": [action for action, _ in excerpt]}
    assert all(r1 != r2 or abs(i - j) >= 32 for (r1, i), (r2, j) in combinations(used, 2))


def generate():
    main = load(RESULTS / "screen.json")["cases"]
    fresh = load(RESULTS / "allocation.json")["source"]
    commuting = load(RESULTS / "commuting.json")["cases"]
    occupied = [(name, row["source"]) for name, row in main.items()] + list(fresh.items())
    occupied += [(name, row["origins"]) for name, row in commuting.items()]
    public = {}
    answers = {}
    for edition in BOOKS:
        sources = list(new_sources(edition, occupied))
        for i in range(16):
            origins = sources[2 * i:2 * i + 2]
            left, right = [row["actions"] for row in origins]
            chart, slopes, selectors, resets = key_for(83, ("trusted", edition, i))
            truth = make_plant(83, slopes, chart, selectors, resets, (left, right))
            answer = dict(truth, actions=[left, right], origins=origins, ids={})
            answers[f"{edition}{i:02}"] = answer
            for damage, arm in enumerate(ARMS):
                claimed = list(right)
                rng = rng_for("trusted", edition, i, arm)
                for site in rng.sample(range(2, 18), damage):
                    claimed[site] = rng.choice([j for j in range(4) if j != right[site]])
                ident = hashlib.sha256(f"W153/trusted/{edition}/{i}/{arm}".encode()).hexdigest()[:16]
                entry = packet(ident, "input", 83, slopes, [left, claimed], truth["emissions"], 20)
                entry["windows"][1]["seen"] = truth["emissions"][1][:26]
                public[ident] = entry
                answer["ids"][arm] = ident
    assert len(public) == 128
    dump(PUBLIC, public)
    dump(ANSWERS, answers)


def trial():
    earlier = [RECOUNT, SENSITIVITY, *(RESULTS / f"{name}.json" for name in (
        "allocation", "full_disclosure", "commuting", "reset_compensation", "anchor_controls",
    ))]
    budget = remaining_cpu(load(AUDIT), *earlier)
    start_cpu, start_wall = cpu_seconds(), perf_counter()
    public = load(PUBLIC)
    packets = [(entry, 2) for entry in public.values()]
    computed = list(run_engine(packets, budget, anchor=True))
    forecasts = {}
    total_checks = total_witnesses = 0
    for (ident, entry), fits in zip(public.items(), computed):
        claimed = entry["windows"][1]["actions"]
        menu = independent_menu(claimed, 20)
        assert len(menu) == 1771
        observed = {actions for actions, fit in fits.items() if fit["counts"][-1]}
        expected = {actions for actions in menu if exists(entry, actions)}
        assert observed == expected, ident
        total_checks += len(menu)
        for actions in sorted(observed):
            assert physical_certificate(entry, actions, fits[actions]) == 26
            total_witnesses += 1
        forecasts[ident] = {}
        for label, positions in ANCHORS.items():
            allowed = [actions for actions in menu if all(actions[t] == claimed[t] for t in positions)]
            assert len(allowed) == (1432 if positions else 1771)
            forecasts[ident][label] = [actions for actions in allowed if actions in observed]
        check_cpu(start_cpu, budget)
        if len(forecasts) % 32 == 0:
            print(f"Audited {len(forecasts)}/{len(public)} trusted-site presentations.", flush=True)
    dump(FORECASTS, {
        "rows": forecasts, "algebra_branches": total_checks, "physical_witnesses": total_witnesses,
        "cpu_seconds": check_cpu(start_cpu, budget), "wall_seconds": perf_counter() - start_wall,
    })
    dump(SEAL, {"public_sha256": digest(PUBLIC), "forecasts_sha256": digest(FORECASTS)})


def grade():
    assert load(SEAL) == {"public_sha256": digest(PUBLIC), "forecasts_sha256": digest(FORECASTS)}
    public, answers, forecast = load(PUBLIC), load(ANSWERS), load(FORECASTS)
    rows = forecast["rows"]
    summary = {anchor: {arm: {"true_retained": 0, "correct_unique": 0, "wrong_unique": 0, "excluded": 0}
                        for arm in ARMS} for anchor in ANCHORS}
    pairs = {arm: {"leading_wins": 0, "trailing_wins": 0} for arm in ARMS}
    for truth in answers.values():
        left, right = truth["actions"]
        for damage, arm in enumerate(ARMS):
            ident = truth["ids"][arm]
            entry = public[ident]
            claimed = entry["windows"][1]["actions"]
            errors = [t for t, (a, b) in enumerate(zip(claimed, right)) if a != b]
            assert len(errors) == damage and all(2 <= t < 18 for t in errors)
            for cut, seq, reset, saved in zip((20, 26), (left, right), truth["resets"], entry["windows"]):
                actual = physical_replay(83, entry["slopes"], truth["selectors"], truth["chart"], seq, reset)
                assert actual[:cut] == saved["seen"]
            for anchor, legal in rows[ident].items():
                stats = summary[anchor][arm]
                stats["true_retained"] += right in legal
                stats["correct_unique"] += legal == [right]
                stats["wrong_unique"] += len(legal) == 1 and legal != [right]
                stats["excluded"] += not legal
            lead = rows[ident]["leading"] == [right]
            tail = rows[ident]["trailing"] == [right]
            pairs[arm]["leading_wins"] += lead and not tail
            pairs[arm]["trailing_wins"] += tail and not lead
    qualified = {}
    for anchor, result in summary.items():
        qualified[anchor] = (
            all(result[arm]["true_retained"] == 32 and result[arm]["correct_unique"] >= 24
                for arm in ARMS[:3])
            and result["three"]["excluded"] >= 24
            and all(result[arm]["wrong_unique"] == 0 for arm in ARMS)
        )
    differs = summary["leading"]["clean"]["correct_unique"] - summary["trailing"]["clean"]["correct_unique"]
    source = {
        name: [{k: v for k, v in row.items() if k != "actions"} for row in truth["origins"]]
        for name, truth in answers.items()
    }
    dump(RESULTS / "trusted.json", {
        **{key: value for key, value in forecast.items() if key != "rows"}, "arms": summary,
        "paired": pairs, "qualified": qualified, "leading_benefit": qualified["leading"] and differs >= 6,
        "source": source, "manifest": {path.name: {"sha256": digest(path), "bytes": path.stat().st_size}
                                       for path in (PUBLIC, ANSWERS, FORECASTS, SEAL)},
    })
    print(summary, qualified, pairs, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "trial", "grade"))
    {"generate": generate, "trial": trial, "grade": grade}[parser.parse_args().stage]()

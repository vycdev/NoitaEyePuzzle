"""Check frozen wire contracts and replay the step 1933 read-out."""

import json

from cd1917_intake import pin, read
from lf1927_inputs import same_bytes
from st1933_intake import begin, checkpoint, DECKS, OUT, ROOT, setup, WORK
from st1933_run import Campaign


def parse_wire(path, arm):
    data = iter(path.read_text().splitlines())
    n, a, bodies = map(int, next(data).split())
    sites = list(map(int, next(data).split()))
    reset = list(map(int, next(data).split()))
    rows = [list(map(int, next(data).split())) for _ in range(a)]
    words = [[tuple(map(int, next(data).split())) for _ in range(int(next(data)))]
             for _ in range(bodies)]
    hard = [tuple(map(int, next(data).split())) for _ in range(int(next(data)))]
    soft = [tuple(map(int, next(data).split())) for _ in range(int(next(data)))] if arm == "GP" else []
    assert next(data, None) is None
    return n, a, sites, reset, rows, words, hard, soft


def verify_wires(campaign):
    total = 0
    unchanged_360 = {}
    for tag, variants in campaign.freeze["wires"].items():
        deck, draw, _, rung = tag.split("_")
        rung = int(rung)
        gr = variants["files"]["plant"]["G"]
        if deck in DECKS and rung == 360:
            unchanged_360.setdefault(deck, {})[draw] = gr["sha256"]
        for kind, arms in variants["files"].items():
            for arm, spec in arms.items():
                path = ROOT / spec["path"]
                same_bytes(pin(path), spec)
                n, a, sites, reset, rows, words, hard, soft = parse_wire(path, arm)
                packet, _, policy, ties = campaign.puzzle(deck, draw, rung, arm, kind)
                assert (n, a, sites) == (packet["n"], packet["a"], packet["sites"])
                assert reset == [-1] * n
                assert rows == [[1, *range(n)], *[[0, len(row), *row] for _, row in policy[1:]]]
                assert [[g for _, g in body] for body in words] == packet["ciphertext"]
                assert [[None if x < 0 else x for x, _ in body] for body in words] == packet["crib"]
                assert sum(x >= 0 for body in words for x, _ in body) == rung
                assert hard == (ties if arm == "GI" else [])
                assert soft == (ties if arm == "GP" else [])
                total += 1
    assert all(len(set(draws.values())) == 1 for draws in unchanged_360.values())
    return total, unchanged_360


def verify_replays(campaign):
    outputs, paths = 0, set()
    pilot, ladder = [read(OUT / f"STAGE{i}.json") for i in (2, 3)]
    rows = [attempt for row in pilot["cases"] for attempt in row["attempts"]]
    for row in [*ladder["cases"], *ladder["english"]]:
        rows.append(row)
        rows.extend(row[k] for k in ("shuffle", "misplaced") if k in row)
        if "ambiguity" in row:
            rows.append(dict(row, attempt=row["ambiguity"]["attempt"]))
    for row in rows:
        attempt = row["attempt"]
        key_pin = attempt["keys_file"]
        path = ROOT / key_pin["path"]
        if path in paths:
            continue
        paths.add(path)
        same_bytes(pin(path), key_pin)
        same_bytes(pin(ROOT / attempt["native"]["path"]), attempt["native"])
        keys = [json.loads(line) for line in path.read_text().splitlines()]
        assert len(keys) == attempt["keys"]
        fields = tuple(row[k] for k in ("deck", "draw", "rung", "arm", "kind"))
        for key in keys:
            campaign.score(*fields, key)
            outputs += 1
    return len(paths), outputs


def main():
    setup()
    begin("CLOSEOUT", reserve=35)
    campaign = Campaign()
    wires, identical = verify_wires(campaign)
    receipts, keys = verify_replays(campaign)
    bulk = sum(path.stat().st_size for path in WORK.rglob("*") if path.is_file())
    assert bulk < 2**30, "Inspect task-local scratch before cleanup"
    checkpoint("CLOSEOUT", status="PASS", independently_parsed_wires=wires,
               native_decisions=receipts, replayed_keys=keys, identical_g_360_digests=identical,
               retained_generated_bytes=bulk, solver_cpu_seconds=campaign.cpu(),
               retained="Task-local patched and rebuilt source/binaries, pinned inputs and witnesses, "
                        "draw wires, and toy and native outputs for exact reproduction.",
               regeneration=dict(
                   baseline_source="Apply scripts/dw1923_search.patch to scripts/cd1917_search.cpp, then "
                                   "scripts/lw1929_search.patch. Copy scripts/lw1929_global.inc next to the output.",
                   preferences_source="PYTHONPATH=scripts python -B -c "
                                      "'from st1933_preferences import build_source; build_source()'",
                   compiler="clang++ -std=c++20 -O3 -Wall -Wextra -Werror SOURCE -o BINARY",
                   wires="PYTHONPATH=scripts python -B -c 'from st1933_freeze import wire_panel; wire_panel(4)'",
                   replay="BINARY first WIRE KEYS_JSONL STATS_JSON CAP 0 DEADLINE UNUSED_JSON. "
                          "Use fresh output paths and set DEADLINE to clock_gettime(CLOCK_UPTIME_RAW) + allowance. "
                          "Paths, caps and expected statuses are in the stage receipts.",
                   dependencies="Apple clang 21.0.0 and Python 3.12. Use the exact input pins in STAGE0.json. "
                                "R3 and shuffle seeds are in DRAWS.json and FREEZE.json."))


if __name__ == "__main__":
    main()

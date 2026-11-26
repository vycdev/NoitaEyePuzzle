"""Count reset keys that fit every glyph with a fixed L1249 move schedule."""

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations, permutations
import json
from math import factorial
from pathlib import Path
from random import Random
import sys
from time import process_time

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from ml1870_arm import shape
from ml1870_data import OUT as ARCHIVE, PANEL, cuts, draw, practice, shuffled
from wr1784_rule import bans, row_legal
from lw1780_layout import physical

OUT = ROOT / "results/idfloor_1878_20261126"
WORK = OUT / "generated"
START_UTC = "2026-11-26T22:56:00+00:00"
AWAKE_LIMIT = 10800
CASE_CPU = 120
LADDER_CPU = 6000
READER = "5abe84da8baecad047673c88c349cb37cb382535"
DECKS = ("en0", "en1", "fi0")
ARCHIVE_FREEZE = ARCHIVE / "FREEZE.json"
ARCHIVE_STARTS = ARCHIVE / "generated/solve/ml1870-pilot_600-starts.json"


def remaining():
    return read(OUT / "if1878_start.json")["start_awake"] + AWAKE_LIMIT - awake()


def checkpoint(tag, **details):
    left = remaining()
    result = dict(utc=utc(), awake_seconds=round(AWAKE_LIMIT - left, 3),
                  remaining_awake_seconds=round(left, 3), **details)
    write(OUT / f"if1878_{tag}.json", result)
    print(tag, details.get("status"), result["awake_seconds"], flush=True)
    return result


def begin(tag):
    if remaining() <= 180:
        raise TimeoutError("At the awake closeout reserve")
    return checkpoint(tag + "_start", status="RUNNING", free_bytes=free_disk())


def setup():
    free_disk()
    OUT.mkdir(parents=True, exist_ok=True)
    clock = OUT / "if1878_start.json"
    if not clock.exists():
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(clock, dict(utc=START_UTC, start_awake=awake() - elapsed,
                          hard_awake_seconds=AWAKE_LIMIT,
                          clock="CLOCK_UPTIME_RAW, anchored to the initial UTC disk check on the awake Mac"))
    environment(WORK / "if1878_tmp")


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def load(spec):
    return read(ROOT / verify(spec)["path"])


def intake():
    return read(ARCHIVE / "PILOT_INPUTS_600.json")


def proposals():
    return read(ARCHIVE / "PILOT_600_PROPOSALS.json")["cases"]


def load_decks():
    source = intake()["cases"]
    packets = {tag: load(case["packet"]) for tag, case in source.items()}
    keys = {tag: load(source[tag]["answer"]) for tag in DECKS}
    return packets, keys


def stage0():
    from ji1728_run import choose

    begin("stage0")
    started = process_time()
    source = intake()
    frozen = read(ARCHIVE_FREEZE)
    reader_freeze = ROOT / "results/w4repair_1784_20261125/FREEZE.json"
    from se1731_panel import confirm_pushed
    assert frozen["reader"] == confirm_pushed(reader_freeze) == READER
    pins = {r["path"]: r for r in frozen["code"] + frozen["generators"] + frozen["assets"]
            + [frozen[k] for k in ("baseline", "framing", "sources")]}
    generator_pins = read(ARCHIVE / "STAGE0.json")["generators"]
    earlier_revisions = [r["path"] for r in generator_pins
                         if r["path"] in pins and r != pins[r["path"]]]
    for spec in generator_pins:
        pins.setdefault(spec["path"], spec)
    assert all(verify(spec) == spec for spec in pins.values())
    packets, keys = load_decks()
    proposed = proposals()
    archived = read(ARCHIVE_STARTS)
    verified = {name: {index: verify(item["proposal"]) for index, item in starts.items()}
                for name, starts in archived.items()}
    assert len(verified) == 6 and all(len(rows) == 19 for rows in verified.values())
    pilot = read(ARCHIVE / "PILOT_600.json")["cases"]
    for name, starts in archived.items():
        selected = choose(starts.values())
        assert selected["proposal"] == proposed[name]["selected_menu"] == pilot[name]["selected_menu"]
        assert selected["index"] == proposed[name]["selected_start"]
    prepared = read(ARCHIVE / "PILOT_600_PREPARED.json")["inputs"]
    for tag, row in prepared.items():
        assert row["packet"] == source["cases"][tag]["packet"]
        verify(row["domains"])
        verify(row["prefix"])
    books = {tag: read(ARCHIVE / "SOURCES.json")["sources"][tag] for tag in DECKS}
    regenerated_packet, regenerated_key, _ = draw(practice(books), books["en0"], source["seeds"]["en0"], 600)
    regenerated_shuffle, _ = shuffled(regenerated_packet, 600, source["seeds"]["shuffle"])
    for value, spec in ((regenerated_packet, source["cases"]["en0"]["packet"]),
                        (regenerated_key, source["cases"]["en0"]["answer"]),
                        (regenerated_shuffle, source["cases"]["shuffle"]["packet"])):
        data = encoded(value)
        assert len(data) == spec["bytes"] and sha256(data).hexdigest() == spec["sha256"]
        assert data == (ROOT / spec["path"]).read_bytes()
    assert all(sum(x is not None for line in pkt["crib"] for x in line) == 600 for pkt in packets.values())
    assert all(shape(row) for row in keys["en0"]["T"])
    checkpoint("stage0", status="PASS", cpu_seconds=round(process_time() - started, 6),
               archive_freeze=pin(ARCHIVE_FREEZE), reader=READER, pinned_dependencies=len(pins),
               generator_pins_superseded_by_archive_freeze=earlier_revisions,
               archive_proposals=pin(ARCHIVE / "PILOT_600_PROPOSALS.json"),
               archive_starts=pin(ARCHIVE_STARTS), proposal_hashes_verified=sum(map(len, verified.values())),
               packets_verified=4, keys_verified=3, byte_exact_rebuilds=["en0 packet", "en0 key", "matched shuffle"],
               round_trip=physical(packets["en0"], keys["en0"], frozen_law=False),
               ledger_check=dict(exact_duplicates=0, ledger=pin(ROOT / "notes/IDEAS.md"),
                                 research_map=pin(ROOT / "data/research-map.json"),
                                 nearest="1870 prefix-only feasibility, 1819 W4 release, 1864 W4 erasure, "
                                         "1728 opened L1249 at 900, and 1750 prior key-space estimate."))


class CaseCap(Exception):
    """The fixed-schedule enumeration reached its work deadline."""


def count_keys(packet, rows, cpu_limit=CASE_CPU):
    """Branch only on assignments of a previously unnamed glyph to a reset slot."""
    started = process_time()
    deadline = started + cpu_limit
    awake_deadline = awake() + remaining() - 180
    n, a, readers = (packet[field] for field in ("n", "a", "sites"))
    known_bans = bans(packet["crib"], packet["ciphertext"], a)
    assert len(rows) == a
    assert all(shape(row) for row in rows)
    placed = [-1] * n
    locations = [-1] * n
    suffixes = []
    count = nodes = 0
    witness = None
    identity = list(range(n))
    pulled = [tuple((old + 1) % n for old in row) for row in rows]

    def bind(slot, glyph):
        if placed[slot] not in (-1, glyph) or locations[glyph] not in (-1, slot):
            return False
        placed[slot] = glyph
        locations[glyph] = slot
        return True

    def step(deck, letter):
        return [deck[old] for old in pulled[letter]]

    def result(status, phase):
        return dict(status=status, phase=phase, key_count=count if status != "capped" else None,
                    certified_lower_bound=count, search_nodes=nodes, witness=witness,
                    named_by_prefix=n - placed.count(-1), cpu_seconds=round(process_time() - started, 6))

    for letter, row in enumerate(rows):
        if not row_legal(row, letter, readers, n, known_bans[letter]):
            return result("proved none", "supplied arc or move restriction")
    for x, row in packet["moves"]:
        if rows[x] != row:
            return result("proved none", "supplied move restriction")
    for slot, glyph in packet["names"]:
        if not bind(slot, glyph):
            return result("proved none", "supplied reset restriction")
    for crib, glyphs in zip(packet["crib"], packet["ciphertext"], strict=True):
        assert len(crib) == len(glyphs)
        stop = next((i for i, x in enumerate(crib) if x is None), len(crib))
        assert all(x is None for x in crib[stop:])
        deck = identity
        for letter, glyph in zip(crib[:stop], glyphs[:stop], strict=True):
            if not bind(deck[readers[letter]], glyph):
                return result("proved none", "supplied reset conflict")
            deck = step(deck, letter)
        suffixes.append((deck, glyphs[stop:]))

    def visit(message, clock, deck):
        nonlocal count, nodes, witness
        nodes += 1
        if process_time() >= deadline or awake() >= awake_deadline:
            raise CaseCap
        while message < len(suffixes):
            glyphs = suffixes[message][1]
            if clock == len(glyphs):
                message += 1
                if message < len(suffixes):
                    deck = suffixes[message][0]
                    clock = 0
                continue
            glyph = glyphs[clock]
            slot = locations[glyph]
            if slot == -1:
                for letter, site in enumerate(readers):
                    candidate = deck[site]
                    if placed[candidate] == -1:
                        assert bind(candidate, glyph)
                        try:
                            visit(message, clock + 1, step(deck, letter))
                        finally:
                            placed[candidate] = locations[glyph] = -1
                return
            letter = next((x for x, site in enumerate(readers) if deck[site] == slot), None)
            if letter is None:
                return
            deck = step(deck, letter)
            clock += 1
        count += factorial(placed.count(-1))
        if witness is None:
            from fm1577_common import decrypt

            unused = iter(g for g, location in enumerate(locations) if location == -1)
            q = [next(unused) if g == -1 else g for g in placed]
            witness = dict(q=q, T=rows, plaintext=decrypt(packet["ciphertext"], q, rows, readers))

    try:
        visit(0, 0, suffixes[0][0])
    except CaseCap:
        return result("capped", "suffix enumeration")
    return result("key found" if count else "proved none", "complete suffix check")


def exhaustive(packet, rows, planted):
    """Independent tiny oracle, enumerating physical reset decks before any reads."""
    n, sites = packet["n"], packet["sites"]
    names = dict(packet["names"])
    steps = [tuple((old + 1) % n for old in row) for row in rows]
    unused = sorted(set(range(n)) - set(names.values()))
    count = 0
    includes_planted = False
    for perm in permutations(unused):
        remaining_names = iter(perm)
        q = tuple(names[i] if i in names else next(remaining_names) for i in range(n))
        passed = True
        for crib, glyphs in zip(packet["crib"], packet["ciphertext"], strict=True):
            deck = q
            for known, glyph in zip(crib, glyphs, strict=True):
                letter = next((x for x, site in enumerate(sites) if deck[site] == glyph), None)
                if letter is None or (known is not None and known != letter):
                    passed = False
                    break
                deck = tuple(deck[old] for old in steps[letter])
            if not passed:
                break
        if passed:
            count += 1
            includes_planted |= list(q) == planted
    return count, includes_planted


def toy_controls():
    from fm1577_common import encrypt

    checks = []
    for index in range(24):
        rng = Random(1878000 + index)
        n = 9 + index % 5
        sites = [0, 3, 6]
        q = rng.sample(range(n), n)

        def move(letter):
            row = list(range(n))
            first, second, third, fourth = rng.sample(range(n), 4)
            if letter == 1:
                row[first], row[second], row[third] = second, third, first
            else:
                row[first], row[second], row[third], row[fourth] = second, first, fourth, third
            return row

        rows = [list(range(n)), move(1), move(2)]
        count_per_message = (2, 5, 11)[index % 3]
        text = [[rng.randrange(3) for _ in range(count_per_message)] for _ in range(2)]
        crib = [body[:1] + [None] * (len(body) - 1) for body in text]
        named = rng.sample(range(n), n - 7)
        packet = dict(n=n, a=3, sites=sites, names=[[slot, q[slot]] for slot in named],
                      moves=[[0, rows[0]]], crib=crib, ciphertext=encrypt(text, q, rows, sites))
        pair = [rows[0], move(1), move(2)]
        assert pair[1] != rows[1] and pair[2] != rows[2]
        for changes, schedule in ((0, rows), (1, [rows[0], pair[1], rows[2]]), (2, pair)):
            counted = count_keys(packet, schedule)
            total, includes_planted = exhaustive(packet, schedule, q)
            assert counted["key_count"] == total
            expected_alternatives = total - (changes == 0 and includes_planted)
            actual_alternatives = counted["key_count"] - (changes == 0)
            assert actual_alternatives == expected_alternatives
            if key := counted["witness"]:
                assert encrypt(key["plaintext"], key["q"], schedule, sites) == packet["ciphertext"]
            checks.append(dict(toy=index, cards=n, changed_rows=changes, keys=total,
                               alternatives=actual_alternatives, nodes=counted["search_nodes"]))
    assert len({r["toy"] for r in checks if r["alternatives"] > 1}) >= 5
    return checks


def stage1():
    begin("stage1")
    started = process_time()
    packets, keys = load_decks()
    toys = toy_controls()
    controls = {}
    for tag, pkt in packets.items():
        truth = keys["en0" if tag == "shuffle" else tag]
        result = count_keys(pkt, truth["T"])
        key = result.pop("witness")
        if tag == "shuffle":
            assert key is None and result["key_count"] == 0
        else:
            assert key == truth and result["key_count"] == 1
            result["replay"] = physical(pkt, key, frozen_law=False)
        controls[tag] = result
    checkpoint("stage1", status="PASS", cpu_seconds=round(process_time() - started, 6),
               toys=toys, controls=controls, shuffle_scope="EN0 moves held to their generating schedule")

    proposed = proposals()
    singles = {True: [], False: []}
    for tag in DECKS:
        entry = proposed[f"l1249-pilot-600-{tag}"]
        for row in entry["wrong_row_details"]:
            consistent = row["prefix_compatible_with_other_planted_moves"]
            singles[consistent].append(dict(deck=tag, letters=[row["letter"]]))
    assert (len(singles[True]), len(singles[False])) == (12, 20)
    cases = []
    for group, items in (("a", singles[True]), ("b", singles[False])):
        cases.extend(dict(group=group, **item) for item in items)
    for tag in DECKS:
        letters = [item["letters"][0] for item in singles[True] if item["deck"] == tag]
        cases.extend(dict(group="c", deck=tag, letters=list(pair)) for pair in combinations(letters, 2))
    checkpoint("freeze", status="FROZEN_BEFORE_CASES", code=pin(Path(__file__)),
               input_receipt=pin(ARCHIVE / "PILOT_INPUTS_600.json"),
               case_source=pin(ARCHIVE / "PILOT_600_PROPOSALS.json"),
               archive_freeze=pin(ARCHIVE_FREEZE), floor_protocol=pin(PANEL / "FLOOR_PROTOCOL.json"),
               controls=pin(OUT / "if1878_stage1.json"), cases=cases,
               ordered_stages=["a: consistent singles at 600", "b: conflicting singles at 600",
                               "c: every within-deck pair from a at 600", "d: repeat a/b/c at 1027"],
               cuts={str(level): cuts(level) for level in (600, 720, 1027)},
               caps=dict(cpu_per_case=CASE_CPU, cpu_per_ladder=LADDER_CPU, awake=AWAKE_LIMIT, workers=1),
               verdict_rule={"ambiguous at 600": "alternative replay on at least two decks",
                             "unique so far": "zero alternatives and at most a third capped",
                             "unresolved": "otherwise"},
               verdict_scope="600-letter cases only. Full-supply outcomes are controls.",
               ambiguous_branch="Repeat groups a/b/c at 720 with the 1791 cuts immediately after Stage 2.",
               count_scope="Every legal reset permutation for each listed fixed schedule; different schedules "
                           "represent disjoint keys. No claim about unlisted schedules or free rows.")


def solve_case(case, packet, truth, selected, budget):
    rows = truth["T"].copy()
    for x in case["letters"]:
        assert rows[x] != selected["T"][x]
        rows[x] = selected["T"][x]
    result = count_keys(packet, rows, budget)
    key = result.pop("witness")
    if key is not None:
        assert key["T"] != truth["T"]
        result["replay"] = physical(packet, key, frozen_law=False)
        result["witness_sha256"] = sha256(encoded(key)).hexdigest()
        result["reset_edits"] = [[i, g] for i, g in enumerate(key["q"]) if g != truth["q"][i]]
        result["plaintext_edits"] = [[m, t, x] for m, (body, answer) in enumerate(
            zip(key["plaintext"], truth["plaintext"], strict=True))
            for t, (x, y) in enumerate(zip(body, answer, strict=True)) if x != y]
    return result


def summarize(results):
    counts = {}
    for level in dict.fromkeys(r["supplied"] for r in results):
        level_counts = counts[str(level)] = {}
        for tag in DECKS:
            groups = level_counts[tag] = {}
            for group in ("a", "b", "c"):
                rows = [r for r in results if r["supplied"] == level and r["deck"] == tag and r["group"] == group]
                statuses = Counter(r["status"] for r in rows)
                groups[group] = dict(cases=len(rows), alternative_keys=sum(r["certified_lower_bound"] for r in rows),
                                     keys_with_changed_plaintext=sum(bool(r.get("plaintext_edits")) for r in rows),
                                     found=statuses["key found"], proved_none=statuses["proved none"],
                                     capped=statuses["capped"], not_run=statuses["not run"])
    return counts


def ladder(stage, levels):
    from nj1606_common import mask
    from se1731_panel import confirm_pushed

    begin(stage)
    started = process_time()
    freeze_path = OUT / "if1878_freeze.json"
    frozen = read(freeze_path)
    freeze_commit = confirm_pushed(freeze_path)
    for field in ("code", "input_receipt", "case_source", "archive_freeze", "floor_protocol", "controls"):
        verify(frozen[field])
    packets, keys = load_decks()
    proposed = proposals()
    selected = {tag: load(proposed[f"l1249-pilot-600-{tag}"]["selected_menu"]) for tag in DECKS}
    results = []
    spent = 0
    for level in levels:
        for case in frozen["cases"]:
            tag = case["deck"]
            if spent >= LADDER_CPU or remaining() <= 180:
                result = dict(status="not run", key_count=None, certified_lower_bound=0, cpu_seconds=0)
            else:
                pkt = mask(dict(packets[tag], crib=keys[tag]["plaintext"]), frozen["cuts"][str(level)])
                if level == 600:
                    assert pkt == packets[tag]
                result = solve_case(case, pkt, keys[tag], selected[tag], min(CASE_CPU, LADDER_CPU - spent))
                assert result["named_by_prefix"] == pkt["n"] or result["key_count"] in (0, None)
                spent += result["cpu_seconds"]
            results.append(dict(case, supplied=level, **result))
        checkpoint(stage + f"_{level}", status="CHECKPOINT", cases_run=sum(
            r["supplied"] == level and r["status"] != "not run" for r in results),
                   counts=summarize([r for r in results if r["supplied"] == level]))
    verdict = None
    if 600 in levels:
        rung = [r for r in results if r["supplied"] == 600]
        found = {r["deck"] for r in rung if "replay" in r}
        unresolved = sum(r["status"] in ("capped", "not run") for r in rung)
        verdict = ("ambiguous at 600" if len(found) >= 2 else "unique so far" if not found and
                   3 * unresolved <= len(rung) else "unresolved")
    return checkpoint(stage, status=verdict or "COMPLETE", freeze_commit=freeze_commit,
                      cpu_seconds=round(process_time() - started, 6), case_cpu_seconds=round(spent, 6),
                      counts=summarize(results), cases=results)


def main():
    setup()
    action = sys.argv[1]
    if action == "stage0":
        stage0()
    elif action == "stage1":
        assert read(OUT / "if1878_stage0.json")["status"] == "PASS"
        stage1()
    elif action == "stage2":
        ladder("stage2", (600, 1027))
    elif action == "stage3-720":
        assert read(OUT / "if1878_stage2.json")["status"] == "ambiguous at 600"
        ladder("stage3", (720,))
    else:
        raise ValueError(action)


if __name__ == "__main__":
    main()

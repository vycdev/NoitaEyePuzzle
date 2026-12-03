#!/usr/bin/env python3
"""Generate, anonymously score, then independently grade the W139 packets."""

import argparse
from bisect import bisect_right
from collections import Counter
from contextlib import contextmanager
from hashlib import sha256
import json
from pathlib import Path
import random
import signal
from statistics import median
import subprocess
from time import perf_counter, process_time

from spacing import audit_paths, packet_decoys, routes_for_mask
from screen import BOOKS, encode_symbols, read_book, space_positions, window_populations
from transport import (
    Transports, bank_domains, exhaustive_audit, mask_boundaries, replay_domains, replay_support,
)

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
SCRATCH = ROOT / "generated/work_W139"
RESULTS = ROOT / "results/work/W139"
WIDTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
CAPACITY = 41
J_SITE = 2 * CAPACITY
SITES = tuple(range(J_SITE + 1))
BANKS = tuple(tuple(range(i * CAPACITY, (i + 1) * CAPACITY)) for i in range(2))
SEEDS = dict(windows=2026120313901, keys=2026120313902, varying=2026120313903,
             decoys=2026120313904, order=2026120313905)
AGGREGATE_CPU = 1200


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def cardinality(bits):
    return bin(bits).count("1")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    with path.open("x", encoding="utf-8") as file:
        json.dump(value, file, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
        file.write("\n")


class BudgetExhausted(Exception):
    pass


def budget_alarm(_signal, _frame):
    raise BudgetExhausted("aggregate 1,200 CPU-second budget exhausted")


@contextmanager
def timed_phase(name):
    """Use one process-CPU budget across separate, sealed stages."""
    path = SCRATCH / "cpu.json"
    ledger = read_json(path) if path.exists() else []
    remaining = AGGREGATE_CPU - sum(row["cpu_seconds"] for row in ledger)
    if remaining <= 0:
        raise BudgetExhausted("aggregate CPU-second budget already exhausted")
    start = utc()
    cpu_start, wall_start = process_time(), perf_counter()
    signal.signal(signal.SIGPROF, budget_alarm)
    signal.setitimer(signal.ITIMER_PROF, remaining)
    status = "UNKNOWN"
    try:
        yield
        status = "complete"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        row = dict(phase=name, start_utc=start, end_utc=utc(), status=status,
                   cpu_seconds=round(process_time() - cpu_start, 6),
                   wall_seconds=round(perf_counter() - wall_start, 6))
        path.write_text(json.dumps([*ledger, row]) + "\n", encoding="utf-8")
        print(row, flush=True)


def source_windows(books, rng):
    selected, used = [], [[] for _ in books]
    for _ in range(12):
        windows = []
        for width in WIDTHS:
            population = window_populations(books, width)
            for _ in range(10000):
                rank = rng.randrange(population[-1])
                runo = bisect_right(population, rank) - 1
                start = rank - population[runo]
                stop = start + width
                if all(stop <= lower or upper <= start for lower, upper in used[runo]):
                    used[runo].append((start, stop))
                    windows.append((runo, start))
                    break
            else:
                raise RuntimeError("window draw cap reached")
        selected.append(windows)
    return selected


def make_key(rng, alphabet):
    initial = rng.sample(SITES, len(SITES))
    readers = rng.sample(BANKS[0], len(alphabet)) + [J_SITE]
    actions = [rng.sample(BANKS[1], CAPACITY) + rng.sample(BANKS[0], CAPACITY) + [J_SITE]
               for _ in alphabet]
    return initial, readers, actions


def draw_separator(rng, incoming=None):
    for _ in range(10000):
        move = rng.sample(SITES, len(SITES))
        if move[J_SITE] in BANKS[1] and (incoming is None or move.index(J_SITE) in BANKS[incoming]):
            return move
    raise RuntimeError("separator permutation draw cap reached")


def bank(site):
    return min(site // CAPACITY, 2)


def matrix_of(move):
    table = [[0] * 3 for _ in range(3)]
    for site, dest in enumerate(move):
        table[bank(site)][bank(dest)] += 1
    return table


def plant(books, windows, alphabet, key, separator, varying_rng):
    initial, readers, actions = key
    incoming = bank(separator.index(J_SITE))
    bodies, true_masks, moving, streams = [], [], [], []
    symbol = {char: i for i, char in enumerate(alphabet + " ")}
    for (runo, start), width in zip(windows, WIDTHS):
        source = books[runo][start:start + width]
        truth = space_positions(source)
        symbols = [symbol[char] for char in source]
        fixed, _ = encode_symbols(initial, readers, [*actions, separator], symbols)
        # Give each occurrence its own symbol and physical action for the
        # producer. The evaluator decodes it as the single space symbol.
        vary_actions = [draw_separator(varying_rng, incoming) for _ in truth]
        reader_list = readers[:-1] + [J_SITE] * len(truth)
        action_list = actions + vary_actions
        indices = iter(range(len(alphabet), len(alphabet) + len(truth)))
        vary_symbols = [next(indices) if char == " " else symbol[char] for char in source]
        vary, _ = encode_symbols(initial, reader_list, action_list, vary_symbols)
        for ciphertext in (fixed, vary):
            assert all(a != b for a, b in zip(ciphertext, ciphertext[1:]))
        bodies.append(fixed)
        moving.append(vary)
        true_masks.append(truth)
        streams.append(vary_actions)
    return bodies, moving, tuple(true_masks), streams


def prepare():
    public, secrets = [], []
    rngs = {name: random.Random(seed) for name, seed in SEEDS.items()}
    audits = {"local": exhaustive_audit(), "paths": audit_paths()}
    sources = {"books": {lang: digest(path) for lang, path in BOOKS.items()}}
    sources["code"] = {
        str(path.relative_to(ROOT)): digest(path)
        for path in [
            HERE / "experiment.py", HERE / "spacing.py", HERE / "transport.py",
            HERE.parent / "W117/screen.py", HERE.parent / "W117/separators.py",
            HERE.parent / "W117/bank_pair.py", HERE.parent / "W117/offbank.py",
            HERE.parent / "W117/book_bank_pairs.py", HERE.parent / "W117/fixed_j.py",
        ]
    }
    write_json(SCRATCH / "freeze.json", dict(sources=sources, seeds=SEEDS, widths=WIDTHS,
                                            panels=PANELS, audits=audits,
                                            protocol_note_sha256=digest(ROOT / "notes/work/WORK_W139.md")))
    for language, path in BOOKS.items():
        books = read_book(path, language)
        alphabet = "".join(sorted(set("".join(books)) - {" "}))
        assert 1 <= len(alphabet) <= CAPACITY
        for index, windows in enumerate(source_windows(books, rngs["windows"]), 1):
            key = make_key(rngs["keys"], alphabet)
            separator = draw_separator(rngs["keys"])
            fixed, varying, mask, moves = plant(books, windows, alphabet, key, separator, rngs["varying"])
            for arm, bodies in (("fixed", fixed), ("varying", varying)):
                decoys, availability = packet_decoys(bodies, mask, CAPACITY, rngs["decoys"])
                records = [(False, decoy) for decoy in decoys] + [(True, mask)]
                rngs["order"].shuffle(records)
                answer = next(i for i, item in enumerate(records) if item[0])
                packet_id = f"{language}{index:02d}-{arm}"
                public.append(dict(id=packet_id, bodies=bodies,
                                   candidates=[candidate for _, candidate in records]))
                secrets.append(dict(id=packet_id, alphabet=alphabet, windows=windows,
                                    key=key, separator=separator, moving=moves if arm == "varying" else None,
                                    count_matrix=matrix_of(separator), incoming=bank(separator.index(J_SITE)),
                                    answer=answer, mask=mask, availability=availability))
            if index % 4 == 0:
                print("Prepared", language, index, "paired packets", flush=True)
    public_path, answers_path = SCRATCH / "packets.json", SCRATCH / "answers.json"
    write_json(public_path, public)
    write_json(answers_path, secrets)
    write_json(SCRATCH / "prepare.json",
               dict(public_sha256=digest(public_path), answers_sha256=digest(answers_path),
                    freeze_sha256=digest(SCRATCH / "freeze.json")))


def checked_boundary(menu, glyphs, left, separator, right):
    domains = bank_domains(glyphs, left, separator, right, menu.cards)
    duplicate = replay_domains(glyphs, left, separator, right, menu.cards)
    assert domains == duplicate, (left, separator, right)
    support = menu.hall_support(*domains)
    replayed = replay_support(menu, *duplicate)
    assert support == replayed, (left, separator, right, support, replayed)
    return support


def score_packet(packet, menu):
    bodies = packet["bodies"]
    caches = [{} for _ in bodies]
    scored = []
    for candidate in packet["candidates"]:
        baseline = routes_for_mask(bodies, candidate, menu.capacity)
        assert baseline, packet["id"]
        common = menu.all_bits
        changes = []
        boundary_count = 0
        local_counts = Counter()
        for panel, glyphs, mask, cache in zip(PANELS, bodies, candidate, caches):
            for left, separator, right in mask_boundaries(glyphs, mask):
                triple = (left, separator, right)
                if triple not in cache:
                    cache[triple] = checked_boundary(menu, glyphs, *triple)
                support = cache[triple]
                local_counts[cardinality(support)] += 1
                boundary_count += 1
                lost = common & ~support
                if lost:
                    changes.append([panel, left, separator, right, hex(lost)])
                    common ^= lost
        allowed_routes = 0
        for route, bits in enumerate(menu.indices.values()):
            if common & sum(bits):
                allowed_routes |= 1 << route
        assert allowed_routes & baseline == allowed_routes
        assert (sum(cardinality(int(change[-1], 16)) for change in changes)
                + cardinality(common) == cardinality(menu.all_bits))
        scored.append(dict(baseline=baseline, common=hex(common), local_counts=dict(local_counts),
                           removal_witnesses=changes, boundaries=boundary_count))
    return dict(id=packet["id"], candidates=scored, unique_boundaries=sum(map(len, caches)))


def score():
    # Deliberately never read the answer path in this phase.
    public_path = SCRATCH / "packets.json"
    commitment = read_json(SCRATCH / "prepare.json")
    assert digest(public_path) == commitment["public_sha256"]
    manifest = read_json(SCRATCH / "freeze.json")
    assert digest(SCRATCH / "freeze.json") == commitment["freeze_sha256"]
    for path, hash_value in manifest["sources"]["code"].items():
        assert digest(ROOT / path) == hash_value, path
    menu = Transports(CAPACITY)
    scored = []
    for index, packet in enumerate(read_json(public_path), 1):
        scored.append(score_packet(packet, menu))
        if index % 8 == 0:
            print("Scored", index, "anonymous packets", flush=True)
    scores_path = SCRATCH / "scores.json"
    write_json(scores_path, scored)
    write_json(SCRATCH / "seal.json", dict(scores_sha256=digest(scores_path), sealed_utc=utc(),
                                           public_sha256=digest(public_path)))


def replay_body(initial, readers, actions, separator_moves, glyphs, alphabet, truth, menu):
    """Invert emitted card sites and advance each card directly by its location."""
    occupied_at = [0] * len(SITES)
    for site, card in enumerate(initial):
        occupied_at[card] = site
    by_site = dict(zip(readers, alphabet + " "))
    ordinary = dict(zip(alphabet, actions))
    next_move = iter(separator_moves)
    observed = []
    matrices = []
    for index, card in enumerate(glyphs):
        char = by_site[occupied_at[card]]
        assert char == truth[index], (index, char, truth[index])
        observed.append(char)
        if char == " ":
            q = next(next_move)
            assert q[J_SITE] in BANKS[1]
            counts = [[0] * 3 for _ in range(3)]
            for site in occupied_at:
                a = site // CAPACITY
                b = q[site] // CAPACITY
                counts[a][b] += 1
            q_bit = menu.bit_for_matrix(counts)
            matrices.append((index, q_bit))
            action = q
        else:
            action = ordinary[char]
        occupied_at = [action[site] for site in occupied_at]
    assert "".join(observed) == truth and next(next_move, None) is None
    return matrices


def check_rejections(bodies, candidate, scored, menu):
    """Verify every matrix in a certified empty intersection has a blocker."""
    if int(scored["common"], 16):
        return 0
    witnesses = 0
    for panel, left, separator, right, bits in scored["removal_witnesses"]:
        panel_index = PANELS.index(panel)
        glyphs = bodies[panel_index]
        mask = candidate[panel_index]
        assert (left, separator, right) in mask_boundaries(glyphs, mask)
        impossible = int(bits, 16)
        duplicate = replay_support(menu, *replay_domains(glyphs, left, separator, right, menu.cards))
        assert not impossible & duplicate
        assert not impossible & witnesses
        witnesses |= impossible
    assert witnesses == menu.all_bits
    return cardinality(witnesses)


def grade():
    public_path, answers_path = SCRATCH / "packets.json", SCRATCH / "answers.json"
    scores_path = SCRATCH / "scores.json"
    seal = read_json(SCRATCH / "seal.json")
    commitment = read_json(SCRATCH / "prepare.json")
    assert digest(scores_path) == seal["scores_sha256"]
    assert seal["public_sha256"] == digest(public_path) == commitment["public_sha256"]
    assert digest(answers_path) == commitment["answers_sha256"]
    public, scores, answers = map(read_json, (public_path, scores_path, answers_path))
    sources = {language: read_book(path, language) for language, path in BOOKS.items()}
    for lang, path in BOOKS.items():
        assert digest(path) == read_json(SCRATCH / "freeze.json")["sources"]["books"][lang]
    menu = Transports(CAPACITY)
    summaries = []
    for packet, scored, answer in zip(public, scores, answers):
        packet_id = packet["id"]
        assert packet_id == scored["id"] == answer["id"]
        fixed = answer["moving"] is None
        true_index = answer["answer"]
        true_mask = answer["mask"]
        assert packet["candidates"][true_index] == true_mask
        books = sources[packet_id[:2]]
        expected = menu.bit_for_matrix(answer["count_matrix"])
        observed_bits = 0
        true_boundaries = 0
        for i, ((runo, start), width, glyphs, mask) in enumerate(
            zip(answer["windows"], WIDTHS, packet["bodies"], true_mask)
        ):
            text = books[runo][start:start + width]
            assert list(space_positions(text)) == mask
            moves = [answer["separator"]] * len(mask) if fixed else answer["moving"][i]
            assert all(bank(move.index(J_SITE)) == answer["incoming"] for move in moves)
            matrices = replay_body(*answer["key"], moves, glyphs, answer["alphabet"], text, menu)
            assert [index for index, _ in matrices] == mask
            for (separator, actual), (left, sep, right) in zip(matrices, mask_boundaries(glyphs, mask)):
                assert separator == sep
                if fixed:
                    assert actual == expected
                true_boundaries += 1
                observed_bits |= actual
                assert checked_boundary(menu, glyphs, left, sep, right) & actual
        candidates = scored["candidates"]
        true_row = candidates[true_index]
        decoys = [row for i, row in enumerate(candidates) if i != true_index]
        certs = sum(check_rejections(packet["bodies"], candidate, row, menu)
                    for candidate, row in zip(packet["candidates"], candidates))
        support = int(true_row["common"], 16)
        assert true_row["boundaries"] == true_boundaries
        assert true_row["baseline"] & (1 << answer["incoming"])
        if fixed:
            assert support & expected
        counts = [cardinality(int(row["common"], 16)) for row in decoys]
        assert len(decoys) == answer["availability"]["decoys_drawn"]
        summaries.append(dict(
            id=packet_id, availability=answer["availability"], source_windows=answer["windows"],
            incoming="AB"[answer["incoming"]], true_space_counts=list(map(len, true_mask)),
            true_support=true_row["common"], true_support_size=cardinality(support),
            expected_matrix=answer["count_matrix"] if fixed else None,
            actual_matrix_types=cardinality(observed_bits), true_boundary_count=true_boundaries,
            decoy_support_sizes=counts, decoy_routes=[row["baseline"] for row in decoys],
            rejects=counts.count(0), passes_threshold=len(decoys) == 12 and counts.count(0) >= 10,
            scored_boundaries=sum(row["boundaries"] for row in candidates),
            unique_boundaries=scored["unique_boundaries"], matrix_contradictions_replayed=certs,
        ))
    assert len(public) == len(scores) == len(answers) == len(summaries) == 48
    population = {}
    for arm in ("fixed", "varying"):
        packets = [row for row in summaries if row["id"].endswith(arm)]
        decoy_widths = [width for row in packets for width in row["decoy_support_sizes"]]
        population[arm] = dict(
            packets=len(packets), decoys=len(decoy_widths), decoys_eliminated=decoy_widths.count(0),
            true_eliminated=sum(row["true_support_size"] == 0 for row in packets),
            rejected_enough=sum(row["passes_threshold"] for row in packets),
            full_decoy_sets=sum(len(row["decoy_support_sizes"]) == 12 for row in packets),
            true_support_range=[min(row["true_support_size"] for row in packets),
                                median(row["true_support_size"] for row in packets),
                                max(row["true_support_size"] for row in packets)],
            decoy_support_range=[min(decoy_widths), median(decoy_widths), max(decoy_widths)],
        )
    write_json(RESULTS / "main.json", dict(
        timings_before_grade=read_json(SCRATCH / "cpu.json"),
        sut="independent Hall assignment and explicit J/2x2 allocation",
        metadata=read_json(SCRATCH / "freeze.json"), scoring_seal=seal, answer_commitment=commitment,
        aggregates=population, matrix_catalog=menu.catalog(), packets=summaries,
    ))
    print(json.dumps(population, sort_keys=True), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("prepare", "score", "grade"))
    phase = parser.parse_args().phase
    stages = {"prepare": prepare, "score": score, "grade": grade}
    with timed_phase(phase):
        stages[phase]()


if __name__ == "__main__":
    main()

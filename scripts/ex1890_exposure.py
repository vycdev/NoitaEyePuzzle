"""Reproduce the opened W4 practice packets and freeze the oracle allocation."""

from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import re
from resource import RUSAGE_CHILDREN, getrusage
from shutil import copy2
from statistics import median
import sys
from time import process_time
from urllib.request import urlopen
from unittest.mock import patch

import cp1876_allocate as reference
import cp1876_pilot as ties
import cr1413_prepare
import ctw1873_practice as geometry
import fl1887_intake as ladder
import lw1780_data
from el1774_model import Practice
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from lw1780_layout import physical
from nj1775_model import bank
from nj1775_run import parse_body
from se1731_panel import checked, git

OUT = ROOT / "results/expose_1890_20261127"
WORK = ROOT / "generated/expose_1890"
OLD = ROOT / "results/finladder_1887_20261127"
LIMIT = 12600
TOTAL = 15000
PROPOSAL = 1100
READER = 1500
ROOT_CPU = 100
AWAKE_RESERVE = 300
CPU_RESERVE = 90
CLOCK_START = process_time()
RUNGS = {"FA": (480, 360), "FB": (480, 360), "EN1": (600, 480)}
SCOPE = "Opened synthetic practice puzzles with oracle-allocated supply and supplied floor sites."


def receipt(label):
    return OUT / f"ex1890_{label}.json"


def local(tag, kind):
    return WORK / "inputs" / f"ex1890_{tag}.{kind}.json"


def remaining():
    return read(receipt("START"))["start_awake"] + LIMIT - awake()


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() - CLOCK_START + children.ru_utime + children.ru_stime


def checkpoint(label, **details):
    left = remaining()
    row = dict(utc=utc(), awake_seconds=round(LIMIT - left, 3),
               remaining_awake_seconds=round(left, 3), **details)
    write(receipt(label), row)
    print(label, row.get("status", ""), row["awake_seconds"], flush=True)
    return row


def begin(label, **details):
    assert remaining() > AWAKE_RESERVE
    return checkpoint(label + "_START", status="RUNNING", free_bytes=free_disk(), **details)


def seed(tag, purpose):
    return int.from_bytes(sha256(f"Noita/1890/{tag}/{purpose}".encode()).digest()[:16], "big")


def digest(value):
    return sha256(ladder.canonical(value)).hexdigest()


def load(spec):
    return read(checked(spec))


def ledger():
    """Check both ledger sources and retain only short matching excerpts."""
    revision = git("rev-parse", "origin/main").stdout.decode().strip()
    records = {}
    pattern = re.compile(
        r"exposure[- ]balanc|pair[- ]balanc|balanc\w* (?:the )?(?:row |letter )?exposure|"
        r"balanc\w* (?:supply|allocation)|(?:pair|row)[- ]cover\w* allocation|"
        r"allocation.{0,45}adjacent (?:letter )?pairs|"
        r"adjacent (?:letter )?pairs.{0,45}allocation|copypilot|finladderw4", re.I
    )
    for name in ("notes/IDEAS.md", "data/research-map.json", "research-map.html"):
        body = (ROOT / name).read_text()
        clips = [dict(line=body.count("\n", 0, match.start()) + 1,
                      excerpt=body[max(0, match.start() - 55):match.end() + 55])
                 for match in pattern.finditer(body)]
        records[name] = dict(file=pin(ROOT / name), hits=clips)
    return dict(revision=revision, records=records, identical=0,
                closest="1876 optimized copy count without using the planted text. 1887 read the "
                        "Finnish ladder using that copy-count rule. Neither balanced row exposures.")


def restore_public(spec):
    path = ROOT / spec["raw"]["path"]
    if not path.exists():
        path = WORK / "sources" / f"pg{spec['id']}.txt"
        path.parent.mkdir(exist_ok=True)
        if not path.exists():
            with urlopen(spec["fetch_url"], timeout=30) as stream:
                raw = stream.read(spec["raw"]["bytes"] + 1)
            assert len(raw) == spec["raw"]["bytes"]
            assert sha256(raw).hexdigest() == spec["raw"]["sha256"]
            path.write_bytes(raw)
    restored = verify(spec["raw"], path)
    _, body = parse_body(path.read_text(encoding="utf-8-sig"))
    assert sha256(body.encode()).hexdigest() == spec["normalized_sha256"]
    return body, restored


def make_packet(deck, truth, windows, cuts):
    original = [row[:k] + [None] * (len(row) - k)
                for row, k in zip(truth["plaintext"], cuts, strict=True)]
    crib, added, contested, conflict = geometry.copy_letters(original, windows["trimmed"])
    assert not contested and not conflict
    assert all(truth["plaintext"][m][i] == x for m, i, x in added)
    mask = [[2 if supplied is None and tied is not None else int(supplied is not None)
             for supplied, tied in zip(before, after, strict=True)]
            for before, after in zip(original, crib, strict=True)]
    return deck | {"crib": crib}, dict(cuts=list(cuts), mask=mask), len(added)


def reconstruct(truth, edits):
    q = truth["q"] if edits["reset_override"] is None else edits["reset_override"]
    rows = [row.copy() for row in truth["T"]]
    for x, changes in edits["move_edits"]:
        for pos, value in changes:
            rows[x][pos] = value
    text = [row.copy() for row in truth["plaintext"]]
    for m, i, old, new in edits["text_edits"]:
        assert text[m][i] == old
        text[m][i] = new
    return dict(q=q, T=rows, plaintext=text)


def supply_reference(tag, truth, windows, quota):
    lengths = list(map(len, truth["plaintext"]))
    if tag == "EN1" and quota == 600:
        cuts = geometry.random_prefixes(lengths, quota, geometry.seed("en1", "supply"))
        exact = read(ties.PREVIOUS / "ctw1873_STAGE1.json")["cases"]["en1"]["cuts"]
        assert cuts == exact
        return cuts, "1873 seeded prefix draw and 1876 tied arm"
    offers, cuts = reference.allocate(lengths, windows["trimmed"], quota)
    return cuts, f"1876 frozen copy-count allocation ({offers} reachable cells)"


def record_arm(tag, quota, arm, packet, mask, added, reference_rule=None):
    key = f"{tag}-{quota}-{arm}"
    packet_path, mask_path = local(key, "packet"), local(key, "mask")
    write(packet_path, packet)
    write(mask_path, mask)
    return dict(tag=key, packet=pin(packet_path), mask=pin(mask_path), cuts=mask["cuts"],
                mask_codes=["".join(map(str, row)) for row in mask["mask"]],
                supplied=quota, copied=added, effective=quota + added,
                contiguous=sum(ties.cuts(packet["crib"])), rule=reference_rule)


def setup():
    begin("STAGE0")
    old = read(OLD / "fl1887_FREEZE.json")
    assert old["reader_commit"] == geometry.READER
    for spec in (*old["code"], *old["historical_protocols"], old["reader_freeze"]):
        verify(spec)
    detector_spec = read(ties.PREVIOUS / "ctw1873_STAGE0.json")["detector"]
    detector = WORK / "assets" / "ex1890_detect.dylib"
    detector.parent.mkdir(exist_ok=True)
    copy2(checked(detector_spec), detector)
    verify(detector_spec, detector)
    native_assets = {}
    for name, prior_asset in read(ties.receipt("STAGE0"))["native_assets"].items():
        target = detector.parent / name
        copy2(checked(prior_asset), target)
        native_assets[name] = verify(old["assets"][name], target)
    assert len(native_assets) == 18

    packets = {}
    sources = read(OLD / "fl1887_SOURCES.json")["chosen"]
    recovered = read(OLD / "fl1887_CERTIFICATES.json")["rungs"]["600"]
    ledger_check = ledger()
    for tag in RUNGS:
        if tag == "EN1":
            deck, truth = ties.replay_1873("en1")
            windows = load(ties.input_pin("en1", "windows"))
            source = read(ties.PREVIOUS / "ctw1873_SOURCES.json")["books"]["en1"]["raw"]
            draws = dict(seed=geometry.seed("en1", "deck"), answer_sha256=digest(truth),
                         archive=pin(ties.PREVIOUS / "ctw1873_STAGE1.json"))
        else:
            source_spec = sources[tag]
            body, source = restore_public(source_spec)
            model = Practice(read(geometry.FRAME)["framing"], {source_spec["id"]: body})
            master = ladder.seed(tag, "deck")
            with patch.object(lw1780_data, "bank", lambda _, s: bank("floor", s)):
                deck, truth, _ = lw1780_data.draw(model, source_spec, master, [1] * 9)
            old_deck = old["declarations"][tag]
            assert master == old_deck["seed"] and digest(truth) == old_deck["answer"]["sha256"]
            assert digest(deck["ciphertext"]) == old_deck["cipher_sha256"]
            assert deck["sites"] == old_deck["sites"]
            with patch.object(geometry, "DETECTOR", detector):
                maximal, trimmed = geometry.detect(deck["ciphertext"])
            windows = dict(maximal=maximal, trimmed=trimmed)
            assert digest(windows) == old_deck["windows"]["sha256"]
            draws = dict(seed=master, answer_sha256=digest(truth), windows_sha256=digest(windows))

        assert deck["sites"] == list(bank("floor", draws["seed"]))
        answer_path, windows_path = local(tag, "answer"), local(tag, "windows")
        write(answer_path, truth)
        write(windows_path, windows)
        arms, historical = {}, {}
        for quota in sorted(set(RUNGS[tag]) | {600}, reverse=True):
            cuts, ref_rule = supply_reference(tag, truth, windows, quota)
            packet, mask, added = make_packet(deck, truth, windows, cuts)
            archive_match = False
            if tag != "EN1":
                frozen = old["declarations"][tag]["rungs"][str(quota)]
                assert digest(mask) == frozen["mask"]["sha256"] and list(cuts) == frozen["cuts"]
                expected_packet = frozen["packet"]
            elif quota == 600:
                expected_packet = read(ties.receipt("STAGE1_INPUTS"))["inputs"]["en1-tied"]["packet"]
            else:
                expected_packet = None
            if expected_packet:
                assert digest(packet) == expected_packet["sha256"]
                archive_match = True
            if quota == 600:
                assert expected_packet and ladder.canonical(packet) == checked(expected_packet).read_bytes()
                if tag != "EN1":
                    assert ladder.canonical(mask) == checked(frozen["mask"]).read_bytes()
                    archived_key = reconstruct(truth, recovered[tag])
                    assert digest(archived_key) == recovered[tag]["recovered_key_sha256"]
                    with patch.object(ladder, "remaining", remaining):
                        certificate = ladder.certify(packet, truth, archived_key)
                    assert certificate["read"] and certificate["correct"] == recovered[tag]["correct"]
                    historical["archived_600_read"] = certificate
                historical["full_planted_roundtrip"] = physical(packet, truth, frozen_law=False)
                assert historical["full_planted_roundtrip"] == dict(
                    messages=9, letters=1027, forward=True, reverse=True, decoded=True)
            arm = record_arm(tag, quota, "frozen", packet, mask, added, ref_rule)
            arms[str(quota)] = arm | dict(archive_digest_matched=archive_match,
                                         retained_packet_bytes_matched=quota == 600)
        packets[tag] = dict(source=source, draw=draws, ciphertext_sha256=digest(deck["ciphertext"]),
                            sites=deck["sites"], truth=pin(answer_path), windows=pin(windows_path),
                            replay=historical, frozen=arms)

    checkpoint("STAGE0", status="PASS", ledger=ledger_check, decks=packets,
               native_assets=native_assets, detector=pin(detector), cpu_seconds=round(cpu(), 6))


ALLOCATION = (
    "Reserve one reset-anchor letter in each message, charged against the quota. Say a run is "
    "a prefix of two or more originally supplied letters. Each run must be at least the median "
    "of the nine frozen prefix lengths for that deck and quota. The frozen proposer requires a "
    "nonempty prefix per message. One-letter anchors contribute zero adjacent uses. Beyond those "
    "anchors allocate only whole reset-anchored prefixes so the frozen proposer scores every "
    "original pair. Count exposure over all 27 rows. A row that never acts has a fixed zero "
    "and cannot affect replay. Maximize the minimum original adjacent-pair count across the "
    "rows that act at least once in the complete planted text, then maximize distinct ordered "
    "original adjacent pairs. A pair counts for its first letter. Copy ties are applied afterward "
    "under the unchanged one-hop rule."
)
ALLOC_SOLVER = dict(workers=1, seed=1890, deterministic_seconds=180, wall_seconds=240,
                    tie_break="single-worker deterministic CP-SAT search order")


def exposures(text, mask, alphabet):
    counts = [Counter() for _ in range(alphabet)]
    pair_sets = {key: set() for key in ("original", "effective", "contiguous")}
    for letters, supply in zip(text, mask, strict=True):
        has_prefix = True
        for i, (x, y) in enumerate(zip(letters, letters[1:])):
            row = counts[x]
            first, second = supply[i:i + 2]
            row[("hidden_uses", "supplied_uses", "copied_uses")[first]] += 1
            has_prefix = has_prefix and bool(first and second)
            for category, known in (("original", first == second == 1),
                                    ("effective", bool(first and second)),
                                    ("contiguous", has_prefix)):
                if known:
                    row[f"{category}_adjacent"] += 1
                    pair_sets[category].add((x, y))
    fields = ("supplied_uses", "copied_uses", "hidden_uses",
              "original_adjacent", "effective_adjacent", "contiguous_adjacent")
    by_row = [{field: row[field] for field in fields} for row in counts]
    hist = {field: dict(sorted(Counter(row[field] for row in by_row).items())) for field in fields}
    active = [x for x, row in enumerate(by_row) if sum(row[k] for k in fields[:3])]
    return dict(rows=by_row, histograms=hist, minimum={f: min(row[f] for row in by_row) for f in fields},
                active_minimum={f: min(by_row[x][f] for x in active) for f in fields},
                distinct_pairs={k: len(pairs) for k, pairs in pair_sets.items()},
                no_nonterminal_occurrences=sorted(set(range(alphabet)) - set(active)))


def optimize(text, frozen_cuts, quota, alphabet=27):
    from ortools import __version__
    from ortools.sat.python import cp_model

    shortest = int(median(frozen_cuts))
    assert shortest >= 2
    problem = cp_model.CpModel()
    cuts = [problem.new_int_var_from_domain(cp_model.Domain.from_intervals(
        [(1, 1), (shortest, len(row))] if shortest <= len(row) else [(1, 1)]), f"cut_{m}")
            for m, row in enumerate(text)]
    problem.add(sum(cuts) == quota)
    possible_pairs = defaultdict(list)
    row_hits = [[] for _ in range(alphabet)]
    for m, row in enumerate(text):
        first_occurrence = {}
        indicators = {}
        for i, pair in enumerate(zip(row, row[1:]), 2):
            threshold = max(i, shortest)
            if threshold > len(row):
                break
            if threshold not in indicators:
                active = problem.new_bool_var(f"msg_{m}_through_{threshold}")
                problem.add(cuts[m] >= threshold).only_enforce_if(active)
                problem.add(cuts[m] < threshold).only_enforce_if(~active)
                indicators[threshold] = active
            active = indicators[threshold]
            row_hits[pair[0]].append(active)
            first_occurrence.setdefault(pair, active)
        for pair, first in first_occurrence.items():
            possible_pairs[pair].append(first)
    present = []
    for (x, y), indicators in sorted(possible_pairs.items()):
        seen = problem.new_bool_var(f"pair_{x}_{y}")
        problem.add_max_equality(seen, indicators)
        present.append(seen)
    totals = Counter(x for row in text for x in row[:-1])
    row_floor = problem.new_int_var(0, min(totals.values()), "acting_row_floor")
    for x in sorted(totals):
        problem.add(row_floor <= sum(row_hits[x]))
    weight = len(present) + 1
    problem.maximize(weight * row_floor + sum(present))
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = ALLOC_SOLVER["workers"]
    solver.parameters.random_seed = ALLOC_SOLVER["seed"]
    solver.parameters.max_deterministic_time = ALLOC_SOLVER["deterministic_seconds"]
    solver.parameters.max_time_in_seconds = min(ALLOC_SOLVER["wall_seconds"], remaining() - AWAKE_RESERVE)
    status = solver.solve(problem)
    assert status in (cp_model.OPTIMAL, cp_model.FEASIBLE), solver.status_name(status)
    selection = [solver.value(cut) for cut in cuts]
    assert sum(selection) == quota and all(k == 1 or k >= shortest for k in selection)
    return selection, dict(status=solver.status_name(status), minimum_run=shortest, objective_weight=weight,
                           minimum_acting_original_adjacent=solver.value(row_floor),
                           distinct_original_pairs=sum(solver.value(x) for x in present),
                           objective=int(solver.objective_value), upper_bound=solver.best_objective_bound,
                           deterministic_seconds=solver.response_proto.deterministic_time,
                           wall_seconds=solver.wall_time, ortools=__version__)


def allocations():
    begin("STAGE1")
    stage0 = read(receipt("STAGE0"))
    decks = stage0["decks"]
    for tag, deck in decks.items():
        truth, windows = load(deck["truth"]), load(deck["windows"])
        text = truth["plaintext"]
        deck["oracle"] = {}
        for raw_quota, ref in deck["frozen"].items():
            ref["exposure"] = exposures(text, load(ref["mask"])["mask"], 27)
        for quota in RUNGS[tag]:
            ref = deck["frozen"][str(quota)]
            start_packet = load(ref["packet"])
            cuts, proof = optimize(text, ref["cuts"], quota)
            packet, mask, added = make_packet(start_packet, truth, windows, cuts)
            record = record_arm(tag, quota, "oracle", packet, mask, added, ALLOCATION)
            exposure = exposures(text, mask["mask"], 27)
            assert exposure["active_minimum"]["original_adjacent"] == proof["minimum_acting_original_adjacent"]
            assert exposure["distinct_pairs"]["original"] == proof["distinct_original_pairs"]
            deck["oracle"][str(quota)] = record | dict(exposure=exposure, optimization=proof)
            print(tag, quota, proof, flush=True)

    fa = decks["FA"]
    selected = fa["oracle"]["360"]
    packet, windows = load(selected["packet"]), load(fa["windows"])
    shuffle_seed = seed("FA-360", "shuffle")
    with patch.object(geometry, "DETECTOR", checked(stage0["detector"])), patch.object(
            cr1413_prepare, "matched_null", ladder.shuffle_with_fixed_messages):
        shuffled, audit = ties.shuffle(packet, windows, shuffle_seed)
    assert shuffled["crib"] == packet["crib"] and shuffled["sites"] == packet["sites"]
    assert all(glyph == other for known, body, null in zip(
        packet["crib"], packet["ciphertext"], shuffled["ciphertext"], strict=True)
               for x, glyph, other in zip(known, body, null, strict=True) if x is not None)
    destination = local("FA-360-oracle-shuffle", "packet")
    write(destination, shuffled)
    shuffle = dict(tag="FA-360-oracle-shuffle", packet=pin(destination), mask=selected["mask"],
                   mask_codes=selected["mask_codes"], starting_seed=shuffle_seed, audit=audit,
                   ciphertext_sha256=digest(shuffled["ciphertext"]))
    draft = read(WORK / "tmp" / "ex1890_all_row_draft.json")
    preflight = dict(
        globally_unused={tag: deck["oracle"]["480"]["exposure"]["no_nonterminal_occurrences"]
                         for tag, deck in decks.items()},
        original_objective="On each deck, a minimum across all 27 is identically zero. "
                           "The pair-count optimum alone left FA row 3 at zero at 480. "
                           "Before the freeze, fixed-zero rows were omitted from the optimization "
                           "minimum. They remain in every exposure histogram.",
        first_attempt="A version-specific CP-SAT status formatter raised an exception. The call "
                      "was fixed and the allocation stage rerun before any freeze or reader.",
        first_attempt_cpu_upper_bound=read(WORK / "tmp" / "ex1890_first_cpu_upper.json"),
        all_row_draft_cpu_seconds=draft["cpu_seconds_this_process"] if draft else 0)
    checkpoint("STAGE1", status="ORACLE_ALLOCATION_READY", scope=SCOPE, preflight=preflight,
               allocation=ALLOCATION, optimizer=ALLOC_SOLVER, decks=decks, shuffle=shuffle,
               cpu_seconds_this_process=round(cpu(), 6))


if __name__ == "__main__":
    (WORK / "inputs").mkdir(parents=True, exist_ok=True)
    environment(WORK / "tmp")
    {"setup": setup, "allocate": allocations}[sys.argv[1]]()

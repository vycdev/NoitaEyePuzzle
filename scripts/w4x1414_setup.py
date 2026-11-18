"""Pin the open practice inputs and check the wider step 1393 build."""
import copy
import hashlib
import itertools
import json
import math
import shutil
import sys

from w4x1414_common import (
    BINARY, HARD, HW, OLD, OUT, ROOT, TABLES, WORK, before, checkpoint, free_disk,
    load, physical, pin, planted, practice, run_children, verify_pin, write_packet,
)

FAST = ROOT / "generated/nc1393"
FAST_RECEIPTS = ROOT / "results/nodecost2_1393_20261117"
PIN1412 = ROOT / "results/freshgate716c_1412_20261118/STAGE0.json"
R2 = ROOT / "results/multicert_1383_20261117/RULE_FREEZE.json"
GUARD = ROOT / "results/guard38_1404_20261118/SELECTION.json"
MOVES = HW / "moves.npz"
PATCH = ROOT / "scripts/w4x1414_decoder.patch"
TAGS = ("en0", "fi0", "en1", "fi1", "null")


def move_rows(deck_size):
    for size in (0, 2, 3, 4):
        for sites in itertools.combinations(range(deck_size), size):
            for targets in itertools.permutations(sites):
                if not any(x == y for x, y in zip(sites, targets)):
                    yield sites, targets


def canonical_move(row):
    return bytes(x for x, y in enumerate(row) if x != y) + bytes(y for x, y in enumerate(row) if x != y)


def stage0():
    before("STAGE0_START")
    import numpy as np

    frozen = load(PIN1412)
    build = load(FAST_RECEIPTS / "BUILD_fast.json")
    pins = [verify_pin(build["binary"]), verify_pin(build["source"]),
            verify_pin(frozen["selected_asset"], FAST / "fast"), verify_pin(frozen["fast_build"]),
            *(verify_pin(p) for p in frozen["fast_dependencies"] + frozen["verified"]),
            verify_pin(frozen["lineage"]), verify_pin(frozen["plan"])]
    for item in frozen["step1394_assets"]:
        name = item["path"].split("/")[-1]
        if name == "refill":
            continue
        original = ROOT.parent / "NoitaEyePuzzle-lane2/generated/rb1388" / name
        pins.append(verify_pin(item, original))
        target = TABLES / name
        shutil.copyfile(original, target)
        pins.append(verify_pin(item, target))
    r2 = load(R2)
    assert (r2["chosen_rule"], r2["R2_agreement"], r2["k"], r2["readability_floor"]) == ("R2", .98, 20, -2.46)
    guard = load(GUARD)
    assert (guard["status"], guard["rule"]) == ("FROZEN", "worst_message")
    pins.extend([pin(R2), pin(GUARD), verify_pin(guard["thresholds"]),
                 pin(ROOT / "scripts/lb1394_common.py"), pin(ROOT / "scripts/gd1404_guard.py")])
    spec = load(ROOT / "results/widerefill_1377_20261117/CATALOGUE.json")["moves"]
    move_pin = verify_pin(spec, MOVES)
    with np.load(MOVES) as catalog:
        stored = [
            bytes(int(x) for x, y in zip(sites, targets) if x != y) +
            bytes(int(y) for x, y in zip(sites, targets) if x != y)
            for sites, targets in zip(catalog["sites"], catalog["images"], strict=True)
        ]
    independent = [bytes(sites) + bytes(targets) for sites, targets in move_rows(29)]
    expected_count = 1 + math.comb(29, 2) + 2 * math.comb(29, 3) + 9 * math.comb(29, 4)
    assert len(stored) == len(set(stored)) == expected_count == 221474
    assert stored == independent, "1321 move order or rows differ"
    packet, packet_pin = practice("en0", 50)
    truth, truth_pin = planted("en0")
    assert len(physical(truth, packet)) == 1027
    checkpoint("STAGE0", status="PASS", pins=pins, move_list=move_pin, rows=expected_count,
               exact_order_and_set=True, floor=r2["readability_floor"],
               known_key=dict(case="en0", messages=9, characters=1027,
                              packet=packet_pin, witness=truth_pin))


def native_job(tag, packet, cap, binary=BINARY, flags=()):
    return tag, [binary, packet, WORK / "outputs" / f"{tag}.json", *flags], cap + 12


def toy_brute(packet, given):
    """Independent permutation oracle across every starting name and unknown move."""
    n, a = packet["n"], packet["a"]
    readers = [n * x // a for x in range(a)]
    slot_to_letter = {r: x for x, r in enumerate(readers)}
    found = {}
    tested = 0
    for row in itertools.permutations(range(n)):
        if sum(x != y for x, y in enumerate(row)) > 4:
            continue
        if any((row[r] + 1) % n == readers[1] for r in readers):
            continue
        moves = [given["T"][0], row, *given["T"][2:]]
        pull = [[(r + 1) % n for r in move] for move in moves]
        for names in itertools.permutations(range(n)):
            tested += 1
            text = []
            for ct, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
                deck = names
                body = []
                for card, known in zip(ct, crib, strict=True):
                    if known is None:
                        x = slot_to_letter.get(deck.index(card))
                        if x is None:
                            break
                    else:
                        x = known
                        if deck[readers[x]] != card:
                            break
                    body.append(x)
                    deck = tuple(deck[r] for r in pull[x])
                else:
                    text.append(tuple(body))
                    continue
                break
            else:
                flat = tuple(itertools.chain.from_iterable(pull)) + names
                found[flat] = tuple(text)
    return found, tested


def verify_toy(packet, expected):
    out = WORK / "outputs/toy.json"
    result = load(out)
    assert result["status"] == "ALL" and result["beam_pruned"] == 0
    keys = {tuple(key) for key in result["solutions"]}
    assert keys == expected.keys(), (len(keys), len(expected), keys ^ expected.keys())
    assert len(keys) == len(result["solutions"]) == result["certified_completions"]
    texts = set()
    for key in keys:
        n, a = packet["n"], packet["a"]
        moves = [[(v - 1) % n for v in key[i*n:(i+1)*n]] for i in range(a)]
        text = expected[key]
        physical(dict(q=list(key[a*n:]), T=moves, plaintext=text), packet)
        texts.add(text)
    with (WORK / "outputs/toy.json.alltexts.jsonl").open() as stream:
        produced = {tuple(map(tuple, json.loads(line)["witness"]["plaintext"])) for line in stream}
    historical = {tuple(map(tuple, row)) for row in load(OLD / "toy_brute_W4.json")}
    assert produced == texts == historical
    return dict(keys=len(keys), texts=len(texts), expanded=result["expanded"], native=pin(out))


def stage1():
    if (OUT / "STAGE1_START.json").exists():
        start = load(OUT / "STAGE1_START.json")["awake_seconds"]
    else:
        start = before("STAGE1_START")["awake_seconds"]
    deadline = min(start + 45 * 60, HARD)
    assert load(OUT / "STAGE0.json")["status"] == "PASS"
    source = WORK / "refill.cpp"
    # patch(1) refuses to overwrite an existing output with stale input.
    source.unlink(missing_ok=True)
    run_children([("patch", ["patch", "-s", "-o", source, FAST / "fast.cpp", "-i", PATCH], 15)], deadline)
    flags = ["-O3", "-std=c++17", "-Wno-deprecated-declarations"]
    run_children([("build", ["clang++", *flags, "-I", ROOT / "scripts", source, "-o", BINARY], 60)], deadline)
    cat = WORK / "catalogue29.txt"
    run_children([("catalogue", [BINARY, "--list-w4", 29, cat], 30)], deadline)
    with cat.open() as stream:
        native = [canonical_move(tuple(map(int, line.split()))) for line in stream]
    expected = [bytes(sites) + bytes(targets) for sites, targets in move_rows(29)]
    assert native == expected
    checkpoint("STAGE1_CATALOGUE", status="PASS", count=len(native), exact_pinned_order=True, dump=pin(cat))

    frozen = load(PIN1412)["benchmark"]
    source_packet = ROOT.parent / "NoitaEyePuzzle-lane3" / frozen["packet"]["path"]
    source_pin = verify_pin(frozen["packet"], source_packet)
    lines = source_packet.read_text().splitlines()
    lines[-6] = str(TABLES / "lm_en.bin")
    lines[-3] = str(TABLES / "S_en.bin")
    fields = lines[0].split()
    fields[3] = "360"
    lines[0] = " ".join(fields)
    lines[-1] = "- 5000 frequent"
    packet = WORK / "inputs/l1249_prefix.txt"
    packet.write_text("\n".join(lines) + "\n")
    run_children([
        native_job("prefix_frozen", packet, 360, binary=FAST / "fast"),
        native_job("prefix_copy", packet, 360),
    ], deadline)
    files = [WORK / "outputs" / f"prefix_{arm}.json.expansions.jsonl" for arm in ("frozen", "copy")]
    digest = hashlib.sha256()
    with files[0].open("rb") as first, files[1].open("rb") as second:
        for record in range(5000):
            a, b = first.readline(), second.readline()
            assert a and a == b, f"Different L1249 branch record {record+1}"
            digest.update(a)
    assert digest.hexdigest() == frozen["runs"]["1393"]["prefix_sha256"]
    rates = {}
    for arm in ("frozen", "copy"):
        row = load(WORK / "outputs" / f"prefix_{arm}.json")
        assert row["status"] == "NODE_LIMIT" and row["expanded"] == 5000
        rates[arm] = row["expanded"] / row["elapsed_seconds"]
    checkpoint("STAGE1_PREFIX", status="PASS", records=5000, sha256=digest.hexdigest(),
               source=source_pin, artifact=pin(packet), nodes_per_second=rates)

    toy = load(OLD / "inputs/toy.json")
    given = load(OLD / "toy_given.json")
    toy_input = write_packet(WORK / "inputs/toy.txt", toy, 90, witness=given, beam=0, keepall=True)
    run_children([native_job("toy", toy_input, 90, flags=("--w4", "--all-keys"))], deadline)
    brute, tested = toy_brute(toy, given)
    assert tested == 544320
    checkpoint("STAGE1_TOY", status="PASS", brute_candidates=tested, **verify_toy(toy, brute))

    packet, _ = practice("en0", 50)
    truth, _ = planted("en0")
    key = dict(q=[-1] * 29, T=truth["T"])
    wrong = copy.deepcopy(packet)
    wrong["crib"][0][0] = (wrong["crib"][0][0] + 1) % 27
    paths = {name: write_packet(WORK / "inputs" / f"{name}.txt", p, 180, witness=key, beam=0)
             for name, p in (("oracle", packet), ("wrong_prefix", wrong))}
    run_children([native_job(name, path, 180, flags=("--w4",)) for name, path in paths.items()], deadline)
    result = load(WORK / "outputs/oracle.json")
    refuted = load(WORK / "outputs/wrong_prefix.json")
    assert result["status"] == "ALL" and result["distinct_texts"] == 1
    assert refuted["status"] == "UNSAT" and refuted["distinct_texts"] == 0
    with (WORK / "outputs/oracle.json.alltexts.jsonl").open() as stream:
        witness = json.loads(stream.readline())["witness"]
        assert not stream.readline()
    assert physical(witness, packet) == physical(truth, packet)
    checkpoint("STAGE1", status="PASS", binary=pin(BINARY), materialized_source=pin(source),
               patch=pin(PATCH), flags=flags, exactness_checks=["STAGE1_PREFIX", "STAGE1_TOY", "STAGE1_CATALOGUE"],
               oracle=dict(correct=1027, messages=9, elapsed=result["elapsed_seconds"],
                           first_certificate_seconds=result["first_certificate_seconds"],
                           wrong_prefix="UNSAT", wrong_elapsed=refuted["elapsed_seconds"]),
               deadline_awake_seconds=deadline)


if __name__ == "__main__":
    {"stage0": stage0, "stage1": stage1}[sys.argv[1]]()

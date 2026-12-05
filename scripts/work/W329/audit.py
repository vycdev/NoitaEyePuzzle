"""Independent full-deck pull replay and inherited-engine comparison."""

import ctypes as C
import itertools
import random
import sys
import time

from protocol import (ABC, CAP, FAMILIES, GENERATED, LEGACY_ORDER, LENGTHS, OFFSETS,
                      READERS, RESULTS, ROOT, WORD, digest, draw_plaintext, naming_menu,
                      now, read, sha, source_text, write)
from run import Engine, Table, common_metrics, int_array, separate_metrics

sys.path.insert(0, str(ROOT / "scripts"))
from naming951_model import keydeck, pullmaps


def decks(maps, word=WORD):
    return [[h[i] for i in keydeck(27, word, 1, 0)] for h in maps]


def pull_body(sequence, deck, origin, moves, *, decode):
    deck = deck[origin:] + deck[:origin]
    readers = {p: a for a, p in enumerate(READERS)}
    plaintext = []
    output = []
    for step, cell in enumerate(sequence):
        shift = sum(a + 1 for a in plaintext[-3:])
        if decode:
            alleged_reader = readers.get(deck.index(cell))
            if alleged_reader is None:
                break
            cell = (alleged_reader - shift) % 27
            output.append(cell)
        else:
            output.append(deck[READERS[(cell + shift) % 27]])
        plaintext.append(cell)
        if step >= 3:
            deck = [deck[p] for p in moves[plaintext[step - 3]]]
        else:
            deck = deck[1:] + deck[:1]
    return bytes(output)


def check_transitions(engine):
    deck = (C.c_int * 83)()
    native = (C.c_int * (27 * 83))()
    engine.lib.expand932(int_array(WORD), 1, 0, deck, native)
    assert list(deck) == keydeck(27, WORD, 1, 0)
    moves = pullmaps(27, "T1", WORD)
    for letter, pull in enumerate(moves):
        assert sorted(pull) == list(range(83))
        for position, old in enumerate(pull):
            assert native[83 * letter + position] == old
    return len(native)


def alternate_table(packet, maps, origins, rows, word=WORD, cap=CAP):
    started = time.process_time()
    moves = pullmaps(27, "T1", word)
    base_decks = decks(maps, word)
    masks = []
    depth = []
    text = bytearray()
    replays = 0
    for i, deck in enumerate(base_decks):
        for j, origin in enumerate(origins):
            if i * len(origins) + j >= rows or time.process_time() - started >= cap:
                return Table(tuple(origins), len(depth) // 9, bytes(depth), bytes(masks), bytes(text)), replays
            warm_sets = [{deck[(p + origin + step) % 83] for p in READERS} for step in range(4)]
            for body in packet:
                warm = all(c in possible for c, possible in zip(body, warm_sets))
                prefix = pull_body(body, deck, origin, moves, decode=True)
                assert warm == (len(prefix) >= 4)
                if len(prefix) == len(body):
                    assert pull_body(prefix, deck, origin, moves, decode=False) == bytes(body)
                    replays += len(body)
                masks.append(warm)
                depth.append(len(prefix))
                text.extend(prefix.ljust(len(body), b"\xff"))
    return Table(tuple(origins), len(depth) // 9, bytes(depth), bytes(masks), bytes(text)), replays


def check_report(packet, table, observations):
    shared = {k: [] for k in ("inherited_order", "joint_filter", "origin_zero_unfiltered",
                               "family_zero", "family_two", "joined_two")}
    for key in shared:
        shared[key] = [[] for _ in range(9)]
    finalists = {"shared": {}, "mixed": {}}
    joined_count = joined_settings = joint_count = replay_attempts = 0
    for pair in range(table.rows // 2):
        prefixes = [[table.prefix(2 * pair + origin, body) for body in range(9)] for origin in range(2)]
        for body, p in enumerate(prefixes[0]):
            shared["origin_zero_unfiltered"][body].append(p)
        if all(len(p) >= 4 for p in prefixes[0]):
            joint_count += 1
            for body, p in enumerate(prefixes[0]):
                shared["joint_filter"][body].append(p)
            for body in LEGACY_ORDER:
                shared["inherited_order"][body].append(prefixes[0][body])
                if len(prefixes[0][body]) < len(packet[body]):
                    break
        good = [[o for o in range(2) if min(len(prefixes[o][b]) for b in group) >= 4]
                for group in FAMILIES]
        viable = all(good)
        joined_count += viable
        joined_settings += len(good[0]) * len(good[1]) * len(good[2])
        for family, group in enumerate(FAMILIES):
            for body in group:
                for o in good[family]:
                    p = prefixes[o][body]
                    shared["family_two"][body].append(p)
                    if o == 0:
                        shared["family_zero"][body].append(p)
                    if viable:
                        shared["joined_two"][body].append(p)
        has_complete = False
        for origins in itertools.product(range(2), repeat=3):
            decoded = [prefixes[origins[b // 3]][b] for b in range(9)]
            if [len(p) for p in decoded] == list(LENGTHS):
                has_complete = True
                kind = "shared" if sum(origins) == 0 else "mixed"
                finalists[kind][(pair, origins)] = digest(b"".join(decoded))
        replay_attempts += has_complete

    for arm, bodies in shared.items():
        branch = "common" if arm in observations["common"] else "separate"
        for body, prefixes in enumerate(bodies):
            got = observations[branch][arm][body]
            maximum = max(map(len, prefixes), default=0)
            sets = [[p[i] for p in prefixes if len(p) > i] for i in range(maximum)]
            consensus = "".join(ABC[at[0]] if len(set(at)) == 1 else "?" for at in sets)
            assert got == {"depth": maximum, "hypotheses": len(prefixes),
                           "at_depth": list(map(len, sets)), "unanimous": consensus}
    for kind, witnesses in observations["separate"]["complete"].items():
        assert {(r["name"], tuple(r["origins"])): r["sha256"] for r in witnesses} == finalists[kind]
    assert observations["common"]["joint_warm_names"] == joint_count
    assert observations["common"]["full_common_names"] == [k[0] for k in finalists["shared"]]
    assert observations["separate"]["joined_warm_names"] == joined_count
    assert observations["separate"]["joined_warm_tuples"] == joined_settings
    assert observations["separate"]["full_common_replays_attempted"] == replay_attempts


def legacy_check(engine, packet, naming, expected_depths):
    inverse = {label: rank for rank, label in enumerate(naming)}
    canonical = [[inverse[cell] for cell in body] for body in packet]
    ciphertext = int_array(itertools.chain.from_iterable(canonical))
    keyword = int_array(WORD)
    candidates = (C.c_int * (720 * 3))()
    stats = (C.c_uint64 * 3)()
    engine.lib.labels898.argtypes = [C.POINTER(C.c_int), C.POINTER(C.c_int),
                                      C.POINTER(C.c_int), C.POINTER(C.c_uint64)]
    engine.lib.labels898.restype = C.c_int
    count = engine.lib.labels898(ciphertext, None, candidates, stats)
    actual = [candidates[3 * i] for i in range(count)]
    expected = []
    wanted_route = None
    keepers = {site for site in READERS}
    word_route = tuple(sorted(range(6), key=lambda j: (WORD[j], j)))
    for route_num, route in enumerate(itertools.permutations(range(6))):
        if route == word_route:
            wanted_route = route_num
        deck = [pos for column in route for pos in range(column, 83, 6)]
        if all((deck.index(c) - t) % 83 in keepers for b in canonical for t, c in enumerate(b[:4])):
            expected.append(route_num)
    assert actual == expected and stats[0] == 720
    kept = wanted_route in actual
    assert kept == all(depth >= 4 for depth in expected_depths)
    if not kept:
        return False

    callback_t = C.CFUNCTYPE(None, C.POINTER(C.c_int), C.c_int, C.c_int,
                             C.POINTER(C.c_int), C.c_int)
    hits = []

    @callback_t
    def emit(word, _mul, _off, plaintext, _mode):
        hits.append((tuple(word[:6]), bytes(plaintext[:OFFSETS[-1]])))

    out = (C.c_uint64 * 10)()
    ptr = C.POINTER(C.c_int)
    engine.lib.search932.argtypes = [ptr, ptr, C.c_int, ptr, C.c_int, ptr, C.c_int,
                                      C.c_uint64, C.c_uint64, C.c_double, callback_t,
                                      C.POINTER(C.c_uint64)]
    engine.lib.search932.restype = None
    engine.lib.search932(ciphertext, int_array([wanted_route, 1, 0]), 1, keyword,
                          27, None, 0, 0, 1, 30, emit, out)
    assert not out[7]
    attained = (C.c_int * 9)()
    engine.lib.depth951_get(attained)
    expected = [0] * 9
    for body in LEGACY_ORDER:
        expected[body] = expected_depths[body]
        if expected[body] < LENGTHS[body]:
            break
    assert list(attained) == expected, (list(attained), expected)
    assert len(hits) == int(tuple(expected) == LENGTHS)
    if hits:
        assert hits[0][0] == WORD
        base = decks([naming])[0]
        moves = pullmaps(27, "T1", WORD)
        for body, cipher in enumerate(packet):
            recovered = hits[0][1][OFFSETS[body]:OFFSETS[body + 1]]
            assert pull_body(recovered, base, 0, moves, decode=False) == bytes(cipher)
    return True


def reduced():
    started = time.process_time()
    maps, _, _ = naming_menu()
    engine = Engine()
    transitions = check_transitions(engine)
    source = source_text()
    starts = [0] + [i + 1 for i, char in enumerate(source) if char == " "]
    used = []
    rows = []
    legacy_hits = 0
    moves = pullmaps(27, "T1", WORD)
    for index in range(4):
        seed = 329200 + index
        selected = [maps[i] for i in random.Random(seed).sample(range(len(maps)), 12)]
        base = decks(selected)[0]
        plaintext, _ = draw_plaintext(seed, source, starts, used)
        origins = tuple(int(index % 2 == 1 and body // 3 == index % 3) for body in range(9))
        packet = [list(pull_body(p, base, origin, moves, decode=False))
                  for p, origin in zip(plaintext, origins)]
        table = engine.scan(packet, selected, (0, 1), CAP)
        control, replays = alternate_table(packet, selected, (0, 1), table.rows)
        assert table.rows == 24 and table == control
        zero = engine.scan(packet, selected, (0,), CAP)
        report = {"common": common_metrics(zero), "separate": separate_metrics(packet, table, selected)}
        check_report(packet, control, report)
        for slot, h in enumerate(selected):
            observed = [zero.depth(slot, body) for body in range(9)]
            legacy_hits += legacy_check(engine, packet, h, observed)
        rows.append({"seed": seed, "split": bool(index % 2), "route_censuses": 12,
                     "depth_checks": 24 * 9, "replayed_cells": replays})
        if index == 0:
            last_fault = [b[:] for b in packet]
            last_fault[-1][-1] = last_fault[-1][-2]
            fault = engine.scan(last_fault, selected[:1], (0,), CAP)
            assert list(fault.depths) == [*LENGTHS[:-1], LENGTHS[-1] - 1]
            assert legacy_check(engine, last_fault, selected[0], list(fault.depths))
            inverse = tuple(selected[0].index(c) for c in range(83))
            wrong = engine.scan(packet, [inverse], (0,), CAP)
            assert [list(wrong.prefix(0, b)) for b in range(9)] != plaintext
    write(RESULTS / "reduced_audit.json", {"utc": now(), "cpu": time.process_time() - started,
                                          "transition_checks": transitions, "rows": rows,
                                          "route_checks": (48 + 1) * 720,
                                          "legacy_nonempty_warmups": legacy_hits,
                                          "faults_caught": ["last_body_terminal_repeat", "inverse_naming"]})


def primary():
    maps, _, _ = naming_menu()
    seal = read(RESULTS / "primary_seal.json")
    input_path = GENERATED / "primary_inputs.json"
    assert sha(input_path) == seal["input_sha256"]
    table_dir = GENERATED / "primary_tables"
    reported = []
    inputs = read(input_path)
    assert len(inputs) == len(seal["packets"])
    for ticket, record in zip(inputs, seal["packets"]):
        started = time.process_time()
        name, packet = ticket["id"], ticket["ciphertext"]
        assert name == record["id"]
        assert not (record["common_cap"] or record["separate_cap"]), name
        path = table_dir / f"{name}_separate.bin"
        assert sha(path) == record["separate_table_sha256"]
        got = Table.load(path, (0, 1), record["separate_rows"])
        expected, replayed = alternate_table(packet, maps, (0, 1), got.rows)
        assert expected == got, name
        obs = table_dir / f"{name}_observations.json"
        assert sha(obs) == record["observation_sha256"]
        check_report(packet, expected, read(obs))
        cpu = time.process_time() - started
        assert cpu < CAP, name
        reported.append({"id": name, "cpu": cpu, "re_encrypted_local_cells": replayed,
                         "depth_mask_checks": got.rows * 9, "decoded_prefix_cells": sum(got.depths),
                         "certified_body_reports": 54})
    write(RESULTS / "primary_audit.json", {"utc": now(), "packets": reported})


if __name__ == "__main__":
    {"reduced": reduced, "primary": primary}[sys.argv[1]]()

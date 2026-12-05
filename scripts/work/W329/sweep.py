"""Complete nonzero one-family reset sweep with compositional depth audit."""

import ctypes as C
import itertools
import random
import re
import sys
import time
from collections import Counter
from dataclasses import dataclass

from audit import decks, pull_body, pullmaps
from phases import ORIGINS
from protocol import (CAP, FAMILIES, GENERATED, LEGACY_ORDER, LENGTHS, READERS, READER_INDEX,
                      RESULTS, ROOT, WORD, digest, draw_plaintext, initial_deck, literal,
                      naming_menu, now, read, script_pins, sha, source_text, swaps_t1, write)
from run import Engine, int_array


def freeze():
    source_seal = read(RESULTS / "primary_seal.json")
    protocol = {"utc": now(), "note_sha256_at_freeze": sha(ROOT / "notes/work/WORK_W329.md"),
                "scope": [16, 3, 82], "origins": ORIGINS, "source_seeds": list(range(329410, 329426)),
                "naming_seed": 329400, "primary_answer_sha256": source_seal["answer_sha256"],
                "cpu_cap_each_route": CAP, "binaries": {name: sha(GENERATED / name) for name in
                                                          ("search.dylib", "sweep.dylib")},
                "script_pins": script_pins("audit.py", "phases.py", "protocol.py", "run.py",
                                           "search.cpp", "sweep.cpp", "sweep.py")}
    assert not (RESULTS / "sweep_protocol.json").exists()
    write(RESULTS / "sweep_protocol.json", protocol)


def transparent_phases(plaintext):
    # At t<=3, placing the reset at shift d makes ciphertext that, at origin
    # zero, has inferred reader site READERS[index]+d. No action has hit yet.
    first_readers = [READERS[(plaintext[t] + sum(a + 1 for a in plaintext[:t])) % 27]
                     for t in range(4)]
    return [d for d in ORIGINS[1:] if all((site + d) % 83 in READER_INDEX for site in first_readers)]


def prepare():
    freeze = read(RESULTS / "sweep_protocol.json")
    primary = GENERATED / "primary_answers.json"
    assert sha(primary) == freeze["primary_answer_sha256"]
    used = [(start, start + n) for row in read(primary) for start, n in zip(row["windows"], LENGTHS)]
    maps, _, _ = naming_menu()
    names = random.Random(329400).sample(range(len(maps)), 16)
    source = source_text()
    starts = [0] + [match.end() for match in re.finditer(" ", source)]
    actions = swaps_t1(WORD)
    input_hashes = []
    answers = []
    for i, name in enumerate(names):
        plaintext, windows = draw_plaintext(329410 + i, source, starts, used)
        deck = initial_deck(WORD, maps[name])
        base = [list(literal(body, deck, 0, actions)) for body in plaintext]
        changed = [[[[*literal(plaintext[b], deck, shift, actions)] for b in family]
                    for shift in ORIGINS[1:]] for family in FAMILIES]
        for sweep in changed:
            for family in sweep:
                assert all(a != b for body in family for a, b in zip(body, body[1:]))
        input_path = GENERATED / "sweep_inputs" / f"packet_{i:02}.json"
        assert not input_path.exists()
        input_hashes.append(write(input_path, {"index": i, "base": base, "changed": changed}))
        answers.append({"index": i, "name": name, "source_starts": windows, "plaintext": plaintext,
                        "transparent_phases": [transparent_phases(plaintext[g[0]]) for g in FAMILIES]})
    answer_hash = write(GENERATED / "sweep_answers.json", answers)
    write(RESULTS / "sweep_prepared.json", {"utc": now(), "input_sha256": input_hashes,
                                           "answer_sha256": answer_hash})


@dataclass
class Profile:
    depths: tuple
    maximums: tuple
    warm: set
    full: set
    horizons: tuple
    signature: str


def profile(depths, lengths):
    all_names = tuple(depths)
    maximums = tuple(map(max, zip(*all_names)))
    horizons = tuple(min(136 if d == n else d for d, n in zip(triple, lengths)) for triple in all_names)
    warm = {name for name, depth in enumerate(horizons) if depth >= 4}
    full = {name for name, depth in enumerate(horizons) if depth == 136}
    signature = digest(bytes(itertools.chain.from_iterable(all_names)))
    return Profile(all_names, maximums, warm, full, horizons, signature)


class FamilyEngine:
    def __init__(self, maps):
        self.library = C.CDLL(str(GENERATED / "sweep.dylib"))
        self.library.init932(27, 0)
        self.library.sweep329.argtypes = [C.POINTER(C.c_int), C.POINTER(C.c_int), C.c_int,
                                         C.c_int, C.c_int, C.POINTER(C.c_int), C.c_double,
                                         C.POINTER(C.c_uint8), C.POINTER(C.c_uint8)]
        self.library.sweep329.restype = C.c_int
        self.maps = int_array(itertools.chain.from_iterable(maps))
        self.word = int_array(WORD)
        self.count = len(maps)

    def scan(self, packet, family_index, shift):
        lengths = tuple(map(len, packet))
        assert lengths == LENGTHS[3 * family_index:3 * family_index + 3]
        depths = (C.c_uint8 * (self.count * 6))()
        warm = (C.c_uint8 * (self.count * 6))()
        cells = int_array(itertools.chain.from_iterable(packet))
        completed = self.library.sweep329(cells, self.maps, self.count, family_index, shift,
                                          self.word, CAP, depths, warm)
        if completed != self.count * 2:
            return None
        assert all(w == (d >= 4) for w, d in zip(warm, depths))
        return [profile((tuple(depths[6 * name + o:6 * name + o + 3]) for name in range(self.count)),
                        lengths) for o in (0, 3)]


def physical_profiles(packet, base_decks, initial_sites, moves, origins):
    lengths = tuple(map(len, packet))
    fixed_openings = [tuple(body[:4]) for body in packet]
    for o in origins:
        rows = []
        for base, site in zip(base_decks, initial_sites):
            prefix_limit = {}
            depths = []
            for body, opening in zip(packet, fixed_openings):
                if opening not in prefix_limit:
                    depth = 0
                    for t, glyph in enumerate(opening):
                        if (site[glyph] - o - t) % 83 not in READER_INDEX:
                            break
                        depth += 1
                    prefix_limit[opening] = depth
                depth = prefix_limit[opening]
                depths.append(depth if depth < 4 else len(pull_body(body, base, o, moves, decode=True)))
            rows.append(tuple(depths))
        yield profile(rows, lengths)


def native_base_profiles(table, count):
    for f, family in enumerate(FAMILIES):
        lengths = tuple(LENGTHS[b] for b in family)
        grouped = []
        for origin in ORIGINS:
            depths = []
            for name in range(count):
                start = (83 * name + origin) * 9 + f * 3
                depths.append(tuple(table.depths[start:start + 3]))
            grouped.append(profile(depths, lengths))
        yield grouped


def run_case(unchanged, perturbed, family, origin, replays, shared_others):
    zero = [groups[0] for groups in unchanged]
    shifted = [groups[origin] for groups in unchanged]
    zero[family], shifted[family] = perturbed

    joint = zero[0].warm & zero[1].warm & zero[2].warm
    maximum_shared = max(map(min, zip(shared_others, zero[family].horizons)))
    assert bool(joint) == (maximum_shared >= 4)
    exact_shared = zero[0].full & zero[1].full & zero[2].full
    assert bool(exact_shared) == (maximum_shared == 136)

    joint_max = [0] * 9
    trace_max = [0] * 9
    for name in joint:
        depths = tuple(itertools.chain.from_iterable(p.depths[name] for p in zero))
        joint_max = list(map(max, zip(joint_max, depths)))
        for b in LEGACY_ORDER:
            trace_max[b] = max(trace_max[b], depths[b])
            if depths[b] != LENGTHS[b]:
                break

    branch_max = []
    phase_max = []
    raw_max = []
    for before, after in zip(zero, shifted):
        local_zero = [0] * 3
        local_other = [0] * 3
        for n in before.warm:
            local_zero = list(map(max, zip(local_zero, before.depths[n])))
        for n in after.warm:
            local_other = list(map(max, zip(local_other, after.depths[n])))
        branch_max.extend(local_zero)
        phase_max.extend(map(max, zip(local_zero, local_other)))
        raw_max.extend(before.maximums)

    full_by_family = [a.full | b.full for a, b in zip(zero, shifted)]
    finalists = set.intersection(*full_by_family)
    found = []
    for name in sorted(finalists):
        choices = [[o for p, o in ((z, 0), (s, origin)) if name in p.full] for z, s in zip(zero, shifted)]
        for origins in itertools.product(*choices):
            found.append([name, list(origins), replays(name, origins)])
    assert exact_shared == {h for h, o, _ in found if o == [0, 0, 0]}
    return {"origin": origin, "family": family, "joint": len(joint),
            "zero_warm_names_disturbed": sorted(zero[family].warm),
            "maximum_shared": maximum_shared, "trace": trace_max, "joint_max": joint_max,
            "family_zero": branch_max, "raw_zero": raw_max, "family_two": phase_max,
            "witnesses": found, "changed_signatures": [p.signature for p in perturbed]}


def scan(audit=False):
    frozen = read(RESULTS / "sweep_protocol.json")
    for binary, expected in frozen["binaries"].items():
        assert sha(GENERATED / binary) == expected
    maps, _, _ = naming_menu()
    native = None if audit else Engine()
    tailored = None if audit else FamilyEngine(maps)
    base_decks = decks(maps) if audit else [initial_deck(WORD, h) for h in maps]
    sites = [[deck.index(g) for g in range(83)] for deck in base_decks]
    actions = pullmaps(27, "T1", WORD) if audit else swaps_t1(WORD)
    path_prefix = GENERATED / ("sweep_audit" if audit else "sweep_native")
    input_hashes = read(RESULTS / "sweep_prepared.json")["input_sha256"]
    outcomes = []
    for index, input_hash in enumerate(input_hashes):
        base_started = time.process_time()
        packet_path = GENERATED / "sweep_inputs" / f"packet_{index:02}.json"
        assert sha(packet_path) == input_hash
        ticket = read(packet_path)
        assert ticket["index"] == index
        base = ticket["base"]
        common_cap = False
        if audit:
            base_profiles = [list(physical_profiles([base[b] for b in family], base_decks, sites,
                                                    actions, ORIGINS)) for family in FAMILIES]
        else:
            table = native.scan(base, maps, ORIGINS, CAP)
            if table.rows < len(maps) * len(ORIGINS):
                common_cap = True
                base_profiles = []
            else:
                base_profiles = list(native_base_profiles(table, len(maps)))
        base_cpu = time.process_time() - base_started
        common_cap |= base_cpu >= CAP
        rows = []
        if not common_cap:
            common_signatures = [[profile.signature for profile in group] for group in base_profiles]
            for family, variants in enumerate(ticket["changed"]):
                others = [g[0].horizons for i, g in enumerate(base_profiles) if i != family]
                shared_others = tuple(map(min, zip(*others)))
                for delta, changed in enumerate(variants, start=1):
                    started = time.process_time()
                    packet = base[:]
                    packet[3 * family:3 * family + 3] = changed
                    if audit:
                        result = list(physical_profiles(changed, base_decks, sites, actions, (0, delta)))
                    else:
                        result = tailored.scan(changed, family, delta)

                    def check_witness(name, origins):
                        outputs = []
                        for b, cipher in enumerate(packet):
                            origin = origins[b // 3]
                            deck = base_decks[name]
                            if audit:
                                p = pull_body(cipher, deck, origin, actions, decode=True)
                                assert pull_body(p, deck, origin, actions, decode=False) == bytes(cipher)
                            else:
                                p = literal(cipher, deck, origin, actions, decode=True)
                                assert literal(p, deck, origin, actions) == bytes(cipher)
                            assert len(p) == LENGTHS[b]
                            outputs.append(p)
                        return digest(b"".join(outputs))

                    if result is None:
                        rows.append({"origin": delta, "family": family, "capped": True})
                        continue
                    values = run_case(base_profiles, result, family, delta, check_witness, shared_others)
                    if time.process_time() - started >= CAP:
                        values = {"origin": delta, "family": family, "capped": True}
                    rows.append(values)
        else:
            common_signatures = []
        output = {"base_capped": common_cap, "common_signatures": common_signatures, "rows": rows}
        output_hash = write(path_prefix / f"packet_{index:02}.json", output)
        outcomes.append({"index": index, "cpu": time.process_time() - base_started,
                         "common_cpu": base_cpu, "sha256": output_hash})
    name = "sweep_audit.json" if audit else "sweep_seal.json"
    write(RESULTS / name, {"utc": now(), "packets": outcomes})


def record_distributions(target, row, focus):
    target["packets"]["cases"] += 1
    target["packets"]["joint_warmup_possible"] += row["joint"] > 0
    target["packets"]["full_common_witnesses"] += sum(o == [0, 0, 0] for _, o, _ in row["witnesses"])
    target["packets"]["complete_two_origin_tuples"] += len(row["witnesses"])
    target["best_common_horizon"][row["maximum_shared"]] += 1
    for scope, body_set in (("disturbed", focus), ("other", set(range(9)) - set(focus))):
        for b in body_set:
            comparisons = {
                "body_order": row["joint_max"][b] - row["trace"][b],
                "warmup_only": row["family_zero"][b] - row["joint_max"][b],
                "unfiltered_only": row["raw_zero"][b] - row["family_zero"][b],
                "second_origin": row["family_two"][b] - row["family_zero"][b],
            }
            for comparison, difference in comparisons.items():
                assert difference >= 0
                target[scope][comparison][difference] += 1


def grade():
    native = read(RESULTS / "sweep_seal.json")["packets"]
    audit = read(RESULTS / "sweep_audit.json")["packets"]
    answer_path = GENERATED / "sweep_answers.json"
    assert sha(answer_path) == read(RESULTS / "sweep_prepared.json")["answer_sha256"]
    answers = read(answer_path)
    assert len(native) == len(audit) == len(answers) == 16
    aggregate = {key: {"packets": Counter(), "best_common_horizon": Counter(),
                       **{scope: {comp: Counter() for comp in ("body_order", "warmup_only",
                                                               "unfiltered_only", "second_origin")}
                          for scope in ("disturbed", "other")}}
                 for key in ("transparent", "nontransparent", "primary_one_site")}
    extra_witnesses = []
    unknown = []
    truth_matches = 0
    per_shift = {d: Counter() for d in ORIGINS[1:]}
    for n, a, truth in zip(native, audit, answers):
        i = n["index"]
        assert i == a["index"] == truth["index"]
        stem = f"packet_{i:02}.json"
        p1, p2 = (GENERATED / f"sweep_{route}" / stem for route in ("native", "audit"))
        assert sha(p1) == n["sha256"] and sha(p2) == a["sha256"]
        one, two = read(p1), read(p2)
        if one["base_capped"] or two["base_capped"]:
            unknown.append({"packet": i, "base": True})
            continue
        assert one["common_signatures"] == two["common_signatures"]
        assert len(one["rows"]) == len(two["rows"]) == 3 * 82
        hash_truth = digest(bytes(itertools.chain.from_iterable(truth["plaintext"])))
        for row, alternative in zip(one["rows"], two["rows"]):
            delta, family = row["origin"], row["family"]
            if row.get("capped") or alternative.get("capped"):
                unknown.append({"packet": i, "family": family, "origin": delta})
                continue
            assert row == alternative
            focus = FAMILIES[family]
            true_transparent = delta in truth["transparent_phases"][family]
            assert true_transparent == (truth["name"] in row["zero_warm_names_disturbed"])
            expected_origins = [delta if f == family else 0 for f in range(3)]
            expected = [truth["name"], expected_origins, hash_truth]
            truth_matches += expected in row["witnesses"]
            for hit in row["witnesses"]:
                if hit != expected:
                    extra_witnesses.append({"packet": i, "family": family, "origin": delta,
                                            "witness": hit})
            record_distributions(aggregate["transparent" if true_transparent else "nontransparent"],
                                 row, focus)
            if delta == 1:
                record_distributions(aggregate["primary_one_site"], row, focus)
            per_shift[delta]["packets"] += 1
            per_shift[delta]["transparent"] += true_transparent
            per_shift[delta]["joint"] += row["joint"] > 0
            per_shift[delta]["shared_full"] += row["maximum_shared"] == 136
    write(RESULTS / "sweep_results.json", {"utc": now(), "classes": aggregate,
                                          "per_shift": per_shift, "truth_matches": truth_matches,
                                          "unknown": unknown, "extra_witnesses": extra_witnesses,
                                          "transparency_per_family": [[len(x) for x in t["transparent_phases"]]
                                                                      for t in answers]})


if __name__ == "__main__":
    {"freeze": freeze, "prepare": prepare, "scan": scan,
     "audit": lambda: scan(audit=True), "grade": grade}[sys.argv[1]]()

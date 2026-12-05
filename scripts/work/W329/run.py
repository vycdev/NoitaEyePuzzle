"""Complete finite G5 census, with separate warmup and replay dispositions."""

import ctypes as C
import itertools
import sys
import time
import zlib
from collections import Counter
from dataclasses import dataclass

from protocol import (ABC, CAP, FAMILIES, GENERATED, LEGACY_ORDER, LENGTHS, OFFSETS,
                      RESULTS, WORD, digest, initial_deck, literal, naming_menu, now,
                      read, sha, swaps_t1, write)


def int_array(values):
    values = tuple(values)
    return (C.c_int * len(values))(*values)


@dataclass
class Table:
    origins: tuple
    rows: int
    depths: bytes
    warmups: bytes
    text: bytes

    def row(self, name, origin):
        return name * len(self.origins) + self.origins.index(origin)

    def depth(self, row, body):
        return self.depths[9 * row + body]

    def warm(self, row, group):
        return all(self.warmups[9 * row + body] for body in group)

    def prefix(self, row, body):
        start = row * OFFSETS[-1] + OFFSETS[body]
        return self.text[start:start + self.depth(row, body)]

    def save(self, path):
        path.write_bytes(zlib.compress(self.depths + self.warmups + self.text, 3))
        return sha(path)

    @classmethod
    def load(cls, path, origins, rows):
        data = zlib.decompress(path.read_bytes())
        assert len(data) == rows * (18 + OFFSETS[-1])
        return cls(tuple(origins), rows, data[:9 * rows], data[9 * rows:18 * rows], data[18 * rows:])


class Engine:
    def __init__(self):
        self.lib = C.CDLL(str(GENERATED / "search.dylib"))
        self.lib.init932(27, 0)
        self.lib.warmups329.argtypes = [C.POINTER(C.c_int), C.POINTER(C.c_int), C.c_int,
                                       C.POINTER(C.c_int), C.c_int, C.POINTER(C.c_int),
                                       C.c_double, C.POINTER(C.c_uint8), C.POINTER(C.c_uint8),
                                       C.POINTER(C.c_int8)]
        self.lib.warmups329.restype = C.c_int

    def scan(self, packet, maps, origins, cap, word=WORD):
        assert tuple(map(len, packet)) == LENGTHS
        row_count = len(maps) * len(origins)
        depths = (C.c_uint8 * (row_count * 9))()
        warmups = (C.c_uint8 * (row_count * 9))()
        text = (C.c_int8 * (row_count * OFFSETS[-1]))()
        C.memset(text, 255, len(text))
        rows = self.lib.warmups329(int_array(itertools.chain.from_iterable(packet)),
                                   int_array(itertools.chain.from_iterable(maps)), len(maps),
                                   int_array(origins), len(origins), int_array(word), cap,
                                   depths, warmups, text)
        return Table(tuple(origins), rows, bytes(depths[:9 * rows]), bytes(warmups[:9 * rows]),
                     C.string_at(text, rows * OFFSETS[-1]))


def summarize_body(table, choices, body):
    encountered = [0] * LENGTHS[body]
    letters = [0] * LENGTHS[body]
    depths = Counter()
    for row in choices:
        prefix = table.prefix(row, body)
        depths[len(prefix)] += 1
        for i, letter in enumerate(prefix):
            encountered[i] += 1
            letters[i] |= 1 << letter
    maximum = max(depths, default=0)
    consensus = "".join(ABC[bits.bit_length() - 1] if bits and not (bits & (bits - 1)) else "?"
                        for bits in letters[:maximum])
    return {"depth": maximum, "hypotheses": len(choices), "at_depth": encountered[:maximum],
            "unanimous": consensus}


def bodies_under(table, choices_by_body):
    return [summarize_body(table, choices, body) for body, choices in enumerate(choices_by_body)]


def common_metrics(table):
    all_bodies = range(9)
    global_warm = [row for row in range(table.rows) if table.warm(row, all_bodies)]
    trace = [[] for _ in all_bodies]
    for row in global_warm:
        for body in LEGACY_ORDER:
            trace[body].append(row)
            if table.depth(row, body) != LENGTHS[body]:
                break
    return {
        "joint_warm_names": len(global_warm),
        "full_common_names": [row for row in global_warm
                              if all(table.depth(row, b) == n for b, n in enumerate(LENGTHS))],
        "inherited_order": bodies_under(table, trace),
        "joint_filter": bodies_under(table, [global_warm] * 9),
        "origin_zero_unfiltered": bodies_under(table, [list(range(table.rows))] * 9),
    }


def family_origins(table, name, full=False):
    result = []
    for group in FAMILIES:
        choices = []
        for origin in table.origins:
            row = table.row(name, origin)
            if row < table.rows and table.warm(row, group):
                if not full or all(table.depth(row, b) == LENGTHS[b] for b in group):
                    choices.append(origin)
        result.append(choices)
    return result


def verify_tuple(packet, table, maps, name, origins, swaps):
    deck = initial_deck(WORD, maps[name])
    candidate = []
    for body, origin in enumerate(origins):
        prefix = table.prefix(table.row(name, origin), body)
        if len(prefix) != LENGTHS[body] or literal(prefix, deck, origin, swaps) != bytes(packet[body]):
            return None
        candidate.append(prefix)
    return digest(b"".join(candidate))


def separate_metrics(packet, table, maps):
    arms = {key: [[] for _ in range(9)] for key in ("family_zero", "family_two", "joined_two")}
    complete = {"shared": [], "mixed": []}
    join_names = join_tuples = replay_attempts = 0
    swaps = swaps_t1(WORD)
    for name in range(len(maps)):
        choices = family_origins(table, name)
        join_possible = all(choices)
        if join_possible:
            join_names += 1
            join_tuples += len(choices[0]) * len(choices[1]) * len(choices[2])
        for group, origins in zip(FAMILIES, choices):
            for o in origins:
                row = table.row(name, o)
                for body in group:
                    arms["family_two"][body].append(row)
                    if o == 0:
                        arms["family_zero"][body].append(row)
                    if join_possible:
                        arms["joined_two"][body].append(row)

        full = family_origins(table, name, full=True)
        if not all(full):
            continue
        replay_attempts += 1
        shared = verify_tuple(packet, table, maps, name, (0,) * 9, swaps)
        if shared is not None:
            complete["shared"].append({"name": name, "origins": (0, 0, 0), "sha256": shared})
        for origins in itertools.product(*full):
            if origins == (0, 0, 0):
                assert shared is not None
                continue
            per_body = tuple(o for o in origins for _ in range(3))
            verified = verify_tuple(packet, table, maps, name, per_body, swaps)
            assert verified is not None
            complete["mixed"].append({"name": name, "origins": origins, "sha256": verified})
    return {"joined_warm_names": join_names, "joined_warm_tuples": join_tuples,
            "full_common_replays_attempted": replay_attempts, "complete": complete,
            **{label: bodies_under(table, arms[label]) for label in arms}}


def primary_scan():
    maps, _, _ = naming_menu()
    engine = Engine()
    prepared = read(GENERATED / "primary_prepared.json")
    input_path = GENERATED / "primary_inputs.json"
    assert sha(input_path) == prepared["inputs"]
    table_dir = GENERATED / "primary_tables"
    table_dir.mkdir(exist_ok=True)
    seals = []
    for ticket in read(input_path):
        name, packet = ticket["id"], ticket["ciphertext"]
        common_start = time.process_time()
        common = engine.scan(packet, maps, (0,), CAP)
        common_report = common_metrics(common)
        common_cpu = time.process_time() - common_start
        separate_start = time.process_time()
        separate = engine.scan(packet, maps, (0, 1), CAP)
        separate_report = separate_metrics(packet, separate, maps)
        separate_cpu = time.process_time() - separate_start
        common_cap = common.rows < len(maps) or common_cpu >= CAP
        separate_cap = separate.rows < 2 * len(maps) or separate_cpu >= CAP
        if not (common_cap or separate_cap):
            for i in range(len(maps)):
                for b in range(9):
                    assert common.prefix(i, b) == separate.prefix(separate.row(i, 0), b)
            assert common_report["full_common_names"] == [hit["name"]
                                                           for hit in separate_report["complete"]["shared"]]
        observations = {"common": common_report, "separate": separate_report}
        observation_hash = write(table_dir / f"{name}_observations.json", observations)
        seals.append({"id": name, "observation_sha256": observation_hash,
                      "common_cpu": common_cpu, "separate_cpu": separate_cpu,
                      "common_cap": common_cap, "separate_cap": separate_cap,
                      "common_rows": common.rows, "separate_rows": separate.rows,
                      "common_table_sha256": common.save(table_dir / f"{name}_common.bin"),
                      "separate_table_sha256": separate.save(table_dir / f"{name}_separate.bin")})
    write(RESULTS / "primary_seal.json", {"utc": now(), "input_sha256": prepared["inputs"],
                                         "answer_sha256": prepared["answers"], "packets": seals})


def report_arm(report, arm, truth, checked):
    rows = report[arm]
    summaries = {"depth": [r["depth"] for r in rows], "hypotheses": [r["hypotheses"] for r in rows],
                 "unanimous_counts": [len(r["unanimous"]) - r["unanimous"].count("?") for r in rows]}
    summaries["unanimous"] = [r["unanimous"] for r in rows]
    summaries["at_depth"] = [r["at_depth"] for r in rows]
    if checked:
        bad = [sum(c != "?" and c != ABC[expected] for c, expected in zip(r["unanimous"], t))
               for r, t in zip(rows, truth)]
        summaries["unanimous_wrong"] = bad
    return summaries


def grade_primary():
    seal = read(RESULTS / "primary_seal.json")
    answer_path = GENERATED / "primary_answers.json"
    assert sha(answer_path) == seal["answer_sha256"]
    answers = read(answer_path)
    grades = []
    for ticket in seal["packets"]:
        name = ticket["id"]
        kind, number = name.split("_")
        answer = answers[int(number)]
        obs_path = GENERATED / "primary_tables" / f"{name}_observations.json"
        assert sha(obs_path) == ticket["observation_sha256"]
        obs = read(obs_path)
        common, separate = obs["common"], obs["separate"]
        arms = {k: report_arm(arm, k, answer["plaintext"], kind != "null")
                for arm, keys in [(common, ("inherited_order", "joint_filter", "origin_zero_unfiltered")),
                                  (separate, ("family_zero", "family_two", "joined_two"))]
                for k in keys}
        witnesses = separate["complete"]
        truth_hash = digest(bytes(itertools.chain.from_iterable(answer["plaintext"])))
        common_true = any(h["name"] == answer["name"] and h["sha256"] == truth_hash
                          for h in witnesses["shared"])
        split_true = any(h["name"] == answer["name"] and h["sha256"] == truth_hash
                         and h["origins"] == answer["split_origins"][::3] for h in witnesses["mixed"])
        disturbed = FAMILIES[answer["disturbed_family"]]
        metrics = {"truth_shared": common_true if kind != "null" else None,
                   "truth_split": split_true if kind != "null" else None,
                   "separate_minus_joint": [arms["family_two"]["depth"][i]
                                            - arms["joint_filter"]["depth"][i] for i in disturbed],
                   "separate_minus_unfiltered_zero": [arms["family_two"]["depth"][i]
                                                     - arms["origin_zero_unfiltered"]["depth"][i]
                                                     for i in disturbed]}
        grades.append({"id": name, "arms": arms, "common_cap": ticket["common_cap"],
                       "separate_cap": ticket["separate_cap"], "witnesses": witnesses,
                       "truth_name": answer["name"] if kind != "null" else None,
                       "disturbed_family": answer["disturbed_family"], "metrics": metrics,
                       "joint_warm_names": common["joint_warm_names"],
                       "joined_warm_names": separate["joined_warm_names"],
                       "joined_warm_tuples": separate["joined_warm_tuples"],
                       "full_common_replays_attempted": separate["full_common_replays_attempted"]})
    write(RESULTS / "primary_results.json", {"utc": now(), "rows": grades})


if __name__ == "__main__":
    {"scan": primary_scan, "grade": grade_primary}[sys.argv[1]]()

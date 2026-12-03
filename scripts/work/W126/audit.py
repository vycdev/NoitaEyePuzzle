"""Recount the W126 receipts using the archived physical coordinates."""

from collections import Counter
import csv
from hashlib import sha256
from itertools import cycle, islice
import json
from pathlib import Path
import re
from time import perf_counter, process_time

from run import ATLAS, GENERATED, MESSAGES, NAMES, NOTE, RESULT, ROOT, SHORT_NAMES, TRIGRAMS, now


ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ !\"#$%&'()*+,-./0123456789:;<=>?@[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~"[:83]
RECORDS = (
    "primary", "copy_checks", "repertoire", "symbolic", "phase_support", "trim", "banks",
    "union_support", "frontier_witness", "joint_copies", "repertoire_threshold",
)


def canonical_packet():
    data = json.loads(MESSAGES.read_text(encoding="utf-8"))["messages"]
    table = {name: [] for name in NAMES}
    with TRIGRAMS.open(encoding="utf-8", newline="") as stream:
        for record in csv.DictReader(stream):
            name = record["message"]
            assert len(table[name]) == int(record["index"])
            table[name].append(int(record["digits_base5"], 5))
            assert table[name][-1] == int(record["value"])
    replay_sites = []
    for name in NAMES:
        body = data[name]
        digits = {(glyph["row"], glyph["col"]): glyph["orientation"] for glyph in body["glyphs"]}
        seen = set()
        sites = []
        for record, expected in zip(body["trigrams"], table[name]):
            cells = tuple(map(tuple, record["coordinates"]))
            assert seen.isdisjoint(cells)
            seen.update(cells)
            sites.append(cells)
            assert int("".join(str(digits[cell]) for cell in cells), 5) == expected
        assert seen == set(digits) and len(sites) == len(table[name])
        replay_sites.append((sites, digits))
    return table, replay_sites


def atlas_positions():
    passage_table = ATLAS.read_text(encoding="utf-8").split("## Passage table\n", 1)[1]
    passage_table = passage_table.split("## Context termination table", 1)[0]
    target = {}
    for line in passage_table.splitlines():
        if line.startswith("| P"):
            _, label, cells, *_ = line.split("|")
            ends = re.findall(r"([EW][1-5]) \[(\d+),(\d+)\)", cells)
            assert len(ends) == 2
            target[label.strip()] = [
                (SHORT_NAMES.index(name), int(start), int(end)) for name, start, end in ends
            ]
    assert len(target) == 18
    return target


def independent_wiring(setting):
    driver, mode = setting.split("/")
    ordered = []
    for letter in (driver if mode == "keyed" else "") + ALPHABET:
        if letter not in ordered:
            ordered.append(letter)
    assert len(ordered) == 83
    letters = {}
    for char in set(driver):
        rest = cycle(ordered[41:82])
        partners = list(islice(rest, ALPHABET.find(char) % 41, ALPHABET.find(char) % 41 + 41))
        keyed = {}
        for first, second in zip(ordered[:41], partners):
            keyed[first] = ALPHABET.find(second)
            keyed[second] = ALPHABET.find(first)
        keyed[ordered[82]] = ALPHABET.find(ordered[82])
        letters[char] = keyed
    return driver, ordered, letters


def encode_text_rows(rows, setting):
    driver, _, wired = independent_wiring(setting)
    return [bytes(wired[step][letter] for step, letter in zip(cycle(driver), row)) for row in rows]


def audit_primary(outputs, primary, table, replay_sites, windows):
    cipher = [bytes(table[name][1:]) for name in NAMES]
    glyph_checks = 0
    null_bodies = 0
    direct_matches = {}
    for index, (setting, plaintext, receipt) in enumerate(zip(outputs["settings"], outputs["eye"], primary["eye"])):
        assert setting == receipt["setting"]
        recomputed = encode_text_rows(plaintext, setting)
        assert recomputed == cipher
        for encoded, (sites, digits), name in zip(recomputed, replay_sites, NAMES):
            raw = [table[name][0], *encoded]
            assert len(sites) == len(raw)
            for value, cells in zip(raw, sites):
                first, second = divmod(value, 25)
                middle, last = divmod(second, 5)
                for cell, digit in zip(cells, (first, middle, last)):
                    assert digit == digits[cell]
                    glyph_checks += 1
        _, chart, _ = independent_wiring(setting)
        counts = []
        for key, ((left, a, end_a), (right, b, end_b)) in windows.items():
            assert end_a - a == end_b - b
            a_plain, b_plain = plaintext[left][a:end_a], plaintext[right][b:end_b]
            banks = sum(
                chart.index(ALPHABET[x]) // 41 != chart.index(ALPHABET[y]) // 41
                for x, y in zip(cipher[left][a:end_a], cipher[right][b:end_b])
            )
            counts.append((key, sum(x == y for x, y in zip(a_plain, b_plain)), banks))
        original = receipt["arrows"]["windows"]
        assert counts == [(r["id"], r["matches"], r["bank_violations"]) for r in original]
        direct_matches[setting] = sum(row[1] for row in counts)

        for scenario, null_receipt in zip(outputs["nulls"], primary["nulls"]):
            trial = encode_text_rows(scenario[index], setting)
            assert sha256(b"".join(trial)).hexdigest() == null_receipt["ciphertext_sha256"]
            for parent, null in zip(cipher, trial):
                assert parent[0] == null[0] and parent[-1] == null[-1]
                assert Counter(zip(parent, parent[1:])) == Counter(zip(null, null[1:]))
                null_bodies += 1
    return {"independent_physical_eye_digit_checks": glyph_checks,
            "independently_replayed_null_bodies": null_bodies, "atlas_matches": direct_matches}


def audit_copy_examples(table, windows, numeric, symbolic):
    packet = [table[name][1:] for name in NAMES]
    numeric_count = 0
    symbolic_count = 0
    for driver, cases in numeric["unknown_chart"].items():
        for key, row in cases["passages"].items():
            (left, a, end_a), (right, b, end_b) = windows[key]
            for reason, example in row["reason_examples"].items():
                phase_a, phase_b = example["phases"]
                for j, u, v, delta in example["cells"]:
                    assert a <= a + j < end_a and b <= b + j < end_b
                    assert (u, v) == (packet[left][a + j], packet[right][b + j])
                    text_a = driver[(a + j + phase_a) % len(driver)]
                    text_b = driver[(b + j + phase_b) % len(driver)]
                    assert (ALPHABET.find(text_a) - ALPHABET.find(text_b)) % 41 == delta
                    numeric_count += 1
                assert (reason == "unresolved") == (not example["cells"])
        for key, j, u, v, delta in cases["joint_fixed_clock"]["witness"]:
            (left, a, end_a), (right, b, end_b) = windows[key]
            assert a + j < end_a and b + j < end_b
            assert (u, v) == (packet[left][a + j], packet[right][b + j])
            assert (ALPHABET.find(driver[(a + j) % len(driver)])
                    - ALPHABET.find(driver[(b + j) % len(driver)])) % 41 == delta
            numeric_count += 1
    for driver, cases in symbolic["eye"].items():
        for key, row in cases.items():
            (left, a, end_a), (right, b, end_b) = windows[key]
            for example in row["witness_examples_by_size"].values():
                phase_a, phase_b = example["phases"]
                coefficient = Counter()
                for j, at, bt, u, v, ca, cb, weight in example["weights"]:
                    assert (at, bt) == (a + j, b + j) and at < end_a and bt < end_b
                    assert (u, v) == (packet[left][at], packet[right][bt]) and u != v
                    assert (ca, cb) == (driver[(at + phase_a) % len(driver)],
                                         driver[(bt + phase_b) % len(driver)])
                    coefficient[v] += weight
                    coefficient[u] -= weight
                    coefficient[cb] += weight
                    coefficient[ca] -= weight
                    symbolic_count += 1
                l, r = example["forcing_collision"]
                assert {term: value % 41 for term, value in coefficient.items() if value % 41} == {
                    l: 40, r: 1,
                }
    return {"numeric_witness_offsets_replayed": numeric_count, "symbolic_witness_offsets_replayed": symbolic_count}


def pin(path):
    data = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "sha256": sha256(data).hexdigest(), "bytes": len(data)}


def main():
    start, wall, cpu = now(), perf_counter(), process_time()
    records = {name: json.loads((RESULT / f"{name}.json").read_text()) for name in RECORDS}
    data_path = GENERATED / "full_outputs.json"
    assert pin(data_path) == records["primary"]["generated"]
    outputs = json.loads(data_path.read_text())
    for item in records["primary"]["inputs_and_code"]:
        assert pin(ROOT / item["path"]) == item
    primary_protocol = NOTE.read_text().split("## Test as fixed before running\n", 1)[1]
    primary_protocol = primary_protocol.split("### Follow-up", 1)[0]
    assert sha256(primary_protocol.encode()).hexdigest() == records["primary"]["protocol_sha256"]
    table, sites = canonical_packet()
    windows = atlas_positions()
    result = {
        "start_utc": start,
        "full_output_replay": audit_primary(outputs, records["primary"], table, sites, windows),
        "copy_witness_replay": audit_copy_examples(table, windows, records["copy_checks"], records["symbolic"]),
        "scripts": [pin(file) for file in sorted(Path(__file__).parent.glob("*.py"))],
        "receipts": [pin(RESULT / f"{name}.json") for name in RECORDS],
        "generated": pin(data_path),
    }
    result["end_utc"] = now()
    result["wall_seconds"] = perf_counter() - wall
    result["cpu_seconds"] = process_time() - cpu
    (RESULT / "audit.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()

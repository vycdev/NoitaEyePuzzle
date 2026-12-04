"""Audit and compare the side-first full-membership search."""

import argparse
import ctypes
import hashlib
import itertools
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

from fixtures313 import BULK, READERS, RESULT, ROOT, SIZE, menu, stream
from proofs import Proof, census, cpu, engine, expire_at, oracle, replay, take, try_key
from run import file_pin, load, save

DIRECTORY = BULK / "bridge"
CPU_SECONDS = 25.0
SIDE_CAP = 1_000_000
NOTE = ROOT / "notes/work/WORK_W313.md"
PRIMARY = BULK / "primary"
SOURCE = ROOT / "scripts/work/W294/continuation.c"


def build():
    code = (BULK / "continuation.c").read_text()
    replacements = {
        '#include "../W272/shared.c"': '#include "../W272/shared.c"\n'
                                          'static int apply_side_domains;\nstatic mask side_allowed[CARDS];',
        'if ((!domains[glyph] || (domains[glyph] & slot)) &&':
            'if ((!apply_side_domains || (side_allowed[glyph] & slot)) &&\n'
            '                (!domains[glyph] || (domains[glyph] & slot)) &&',
        'mask choices = next_options(q, deck, -1, -1);':
            'mask choices = next_options(q, deck, -1, -1);\n'
            '                if (apply_side_domains) { choices &= side_allowed[(int)glyph]; }',
    }
    for before, after in replacements.items():
        assert code.count(before) == 1
        code = code.replace(before, after)
    core = BULK / "bridge_core.c"
    core.write_text(code)
    native_source = Path(__file__).with_suffix(".c")
    output = BULK / "bridge.so"
    subprocess.run(["cc", "-std=c99", "-O3", "-Wall", "-Wextra", "-Werror", "-fPIC", "-shared",
                    "-I", str(BULK), "-I", str(SOURCE.parent), str(native_source), "-o", str(output)], check=True)
    note = NOTE.read_text().split("### Follow-up — Solve the shared read sides before naming the slots\n", 1)[1]
    section = note.split("\n## Results\n", 1)[0]
    save(RESULT / "bridge_protocol.json", {"fixed_sha256": hashlib.sha256(section.encode()).hexdigest(),
         "pins": {str(path.relative_to(ROOT)): file_pin(path) for path in (Path(__file__), native_source, core, output)},
         "case_cap": CPU_SECONDS, "side_node_cap": SIDE_CAP})


@lru_cache(maxsize=1)
def library():
    lib = ctypes.CDLL(str(BULK / "bridge.so"))
    lib.set_cpu_deadline.argtypes = [ctypes.c_double]
    lib.set_cpu_deadline.restype = None
    native = lib.bridge_sides
    native.argtypes = [ctypes.c_char_p] * 7 + [ctypes.POINTER(ctypes.c_uint64)] + [ctypes.c_int] * 6
    native.restype = ctypes.c_int
    return lib


def query(crib, wire, setting, deadline, reverse, size=SIZE, readers=READERS, cap=SIDE_CAP):
    width = len(crib[0])
    prefix = take(wire, width)
    follow = [row[width:] for row in wire]
    lengths = list(map(len, follow))
    key = ctypes.create_string_buffer(size)
    text = ctypes.create_string_buffer(sum(lengths))
    counts = (ctypes.c_uint64 * 4)()
    lib = library()
    lib.set_cpu_deadline(deadline)
    status = lib.bridge_sides(engine.flatten(crib), engine.flatten(prefix), engine.flatten(follow), bytes(setting),
                              bytes(lengths), key, text, counts, size, readers, len(crib), width, cap, reverse)
    if status == 1:
        decoded = replay(crib, wire, list(key.raw), setting, readers)
        assert engine.flatten([row[width:] for row in decoded]) == text.raw
    return status, list(key.raw) if status == 1 else None, list(counts)


def toys():
    began, counts = cpu(), Counter()
    size, readers = 5, 3
    settings = oracle.menu(size, readers)
    decks = list(itertools.permutations(range(size)))
    for seed in range(313850, 313874):
        rng = stream(seed, "side-toy")
        width = 2 if seed % 2 else 3
        p = rng.randrange(readers)
        text = [[p] + [rng.randrange(readers) for _ in range(rng.randint(4, 9))] for _ in range(3)]
        deck, setting = rng.choice(decks), rng.choice(settings)
        wire = [oracle.trace(body, deck, setting)[0] for body in text]
        true_head = tuple(tuple(body[:width]) for body in text)
        edits = [true_head]
        for i in range(len(text)):
            for j in range(1, width):
                for rank in range(readers):
                    if rank != true_head[i][j]:
                        changed = true_head[i][:j] + (rank,) + true_head[i][j + 1:]
                        edits.append(true_head[:i] + (changed,) + true_head[i + 1:])
        exact = set()
        for index, option in enumerate(settings):
            for full_deck in decks:
                decoded = try_key(((), (), ()), wire, full_deck, option, readers)
                counts["decks_enumerated"] += 1
                if decoded is not None:
                    exact.add((index, tuple(tuple(row[:width]) for row in decoded)))
        prefix_fits = census(edits, take(wire, width), settings, size, readers)
        for opener, indices in zip(edits, prefix_fits):
            for index in indices:
                expected = int((index, opener) in exact)
                for reverse in (0, 1):
                    found, _, _ = query(opener, wire, settings[index], 0, reverse, size, readers)
                    assert expected == found, (seed, index, opener, reverse, expected, found)
                    counts["queries"] += 1
                    counts["legal_answers" if found else "exclusions"] += 1
                found, _, _ = query(opener, wire, settings[index], 0, 0, size, readers, cap=0)
                assert found == -1
                counts["forced_caps"] += 1
    save(RESULT / "bridge_toys.json", {"counts": counts, "cases": 24, "cpu_seconds": cpu() - began})


def choose():
    chosen = []
    for path in sorted(PRIMARY.glob("*.bank.sealed.json.gz")):
        result = load(path)["outcome"]
        first = next((r for r in result["records"] if r["proof"]["membership"] == "unknown"), None)
        if first is not None:
            chosen.append({"stem": path.name.split(".", 1)[0], "member": result["selected"],
                           "schedule": first["schedule"], "bank_seal": file_pin(path)})
        if len(chosen) == 12:
            break
    return chosen


def compare(item):
    source = PRIMARY / f'{item["stem"]}.input.json.gz'
    packet = load(source)
    crib, wire = packet["bank"][item["member"]], packet["wire"]
    setting = menu()[item["schedule"]]
    began = cpu()
    deadline = began + CPU_SECONDS - 0.1
    expire_at(deadline)
    proof = Proof(crib, wire, setting, deadline)
    prior = proof.membership()
    old_cpu = cpu() - began
    began = cpu()
    deadline = began + CPU_SECONDS - 0.1
    bridge_status, bridge_witness, counts = query(crib, wire, setting, deadline, 0)
    reverse = None
    if bridge_status == 0 and cpu() < deadline:
        reverse, _, reverse_counts = query(crib, wire, setting, deadline, 1)
        assert reverse != 1
        counts = [x + y for x, y in zip(counts, reverse_counts)]
    status = "feasible" if bridge_status == 1 else ("infeasible" if bridge_status == reverse == 0 else "unknown")
    bridge_cpu = cpu() - began
    assert old_cpu <= CPU_SECONDS and bridge_cpu <= CPU_SECONDS
    assert {prior, status} != {"feasible", "infeasible"}
    result = {**item, "w294": prior, "bridge": status, "bridge_routes": [bridge_status, reverse],
              "bridge_counts": counts, "w294_cpu_seconds": old_cpu, "bridge_cpu_seconds": bridge_cpu,
              "w294_witness": proof.key, "bridge_witness": bridge_witness}
    save(DIRECTORY / f'{item["stem"]}.sealed.json', result)


def run():
    DIRECTORY.mkdir(exist_ok=True)
    selection = DIRECTORY / "chosen.json"
    if not selection.exists():
        save(selection, choose())
    chosen = load(selection)

    def call(item):
        if not (DIRECTORY / f'{item["stem"]}.sealed.json').exists():
            subprocess.run([sys.executable, "-B", __file__, "worker", "--stem", item["stem"]], check=True)

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(call, chosen))
    rows = [load(DIRECTORY / f'{item["stem"]}.sealed.json') for item in chosen]
    for row in rows:
        wire = load(PRIMARY / f'{row["stem"]}.input.json.gz')
        for label in ("bridge", "w294"):
            if row[label] == "feasible":
                replay(wire["bank"][row["member"]], wire["wire"], row[f"{label}_witness"], menu()[row["schedule"]])
    save(RESULT / "bridge.json", {"rows": rows, "selection": file_pin(selection)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("build", "toys", "run", "worker"))
    parser.add_argument("--stem")
    args = parser.parse_args()
    if args.stage == "worker":
        compare(next(item for item in load(DIRECTORY / "chosen.json") if item["stem"] == args.stem))
    else:
        {"build": build, "toys": toys, "run": run}[args.stage]()


if __name__ == "__main__":
    main()

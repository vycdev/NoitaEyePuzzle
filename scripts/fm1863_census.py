"""Run exact menu censuses and independent small-deck comparisons."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from resource import RUSAGE_CHILDREN, getrusage
import subprocess
from time import process_time

from fm1863_pins import ROOT, OUT, WORK, age, pin, record, write
from fm1863_shapes import MENUS

BELL = (1, 1, 2, 5, 15, 52, 203, 877, 4140, 21147, 115975, 678570, 4213597)
CANDIDATE_LENGTH = 12
MINIMUM_LENGTH = 9
PILOT_CAP = 180
BANK = 27
N = 83


def cpu():
    usage = getrusage(RUSAGE_CHILDREN)
    return round(process_time() + usage.ru_utime + usage.ru_stime, 6)


def encode(glyphs):
    labels = {}
    return "".join(format(labels.setdefault(g, len(labels)), "x") for g in glyphs)


def patterns(length, prefix="0", largest=0):
    if len(prefix) == length:
        yield prefix
        return
    for label in range(largest + 2):
        yield from patterns(length, prefix + format(label, "x"), max(largest, label))


def compile_cpp(source, binary):
    subprocess.run(["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror",
                    source, "-o", str(binary)], cwd=ROOT, timeout=60, check=True)


def action_table(menu, name, n):
    table = WORK / f"fm1863_{name}_{n}.actions"
    with table.open("w") as stream:
        print(len(menu.shapes), file=stream)
        for r in range(n):
            for s in range(len(menu.shapes)):
                pull = menu.pull(r, n, s)
                push = [None] * n
                for p, prior in enumerate(pull):
                    push[(prior + 1) % n] = p
                print(*push, file=stream)
    return table


def parse_census(log):
    entries = {}
    for line in log.read_text().splitlines(keepends=True):
        if not line.endswith("\n"):
            break
        length, allowed, forbidden, nodes, count, *words = line.split()
        length, allowed, forbidden, nodes, count = map(int, (length, allowed, forbidden, nodes, count))
        assert length == len(entries) + 1 and allowed + forbidden == BELL[length]
        assert len(words) == len(set(words)) == count <= forbidden
        minimal = [word.zfill(length) for word in words]
        assert all(encode(word) == word for word in minimal)
        entries[length] = dict(allowed=allowed, forbidden=forbidden, nodes=nodes, minimal=minimal)
    return entries


def census(name, n, k, length, cap, suffix="", binary="fm1863_exact", project_front=True):
    menu = MENUS[name]
    table = action_table(menu, name + suffix, n)
    log = WORK / f"fm1863_{name}_{n}_{k}{suffix}.log"
    command = [str(WORK / binary), n, k, length, int(menu.rotational),
               int(menu.detached), int(menu.sticky), int(menu.identity), str(table), int(project_front)]
    before_cpu, before_awake = cpu(), age()
    capped = False
    with log.open("w") as stream:
        try:
            subprocess.run(list(map(str, command)), stdout=stream,
                           timeout=min(cap, 10700 - before_awake), check=True)
        except subprocess.TimeoutExpired:
            capped = True
    return parse_census(log), dict(capped=capped, cpu_seconds=round(cpu() - before_cpu, 6),
                                  awake_seconds=round(age() - before_awake, 3), log=pin(log))


def is_forbidden(word, minimal):
    return any(encode(word[i:i + width]) in cores
               for width, cores in minimal.items()
               for i in range(len(word) - width + 1))


def pilot():
    record("CENSUS_START", candidate_length=CANDIDATE_LENGTH, minimum_length=MINIMUM_LENGTH,
           menu_cap_seconds=PILOT_CAP, raw_eye_reads=0)
    compile_cpp("scripts/fm1863_exact.cpp", WORK / "fm1863_exact")
    tables = {}
    for name in MENUS:
        result, timing = census(name, N, BANK, CANDIDATE_LENGTH, PILOT_CAP, project_front=False)
        tables[name] = dict(timing=timing, complete_through=len(result), entries=result)
        print(name, timing, flush=True)
        write(WORK / f"fm1863_{name}_census.json", tables[name])
    record("CENSUS", cpu_seconds=cpu(), menus=tables, raw_eye_reads=0)


def retry_front():
    record("FRONT_START", candidate_length=CANDIDATE_LENGTH, menu_cap_seconds=PILOT_CAP,
           method="Project onto doubled labels, then extend or fall back to exact search.",
           raw_eye_reads=0)
    binary = "fm1863_exact_front"
    compile_cpp("scripts/fm1863_exact.cpp", WORK / binary)
    tables = {}
    for name in ("F1", "F2"):
        result, timing = census(name, N, BANK, CANDIDATE_LENGTH, PILOT_CAP,
                                suffix="_front", binary=binary)
        tables[name] = dict(timing=timing, complete_through=len(result), entries=result)
        print(name, timing, flush=True)
        write(WORK / f"fm1863_{name}_front_census.json", tables[name])
    record("FRONT", cpu_seconds=cpu(), menus=tables, raw_eye_reads=0)


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["front"]:
        retry_front()
    else:
        pilot()

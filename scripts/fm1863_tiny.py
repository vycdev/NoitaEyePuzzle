"""Compare each toy equality-pattern verdict with a literal full-deck enumeration."""
from math import comb
import subprocess

from fm1863_census import MENUS, OUT, WORK, age, census, compile_cpp, cpu, is_forbidden, patterns, record


def brute(name, n, k, length):
    menu = MENUS[name]
    path = WORK / f"fm1863_{name}.cycles"
    with path.open("w") as stream:
        print(len(menu.shapes), file=stream)
        for shape in menu.shapes:
            print(len(shape), file=stream)
            for cycle in shape:
                print(len(cycle), *cycle, file=stream)
    command = [WORK / "fm1863_brute", n, k, length, int(menu.rotational), path]
    lines = subprocess.check_output(list(map(str, command)), text=True, timeout=90).splitlines()
    banks, schedules = map(int, lines[0].split())
    assert banks == comb(n - k, k) + comb(n - k - 1, k - 1)
    assert schedules == banks * (k * len(menu.shapes)) ** length
    entries = {}
    for line in lines[1:]:
        width, *words = line.split()
        entries[int(width)] = {word.zfill(int(width)) for word in words}
    assert len(entries) == length
    return entries, banks, schedules


def verify():
    stages = ("TINY_START", "TINY_RETRY_START", "TINY_RECHECK_START")
    stage = next(name for name in stages if not (OUT / f"{name}.json").exists())
    record(stage, raw_eye_reads=0)
    compile_cpp("scripts/fm1863_brute.cpp", WORK / "fm1863_brute")
    rows = {}
    binary = "fm1863_exact_tiny"
    compile_cpp("scripts/fm1863_exact.cpp", WORK / binary)
    for name, menu in MENUS.items():
        menu_rows = []
        for n, k in [*((n, n // 3) for n in range(7, 14)), (7, 3), (9, 4), (13, 6)]:
            age()
            if n < 9 and len(menu.shapes) <= 3:
                length = 6 if len(menu.shapes) == 2 or k == 2 else 5
            else:
                length = 5 if n == 9 and len(menu.shapes) <= 3 else 4
            actual, banks, schedules = brute(name, n, k, length)
            predicted, _ = census(name, n, k, length, 60, suffix="_tiny", binary=binary)
            assert len(predicted) == length
            minimal = {width: set(row["minimal"]) for width, row in predicted.items()}
            for width in range(1, length + 1):
                keywords = set(patterns(width))
                permitted = {word for word in keywords if not is_forbidden(word, minimal)}
                assert permitted == actual[width], (name, n, k, width, permitted ^ actual[width])
                assert len(permitted) == predicted[width]["allowed"]
            menu_rows.append(dict(n=n, k=k, length=length, banks=banks, schedules=schedules,
                                  decisions=sum(len(list(patterns(w))) for w in actual),
                                  accepted=sum(map(len, actual.values()))))
        rows[name] = menu_rows
        print(name, "tiny passed", flush=True)
    record("TINY", status="PASS", by_menu=rows, disagreements=0, raw_eye_reads=0,
           decisions=sum(row["decisions"] for rows in rows.values() for row in rows),
           schedules=sum(row["schedules"] for rows in rows.values() for row in rows),
           cpu_seconds=cpu())


if __name__ == "__main__":
    verify()

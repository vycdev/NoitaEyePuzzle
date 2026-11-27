"""Call and parse the exact synthetic physical census."""

from functools import cache
import subprocess

from un1893_core import menu
from us1895_common import OUT, WORK

SOURCE = OUT / "us1895_census.cpp"
BINARY = WORK / "us1895_census"


def compile_census():
    subprocess.run(["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", str(SOURCE),
                    "-o", str(BINARY)], check=True)


@cache
def rows_for(n, family, exclude_identity):
    identity = tuple(range(n))
    return tuple(sorted(row for row in menu(n, family) if not exclude_identity or row != identity))


def count(frame, n, a, family, glyphs, dose, cap, mode, bank=0, pairs=True,
          output_cap=200_000, exclude_identity=False, last_dose=None):
    rows = () if mode == 1 else rows_for(n, family, exclude_identity)
    last_dose = dose if last_dose is None else last_dose
    size = frame.end_at[last_dose]
    header = (n, a, dose, size, len(rows), cap, output_cap, mode, bank, int(pairs), last_dose)
    packet = [" ".join(map(str, header))]
    packet.extend(f"{parent} {cls} {glyph}" for (parent, cls, _, _), glyph
                  in zip(frame.nodes[:size], glyphs))
    packet.extend(" ".join(map(str, row)) for row in rows)
    packet.append(" ".join(map(str, frame.end_at[dose:last_dose+1])))
    stdout = subprocess.run([str(BINARY)], input="\n".join(packet) + "\n",
                            text=True, capture_output=True, check=True,
                            timeout=max(30, 10 * cap)).stdout
    headline, *lines = stdout.splitlines()
    verdict, steps, projected, cpu = headline.split()
    texts = {}
    for line in lines:
        text, all_keys, guarded = line.split()
        texts[tuple(map(int, text))] = int(all_keys), int(guarded)
    assert int(projected) == len(texts) == len(lines)
    return texts, dict(exact=verdict == "EXACT", projected=len(texts),
                       native_steps=int(steps), native_cpu=float(cpu))

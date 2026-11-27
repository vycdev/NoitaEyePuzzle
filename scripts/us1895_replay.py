"""Regenerate pinned step-1893 plants and independently replay exact endpoints."""

from itertools import product
from math import prod
from shutil import disk_usage
import subprocess
import sys

from un1893_core import menu
from un1893_project import score
from un1893_toy import seed_replay
from us1895_common import ROOT, OLD, OUT, WORK, checkpoint, cpu, framing, read

SOURCE = OUT / "us1895_project.cpp"
BINARY = WORK / "us1895_project"


def compile_projector():
    subprocess.run(["clang++", "-std=c++20", "-O3", str(SOURCE), "-o", str(BINARY)],
                   check=True)


def project(frame, n, a, family, glyphs, dose, cap):
    moves = sorted(menu(n, family))
    sizes = frame.end_at[dose]
    packet = [f"{n} {a} {dose} {sizes} {len(moves)} {cap} 200000 0"]
    packet.extend(f"{parent} {cls} {glyph}" for (parent, cls, _, _), glyph
                  in zip(frame.nodes[:sizes], glyphs))
    packet.extend(" ".join(map(str, row)) for row in moves)
    stdout = subprocess.run([str(BINARY)], input="\n".join(packet) + "\n",
                            text=True, capture_output=True, check=True, timeout=cap * 12).stdout
    headline, *lines = stdout.splitlines()
    verdict, steps, projected, native_cpu, _ = headline.split()
    texts = [tuple(map(int, line)) for line in lines]
    assert int(projected) == len(set(texts)) == len(texts)
    return texts, dict(exact=verdict == "EXACT", projected_count=int(projected),
                       native_steps=int(steps), native_cpu=float(native_cpu))


def run():
    start = cpu()
    free = disk_usage(ROOT).free
    checkpoint("STAGE0_START", free_bytes=free)
    assert free >= 6 << 30
    compile_projector()
    frame = framing()
    old = read(OLD / "un1893_SUPPLEMENT.json")["points"]
    endpoints = [r for r in old if r["dose"] == 203 and r["exact"]]
    assert len(endpoints) == 8
    output = []
    for row in endpoints:
        n, a, family, lang, seed, arm, dose = [row[k] for k in
                                             ("deck", "alphabet", "family", "lang", "seed", "arm", "dose")]
        truth, glyphs, digest = seed_replay(frame, n, a, family, lang, seed, arm)
        assert digest == row["ciphertext_sha256"]
        values, counts = project(frame, n, a, family, glyphs, dose, 30)
        counts.update(score(frame, a, family, lang, arm, dose, truth, values, counts["exact"]))
        for key in ("exact", "projected_count", "named", "better", "tied_other", "model_top"):
            assert counts[key] == row[key], (family, lang, arm, key, counts[key], row[key])
        output.append(dict(family=family, lang=lang, seed=seed, arm=arm, ciphertext_sha256=digest, **counts))
    # seed_replay checks physical emission against the independent decryptor.
    round_trips = {family: seed_replay(frame, 6, 4, family, "EN", 1, "natural")[-1]
                   for family in ("L1249", "W4", "free")}
    checkpoint("STAGE0", status="PASS", endpoints=output, full_key_round_trips=round_trips,
               cpu_seconds=cpu() - start)


if __name__ == "__main__":
    run()

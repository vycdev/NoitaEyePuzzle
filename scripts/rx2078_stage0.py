"""Check both historical binary pins and exhaust the children of 20 toy pairs."""

from collections import Counter
from itertools import chain
import os
from random import Random
import re
import subprocess

from br2061_grade import literal
from da2046_model import Scorer, bank_options, native, ties, trace as physical_paths, violations
from dr2012_model import CELLS, replay, trace
from rx2078_common import (FROZEN_BR, LENGTHS, OUT, ROOT, SPACE, TOY, begin, build, checkpoint,
                           command, dev_pins, directory, load, pin, seed, setup)

LEDGERS = ("notes/IDEAS.md", "data/research-map.json", "research-map.html")


def ledger():
    query = r"crossover|recombin\w*|\b1348\b|\b1372\b"
    result = subprocess.run(["rg", "-nio", query, *LEDGERS], cwd=ROOT, text=True, capture_output=True,
                            check=True, timeout=30)
    hits = Counter(line.split(":", 1)[0] for line in result.stdout.splitlines())
    locations = {}
    patterns = (r"((crossover|recombin\w*).{0,100}(Separator|deck)|"
                r"(Separator|deck).{0,100}(crossover|recombin\w*))")
    for file in LEDGERS:
        artifact = subprocess.run(["rg", "-nio", patterns, file], cwd=ROOT, text=True,
                                  capture_output=True, timeout=30)
        assert artifact.returncode in (0, 1)
        locations[file] = artifact.stdout.splitlines()
    path = directory("stage0") / "ledger-hits.txt"
    path.write_text(result.stdout + "\n" + "\n".join(
        f"{file}:{line}" for file, lines in locations.items() for line in lines))
    return dict(searched=LEDGERS, keyword_counts=dict(hits),
                scoped_counts={file: len(lines) for file, lines in locations.items()},
                nearby_steps=[1348, 1372], exact_repeat=False, evidence=pin(path))


def check_toys(end):
    rng = Random(seed("stage0", "toys"))
    cases, packets = [], []
    for label in range(20):
        n, readers, word = 12 + (label % 5), 4, 4
        a, move = (rng.sample(range(n), n) for _ in range(2))
        b = a[:]
        if label < 10:
            slots = rng.sample(range(n), n)
            for i in range(label % 6):
                p, q = slots[2 * i:2 * i + 2]
                b[p], b[q] = b[q], b[p]
        else:
            rng.shuffle(b)
        banks = {}
        for site, bank in bank_options(move, readers, 1):
            banks.setdefault(site, []).append(bank)
        site = rng.choice(sorted(banks))
        glyphs = [rng.choices(range(n), k=37), rng.choices(range(n), k=31)]
        glyphs[1][:6] = glyphs[0][:6]
        parts = [[n, readers, site, word, len(glyphs)], a, b, move,
                 *([len(body), *body] for body in glyphs)]
        packets.extend(" ".join(map(str, part)) for part in parts)
        cases.append((n, site, word, a, b, move, glyphs, banks[site]))
    folder = directory("stage0")
    inp = folder / "toys.in"
    inp.write_text("\n".join(packets) + "\n")
    result = command([str(TOY)], end, capture_output=True, text=True, input=inp.read_text())
    out = folder / "toys.out"
    out.write_text(result.stdout)
    lines = iter(result.stdout.splitlines())
    checked = greedy = 0
    cycle_counts = []
    for n, site, word, a, b, move, glyphs, banks in cases:
        marker, count = next(lines).split()
        assert marker == "cycles"
        count = int(count)
        cycle_counts.append(count)
        steps = [list(map(int, next(lines).split())) for _ in range(count)]
        for length, *positions in steps:
            assert length == len(positions) >= 2
            for j, p in enumerate(positions):
                assert b[p] == a[positions[(j + 1) % length]]
        indices = sorted(p for _, *positions in steps for p in positions)
        assert indices == [i for i in range(n) if a[i] != b[i]]
        children = []
        for mask in range(1 << count):
            value, *deck = map(int, next(lines).split())
            expected = a[:]
            for i, (_, *positions) in enumerate(steps):
                if (mask >> i) & 1:
                    for p in positions:
                        expected[p] = b[p]
            assert sorted(deck) == list(range(n)) and deck == expected
            paths = physical_paths(glyphs, deck, move, site)
            misses = min(sum(p not in bank for path in paths for p in path) for bank in banks)
            assert value == misses + violations(paths, site, word, list(ties(glyphs)))
            children.append((value, deck))
            checked += 1
        assert children[0][1] == a and children[-1][1] == b
        assert len({tuple(deck) for _, deck in children}) == len(children)
        for exact_limit in (10, 2):
            value, mixed, *child = map(int, next(lines).split())
            if count < 2:
                sa, sb = children[0][0], children[-1][0]
                assert not mixed and (value, child) == (min(sa, sb), a if sa <= sb else b)
            else:
                assert mixed and (value, child) in children[1:-1]
                if count <= exact_limit:
                    assert (value, child) == min(children[1:-1])
                else:
                    greedy += 1
    assert next(lines, None) is None and greedy > 0
    return dict(pairs=len(cases), enumerated_children=checked, forced_greedy_pairs=greedy,
                cycle_counts=cycle_counts, input=pin(inp), output=pin(out))


def stage0(end):
    ledger_receipt = ledger()
    started = os.times()
    receipt = build(end)
    key_case = load(dev_pins()["b24-en1"])["case"]
    key, glyphs, planted = (key_case[name] for name in ("key", "glyphs", "plain"))
    deck, move, site = key["physical"], key["row"], key["sites"][SPACE]
    parts = [[-1, 1, 0, 30, end], deck, *([len(row), *row] for row in glyphs), key["sites"], move]
    folder = directory("stage0")
    packet = folder / "known.in"
    packet.write_text("\n".join(" ".join(map(str, row)) for row in parts) + "\n")
    output = folder / "known.out"
    result = command([str(FROZEN_BR), *(str(ROOT / row["path"]) for row in receipt["tables"])],
                     end, capture_output=True, text=True, input=packet.read_text())
    output.write_text(result.stdout)
    header, decoded = result.stdout.splitlines()
    assert header.split()[:2] == ["decode", str(CELLS)]
    assert trace(key, glyphs) == planted and replay(key, planted, glyphs) == LENGTHS
    assert list(map(int, decoded.split())) == list(chain.from_iterable(planted))
    dll = native(ROOT / receipt["verified"][0]["path"])
    with Scorer(dll, glyphs, move) as scorer:
        assert scorer.score(deck)[0] == literal(glyphs, deck, move, site)[0] == 0
    toy = check_toys(end)
    checkpoint("STAGE0", status="PASS", ledger=ledger_receipt, build=receipt, toy=toy,
               roundtrip=dict(correct_chars=CELLS, bodies_reencrypted=len(LENGTHS), score=0,
                              input=pin(packet), output=pin(output)),
               cpu_s=round(sum(os.times()[:4]) - sum(started[:4]), 3))


if __name__ == "__main__":
    setup()
    try:
        stage0(begin("STAGE0"))
    except Exception as exc:
        checkpoint("STAGE0", status="FAIL", detail=repr(exc))
        raise

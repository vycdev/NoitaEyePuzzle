"""Supplemental full Cartesian control with five distinct 7-card opening glyphs."""
from itertools import permutations
from math import factorial, prod
from random import Random
import subprocess

from fm1577_common import encrypt, legal
import zr1750_data as d
from zr1750_run import native, shuffled


def main():
    d.setup()
    folder = d.WORK / "controls"
    plan = d.read(d.OUT / "FREEZE.json")
    end = d.stage_start(1)
    rng = Random(d.seed("finite-7-card-five-openings"))
    n = 7
    sites = tuple(d.practice.readers(n))
    a = len(sites)
    banks = d.catalogues(n, sites)
    for letter, bank in enumerate(banks):
        assert set(bank) == {row for row in permutations(range(n))
                             if legal(row, letter, sites, "L1249", n)}
    bank_file = folder / "seven-five-openings.banks"
    with bank_file.open("w") as stream:
        for bank in banks:
            print(len(bank), file=stream)
            for row in bank:
                print(*row, file=stream)

    names = rng.sample(range(n), n)
    moves = [list(rng.choice(bank)) for bank in banks]
    tokens = [[m % a] + [rng.randrange(a) for _ in range(11 + m)] for m in range(9)]
    ciphertext = encrypt(tokens, names, moves, sites)
    planted = d.packet(n, ciphertext)
    d.certify(planted, names, moves, tokens)
    null = [line[:1] + new for line, new in zip(
        ciphertext, shuffled([line[1:] for line in ciphertext], rng), strict=True)]
    # Hold the initial glyph fixed while removing an accidental new opening double.
    for i, body in enumerate(null):
        if body[0] == body[1]:
            null[i] = ciphertext[i]
    assert any(first != second for first, second in zip(ciphertext, null, strict=True))

    cases = []
    for kind, packet in (("plant", planted), ("shuffle", d.packet(n, null))):
        assert len({line[0] for line in packet["ciphertext"]}) == a
        label = f"seven-five-openings-{kind}"
        stats, actual = native(packet, folder, label, 59.85, end, plan["solver"])
        assert stats["status"] == "COMPLETE", stats
        oracle = folder / f"{label}.brute.bin"
        started = d.awake()
        try:
            result = subprocess.run([d.WORK / "brute", folder / f"{label}.input", bank_file, oracle],
                                    check=True, capture_output=True, text=True,
                                    timeout=min(300, end-d.awake()))
        except subprocess.TimeoutExpired:
            cases.append(dict(kind=kind, status="LITERAL_CAP", awake_seconds=d.awake()-started))
            break
        total, num_keys = map(int, result.stdout.split())
        assert total == factorial(n)*prod(map(len, banks))
        expected, found = set(d.keys(packet, oracle)), set(d.keys(packet, actual))
        assert found == expected and len(found) == num_keys == stats["keys"]
        if kind == "plant":
            planted_key = (tuple(names), tuple(bank.index(tuple(row))
                                               for bank, row in zip(banks, moves, strict=True)))
            assert planted_key in found
        texts = {d.flattened(d.witness(packet, q, ix)["plaintext"]) for q, ix in found}
        cases.append(dict(kind=kind, status="PASS", full_tuples=total, keys=num_keys,
                          distinct_texts=len(texts), exhaustive_reset_roots=stats["reset_roots_completed"],
                          search_cpu_seconds=stats["cpu_seconds"], oracle_awake_seconds=d.awake()-started))
    d.record("EXACTNESS7_GROUPED", status="PASS" if all(x["status"] == "PASS" for x in cases) else "CAP",
             cases=cases, known_key_verified=True, starts="Five distinct first glyphs. Fixed during shuffle.",
             seeds=d.seed("finite-7-card-five-openings"))


if __name__ == "__main__":
    main()

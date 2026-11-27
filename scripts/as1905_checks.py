"""Exhaustive per-key checks and a full-size singleton replay for the arc solver."""

from itertools import permutations, product
from random import Random

from ab1904_model import arc_key
from as1905_clock import OUT, check, event, write
from as1905_solver import solve
from es1884_load import LENGTHS, digest


def simulate(text, reset, rows, bank):
    result = []
    for body in text:
        deck = list(reset)
        trace = []
        for letter in body:
            trace.append(deck[bank[letter]])
            advanced = deck[1:] + deck[:1]
            deck = [advanced[old] for old in rows[letter]]
        result.append(trace)
    return result


def identify(packet, reset, rows, bank):
    for cipher, known in zip(packet["glyphs"], packet["crib"], strict=True):
        deck = list(reset)
        for glyph, crib in zip(cipher, known, strict=True):
            if crib is not None:
                if deck[bank[crib]] != glyph:
                    return False
                letter = crib
            else:
                readers = [x for x, site in enumerate(bank) if deck[site] == glyph]
                if not readers:
                    return False
                letter = readers[0]
            advanced = deck[1:] + deck[:1]
            deck = [advanced[i] for i in rows[letter]]
    return True


def schedules(n, width, anchor, sites, k):
    bank_options = [tuple(sites)] if sites is not None else permutations(range(n), k)
    arc = {(anchor - t) % n for t in range(width)}
    available = []
    for row in permutations(range(n)):
        moved = {i for i, old in enumerate(row) if i != old}
        if moved <= arc and len(moved) <= 4:
            available.append(row)
    for bank in bank_options:
        if any((site - 1) % n in bank for site in bank):
            continue
        menus = [[row for row in available
                  if all((row[reader] + 1) % n != bank[letter] for reader in bank)]
                 for letter in range(k)]
        for rows in product(*menus):
            if len(set(rows)) == k:
                yield bank, rows


def signature(reset, rows, bank):
    return tuple(reset), tuple(map(tuple, rows)), tuple(bank)


def brute(packet):
    n, width, k = (packet[x] for x in ("n", "width", "alphabet"))
    sites = packet["readers"]
    anchors = [0] if sites is None else range(n)
    checks = 0
    matches = set()
    for anchor in anchors:
        for bank, rows in schedules(n, width, anchor, sites, k):
            check(3600)
            for reset in permutations(range(n)):
                checks += 1
                if identify(packet, reset, rows, bank):
                    matches.add(signature(reset, rows, bank))
    return matches, checks


def toy(seed, n, width, hidden, supply, damage=False):
    rng = Random(seed)
    anchor = 0 if hidden else rng.randrange(n)
    schedules_at_anchor = list(schedules(n, width, anchor, None, 2))
    bank, moves = rng.choice(schedules_at_anchor)
    reset = rng.sample(range(n), n)
    text = [[rng.randrange(2) for _ in range(length)] for length in (2*n + 2, n + 2, n + 5)]
    glyphs = simulate(text, reset, moves, bank)
    crib = [[x if supply == "all" or (supply == "spread" and (i + t) % 3 == 0) else None
             for t, x in enumerate(row)] for i, row in enumerate(text)]
    if damage:
        # Re-use an entire glyph prefix while assigning a different first letter.
        glyphs[1][0] = glyphs[0][0]
        crib[1][0] = 1 - crib[0][0]
    packet = dict(n=n, width=width, alphabet=2, readers=None if hidden else list(bank),
                  glyphs=glyphs, crib=crib)
    return packet, signature(reset, moves, bank)


def verify():
    check(3600)
    event("stage1_start", awake_cap_seconds=3600)
    results = []
    configs = ((4, 2, False, "all"), (4, 2, False, "zero"), (4, 2, True, "spread"),
               (5, 3, False, "all"), (5, 3, True, "spread"), (5, 3, True, "zero"),
               (6, 3, False, "spread"), (5, 3, False, "all", True))
    for index, config in enumerate(configs):
        check(3600)
        packet, planted = toy(190501 + index, *config)
        expected, checked = brute(packet)
        verdict, found, counts = solve(packet, 12, exhaustive=True)
        actual = {signature(f["key"]["reset"], f["key"]["moves"], f["key"]["readers"])
                  for f in found}
        assert verdict == ("KEY" if expected else "KEYLESS"), (config, verdict, counts)
        assert expected == actual, (config, len(expected), len(actual))
        assert (planted in actual) != (len(config) == 5)
        results.append(dict(cards=config[0], arc=config[1], hidden=config[2], supply=config[3],
                            damaged=len(config) == 5, brute_anchor_keys=checked,
                            distinct_compatible=len(actual), sat_anchor_witnesses=len(found),
                            conflicts=counts["conflicts"]))
    generator = Random(19050001)
    (reset, moves, readers), anchor = arc_key(generator, 27)
    text = [[generator.randrange(27) for _ in range(length)] for length in LENGTHS]
    packet = dict(n=83, width=6, alphabet=27, readers=None,
                  glyphs=simulate(text, reset, moves, readers),
                  crib=[[None] * length for length in LENGTHS])
    verdict, found, counts = solve(packet, 30, fixed=dict(
        anchor=anchor, reset=reset, moves=moves, readers=readers))
    assert verdict == "KEY" and len(found) == 1 and found[0]["text"] == text
    assert signature(**dict(reset=reset, rows=moves, bank=readers)) == signature(
        found[0]["key"]["reset"], found[0]["key"]["moves"], found[0]["key"]["readers"])
    write(OUT / "as1905_STAGE1.json", dict(
        verdict="PASS", exhaustive=results, brute_anchor_keys=sum(r["brute_anchor_keys"] for r in results),
        singleton=dict(seed=19050001, messages=len(text), letters=sum(map(len, text)),
                       supplied_letters=0, packet_sha256=digest(packet), solver=counts), eye_reads=0))
    event("stage1_complete", complete=True, toy_decks=len(results), singleton_letters=sum(map(len, text)))


if __name__ == "__main__":
    try:
        verify()
    except BaseException as exc:
        event("stage1_stopped", complete=True, error=repr(exc))
        raise

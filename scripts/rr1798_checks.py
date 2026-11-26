"""Brute-force and planted checks for the W4 trace and repair rules."""

from itertools import combinations, permutations, product
from random import Random
from time import process_time
from unittest.mock import patch

from el1774_model import proposal
from ft1578_runtime import read, write, pin
import lw1780_data as practice
from nj1775_model import bank
from rg1797_rows import Enumerator
from rg1797_run import OLD
from rr1798_repair import Prefix, Relist, letters, search, scopes
from rr1798_run import LIBRARY, OUT, WORK, checkpoint, configure, remaining

SMALL_SEED = 17980101
FLOOR_SEED = (1 << 130) + 17980300
FLOOR_DECKS = 40


def independent(packet, rows):
    """Replay actual labeled cards with an arbitrary reset and test equality."""
    n, sites = packet["n"], packet["sites"]
    pairs = set()
    for crib, body in zip(packet["crib"], packet["ciphertext"], strict=True):
        deck = list(range(n - 1, -1, -1))
        for x, glyph in zip(crib, body, strict=True):
            if x is None:
                break
            pairs.add((glyph, deck[sites[x]]))
            deck = deck[1:] + deck[:1]
            deck = [deck[old] for old in rows[x]]
    return len(pairs) == len({glyph for glyph, _ in pairs}) == len({card for _, card in pairs})


def small_packet(n, rng, index):
    ident = tuple(range(n))
    legal = [row for row in permutations(ident) if sum(i != src for i, src in enumerate(row)) <= 4]
    actual = [ident, rng.choice(legal), rng.choice(legal)]
    base = rng.sample(range(n), n)
    sites = rng.sample(range(n), len(actual))
    texts, glyphs = [], []
    for _ in range(3):
        deck = base.copy()
        text = rng.choices(range(3), k=rng.randint(4, 12))
        cipher = []
        for x in text:
            cipher.append(deck[sites[x]])
            deck = deck[1:] + deck[:1]
            deck = [deck[src] for src in actual[x]]
        if index % 4 == 0:
            i = rng.randrange(len(cipher))
            cipher[i] = (cipher[i] + 1) % n
        cut = rng.randrange(1, len(text) + 1)
        texts.append(text[:cut] + [None] * (len(text) - cut))
        glyphs.append(cipher)
    return dict(n=n, a=3, sites=sites, crib=texts, ciphertext=glyphs), ident, legal


def finite(native):
    rng = Random(SMALL_SEED)
    checks = 0
    for index in range(42):
        n = 3 + index % 3
        packet, ident, legal = small_packet(n, rng, index)
        prefix = Prefix(packet)
        menus = [{row: i for i, row in enumerate(options)}
                 for options in ([ident], legal, legal)]
        guess = [ident, rng.choice(legal), rng.choice(legal)]
        cores = prefix.cores(guess)
        groups = [group for size in range(3) for group in combinations((1, 2), size)]
        wanted = {group for group in groups
                  if all(any(core & 1 << x for x in group) for core in cores)}
        emitted = list(scopes(cores, [1, 2], max_count=8))
        assert set(emitted) == wanted
        assert list(map(len, emitted)) == sorted(map(len, emitted))

        expected = set()
        for rows in product(*menus):
            checks += 1
            if not all(prefix.legal(x, row) for x, row in enumerate(rows)):
                continue
            replay = independent(packet, rows)
            assert replay == (prefix.blocks(dict(enumerate(rows))) is not None)
            if replay:
                changed = {x for x, (before, after) in enumerate(zip(guess, rows, strict=True))
                           if before != after and prefix.counts[x]}
                assert all(mask & sum(1 << x for x in changed) for mask in cores)
                expected.add(tuple(rows))
        for group in groups:
            target = tuple(x for x in group if prefix.counts[x])
            relist = Relist(prefix, native, menus, process_time() + 5)
            relist.learn = True
            with patch("rr1798_repair.NODES_PER_SCOPE", 4096):
                result = relist.solve(guess, target)
            compatible = {rows for rows in expected
                          if all(x in group or rows[x] == guess[x] for x in (0, 1, 2))}
            # A row with no transitions cannot affect replay, yet supplied-pair
            # legality is still checked in the construction of compatible.
            if any(x not in target and not prefix.legal(x, guess[x]) for x in (0, 1, 2)):
                continue
            assert bool(result) == bool(compatible), (index, group, result, len(compatible))
            if result:
                assert tuple(result[0]) in compatible
            assert not relist.tally["cpu_cap"] and not relist.tally["node_cap"]
            if relist.learned is not None:
                assert all(any(rows[x] != guess[x] for x in letters(relist.learned))
                           for rows in expected)
    return dict(decks=42, assignments=checks, scopes_checked=42 * 4, seed=SMALL_SEED)


def corrupt(prefix, planted, rng, count):
    """Inject legal, individually observable mistakes, one row per letter."""
    candidates = [x for x in prefix.counts if x]
    rng.shuffle(candidates)
    altered = {}
    for x in candidates:
        for _ in range(40):
            options = proposal("W4", x, rng)
            if options == planted[x] or not prefix.legal(x, options):
                continue
            held = dict(enumerate(planted)) | {x: options}
            if prefix.blocks(held) is None:
                altered[x] = options
                break
        if len(altered) == count:
            return altered
    raise AssertionError("Could not construct the planned number of visible corruptions")


def soundness(native, runtime):
    protocol = read(OLD / "OPENED_PROTOCOL.json")
    sources = protocol["sources"]
    model = practice.practice(sources)
    evidence = []
    seen = set()
    with patch.object(practice, "bank", lambda _, seed: bank("floor", seed)):
        for index in range(FLOOR_DECKS):
            assert remaining() > 5000
            seed = FLOOR_SEED + index
            language = "opened-fi0" if index % 2 else "opened-en0"
            packet, truth, _ = practice.draw(model, sources[language], seed, protocol["cuts"])
            fingerprint = tuple(map(tuple, packet["ciphertext"]))
            assert fingerprint not in seen
            seen.add(fingerprint)
            planted = truth["T"]
            tag = f"soundness-{index:02d}"
            path = WORK / "inputs" / f"{tag}.packet.json"
            write(path, packet)
            root_path, root_timing = runtime.export_root(tag, path)
            root = read(root_path)
            assert root["root_complete"] and root["root_consistent"]
            prefix = Prefix(packet, root)
            assert not prefix.cores(planted) and independent(packet, planted)
            clean = dict(enumerate(planted))
            for x in sorted(prefix.counts):
                held = {y: row for y, row in clean.items() if y != x}
                blocks = prefix.blocks(held)
                assert blocks is not None and prefix.problem(held, x, blocks).accepts(planted[x])
            changes = corrupt(prefix, planted, Random(seed), 1 + index % 3)
            guess = [changes.get(x, row) for x, row in enumerate(planted)]
            mask = sum(1 << x for x in changes)
            cores = prefix.cores(guess)
            assert all(core & mask for core in cores)
            menus = [[guess[x], row] if x in changes else [row] for x, row in enumerate(planted)]
            _, witness, stats = search(packet, root, [(0, dict(q=truth["q"], T=guess, rankings=menus))], native)
            learned = stats["starts"][0]["learned_cores"]
            assert all(changes.keys() & set(core) for core in learned)
            recovered = witness is not None and all(witness["T"][x] == planted[x] for x in changes)
            hit = any(changes.keys() <= set(scope) for scope in stats["starts"][0]["tried"])
            if witness:
                assert independent(packet, witness["T"])
            evidence.append(dict(seed=seed, language=language, corrupted=sorted(changes), recovered=recovered,
                                 hit=hit, cores=len(cores), learned=len(learned),
                                 scope=stats["prefix_witness"], tried=stats["scopes"],
                                 tallies=stats["tallies"], root=pin(root_path), packet=pin(path),
                                 root_cpu_seconds=root_timing["cpu_seconds"]))
            if len(evidence) % 10 == 0:
                print(f"Checked {len(evidence)} / {FLOOR_DECKS} floor decks", flush=True)
    failures = [row["seed"] for row in evidence if not (row["recovered"] or row["hit"])]
    summary = dict(decks=len(seen), clean_without_conflicts=len(seen),
                   recovered=sum(row["recovered"] for row in evidence),
                   fully_covered=sum(row["hit"] for row in evidence), successes=len(evidence) - len(failures),
                   failures=failures, cases=evidence)
    return summary


if __name__ == "__main__":
    _, runtime = configure()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("CHECKS_START", status="RUNNING", root="frozen native prefix",
               planned_decks=FLOOR_DECKS, minimum_floor_controls=30)
    native = Enumerator(LIBRARY)
    small = finite(native)
    checkpoint("BRUTE_FORCE", status="PASS", **small)
    floor = soundness(native, runtime)
    passed = floor["successes"] >= 30
    checkpoint("CHECKS", status="PASS" if passed else "FAIL", tiny=small, floor=floor)
    assert passed

"""Verify frozen builds, a known-key round trip and bounded crossover behavior."""

from itertools import chain, combinations
import os
from random import Random

from br2061_grade import literal
from da2046_model import Scorer, bank_options, native, ties, trace as physical_paths, violations
from dr2012_model import CELLS, replay, trace
from rx2079_common import (AUDIT, FROZEN_BR, LENGTHS, N, OUT, ROOT, SPACE, begin, build,
                           checkpoint, command, dev_pins, directory, load, pin, read, scramble,
                           seed, setup, wire)


def known_key(case, built, end):
    key, glyphs, planted = (case[name] for name in ("key", "glyphs", "plain"))
    deck, move, site = key["physical"], key["row"], key["sites"][SPACE]
    parts = [[-1, 1, 0, 30, end], deck, *([len(row), *row] for row in glyphs),
             key["sites"], move]
    folder = directory("stage0_recheck", "known")
    inp, out = folder / "decode.in", folder / "decode.out"
    inp.write_text("\n".join(" ".join(map(str, row)) for row in parts) + "\n")
    finished = command([str(FROZEN_BR), *(str(ROOT / r["path"]) for r in built["tables"])],
                       end, capture_output=True, text=True, input=inp.read_text())
    out.write_text(finished.stdout)
    header, decoded = finished.stdout.splitlines()
    assert header.split()[:2] == ["decode", str(CELLS)]
    assert trace(key, glyphs) == planted and replay(key, planted, glyphs) == LENGTHS
    assert list(map(int, decoded.split())) == list(chain.from_iterable(planted))
    dll = native(ROOT / built["verified"][0]["path"])
    with Scorer(dll, glyphs, move) as scorer:
        assert scorer.score(deck)[0] == literal(glyphs, deck, move, site)[0] == 0
    return dict(correct_chars=CELLS, bodies_reencrypted=len(LENGTHS), score=0,
                input=pin(inp), output=pin(out))


def toys():
    rng = Random(seed("stage0", "toys"))
    for label in range(20):
        n, readers, word = 10 + label % 7, 4, 4
        a, move = (rng.sample(range(n), n) for _ in range(2))
        b = a[:]
        if label < 10:
            order = rng.sample(range(n), n)
            for i in range(1 + label % min(6, n // 2)):
                p, q = order[2 * i:2 * i + 2]
                b[p], b[q] = b[q], b[p]
        else:
            rng.shuffle(b)
        banks = {}
        for site, bank in bank_options(move, readers, 1):
            banks.setdefault(site, []).append(bank)
        site = rng.choice(sorted(banks))
        glyphs = [rng.choices(range(n), k=37), rng.choices(range(n), k=31)]
        glyphs[1][:6] = glyphs[0][:6]
        opening = list(ties(glyphs))

        def score(deck):
            paths = physical_paths(glyphs, deck, move, site)
            misses = min(sum(p not in bank for path in paths for p in path) for bank in banks[site])
            return misses + violations(paths, site, word, opening)

        yield f"toy-{label:02d}", a, b, move, site, readers, word, glyphs, score, None


def full_case(label, case, a, b, expected=None):
    glyphs, key = case["glyphs"], case["key"]
    move, site = key["row"], key["sites"][SPACE]
    return label, a, b, move, site, SPACE + 1, 20, glyphs, lambda d: literal(glyphs, d, move, site)[0], expected


def edges(case):
    a = Random(seed("stage0", "edge-parent")).sample(range(N), N)
    swapped = a[:]
    swapped[3], swapped[7] = swapped[7], swapped[3]
    transpositions = a[:]
    for i in range(0, N - 1, 2):
        transpositions[i:i + 2] = reversed(a[i:i + 2])
    for label, b, sizes in (("identical", a, []), ("single-swap", swapped, [2]),
                            ("single-83-cycle", a[1:] + a[:1], [N]),
                            ("disjoint-transpositions", transpositions, [2] * (N // 2))):
        yield full_case(label, case, a, b, sizes)


def short_stalls(tag, case, built, end, record):
    folder = directory("stage0_recheck", "stalls")
    key = case["key"]
    decks, jobs = [], []
    for i in range(8):
        packet = dict(glyphs=case["glyphs"], deck=scramble(key["physical"], ("audit", tag, i)),
                      site=key["sites"][SPACE], move=key["row"])
        label = f"{tag}-{i}"
        inp, out = folder / f"{label}.in", folder / f"{label}.out"
        inp.write_text(wire(packet, "K", seed("stage0", "stall", tag, i), 2, end))
        result = command([str(FROZEN_BR), *(str(ROOT / r["path"]) for r in built["tables"])],
                         end, capture_output=True, text=True, input=inp.read_text())
        out.write_text(result.stdout)
        _, final, deck, *_ = result.stdout.splitlines()
        assert final.startswith("final ") and int(final.split()[1]) > 0 and deck.startswith("deck ")
        deck = list(map(int, deck.split()[1:]))
        assert sorted(deck) == list(range(N))
        jobs.append(dict(score=int(final.split()[1]), input=pin(inp), output=pin(out)))
        if deck not in decks:
            decks.append(deck)
        record("Full-size stall generated")
        if len(decks) == 4:
            break
    return decks, jobs


def audit(test, end):
    label, a, b, move, site, readers, word, glyphs, score, expected = test
    n = len(a)
    folder = directory("stage0_recheck", "pairs")
    inp, out = folder / f"{label}.in", folder / f"{label}.out"
    parts = [[n, readers, site, word, len(glyphs), seed("stage0", label)], a, b, move,
             *([len(body), *body] for body in glyphs)]
    inp.write_text("\n".join(" ".join(map(str, part)) for part in parts) + "\n")
    result = command([str(AUDIT)], end, capture_output=True, text=True, input=inp.read_text())
    out.write_text(result.stdout)
    lines = iter(result.stdout.splitlines())
    marker, count = next(lines).split()
    assert marker == "cycles", label
    count = int(count)
    cycles = [list(map(int, next(lines).split())) for _ in range(count)]
    assert sorted(p for cycle in cycles for p in cycle) == [p for p in range(n) if a[p] != b[p]], label
    for cycle in cycles:
        assert len(cycle) >= 2 and all(b[p] == a[q] for p, q in zip(cycle, cycle[1:] + cycle[:1])), label
    if expected is not None:
        assert sorted(map(len, cycles)) == expected, label

    masks, scores, chosen = {}, {}, []
    replayed = evaluations = 0
    for row in lines:
        marker, detail, value, *deck = row.split()
        detail, value = int(detail), int(value)
        deck = list(map(int, deck))
        assert sorted(deck) == list(range(n)), (label, marker)
        assert value == score(deck), (label, marker, detail, value)
        replayed += 1
        mask = 0
        for i, cycle in enumerate(cycles):
            if deck[cycle[0]] == b[cycle[0]]:
                mask |= 1 << i
        reconstructed = a[:]
        for i, cycle in enumerate(cycles):
            if (mask >> i) & 1:
                for p in cycle:
                    reconstructed[p] = b[p]
        assert reconstructed == deck, (label, marker, detail)
        if marker == "M":
            assert detail == mask, (label, detail, mask)
            masks[mask] = deck
        elif marker == "E":
            assert 0 < mask < (1 << count) - 1, label
            scores.setdefault(detail, []).append((value, deck, mask))
            evaluations += 1
        elif marker == "R":
            chosen.append((detail, value, deck))
        else:
            raise AssertionError((label, marker))
    assert masks[0] == a and masks[(1 << count) - 1] == b and len(chosen) == 2, label
    assert len(masks) == len({tuple(deck) for deck in masks.values()}), label
    for limit, (mixed, value, deck) in zip((10, 2), chosen, strict=True):
        if count < 2:
            sa, sb = score(a), score(b)
            assert not mixed and (value, deck) == (min(sa, sb), a if sa <= sb else b), label
        else:
            assert mixed and (value, deck) == min((s, d) for s, d, _ in scores[limit]), label
            if count <= limit:
                assert set(mask for _, _, mask in scores[limit]) == set(range(1, (1 << count) - 1)), label
    return dict(cycles=count, cycle_sizes=list(map(len, cycles)), checked_children=replayed,
                choice_evaluations=evaluations, input=pin(inp), output=pin(out))


def stage0(end):
    started = os.times()
    sampling = read(OUT / "STAGE0_SAMPLING.json")
    previous_cpu = sampling["cpu_s"] if sampling is not None else 0
    payload = dict(toys={}, edges={}, full_size={}, stall_jobs={},
                   bounds_checks="Deck, inverse and visited lookups use at() in the shared crossover.",
                   prior_ledger=pin(ROOT / "results/recombrepair_2078_20261129/STAGE0.json"))

    def record(phase, status="RUNNING", **fields):
        payload.update(fields)
        checkpoint("STAGE0", status=status, phase=phase,
                   cpu_s=round(previous_cpu + sum(os.times()[:4]) - sum(started[:4]), 6), **payload)

    if sampling is not None:
        payload["sampling_receipt"] = pin(OUT / "STAGE0_SAMPLING.json")
    phase = "Frozen builds"
    record(phase)
    try:
        built = build(end, record)
        record(phase, build=built)
        sources = dev_pins()
        first = load(sources["b24-en1"])["case"]
        phase = "Known-key round trip"
        record(phase)
        record(phase, roundtrip=known_key(first, built, end))
        for suite, tests in (("toys", toys()), ("edges", edges(first))):
            for test in tests:
                phase = test[0]
                record(phase)
                payload[suite][phase] = audit(test, end)
                record(phase)
        for tag in ("b24-en1", "b24-en2", "b24-fi1", "b24-fi2"):
            phase = f"Full-size parents {tag}"
            record(phase)
            case = load(sources[tag])["case"]
            decks, jobs = short_stalls(tag, case, built, end, record)
            payload["stall_jobs"][tag] = jobs
            pairs = [(i, j) for i, j in combinations(range(len(decks)), 2) if decks[i] != decks[j]]
            assert len(pairs) >= 5, (tag, pairs)
            for i, j in pairs[:5]:
                phase = f"{tag}-parents-{i}-{j}"
                record(phase)
                payload["full_size"][phase] = audit(full_case(phase, case, decks[i], decks[j]), end)
                record(phase)
        record("Crossover correctness verified", "PASS",
               pairs={suite: len(payload[suite]) for suite in ("toys", "edges", "full_size")},
               checked_children=sum(row["checked_children"] for suite in ("toys", "edges", "full_size")
                                    for row in payload[suite].values()))
    except BaseException as error:
        record(phase, "FAIL", error=repr(error))
        raise


if __name__ == "__main__":
    setup()
    stage0(begin("STAGE0"))

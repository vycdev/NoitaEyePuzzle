"""Independent physical grade and ciphertext-equivalence certificates for step 2061."""

from collections import Counter
import ctypes as ct
from itertools import accumulate, chain

from br2061_build import ROOT, SCORE, verify
from dr2012_model import CELLS, LENGTHS, MIN_CORRECT, N, SPACE, make_key, replay, trace
from sz1996_practice import digest

CPU_FIELDS = ("descent", "votes", "escape", "kicked_descent", "naming")


def literal(glyphs, deck, move, space):
    """Replay the physical glyphs, then optimize the separated read bank by cardinality."""
    forbidden = move.index((space - 1) % N)
    assert forbidden != space
    paths = []
    counts = Counter()
    violations = 0
    for body in glyphs:
        state = deck[:]
        path = []
        age = 0
        for glyph in body:
            pos = state.index(glyph)
            path.append(pos)
            state = state[1:] + state[:1]
            if pos == space:
                violations += len(path) > 1 and path[-2] == space
                age = 0
                state = [state[p] for p in move]
            else:
                age += 1
                violations += age > 20
        paths.append(path)
        counts.update(path)

    older = best = {0: (0, ())}
    for offset in range(2, N - 1):
        site = (space + offset) % N
        next_best = best.copy()
        if site != forbidden:
            for used, (weight, members) in older.items():
                total = weight + counts[site]
                if used < SPACE and total > next_best.get(used + 1, (-1, ()))[0]:
                    next_best[used + 1] = total, (*members, site)
        older, best = best, next_best
    weight, bank = best[SPACE]
    return counts.total() - counts[space] - weight + violations, [*bank, space], paths


def native_score(glyphs, deck, move, space):
    dll = ct.CDLL(str(SCORE))
    integers = ct.POINTER(ct.c_int)
    dll.nd_create.argtypes = [ct.c_int] * 4 + [integers] * 3 + [ct.c_int]
    dll.nd_create.restype = ct.c_void_p
    dll.nd_destroy.argtypes = [ct.c_void_p]
    dll.nd_destroy.restype = None
    dll.nd_score_deck.argtypes = [ct.c_void_p, ct.POINTER(ct.c_uint8), ct.c_int]
    dll.nd_score_deck.restype = ct.c_int
    arrays = [[0, *accumulate(map(len, glyphs))], list(chain.from_iterable(glyphs)), move]
    arrays = [(ct.c_int * len(values))(*values) for values in arrays]
    handle = dll.nd_create(N, SPACE + 1, len(glyphs), 20, *arrays, space)
    try:
        value = dll.nd_score_deck(handle, (ct.c_uint8 * N)(*deck), 0)
        assert value >= 0
        return value
    finally:
        dll.nd_destroy(handle)


def output_lines(job):
    if job["returncode"]:
        raise ValueError((job, (ROOT / job["log"]["path"]).read_text()))
    return (ROOT / verify(job["output"])["path"]).read_text().splitlines()


def grade(spec, job):
    assert job["answer_sha256"] == digest(spec)
    case, move, space, start = (spec[k] for k in ("case", "move", "site", "deck"))
    truth, glyphs, planted = case["key"]["physical"], case["glyphs"], case.get("plain")
    lines = iter(output_lines(job))
    marker, initial, stop, *counters = next(lines).split()
    assert marker == "basin"
    counts = dict(zip(("moves", "swap_evaluations", "rankings", "lookahead_evaluations",
                       "kicks", "accepted_escapes", "strict_escapes"), map(int, counters), strict=True))
    marker, score, depth, capped = next(lines).split()
    assert marker == "final"
    score, depth, capped = int(score), int(depth), bool(int(capped))
    marker, *labels = next(lines).split()
    deck = list(map(int, labels))
    assert marker == "deck" and sorted(deck) == list(range(N))
    assert score <= int(initial)
    assert counts["moves"] or deck == start

    value, bank, paths = literal(glyphs, deck, move, space)
    assert value == score
    physical_legal = all(p in bank for path in paths for p in path)
    assert physical_legal == (depth == CELLS) and (score != 0 or physical_legal)
    if physical_legal:
        unnamed = [[bank.index(p) for p in line] for line in paths]
        assert replay(make_key(deck, 1, bank, move), unnamed, glyphs) == LENGTHS

    selected, previous, witness_count, breakdown = None, -float("inf"), 0, None
    for line in lines:
        marker, *fields = line.split()
        if marker == "cpu":
            breakdown = dict(zip(CPU_FIELDS, map(float, fields), strict=True))
        elif marker == "spaces":
            assert fields == ["1", str(space)]
        elif marker == "search":
            capped |= bool(int(fields[-1]))
        elif marker in ("exact", "coverage"):
            if marker == "exact":
                kind, cells, language_score = next(lines).split()
                assert kind == "witness" and int(cells) == CELLS and float(language_score) > previous
                previous = float(language_score)
                witness_count += 1
            reset, sites, row = [list(map(int, next(lines).split())) for _ in range(3)]
            assert reset == deck and row == move and sites[SPACE] == space
            key = make_key(reset, 1, sites, row)
            plaintext = trace(key, glyphs)
            assert replay(key, plaintext, glyphs) == LENGTHS
            if marker == "exact":
                selected = key, plaintext
        else:
            raise ValueError(f"Unexpected naming output {marker}")
    assert breakdown is not None
    assert sum(breakdown.values()) <= job["cpu_s"] + 0.01
    breakdown["overhead"] = max(0, job["cpu_s"] - sum(breakdown.values()))
    differences = None
    correct = None
    if selected is not None and planted is not None:
        differences = [[b, t] for b, (observed, expected) in enumerate(zip(selected[1], planted, strict=True))
                       for t, (a, p) in enumerate(zip(observed, expected, strict=True)) if a != p]
        correct = CELLS - len(differences)
    if selected is not None:
        # The certificate is the complete selected key and its exact physical and
        # coordinate re-encryption, checked above. No individual substitutions
        # are claimed to be equivalent in isolation.
        certificate = dict(key=selected[0], plain=selected[1], full_replay_sha256=digest(glyphs))
    else:
        certificate = None
    row = dict(arm=spec["arm"], role=spec["role"], errors=spec["errors"], initial_score=int(initial),
               final_score=score, final_depth=depth, stop=stop, capped=capped, cpu_s=job["cpu_s"],
               cpu_split={k: round(v, 6) for k, v in breakdown.items()}, legal_key=physical_legal,
               exact_read=physical_legal and correct is not None and correct >= MIN_CORRECT,
               exact_text=correct == CELLS, correct_chars=correct, certified_differences=differences,
               named_witnesses=witness_count, replayed_bodies=9 if physical_legal else 0,
               certificate_sha256=digest(certificate) if certificate else None, **counts)
    if planted is not None:
        row.update(initial_wrong=sum(a != b for a, b in zip(start, truth, strict=True)),
                   wrong_left=sum(a != b for a, b in zip(deck, truth, strict=True)))
    return row, deck, certificate

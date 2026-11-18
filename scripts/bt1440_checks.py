"""Exhaustive small-span checks and pinned legacy filling-set replays."""
from functools import cache
from itertools import permutations, product
from random import Random
import sys

from bt1440_pins import CHECK, OLD_LIBRARY, WORK, answer_key, past, paths
from bt1440_search import Search, hidden_start
from lr1434_score import Model
from nm1399_run import decrypt, encrypt, legal_row, physical
from sc1409_replay_io import Case, parse, pin, read, write
from ts1437_checks import alternatives
import ts1437_search as legacy

SEED = 144001


@cache
def values(n, readers, unknown_letter):
    return [list(row) for row in permutations(range(n))
            if legal_row(row, n, readers, unknown_letter)]


def toy_case(reference, rng, trial):
    cards = list(range(7))
    a = 3 if trial % 4 else 2
    moves = {0: cards}
    q = rng.sample(cards, len(cards))
    known_names = {} if a == 2 else {slot: q[slot] for slot in range(5)}
    case = Case(7, a, known_names, moves, [], [], reference.lm, reference.source_model)
    banks = [[cards]] + [values(case.n, tuple(case.readers), x) for x in range(1, a)]
    rows = [rng.choice(bank) for bank in banks]
    lengths = [rng.randint(4, 8)] if trial % 4 else [rng.randint(11, 16) for _ in range(3)]
    text = [[rng.randrange(a) for _ in range(length)] for length in lengths]
    if a == 2:
        text[0][0], text[1][0] = 0, 1
    case.ciphertext = encrypt(case.packet(), q, rows, text)
    case.crib = [line[:1]+[None]*(len(line)-1) for line in text]
    names = known_names | {case.readers[line[0]]: body[0]
                           for line, body in zip(text, case.ciphertext, strict=True)}
    free_slots = [slot for slot in cards if slot not in names]
    free_names = [glyph for glyph in cards if glyph not in names.values()]
    keys, represented = {}, set()
    packet = case.packet()
    for assignment in permutations(free_names):
        mapping = names | dict(zip(free_slots, assignment, strict=True))
        candidate_q = [mapping[slot] for slot in cards]
        for candidate_t in product(*banks):
            try:
                candidate = decrypt(packet, candidate_q, candidate_t)
            except KeyError:
                continue
            if any([line[0]] != crib[:1] for line, crib in zip(candidate, case.crib, strict=True)):
                continue
            represented.add(tuple(candidate_t[1]))
            frozen = tuple(map(tuple, candidate))
            keys.setdefault(frozen, dict(q=candidate_q, T=list(candidate_t), plaintext=candidate))
    plant = dict(q=q, T=rows, plaintext=text)
    assert tuple(map(tuple, text)) in keys
    return case, plant, keys, [row for row in banks[1] if tuple(row) not in represented]


def expected_rows(model, keys, base, m, start):
    scores = []
    for text, key in keys.items():
        if text[m][:start] == tuple(base[m][:start]) and all(
            line == tuple(base[i]) for i, line in enumerate(text) if i != m
        ):
            scores.append((model.score(key["plaintext"]), text[m][start:]))
    return sorted(scores, key=lambda row: (-row[0], row[1]))


def toys(deadline):
    rng = Random(SEED)
    example = parse(paths("EN_a", past("FREEZE"))[0])
    outputs = WORK / "outputs"
    checks, probe_count, fixed = [], 0, 0
    wrong_rejection = None
    while len(checks) < 64 or probe_count < 1000 or max(c["legal"] for c in checks) <= 20:
        trial = len(checks)
        if trial >= 160:
            raise RuntimeError("toy generator did not exercise the requested coverage")
        case, plant, keys, wrong_rows = toy_case(example, rng, trial)
        model = Model(case)
        search = Search(case, model)
        # The planted fixed-point controls include deliberately constrained
        # exteriors and are separate from the random release draw.
        m = rng.randrange(len(case.crib))
        start = 1 if len(case.crib) == 1 else rng.randrange(1, len(case.crib[m]))
        base = plant["plaintext"]
        expected = expected_rows(model, keys, base, m, start)
        partial = {}
        for score, tail in expected:
            for d in range(len(tail)):
                partial[tail[:d]] = max(score, partial.get(tail[:d], float("-inf")))
        probes = rng.sample(list(partial), min(36, len(partial)))
        witness, stats, ranked = search.span(plant, m, start, outputs / f"toy_{trial:03}",
                                             deadline, probes=probes)
        actual = [(row["S"], tuple(row["witness"]["plaintext"][m][start:])) for row in ranked]
        assert actual == expected[:20], (trial, actual, expected[:20])
        assert stats["stop"] in ("EXHAUSTED", "TOP20")
        assert stats["proven_best"] and model.score(witness["plaintext"]) == expected[0][0]
        assert len(stats["audit_bounds"]) == len(probes)
        assert all(bound >= partial[prefix]
                   for bound, prefix in zip(stats["audit_bounds"], probes, strict=True))
        probe_count += len(probes)
        checks.append(dict(trial=trial, message=m+1, start=start, legal=len(expected),
                           upper_bound_checks=len(probes), minimum_slack=min(
                               bound-partial[prefix] for bound, prefix in
                               zip(stats["audit_bounds"], probes, strict=True)),
                           stop=stats["stop"], files=[stats["input"], stats["log"],
                                                      *stats["audit_files"]]))
        if trial % 4 == 0 and len(expected) == 1:
            assert witness == plant
            fixed += 1
        if trial % 4 == 0 and wrong_rejection is None:
            wrong_row = next(iter(wrong_rows), None)
            if wrong_row is not None:
                assert legal_row(wrong_row, case.n, case.readers, 1)
                masks = search.masks.copy()
                masks[case.n:2*case.n] = [1 << ((site+1) % case.n) for site in wrong_row]
                _, wrong, wrong_ranked = search.span(plant, m, start, outputs / "toy_wrong",
                                                    deadline, masks=masks)
                assert wrong["stop"] in ("INCONSISTENT_FIXED", "EXHAUSTED") and not wrong_ranked
                wrong_rejection = wrong["stop"]
    assert fixed and wrong_rejection
    write(outputs / "toy_checks.json", dict(status="PASS", seed=SEED,
          queries=checks, unique_partial_states=probe_count, fixed_points=fixed,
          wrong_legal_row=wrong_rejection, top20_truncations=sum(c["legal"] > 20 for c in checks)))


def base_from_input(case, source):
    values = iter(map(int, CHECK(source).read_text().split()))
    n, a, messages, m, start = [next(values) for _ in range(5)]
    assert (n, a, messages) == (case.n, case.a, len(case.crib))
    assert [next(values) for _ in range(a)] == case.readers
    q = [next(values) for _ in range(n)]
    rows = [[next(values) for _ in range(n)] for _ in range(a)]
    text = []
    for cipher in case.ciphertext:
        length = next(values)
        assert length == len(cipher)
        assert [next(values) for _ in range(length)] == cipher
        text.append([next(values) for _ in range(length)])
        for _ in range(length):
            next(values)
    return dict(q=q, T=rows, plaintext=text), m, start


def replay(deadline):
    legacy.LIBRARY = OLD_LIBRARY
    prior = past("FREEZE")
    expected = past("STAGE1")["existence"]
    outputs = WORK / "outputs"
    membership = {}
    for tag, row in expected.items():
        packet, root, seed = paths(tag, prior)
        case = parse(packet)
        known = read(seed)["witness"]
        truth = answer_key(case, tag)["plaintext"]
        model = Model(case)
        root = read(root)
        m = row["message"] - 1
        i = row["start_index"]
        assert hidden_start(case.crib[m]) == i
        assert known["plaintext"][m][:i] == truth[m][:i]
        assert all(body == truth[j] for j, body in enumerate(known["plaintext"]) if j != m)
        old = legacy.Search(case, model, root)
        new = Search(case, model, root)
        tail = truth[m][i:]
        old_key, old_stats = old.span(known, m, i, outputs / f"legacy_member_{tag}",
                                      deadline, forced_tail=tail)
        ref = row["membership_query"]
        assert old_stats["input"]["sha256"] == ref["input"]["sha256"]
        assert old_stats["log"]["sha256"] == ref["log"]["sha256"]
        assert old_stats["best_S"] == ref["best_S"] and old_key["plaintext"] == truth
        new_key, new_stats, ranked = new.span(known, m, i, outputs / f"member_{tag}",
                                             deadline, forced_tail=tail)
        assert len(ranked) == 1 and new_key["plaintext"] == truth
        assert new_stats["input"]["sha256"] == ref["input"]["sha256"]
        assert new_stats["best_S"] == old_stats["best_S"] == model.score(truth)
        membership[tag] = dict(planted_R2=new_stats["best_S"], legacy=old_stats,
                               besttail=new_stats, message=m+1, start=i)

    tag = "cr_fi0"
    packet, root, _ = paths(tag, prior)
    case = parse(packet)
    run = read(CHECK(past("STAGE2")["runs"]["tail_cr_fi0"]["output"]))
    model, root = Model(case), read(root)
    old, new = legacy.Search(case, model, root), Search(case, model, root)
    comparable = {}
    for span in run["spans"]:
        message = span["message"]
        if message not in (2, 3) or message in comparable or not span["whole"]:
            continue
        assert span["stop"] == "EXHAUSTED"
        key, m, i = base_from_input(case, span["input"])
        _, old_stats = old.span(key, m, i, outputs / f"legacy_fi0_m{message}", deadline)
        assert old_stats["input"]["sha256"] == span["input"]["sha256"]
        assert old_stats["log"]["sha256"] == span["log"]["sha256"]
        _, stat, ranked = new.span(key, m, i, outputs / f"parallel_fi0_m{message}", deadline)
        assert old_stats["stop"] == stat["stop"] == "EXHAUSTED"
        assert set(alternatives(old_stats["log"]["path"])) == {
            tuple(row["witness"]["plaintext"][m][i:]) for row in ranked}
        comparable[message] = dict(legacy=old_stats, besttail=stat)
    assert set(comparable) == {2, 3}
    write(outputs / "legacy_checks.json", dict(status="PASS", member=membership,
                                               same_filling_set=comparable))


if __name__ == "__main__":
    action, end = sys.argv[1:]
    {"toy": toys, "legacy": replay}[action](float(end))

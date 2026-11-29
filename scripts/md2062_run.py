"""Run the staged whole-message descent tests on synthetic Separator sheets."""

from collections import Counter
from itertools import combinations, pairwise
from random import Random
import subprocess
from resource import RUSAGE_CHILDREN, getrusage

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, write
from md2062_archive import ARCHIVED_JOB, BUILD, LOCAL, NEAR, OUT, WORK, build_move, rebuild
from md2062_model import Native, cpu, descend, distance, left, literal, load_native, support, swap

environment(WORK / "tmp")

from dr2012_model import CELLS, LENGTHS, N, SPACE, make_key, replay, trace
from sz1996_practice import digest

SEED = "step-2062/2026-11-29/md2062-v1"
START = read(OUT / "START.json")
HARD_END = START["start_awake"] + START["hard_awake_s"]
END = HARD_END - 120


def rng(*label):
    return Random(SEED + "/" + "/".join(map(str, label)))


def check():
    if awake() >= END:
        raise TimeoutError("Measured awake deadline for experiments")


def checkpoint(label, **fields):
    row = dict(utc=utc(), awake_s=round(awake() - START["start_awake"], 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row["awake_s"], fields.get("status", ""), flush=True)
    return row


def start_stage(label):
    check()
    checkpoint(f"{label}_START", status="RUNNING", soft_deadline_awake=END, hard_deadline_awake=HARD_END)


def models():
    directory = LOCAL / "results/deckerr_2055_20261129/generated"
    return [directory / name for name in ("en.lm", "fi.lm")]


def wire(glyphs, deck, move, space, seed, budget, limit=0):
    assert list(map(len, glyphs)) == LENGTHS and sorted(deck) == sorted(move) == list(range(N))
    rows = [[2, 1, seed, budget, END], deck, *([len(row), *row] for row in glyphs),
            [space, 0], move, ["A", limit]]
    return "\n".join(" ".join(map(str, row)) for row in rows) + "\n"


def native_reader(binary, packet, stem):
    check()
    input_ = stem.with_suffix(".in")
    output = stem.with_suffix(".out")
    error = stem.with_suffix(".log")
    input_.write_text(packet)
    with input_.open("r") as inp, output.open("w") as out, error.open("w") as log:
        subprocess.run([str(binary), *map(str, models())], cwd=ROOT, stdin=inp,
                       stdout=out, stderr=log, check=True, timeout=END - awake())
    return dict(input=pin(input_), output=pin(output), log=pin(error))


def named(output, glyphs, deck, move, space):
    lines = (ROOT / output["path"]).read_text().splitlines()
    candidates = []
    for i, line in enumerate(lines):
        if not line.startswith("exact "):
            continue
        witness, cells, rank = lines[i + 1].split()
        assert witness == "witness" and int(cells) == CELLS
        reset, sites, pull = [list(map(int, row.split())) for row in lines[i + 2:i + 5]]
        assert reset == deck and pull == move and sites[SPACE] == space
        key = make_key(deck, 1, sites, move)
        plain = trace(key, glyphs)
        assert replay(key, plain, glyphs) == LENGTHS
        candidates.append((float(rank), key, plain))
    assert all(a[0] < b[0] for a, b in pairwise(candidates))
    return candidates[-1][1:] if candidates else None


def archive_repair(builds):
    path = LOCAL / NEAR / "generated/stage2"
    archive = read(path / f"evaluator/{ARCHIVED_JOB}.json")
    spec, final_deck = archive["spec"], archive["final_deck"]
    assert digest(spec) == builds["archived_answer_sha256"]
    glyphs = spec["case"]["glyphs"]
    planted = spec["case"]["key"]
    move, space = planted["row"], planted["sites"][SPACE]
    wrong = spec["deck"]
    assert sum(a != b for a, b in zip(planted["physical"], wrong, strict=True)) == spec["errors"] == 16
    packet = wire(glyphs, wrong, move, space, spec["reader_seed"], 600, spec["limit"])
    old_packet = (path / f"solver/{ARCHIVED_JOB}.in").read_text()
    fresh, archived = packet.splitlines(), old_packet.splitlines()
    assert fresh[0].split()[:-1] == archived[0].split()[:-1] and fresh[1:] == archived[1:]
    before = getrusage(RUSAGE_CHILDREN)
    result = native_reader(BUILD / "near/nd2059-v1", packet, WORK / "archive-repair")
    after = getrusage(RUSAGE_CHILDREN)
    archive_lines = (path / f"solver/{ARCHIVED_JOB}.out").read_text().splitlines()
    lines = (ROOT / result["output"]["path"]).read_text().splitlines()
    stable = lambda rows: [line for line in rows if line.startswith(("phase ", "swap ", "final ", "deck "))]
    assert stable(lines) == stable(archive_lines)
    assert "final 0 1027 0" in lines and next(row for row in lines if row.startswith("deck ")) == (
        "deck " + " ".join(map(str, final_deck)))
    assert literal(glyphs, final_deck, move, space)[0] == 0
    key, plain = named(result["output"], glyphs, final_deck, move, space)
    assert replay(key, plain, glyphs) == LENGTHS
    correct = sum(a == b for row, wanted in zip(plain, spec["case"]["plain"], strict=True)
                  for a, b in zip(row, wanted, strict=True))
    return spec["case"], dict(archive=ARCHIVED_JOB, wrong_cards=16, final_score=0, replayed_bodies=9,
                              correct_chars=correct, swaps=sum(line.startswith("swap ") for line in lines),
                              cpu_s=round(after.ru_utime + after.ru_stime -
                                          before.ru_utime - before.ru_stime, 6), **result)


def score_witness(glyphs, deck, move, space, readers, word):
    """Retain the exact failing case and enumerate the score's price bracket."""
    brute, bank, paths = literal(glyphs, deck, move, space, readers, word, brute=True)
    dynamic = literal(glyphs, deck, move, space, readers, word)[0]
    n = len(deck)
    counts = Counter(p for line in paths for p in line)
    slots = [(space + offset) % n for offset in range(2, n - 1)]
    cut = move.index((space - 1) % n)
    slots = [p for p in slots if p != cut]
    exact_weights = [
        max(sum(counts[p] for p in members) for members in combinations(slots, size)
            if all((p + 1) % n not in members for p in members))
        for size in range(readers)
    ]
    lower_bound = -max(counts.values()) - 1
    values = [weight - lower_bound * size for size, weight in enumerate(exact_weights)]
    relaxed_size = max(range(readers), key=lambda size: (values[size], size))
    relaxed_weight = values[relaxed_size] + lower_bound * (readers - 1)
    grammar = brute - sum(map(len, glyphs)) + counts[space] + exact_weights[-1]
    return dict(glyphs=glyphs, deck=deck, edited_move=move, space=space, readers=readers, word=word,
                brute=brute, fixed_cardinality_dp=dynamic, bank=bank, forbidden_slot=cut,
                read_counts=[counts[p] for p in range(n)], grammar_penalty=grammar,
                exact_weights_by_ordinary_reader_count=exact_weights, native_price_floor=lower_bound,
                optimal_ordinary_readers_at_floor=relaxed_size, relaxed_bank_weight=relaxed_weight,
                native_score_explained=sum(map(len, glyphs)) - counts[space] - relaxed_weight + grammar)


def audit_toys(dll):
    r = rng("toy-audit")
    paths, comparisons, invalid, ties, steps = 0, 0, 0, 0, 0
    for n in (9, 11, 13):
        for ix in range(8):
            check()
            glyphs = [[r.randrange(n) for _ in range(r.randrange(12, 25))] for _ in range(3)]
            deck, move, space = r.sample(range(n), n), r.sample(range(n), n), r.randrange(n)
            readers, word = (n - 1) // 2, 5
            joint = ix % 2 == 0
            pairs = list(combinations(range(n), 2))
            with Native(dll, glyphs, n, space, readers, word) as native:
                first_deck, first_move = deck, move
                observed = descend(native, deck, move, joint, cpu() + 30, END)
                exact = lambda d, m: literal(glyphs, d, m, space, readers, word, brute=True)[0]
                value = exact(deck, move)
                assert value == observed["initial_score"]
                expected = []
                while value != 0:
                    by_left = [[b if v == a else a if v == b else v for v in move] for a, b in pairs]
                    by_right = [swap(move, a, b) for a, b in pairs]
                    assert set(map(tuple, by_left)) == set(map(tuple, by_right))
                    all_moves = [(deck, candidate) for candidate in by_left]
                    if joint:
                        all_moves.extend((swap(deck, a, b), move) for a, b in pairs)
                    scores = [exact(d, m) for d, m in all_moves]
                    observed_scores = native.sweep(deck, move, joint, cpu() + 30, END)
                    if len(observed_scores) != len(scores):
                        raise TimeoutError("Correctness sweep expired")
                    comparisons += len(scores)
                    for index, (actual, expected_score) in enumerate(zip(observed_scores, scores, strict=True)):
                        if actual == expected_score:
                            continue
                        edited_deck, edited_move = all_moves[index]
                        witness = score_witness(glyphs, edited_deck, edited_move, space, readers, word)
                        assert witness["brute"] == expected_score
                        assert witness["fixed_cardinality_dp"] == expected_score
                        return dict(status="FAIL", completed_paths=paths, comparisons=comparisons,
                                    invalid=invalid, tied_steps=ties, accepted_steps=steps,
                                    mismatch=dict(cards=n, toy=ix, already_accepted=len(expected),
                                                  joint=joint, baseline_score=value, baseline_move=move,
                                                  edit=("move" if index < len(pairs) else "deck"),
                                                  index=index, pair=pairs[index % len(pairs)],
                                                  native_sweep=actual, native_cold=native.score(edited_deck, edited_move),
                                                  **witness))

                    invalid += scores.count(-1)
                    improving = [(s, sum(slot != src for slot, src in enumerate(m)), i)
                                 for i, (s, (_, m)) in enumerate(zip(scores, all_moves, strict=True))
                                 if s >= 0 and (value < 0 or s < value)]
                    if not improving:
                        assert observed["stop"] == "local-minimum"
                        break
                    value, moved, index = min(improving)
                    ties += sum(score == value for score, _, _ in improving) > 1
                    deck, move = all_moves[index]
                    expected.append((index, value, moved))
                assert observed["deck"] == deck and observed["move"] == move and observed["final_score"] == value
                assert [(row["index"], row["score"], row["support"]) for row in observed["path"]] == expected
                assert distance(first_move, move) <= len(expected) and distance(first_deck, deck) <= len(expected)
                paths += 1
                steps += len(expected)
    assert paths == 24 and steps > 0 and ties > 0 and invalid > 0
    return dict(status="PASS", completed_paths=paths, comparisons=comparisons,
                invalid=invalid, tied_steps=ties, accepted_steps=steps)


def stage0():
    start_stage("STAGE0")
    builds = rebuild(END)
    binary = build_move(END)
    case, repair = archive_repair(builds)
    dll = load_native(binary)
    r = rng("edited-move-audit")
    keyed = case["key"]
    glyphs, deck, move, space = case["glyphs"], keyed["physical"], keyed["row"], keyed["sites"][SPACE]
    pairs = list(combinations(range(N), 2))
    # Include every transposition that makes the separator itself forbidden, and 240 independent edits.
    special = [left(move, a, b) for a, b in pairs if left(move, a, b)[space] == (space - 1) % N]
    edited = [left(move, *pair) if i % 2 == 0 else swap(move, *pair)
              for i, pair in enumerate(r.sample(pairs, 240))]
    edited = list({tuple(m): m for m in [*special, *edited]}.values())
    with Native(dll, glyphs, N, space) as native:
        assert native.score(deck, move) == literal(glyphs, deck, move, space)[0] == 0
        scores = []
        for trial in edited:
            check()
            assert distance(move, trial) == 1
            value = native.score(deck, trial)
            assert value == literal(glyphs, deck, trial, space)[0]
            scores.append(value)
    assert len(edited) >= 200 and scores.count(-1) > 0
    toy_result = audit_toys(dll)
    passed = toy_result["status"] == "PASS"
    checkpoint("STAGE0", status="PASS" if passed else "CORRECTNESS_FAIL", builds=builds,
               repair=repair, native_build=pin(binary), full_size_edits=len(edited),
               invalid_edits=scores.count(-1), scores_sha256=digest(scores), toys=toy_result,
               opened_stages=[0], eligible_for_L3=passed)
    return passed


if __name__ == "__main__":
    raise SystemExit(0 if stage0() else 1)

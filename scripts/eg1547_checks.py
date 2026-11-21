"""Known-key replay and move-row controls for the Noita practice gate."""
from dataclasses import replace
from pathlib import Path
from random import Random
import sys

import numpy as np
from pysat.solvers import Cadical300

from ag1539_grade import complete_lines
from cl1466_checks import toy_root
from cl1466_engine import load_case
from cs1464_engine import legal_rows
import ct1544_worker as tied
from ds1484_packets import decrypt, legal_row, replay
from kn25_1493_checks import assumptions, check_key
import kn25_1493_eager as eager
from nm1399_run import physical
from sc1409_replay_io import read, text_hash, verify, write
from sc1409_replay_sat import FALSE
from sc1409_sat import SEED


def archived_replay(packet, pool, tie_map):
    case = load_case(verify(packet)["path"])
    first = next(complete_lines(Path(verify(pool)["path"])))
    key = first["witness"]
    groups = read(verify(tie_map)["path"])["nonsingleton_classes"]
    assert tied.matches(key["plaintext"], groups)
    assert first["text_sha256"] == text_hash(key["plaintext"])
    assert len(replay(case.packet(), key)) == 1027
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    return dict(status="PASS", case="FI0", packet=packet, archive_pool=pool, tie_map=tie_map,
                first_text_sha256=first["text_sha256"], characters=1027, exact_messages=9,
                legal_key=True, ties_match=True)


def ambiguity(case, key, groups):
    plain = key["plaintext"]
    unused = sorted(set(range(1, case.a)) - {letter for row in plain for letter in row})
    moves = key["T"].copy()
    for letter in unused:
        moves[letter] = next(row for row in legal_rows(case.n)
                             if row != moves[letter] and legal_row(row, letter, case.readers, case.n))
    alternate = dict(key, T=moves)
    assert tied.matches(plain, groups) and replay(case.packet(), alternate) == replay(case.packet(), key)
    physical(case.packet(), alternate, plain, case.names, case.moves)
    # Each choice is independent since this fixed text visits none of the changed move rows.
    return dict(unused_row_count=len(unused), keys_at_least=2 ** len(unused), exact_messages=9,
                alternative_rows_commitment=text_hash([moves[letter] for letter in unused]))


def finite_wrong_row(case, key, groups, crib, cipher):
    """Test the whole legal bank against the openings with every other row fixed."""
    n = case.n
    bank = np.asarray(list(legal_rows(n)), dtype=np.uint8)
    pull = (bank + 1) % n
    planted = (np.asarray(key["T"], dtype=np.uint8) + 1) % n
    reset = np.asarray(key["q"], dtype=np.uint8)
    used = {letter for body in key["plaintext"] for letter in body} - {0}
    tested, kept, rejected = 0, 0, None
    for letter in sorted(used):
        valid = (pull[:, case.readers] != case.readers[letter]).all(axis=1)
        indices = np.flatnonzero(valid & (pull != planted[letter]).any(axis=1))
        tested += len(indices)
        first = int(indices[0]) if len(indices) else None
        for body, glyphs in zip(crib, cipher, strict=True):
            if not len(indices):
                break
            if letter not in body[:-1]:
                continue
            onset = body.index(letter)
            deck = reset
            for x in body[:onset]:
                deck = deck[planted[x]]
            decks = deck[pull[indices]]
            for x, glyph in zip(body[onset + 1:], glyphs[onset + 1:], strict=True):
                keep = decks[:, case.readers[x]] == glyph
                indices, decks = indices[keep], decks[keep]
                if not len(indices):
                    break
                decks = np.take_along_axis(decks, pull[indices], axis=1) if x == letter else decks[:, planted[x]]
        kept += len(indices)
        for index in indices:
            moves = key["T"].copy()
            moves[letter] = bank[index].tolist()
            plain = decrypt(case.ciphertext, key["q"], moves, case.readers, case.crib)
            if plain is None or not tied.matches(plain, groups):
                assert decrypt(cipher, key["q"], moves, case.readers, crib) == crib
                return "finite_bank", int(index), letter, moves, plain is not None, True, None
        if rejected is None and first is not None and first not in indices:
            rejected = first, letter
    assert rejected is not None, "No legal rejecting row with other rows and the reset fixed"
    index, letter = rejected
    moves = key["T"].copy()
    moves[letter] = bank[index].tolist()
    assert legal_row(moves[letter], letter, case.readers, n)
    assert decrypt(cipher, key["q"], moves, case.readers, crib) is None
    return "finite_bank_opening_conflict", index, letter, moves, False, False, dict(
        legal_alternatives_tested=tested, alternatives_preserving_opening=kept, used_mutable_rows=len(used))


def wrong_candidate(case, key, groups, seed):
    sizes = [row.index(None) for row in case.crib]
    crib = [row[:n] for row, n in zip(case.crib, sizes, strict=True)]
    cipher = [row[:n] for row, n in zip(case.ciphertext, sizes, strict=True)]
    rng = Random(seed)
    for attempt in range(6000):
        letter = 1 + attempt % (case.a - 1)
        row = list(range(case.n))
        a, b, c, d = rng.sample(row, 4)
        if attempt % 2:
            c = b
        row[a], row[b] = row[b], row[a]
        row[c], row[d] = row[d], row[c]
        if row == key["T"][letter] or not legal_row(row, letter, case.readers, case.n):
            continue
        moves = key["T"].copy()
        moves[letter] = row
        if decrypt(cipher, key["q"], moves, case.readers, crib) != crib:
            continue
        plain = decrypt(case.ciphertext, key["q"], moves, case.readers, case.crib)
        if plain is None or not tied.matches(plain, groups):
            return "seeded_sample", attempt, letter, moves, plain is not None, True, None
    # A row for a letter absent from all supplied prefixes cannot change a prefix.
    supplied = {letter for body in crib for letter in body}
    used = {letter for body in key["plaintext"] for letter in body}
    for letter in sorted(used - supplied - {0}):
        for index, row in enumerate(legal_rows(case.n)):
            if row == key["T"][letter] or not legal_row(row, letter, case.readers, case.n):
                continue
            moves = key["T"].copy()
            moves[letter] = row
            plain = decrypt(case.ciphertext, key["q"], moves, case.readers, case.crib)
            if plain is None or not tied.matches(plain, groups):
                assert decrypt(cipher, key["q"], moves, case.readers, crib) == crib
                return "finite_bank_absent_from_prefix", index, letter, moves, plain is not None, True, None
    return finite_wrong_row(case, key, groups, crib, cipher)


def check(packet, root, answer, tie_map, seed):
    case, key = load_case(packet), read(answer)
    groups = read(tie_map)["nonsingleton_classes"]
    assert tied.matches(key["plaintext"], groups)
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    assert len(replay(case.packet(), key)) == 1027
    build = tied.tied_builder(eager.build, groups)
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, case, read(root), tied.ARM)
        check_key(model, solver, key, "eager")
        clauses = model.formula.family_counts()["copy_ties"]
        assert clauses["clauses"] > 0
        counts = model.formula.counts()
    method, trial, letter, moves, untied_replay, preserves, census = wrong_candidate(case, key, groups, int(seed))
    fixed = replace(case, names=dict(enumerate(key["q"])),
                    moves={i: row for i, row in enumerate(key["T"]) if i != letter})
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, fixed, toy_root(fixed), tied.ARM)
        check_key(model, solver, key, "eager")
        given = assumptions(model, dict(q=key["q"], T=moves))
        assert not preserves or FALSE not in given
        assert not solver.solve(assumptions=given)
    return dict(planted_key="SAT", legal_wrong_row="UNSAT", wrong_row_preserves_360=preserves,
                attempt=trial, wrong_row_method=method, wrong_row_letter=letter, wrong_row_survives_untied=untied_replay,
                wrong_row_has_impossible_root_literal=FALSE in given, finite_row_audit=census,
                exact_messages=9, exact_characters=1027, initial_cnf=counts, tie_clauses=clauses,
                key_ambiguity=ambiguity(case, key, groups))


if __name__ == "__main__":
    output, *args = sys.argv[1:]
    write(output, check(*args))

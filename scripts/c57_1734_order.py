"""Rank alternatives by supplied-segment consistency with flexible reset names."""
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

from c57_1732_audit import archive
from c57_1732_menu import generate, roots, widths
from c57_1734_run import ROWS
from ft1578_runtime import pin, read, write
from l57_1729_coverage import visited_ranking
import sp1710_run as history
import wt1694_solver as original


def reset_scores(data, root, guess, letter, alternatives):
    """Score supplied reads jointly, then test physical continuation into hidden letters."""
    n, a, readers = (data[name] for name in ("n", "a", "sites"))
    pulls = (np.asarray(guess["T"]) + 1) % n
    varied = (np.asarray(alternatives) + 1) % n
    index = np.arange(len(varied))
    counts = np.zeros((len(varied), n, n), dtype=np.int16)
    identity = np.arange(n)
    boundaries = []
    for known, cipher in zip(data["crib"], data["ciphertext"], strict=True):
        base = np.broadcast_to(identity, varied.shape)
        fixed = identity
        for at, (x, glyph) in enumerate(zip(known, cipher, strict=True)):
            if x is None:
                break
            reset_slots = base[:, fixed[readers[x]]]
            counts[index, reset_slots, glyph] += 1
            if x == letter:
                base = base[index[:, None], fixed[varied]]
                fixed = identity
            else:
                fixed = fixed[pulls[x]]
        if known[at] is None:
            boundaries.append((base[:, fixed], cipher[at:]))
    masks = np.asarray(root["root_domains"][a*n:(a+1)*n], dtype=np.uint64)
    allowed = ((masks[:, None] >> identity.astype(np.uint64)) & 1).astype(bool)
    counts[:, ~allowed] = -2048
    scores = np.empty(len(alternatives), dtype=np.intp)
    resets = np.empty((len(alternatives), n), dtype=np.intp)
    proposed = np.asarray(guess["q"])
    chosen_root_legal = allowed[identity, proposed].all()
    for k, weights in enumerate(counts):
        i, j = linear_sum_assignment(weights, maximize=True)
        assert (weights[i, j] >= 0).all(), "No root-compatible reset permutation"
        scores[k] = weights[i, j].sum()
        reset = proposed if chosen_root_legal and weights[identity, proposed].sum() == scores[k] else j
        resets[k] = reset
    from ss1686_moves import prefix_hits

    changed = list(guess["T"])
    changed[letter] = list(alternatives[0])
    assert prefix_hits(data, dict(T=changed, q=resets[0].tolist())) == scores[0]
    lookup = np.full(n, -1, dtype=np.intp)
    lookup[readers] = np.arange(a)
    pushes = np.argsort(pulls, axis=1)
    varied_pushes = np.argsort(varied, axis=1)
    hidden = np.zeros(len(alternatives), dtype=np.intp)
    for mapping, suffix in boundaries:
        positions = np.argsort(resets[index[:, None], mapping], axis=1)
        active = np.ones(len(alternatives), dtype=bool)
        for glyph in suffix:
            letter_at_reader = lookup[positions[:, glyph]]
            active &= letter_at_reader >= 0
            if not active.any():
                break
            hidden += active
            chosen = active & (letter_at_reader == letter)
            other = active & ~chosen
            positions[chosen] = np.take_along_axis(varied_pushes[chosen], positions[chosen], axis=1)
            positions[other] = np.take_along_axis(
                pushes[letter_at_reader[other]], positions[other], axis=1)
    # Spot-check the first candidate against physical list-deck replay.
    plain_readers = {site: x for x, site in enumerate(readers)}
    suffix_count, reset = 0, resets[0].tolist()
    for known, cipher in zip(data["crib"], data["ciphertext"], strict=True):
        deck = reset[:]
        for x, glyph in zip(known, cipher, strict=True):
            if x is None:
                x = plain_readers.get(deck.index(glyph))
                if x is None:
                    break
                suffix_count += 1
            deck = [deck[(old + 1) % n] for old in changed[x]]
    assert suffix_count == hidden[0]
    return list(zip(scores.tolist(), hidden.tolist(), strict=True))


def ordered(data, root, guess, broad):
    """Reserve four early choices for rows with independent reset support."""
    widths_for_row = widths(data)
    menus, scored = [], []
    for x, (old, new) in enumerate(zip(guess["rankings"], broad, strict=True)):
        if len(old) < 8:
            menus.append(old)
            scored.append(None)
            continue
        candidates = list(dict.fromkeys(map(tuple, (*old, *new))))
        masks = roots(data, root, x).tolist()
        eligible = [row for row in candidates if all(
            mask & (1 << site) for mask, site in zip(masks, row, strict=True))]
        scores = reset_scores(data, root, guess, x, eligible)
        score_by_row = dict(zip(eligible, scores, strict=True))
        old_head = set(map(tuple, old[:8]))
        best_old = max((score_by_row.get(row, (-1, -1)) for row in old_head), default=(-1, -1))
        rare = widths_for_row[x] == 1024
        extras = [i for i, (row, score) in enumerate(zip(eligible, scores, strict=True))
                  if row not in old_head and (score > best_old or (rare and score == best_old))]
        extras.sort(key=lambda i: (-scores[i][0], -scores[i][1], i))
        promoted = []
        for incumbent, idx in zip(old[:4], extras[:4]):
            promoted.extend((tuple(incumbent), eligible[idx]))
        revised = list(dict.fromkeys([*promoted, *map(tuple, old)]))[:len(old)]
        assert len(revised) == len(old) and revised[0] == tuple(old[0])
        menus.append([list(row) for row in revised])
        scored.append(dict(scores=score_by_row, candidates=candidates, best_old=best_old,
                           promoted=len(promoted)//2))
    return menus, scored


def revise(rule_path, packet_path, root_path, selection_path, new_proposal, new_first, receipt):
    paths = tuple(map(Path, (rule_path, packet_path, root_path, selection_path, new_proposal, new_first, receipt)))
    rule, data, root, selected = map(read, paths[:4])
    if rule["variant"] != "reset-suffix-interleave":
        raise ValueError(rule["variant"])
    guess, first, soft, _ = archive(selected)
    assert first["rankings"] == guess["rankings"]
    original.BINARY = history.ASSETS / "rank.dylib"
    adopted = visited_ranking(data, root, selected, guess, original.NativeRanking().rank)
    with np.load(soft, allow_pickle=False) as archive_file:
        broad = generate(data, root, guess, archive_file["moves"], ROWS, adopted, widths(data))
    updated, scored = ordered(data, root, guess, broad)
    write(paths[4], guess | dict(rankings=updated))
    write(paths[5], first | dict(rankings=updated))
    write(paths[6], dict(proposal=pin(paths[4]), first=pin(paths[5]),
                         row_count=sum(map(len, updated)),
                         changed_rows=[dict(letter=x, inserted=row["promoted"])
                                       for x, row in enumerate(scored) if row and row["promoted"]]))


def calibrate(label, destination):
    from c57_1732_audit import truth_for
    from c57_1734_oracle import case_data
    import l57_1729_run as ladder

    intake, tag, case, paths, selected = case_data(label)
    data, root = map(read, paths)
    guess, _, _, _ = archive(selected)
    broad = read(ladder.output(f"{label}.v5-oracle.base.proposal"))["rankings"]
    result, scored = ordered(data, root, guess, broad)
    truth, _ = truth_for(label, data, intake, tag, case)
    used = {x for body in truth["plaintext"] for x in body[:-1]}
    rows = []
    for x in sorted(used):
        target = truth["T"][x]
        if target in guess["rankings"][x][:8]:
            continue
        info = scored[x]
        row = dict(letter=x, prefix_score=None, hidden_run_score=None, best_v3_head_score=None,
                   score_rank_in_pool=None,
                   old_rank=guess["rankings"][x].index(target)+1 if target in guess["rankings"][x] else None,
                   new_rank=result[x].index(target)+1 if target in result[x] else None)
        if info and tuple(target) in info["scores"]:
            score = info["scores"][tuple(target)]
            candidates = [row for row in info["candidates"] if row in info["scores"]]
            before = candidates.index(tuple(target))
            row.update(prefix_score=score[0], hidden_run_score=score[1],
                       best_v3_head_score=info["best_old"], score_rank_in_pool=(
                1 + sum(v > score for v in info["scores"].values()) +
                sum(info["scores"][r] == score for r in candidates[:before])))
        rows.append(row)
    write(Path(destination), dict(case=label, rows=rows, old_used_head=sum(
        truth["T"][x] in guess["rankings"][x][:8] for x in used), new_used_head=sum(
        truth["T"][x] in result[x][:8] for x in used), used=len(used)))

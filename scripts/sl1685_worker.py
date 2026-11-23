"""Allowlisted workers for the synthetic 29-card ladder."""

import ctypes
from pathlib import Path
import sys
from unittest.mock import patch

from fm1577_common import ROOT, awake, read, write
from sm1645_prefix import restrict_worker

WORK = ROOT / "generated/smoothladder29_1685"


def rank_archive(crop, archived, answer, stop):
    """Replay to the recorded winning pass, then order feasible rows as projection does."""
    import numpy as np
    import sf1683_proposal as solver
    from sf1683_run import score_proposal

    selected = archived["selection"]
    winning_pass = selected["restart"] * (solver.ITERATIONS // 3) + selected["iteration"] + 1
    step, project = solver.smooth_step, solver.project
    calls, captured = 0, []

    def until_winner(*args):
        nonlocal calls
        calls += 1
        return step(*args) if calls <= winning_pass else None

    def capture(rows, names, packet, move_mask, name_mask):
        captured.extend((rows, move_mask))
        return project(rows, names, packet, move_mask, name_mask)

    with patch.multiple(solver, smooth_step=until_winner, project=capture):
        key, counts = solver.smooth(crop, stop - 5)
    assert key == archived["key"] and counts["selection"] == selected
    assert solver.match_counts(crop, key) == archived["matches"]

    rows, masks = captured
    used = {letter for body in answer["plaintext"] for letter in body[:-1]}
    missed = sorted(used.intersection(score_proposal(crop, key, answer)["errors_by_letter_index"]))
    results = []
    assert len(missed) == 7
    for letter in missed:
        weight = np.log(np.maximum(rows[letter], 1e-250))
        mask = masks[letter]
        diagonal, allowed_diagonal = weight.diagonal(), mask.diagonal()
        target = np.array(answer["T"][letter])
        support = np.flatnonzero(target != np.arange(crop["n"]))
        assert mask[np.arange(crop["n"]), target].all()
        target_score = (weight[support, target[support]] - diagonal[support]).sum()
        earlier_greater = int(allowed_diagonal.all() and 0 > target_score)
        earlier_equal = int(bool(len(support)) and allowed_diagonal.all() and 0 == target_score)
        feasible = int(allowed_diagonal.all())
        tied = int(allowed_diagonal.all() and 0 == target_score)
        for sites, images in solver.w4_menu(crop["n"]):
            scores = (weight[sites[:, None, :], images] - diagonal[sites][:, None, :]).sum(axis=2)
            allowed = mask[sites[:, None, :], images].all(axis=2)
            allowed &= ((~allowed_diagonal[sites]).sum(axis=1) == (~allowed_diagonal).sum())[:, None]
            higher = allowed & (scores > target_score)
            equal = allowed & (scores == target_score)
            feasible += int(allowed.sum())
            earlier_greater += int(higher.sum())
            tied += int(equal.sum())
            if sites.shape[1] < len(support):
                earlier_equal += int(equal.sum())
            if sites.shape[1] == len(support):
                where = np.flatnonzero((sites == support).all(axis=1))
                assert len(where) == 1
                i = where[0]
                j, = np.flatnonzero((images[i] == target[support]).all(axis=1))
                assert equal[i, j]
                earlier_equal += int(equal[:i].sum() + equal[i, :j].sum())
        results.append(dict(letter_index=letter, rank=1 + earlier_greater + earlier_equal,
                            better=earlier_greater, tied=tied, legal_rows=feasible,
                            planted_log_weight_relative_to_identity=float(target_score)))
    return dict(status="PASS", selected=selected, archive_key_and_loss_match=True, rows=results)


def main():
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    mode, output, deadline, *args = sys.argv[1:]
    output, stop = Path(output), float(deadline)
    paths = [output, output.with_suffix(".json.tmp")]
    if mode == "rank":
        paths.extend(map(Path, args))
        restrict_worker(paths)
        crop, archive, opened = map(read, args)
        write(output, rank_archive(crop, archive, opened["certificate"], stop))
    elif mode == "pool":
        import sr1652_pool as pool

        request = Path(args[0])
        pool.WORK = WORK
        paths.extend([request, output.with_suffix(".hits"), output.with_suffix(".counts"),
                      *(WORK / "tmp" / name for name in ("sweep.dylib", "replay.dylib")),
                      *(pool.HIST / f"model_{lang}.ngram.gz" for lang in ("en", "fi"))])
        restrict_worker(paths)
        pool.run(request, output, stop)
    else:
        # Preserve the exact 1683 proposal, random control, finish and tiny check paths.
        from sf1683_worker import main as frozen_worker
        frozen_worker()


if __name__ == "__main__":
    main()

"""Controls and proposal adapters for the 83-card practice run."""
from pathlib import Path
import sys

from ft1578_runtime import read, write


def margins(proposal, key):
    import numpy as np
    from ch1704_inputs import MARGIN_SCALE

    with np.load(proposal.with_suffix(".npz"), allow_pickle=False) as data:
        weights = np.log(np.maximum(data["moves"], 1e-250))
    slots = np.arange(weights.shape[1])
    return [round(max(0, float(np.sum(log[slots, ranks[0]] - log[slots, ranks[1]]))) * MARGIN_SCALE)
            if len(ranks) > 1 else 0
            for log, ranks in zip(weights, key["rankings"], strict=True)]


def controls(output, *paths):
    from itertools import islice, permutations

    from ch1704_inputs import audit_domains
    from ds1484_packets import legal_row
    from nj1606_common import replay
    from rr1702_solver import pull_rows, restrict_root, used_rows
    from wt1694_solver import stock

    known = {}
    negative = None
    for packet, root, answer in zip(*[iter(paths)] * 3, strict=True):
        case, truth = stock.load_case(packet), read(answer)
        data = read(root)
        known[packet.name] = dict(physical=replay(read(packet), truth, "L1249"),
                                  root_masks=audit_domains(case, data, truth))
        if negative is not None:
            continue
        for letter in used_rows(case):
            slots = [x for x in range(case.n) if x != case.readers[letter]]
            for i, j, k in islice(permutations(slots, 3), 64):
                row = list(range(case.n))
                row[i], row[j], row[k] = j, k, i
                if row == truth["T"][letter] or not legal_row(row, letter, case.readers, case.n):
                    continue
                replacement = truth["T"].copy()
                replacement[letter] = row
                fixed = pull_rows(case, replacement)
                result, proof = restrict_root(case, data, fixed, frozenset())
                if result is None:
                    negative = dict(status="UNSAT", letter=letter, cycle=[i, j, k], reason=proof,
                                    packet=packet.name, names_free=True, all_move_rows_fixed=True)
                    break
            if negative is not None:
                break
    assert negative is not None
    write(output, dict(status="PASS", known=known, corrupted_row=negative))


def proposal(packet, root, schedule, output, index):
    """Use the same 83-card reader adapter as the original smoother."""
    import ast
    import math
    from unittest.mock import patch

    import numpy as np
    from scipy.optimize import linear_sum_assignment

    from ft1578_runtime import ROOT
    import ms1705_moves
    import ms1705_worker

    archived = ms1705_moves.archived
    original_scope = ms1705_moves.archived_scope

    def floor_scope(case):
        if (case.n, case.a) != (83, 27):
            return original_scope(case)
        scope = dict(np=np, math=math, linear_sum_assignment=linear_sum_assignment,
                     model_banks=lambda n, a: case.readers)
        archived.archived_functions("rx1254_soft.py", {"sinkhorn", "evidence"}, scope)
        archived.archived_functions("nh1266_soft.py",
                                    {"hard", "anchors", "bootstrap", "joint_step"}, scope)
        initializer = ROOT / "scripts/rx1254_soft.py"
        node = next(node for node in ast.parse(initializer.read_text()).body
                    if isinstance(node, ast.FunctionDef) and node.name == "initialise")
        source = ast.unparse(node)
        old = "list(range(0, 81, 3)) if (n, a) == (83, 27) else [n * i // a for i in range(a)]"
        assert source.count(old) == 1
        exec(compile(source.replace(old, "model_banks(n, a)"), str(initializer), "exec"), scope)
        return scope

    with patch.object(ms1705_moves, "archived_scope", floor_scope):
        ms1705_worker.start(packet, root, schedule, output, index)


def shuffle_case(plant, _plant_root, packet, root, evidence, *, seed=17130900):
    from collections import Counter

    from h43_1607_packets import shuffle_checks
    from nj1606_common import check_packet, mask, protected_positions, shuffle
    from ws1709_generate import CUTS
    from ws1709_worker import export_root

    original = read(plant)
    protected = protected_positions()
    prefix = mask(original, CUTS)
    null, changes = shuffle(prefix, CUTS, protected, seed)
    check_packet(null, 83)
    changed = shuffle_checks(prefix, null, CUTS, protected, changes)
    assert sum(CUTS) == 899 and all(row["changed"] > 0 for row in changes)
    for source, permuted in zip(original["ciphertext"], null["ciphertext"], strict=True):
        assert Counter(source) == Counter(permuted)
        assert all(a != b for a, b in zip(permuted, permuted[1:]))
    write(packet, null)
    export_root(packet, root)
    write(evidence, dict(seed=seed, protected_cells=len(protected), supplied=sum(CUTS),
                         changed=changed, messages=changes))


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "proposal":
        proposal(*map(Path, args[:-1]), int(args[-1]))
    elif action == "rerank":
        from wt1713_rerank import run

        run(*map(Path, args[:4]), args[4], args[5:])
    else:
        globals()[action](*map(Path, args))

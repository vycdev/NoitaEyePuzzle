"""Search-order experiments for the exact synthetic W4 puzzle."""
from pathlib import Path
import sys
from unittest.mock import patch

from cl1466_engine import load_case
from sc1409_replay_io import read
from sc1409_replay_sat import FALSE, awake
from sc1409_sat import FixedValues
from w4e1476_order import DecisionOrder, LanguageBeam, label_order, move_type_order
import w4l1473_engine as ladder
from w4l1473_moves import move_type

FROZEN_LAYOUT = ladder.ladder_layout


def hidden_edges(pool, lines):
    """Fold message-wise preferences onto the shared ciphertext-prefix trie."""
    preferences = {}
    for crib, path, line in zip(pool.case.crib, pool.paths, lines, strict=True):
        for known, edge, letter in zip(crib, path[1:], line, strict=True):
            if known is None:
                preferences.setdefault(edge, letter)
    return preferences


class OrderPool:
    """Keep every original clause and change only the specified search signals."""
    def __init__(self, formula, case, root, *args, setting, oracle):
        super().__init__(formula, case, root, *args)
        self.setting = setting
        self.preferences = {}
        if self.names is None:
            return
        if setting == "O1":
            assert len(oracle) == len(self.moves)
            for move, kind in zip(self.moves, oracle, strict=True):
                assert move.types[kind] != FALSE
                formula.add(move.types[kind])
        elif setting == "O2":
            assert len(oracle) == self.n
            for choices, label in zip(self.names.forward, oracle, strict=True):
                formula.add(choices[label])
        elif setting == "O3":
            self.preferences = hidden_edges(self, oracle)
        elif setting == "F2":
            self.beam = LanguageBeam(case)
            self.preferences = hidden_edges(self, self.beam.lines)
            self.topology["w4e_language_" + self.beam.language] = 1

    def prepare(self, variant):
        super().prepare(variant)
        if self.names is None or self.setting not in {"F1", "F3"}:
            return
        labels = label_order(self) if self.setting == "F3" else []
        solver = self.formula.solver
        consistent, implied = solver.propagate()
        assert not implied
        if not consistent:
            return
        fixed = FixedValues(solver)
        if self.setting == "F1":
            rung = getattr(self, "rung", "A")
            order = move_type_order(self, fixed, rung)
        else:
            order = [lit for lit in labels if not fixed(lit)]
        if order:
            self.decision_order = DecisionOrder(solver, order)
            self.topology["w4e_branch_variables"] = len(order)

    def phase_edge(self, edge, choices):
        if edge not in self.preferences or len(choices) <= 1:
            return
        preferred = self.preferences[edge]
        if preferred in choices:
            self.formula.solver.set_phases([lit if letter == preferred else -lit
                                            for letter, lit in choices.items()])
            self.topology["w4e_phased_emissions"] += 1

    def emit(self, edge):
        new = edge not in self.letters
        choices = super().emit(edge)
        if new:
            self.phase_edge(edge, choices)
        return choices

    def block_text(self, text):
        super().block_text(text)
        self.rephase_certificate(text)

    def rephase_certificate(self, text):
        if self.setting == "F2":
            self.beam.consider(text)
            self.preferences = hidden_edges(self, self.beam.lines)
            for edge, choices in self.letters.items():
                self.phase_edge(edge, choices)
            self.topology["w4e_rephase_events"] += 1


def layout(rung, mode, case, root, setting, oracle):
    pool, args, options, project, policy = FROZEN_LAYOUT(rung, mode, case, root)
    if setting == "O0" or setting == "O4":
        return pool, args, options, project, dict(policy, w4english=setting)

    class OrderedPool(OrderPool, pool):
        pass

    def factory(*inputs):
        return OrderedPool(*inputs, setting=setting, oracle=oracle)

    return factory, args, options, project, dict(policy, w4english=setting)


def solve(case, root, output, deadline, limit, started, invoked, rung, setting, oracle):
    def custom_layout(rung, mode, case, root):
        return layout(rung, mode, case, root, setting, oracle)

    with patch.object(ladder, "ladder_layout", custom_layout):
        ladder.solve(case, root, output, deadline, limit, started, invoked, rung)


if __name__ == "__main__":
    started = awake()
    command, packet, root, output, deadline, limit, invoked, rung, setting, *oracle_paths = sys.argv[1:]
    assert command == "solve" and setting in {"O1", "O2", "O3", "O4", "F1", "F2", "F3"}
    assert len(oracle_paths) == (1 if setting in {"O1", "O2", "O3"} else 0)
    oracle = read(oracle_paths[0]) if oracle_paths else None
    solve(load_case(packet), read(root), Path(output), float(deadline), int(limit),
          started, float(invoked), rung, setting, oracle)

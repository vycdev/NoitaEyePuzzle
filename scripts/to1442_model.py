"""Exact L1249 CNF with a linear bigram objective over a single released suffix."""
from dataclasses import replace
from random import Random
import ctypes

import numpy as np
from ortools.sat.python import cp_model

import cg1426_pool as engine
from lr1434_score import Model
from sc1409_replay_io import native_input, read
from ts1437_search import hidden_start


SCALE = 1000
SHUFFLE_SEED = 144202
SOLVER_SEED = 144203
ROOT_SECONDS = 20
ALPHABET = 27


def scoped(case, witness, message, start):
    assert hidden_start(case.crib[message]) <= start < len(case.crib[message])
    known = [line.copy() for line in witness["plaintext"]]
    known[message][start:] = [None] * (len(known[message]) - start)
    assert all(x is None or x == y for left, right in zip(case.crib, known, strict=True)
               for x, y in zip(left, right, strict=True))
    return replace(case, crib=known)


class Root:
    def __init__(self, library):
        self.lib = ctypes.CDLL(str(library.resolve()))
        self.run = self.lib.to1442_root
        self.run.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
        self.run.restype = ctypes.c_int

    def __call__(self, case, stem, cap=ROOT_SECONDS):
        source, output = (stem.with_suffix(suffix) for suffix in (".root.txt", ".root.json"))
        known = [row[:hidden_start(row)] for row in case.crib]
        trimmed = replace(case, crib=known, ciphertext=[row[:len(letters)] for row, letters in
                          zip(case.ciphertext, known, strict=True)])
        native_input(trimmed, source, cap)
        assert self.run(bytes(source), bytes(output)) == 0
        return read(output)


class ClauseSink:
    """Write the stock engine's signed CNF literals directly into CP-SAT."""

    def __init__(self, model):
        self.proto = model.proto

    def add_clause(self, clause):
        # Clause references use stable indexes. The variables can be added
        # together once the stock engine has assigned its last index.
        target = self.proto.constraints.add().bool_or
        target.literals.extend([lit - 1 if lit > 0 else lit for lit in clause])

    def complete(self, count):
        for _ in range(count - len(self.proto.variables)):
            self.proto.variables.add().domain.extend((0, 1))


def weights(case, mode):
    # The order-two block in the frozen R2 table is already the log marginal
    # conditional on one letter. Keep its natural-log base and row-major order.
    table = Model(case).tables[5]
    logp = np.array(table[ALPHABET:ALPHABET + ALPHABET**2]).reshape(ALPHABET, ALPHABET)
    assert np.allclose(np.exp(logp).sum(axis=1), 1.0, rtol=0, atol=2e-14)
    bigrams = np.rint(SCALE * logp).astype(np.int64).ravel().tolist()
    if mode == "SHUFFLED":
        Random(SHUFFLE_SEED).shuffle(bigrams)
    return [bigrams[i:i + ALPHABET] for i in range(0, len(bigrams), ALPHABET)]


def solver(seconds, *, enumerate_all=False, seed=SOLVER_SEED, log=False):
    cp = cp_model.CpSolver()
    config = cp.parameters
    config.num_search_workers = 1
    config.max_time_in_seconds = max(.001, seconds)
    config.max_memory_in_mb = 3800
    config.random_seed = seed
    config.cp_model_probing_level = 0
    config.symmetry_level = 0
    config.linearization_level = 1
    config.absolute_gap_limit = 0
    config.relative_gap_limit = 0
    config.enumerate_all_solutions = enumerate_all
    config.log_search_progress = log
    return cp


class FillModel:
    def __init__(self, case, root, message, start, bigrams):
        self.model = cp_model.CpModel()
        self.sink = ClauseSink(self.model)
        self.formula = engine.MeteredFormula(self.sink)
        # Materialize the exact clause-engine encoding for all observations.
        # Stock sparse prefix transport and thin suffix guards keep the eagerly
        # materialized variant A within the CP-SAT child budget.
        self.encoding = engine.SparsePrefixPool(self.formula, case, root, 0)
        self.encoding.prepare("A")
        assert self.encoding.names is not None
        self.sink.complete(self.formula.variables)
        self.case, self.message, self.start = case, message, start
        self.bigrams = bigrams
        self.path = self.encoding.paths[message][1:]
        self.choices = [self.encoding.letters[edge] for edge in self.path]
        assert start > 0
        self.groups = [self.choices[i] for i in range(start, len(self.path))]
        for position in range(start):
            assert self.choices[position] == {case.crib[message][position]: engine.TRUE}

    def size(self):
        legal = self.formula.counts()
        two = 0
        three = 0
        for at in range(self.start, len(self.path)):
            counts = [len(row) for row in self.choices[max(0, at-2):at+1]]
            if counts[-1] > 1 and counts[-2] > 1:
                two += counts[-1] * counts[-2]
            varying = [n for n in counts if n > 1]
            if len(varying) >= 2:
                n = 1
                for count in varying:
                    n *= count
                three += n
        domains = self.encoding.names.forward
        return dict(cnf_variables=legal["variables"], cnf_clauses=legal["clauses"],
                    cnf_literals=legal["literals"], key_and_prefix=self.formula.family_counts(),
                    open_names=sum(len(row) > 1 for row in domains),
                    open_rows=sum(any(len(row) > 1 for row in move.forward)
                                  for move in self.encoding.moves),
                    open_letter_positions=sum(len(row) > 1 for row in self.groups),
                    bigram_auxiliaries=two, trigram_auxiliaries_upper_bound=three)

    def literal(self, index):
        value = self.model.get_bool_var_from_proto_index(abs(index) - 1)
        return value if index > 0 else ~value

    def objective(self):
        terms, coefficients, constant = [], [], 0
        for i in range(self.start, len(self.path)):
            left, right = self.choices[i-1:i+1]
            pairs = []
            for x, prior in left.items():
                for y, current in right.items():
                    weight = self.bigrams[x][y]
                    flags = [lit for lit in (prior, current) if lit != engine.TRUE]
                    if len(flags) == 2:
                        pair = self.model.new_bool_var("")
                        self.model.add_implication(pair, self.literal(prior))
                        self.model.add_implication(pair, self.literal(current))
                        pairs.append(pair)
                        terms.append(pair)
                    elif flags:
                        terms.append(self.literal(flags[0]))
                    else:
                        constant += weight
                        continue
                    coefficients.append(weight)
            if pairs:
                self.model.add_exactly_one(pairs)
        self.model.maximize(cp_model.LinearExpr.weighted_sum(terms, coefficients) + constant)

    def score(self, tail):
        prior = next(iter(self.choices[self.start-1]))
        return sum(self.bigrams[x][y] for x, y in zip([prior, *tail[:-1]], tail, strict=True))

    def block(self, tail):
        self.model.add_bool_or(~self.literal(choices[x])
                               for choices, x in zip(self.groups, tail, strict=True))

    def force_tail(self, tail):
        for choices, x in zip(self.groups, tail, strict=True):
            self.model.add_bool_or([self.literal(choices.get(x, engine.FALSE))])

    def force_key(self, key):
        for row, glyph in zip(self.encoding.names.forward, key["q"], strict=True):
            self.model.add_bool_or([self.literal(row.get(glyph, engine.FALSE))])
        for move, row in zip(self.encoding.moves, key["T"], strict=True):
            self.force_row(move, row)

    def force_row(self, move, row):
        for at, old in enumerate(row):
            lit = move.inverse[at].get((old + 1) % self.case.n, engine.FALSE)
            self.model.add_bool_or([self.literal(lit)])

    def extract(self, cp):
        class TrueLiterals:
            def __contains__(_, value):
                return cp.boolean_value(self.literal(value))

        values = TrueLiterals()
        key, _ = self.encoding.candidate(values)
        text = [[next(x for x, lit in self.encoding.letters[edge].items() if lit in values)
                 for edge in path[1:]] for path in self.encoding.paths]
        key["plaintext"] = text
        return key

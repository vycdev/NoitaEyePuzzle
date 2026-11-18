"""Exact SAT encodings for the synthetic L1249 deck puzzle."""
from collections import defaultdict
from itertools import combinations
import resource
import sys
import time

import pysolvers
from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical300

from sc1409_replay_io import parse, read, write

TRUE, FALSE = 1, -1


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def members(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def mask_for(values):
    return sum(1 << value for value in values)


def trie(case):
    """Keep exactly the same prefix-state order as the independent decoder."""
    prefixes = {(): 0}
    edges = []
    for text in case.crib:
        prefix = ()
        for letter in text[:-1]:
            child = prefix + (letter,)
            if child not in prefixes:
                prefixes[child] = len(prefixes)
                edges.append((prefixes[prefix], prefixes[child], letter))
            prefix = child
    return edges


class Formula:
    def __init__(self, solver):
        self.solver = solver
        self.variables = 1
        self.clauses = 1
        self.literals = 1
        self.solver.add_clause([TRUE])
        self.phases = []

    def fresh(self):
        self.variables += 1
        return self.variables

    def add(self, *literals):
        if TRUE in literals:
            return
        self.raw([lit for lit in literals if lit != FALSE])

    def raw(self, clause):
        self.clauses += 1
        self.literals += len(clause)
        self.solver.add_clause(clause)

    def amo(self, choices):
        if len(choices) <= 5:
            for x, y in combinations(choices, 2):
                self.add(-x, -y)
            return
        prev = FALSE
        for x in choices[:-1]:
            following = self.fresh()
            self.add(-prev, following)
            self.add(-x, following)
            self.add(-prev, -x)
            prev = following
        self.add(-prev, -choices[-1])

    def exactly_one(self, choices):
        self.add(*choices)
        self.amo(choices)

    def guarded_count(self, choices, k, guard):
        k -= choices.count(TRUE)
        choices = [lit for lit in choices if abs(lit) > 1]
        if not 0 <= k <= len(choices):
            self.add(-guard)
            return
        constraint = CardEnc.equals(choices, bound=k, top_id=self.variables, encoding=EncType.seqcounter)
        self.variables = max(constraint.nv, self.variables)
        for clause in constraint.clauses:
            self.add(-guard, *clause)

    def bits(self, choices, width):
        result = []
        for offset in range(width):
            values = {bool((index >> offset) & 1) for index in choices}
            if len(values) == 1:
                result.append(TRUE if values.pop() else FALSE)
                continue
            bit = self.fresh()
            for index, selected in choices.items():
                self.add(-selected, bit if (index >> offset) & 1 else -bit)
            result.append(bit)
        return result

    def equality(self, guard, left, right):
        if guard == FALSE or left == right:
            return
        self.add(-guard, -left, right)
        self.add(-guard, left, -right)

    def counts(self):
        return dict(variables=self.variables, clauses=self.clauses, literals=self.literals)


class Permutation:
    """Exactly one value in each row and column of a bitmask domain."""
    def __init__(self, formula, domains):
        self.formula = formula
        self.width = (len(domains) - 1).bit_length()
        self.forward = []
        self.inverse = [{} for _ in domains]
        self.bit_cache = {}
        for row, mask in enumerate(domains):
            single = mask.bit_count() == 1
            choices = {col: TRUE if single else formula.fresh() for col in members(mask)}
            self.forward.append(choices)
            formula.exactly_one(list(choices.values()))
            for col, lit in choices.items():
                self.inverse[col][row] = lit
        for choices in self.inverse:
            formula.exactly_one(list(choices.values()))

    def bits(self, inverse, index):
        k = (inverse, index)
        if k not in self.bit_cache:
            choices = self.inverse if inverse else self.forward
            self.bit_cache[k] = self.formula.bits(choices[index], self.width)
        return self.bit_cache[k]

    def selected(self, model, inverse=False):
        matrix = self.inverse if inverse else self.forward
        return [next(index for index, lit in row.items() if lit == TRUE or lit in model)
                for row in matrix]


def key_variables(formula, case, root):
    size = case.n
    names = Permutation(formula, root[case.a * size:(case.a + 1) * size])
    moves = []
    for x in range(case.a):
        offset = x * size
        masks = [0] * size
        for new, mask in enumerate(root[offset:offset + size]):
            for old in members(mask):
                masks[old] |= 1 << new
        move = Permutation(formula, masks)
        moves.append(move)
        if all(mask.bit_count() == 1 for mask in masks):
            continue
        # A nonbaseline arc is in the unadvanced permutation. Exactly 3 moved
        # sites force a directed triangle. On 4 moved sites enforce reciprocity.
        diagonal = [move.forward[(new + 1) % size].get(new, FALSE) for new in range(size)]
        formula.phases += [lit for lit in diagonal if lit > 1]
        identity, triangle, swaps = [formula.fresh() for _ in range(3)]
        formula.exactly_one([identity, triangle, swaps])
        formula.phases.append(identity)
        for lit in diagonal:
            formula.add(-identity, lit)
        formula.guarded_count([-lit for lit in diagonal], 3, triangle)
        formula.guarded_count([-lit for lit in diagonal], 4, swaps)
        for old, row in enumerate(move.forward):
            for new, lit in row.items():
                src = (old - 1) % size
                if new == src:
                    continue
                reverse = move.forward[(new + 1) % size].get(src, FALSE)
                formula.add(-swaps, -lit, reverse)
                formula.add(-triangle, -lit, -reverse)
    return names, moves


def direct(formula, case, domains, names, moves):
    n, a = case.n, case.a
    state_domains = [domains[i:i + n] for i in range(a * n, len(domains), n)]
    identity = list(range(n))
    bases = [0]
    slots = [identity]
    updates = [None] + [
        move.selected(set(), inverse=True) if all(len(row) == 1 for row in move.forward) else None
        for move in moves[1:]]
    updates[0] = [(new + 1) % n for new in range(n)]
    combined = [state_domains[0].copy()]
    dynamic = []
    for parent, child, letter in trie(case):
        assert child == len(bases)
        if updates[letter] is not None:
            mapping = [slots[parent][old] for old in updates[letter]]
            base = bases[parent]
            for new, ref in enumerate(mapping):
                combined[base][ref] &= state_domains[child][new]
        else:
            mapping = identity
            base = len(combined)
            combined.append(state_domains[child].copy())
            dynamic.append((parent, base, letter))
        slots.append(mapping)
        bases.append(base)
    assert len(state_domains) == len(bases)
    states = [names] + [Permutation(formula, domain) for domain in combined[1:]]
    for slot, mask in enumerate(combined[0]):
        for glyph, lit in names.forward[slot].items():
            if not (mask & (1 << glyph)):
                formula.add(-lit)

    inverse_maps = {}
    mapped_bits = {}
    sparse_groups = dense_groups = 0
    for parent, dest, letter in dynamic:
        source = bases[parent]
        left, right = states[source], states[dest]
        move = moves[letter]
        mapping = slots[parent]
        if id(mapping) not in inverse_maps:
            inverse_maps[id(mapping)] = {ref: slot for slot, ref in enumerate(mapping)}
        unmap = inverse_maps[id(mapping)]
        for glyph in range(n):
            before = {unmap[ref]: lit for ref, lit in left.inverse[glyph].items()}
            after = right.inverse[glyph]
            for old, here in before.items():
                options = move.forward[old]
                if len(options) <= 2 * move.width or len(after) == 1:
                    sparse_groups += 1
                    for new, arc in options.items():
                        formula.add(-here, -arc, after.get(new, FALSE))
                else:
                    dense_groups += 1
                    baseline = (old - 1) % n
                    formula.add(-here, -options.get(baseline, FALSE), after.get(baseline, FALSE))
                    for bit, target in zip(move.bits(False, old), right.bits(True, glyph), strict=True):
                        formula.equality(here, bit, target)
            for new, here in after.items():
                options = move.inverse[new]
                if len(options) <= 2 * move.width or len(before) == 1:
                    sparse_groups += 1
                    for old, arc in options.items():
                        formula.add(-here, -arc, before.get(old, FALSE))
                else:
                    dense_groups += 1
                    baseline = (new + 1) % n
                    formula.add(-here, -options.get(baseline, FALSE), before.get(baseline, FALSE))
                    key = (parent, glyph)
                    if key not in mapped_bits:
                        mapped_bits[key] = left.bits(True, glyph) if mapping is identity else formula.bits(
                            before, move.width)
                    for bit, target in zip(move.bits(True, new), mapped_bits[key], strict=True):
                        formula.equality(here, bit, target)
    return dict(trie_states=len(bases), encoded_decks=len(states), variable_move_edges=len(dynamic),
                sparse_implication_groups=sparse_groups, bit_implication_groups=dense_groups)


class Trajectories:
    """The MOVE83 transport check, used as a lazy clause generator.

    A segment starts at the reset deck or the last emission of the same glyph.
    Its target is the current reader. Restricting selected arcs and relaxing the
    other inputs to their root domains gives a sound reachability test.
    """
    def __init__(self, case, names, moves):
        self.case = case
        self.names = names
        self.moves = moves
        self.segments = []
        self.full = [[mask_for(row) for row in move.forward] for move in moves]
        for message, (cipher, text) in enumerate(zip(case.ciphertext, case.crib, strict=True)):
            previous = {}
            for end, (glyph, letter) in enumerate(zip(cipher, text, strict=True)):
                start = previous.get(glyph)
                actions = text[0 if start is None else start:end]
                slot = None if start is None else case.readers[text[start]]
                self.segments.append((len(actions), message, end, glyph, slot, actions, case.readers[letter]))
                previous[glyph] = end
        self.segments.sort()

    def reachable(self, glyph, start, actions, target, constraints):
        assigned_name, arcs = constraints
        if start is None:
            current = (1 << assigned_name) if assigned_name is not None else mask_for(self.names.inverse[glyph])
        else:
            current = 1 << start
        max_mask = (1 << self.case.n) - 1
        for letter in actions:
            rows = self.full[letter]
            reduced = arcs.get(letter, {})
            following = 0
            for old in members(current):
                following |= reduced.get(old, rows[old])
                if following == max_mask:
                    break
            current = following
        return bool(current & (1 << target))

    def conflict(self, glyph, start, actions, target, name, pushes):
        selected = {}
        current = start
        if start is None:
            current = name[glyph]
            lit = self.names.inverse[glyph][current]
            if lit > 1:
                selected[lit] = (None, current, None)
        for letter in actions:
            following = pushes[letter][current]
            lit = self.moves[letter].forward[current][following]
            if lit > 1:
                selected[lit] = (letter, current, following)
            current = following
        if current == target:
            return None

        name_slot = None
        arcs = defaultdict(dict)
        for letter, old, new in selected.values():
            if letter is None:
                name_slot = old
            else:
                arcs[letter][old] = 1 << new
        for lit, (letter, old, new) in list(selected.items()):
            if letter is None:
                name_slot = None
            else:
                del arcs[letter][old]
            if self.reachable(glyph, start, actions, target, (name_slot, arcs)):
                if letter is None:
                    name_slot = old
                else:
                    arcs[letter][old] = 1 << new
            else:
                del selected[lit]
        return tuple(-lit for lit in sorted(selected))

    def failed(self, name, pushes):
        failures = set()
        for _, _, _, glyph, start, actions, target in self.segments:
            conflict = self.conflict(glyph, start, actions, target, name, pushes)
            if conflict is not None:
                failures.add(conflict)
                if len(failures) == 12 or not conflict:
                    break
        return sorted(failures)


def binary_proof(solver):
    """Count DRAT additions and retain their unit literals without loading the trace."""
    pysolvers.flushpr(solver.prfp)
    stream = solver.prfile
    end = stream.seek(0, 2)
    stream.seek(0)
    additions = 0
    unit = set()
    tail = b""
    while block := stream.read(1 << 20):
        records = (tail + block).split(b"\0")
        tail = records.pop()
        for record in records:
            if record.startswith(b"a"):
                additions += 1
                literal = record[1:]
                if literal and all(byte & 128 for byte in literal[:-1]):
                    code = sum((byte & 127) << (7 * i) for i, byte in enumerate(literal))
                    unit.add(-(code >> 1) if code & 1 else code >> 1)
            elif not record.startswith(b"d"):
                raise ValueError("unrecognized CaDiCaL proof record")
    assert not tail
    return additions, unit, end


def fixed_rows(moves, units):
    fixed = {}
    for index, move in enumerate(moves):
        row = []
        for options in move.inverse:
            candidates = [(old, lit) for old, lit in options.items() if -lit not in units]
            positives = [old for old, lit in candidates if lit == TRUE or lit in units]
            if len(positives) == 1:
                row.append(positives[0])
            elif not positives and len(candidates) == 1:
                row.append(candidates[0][0])
            else:
                break
        if len(row) == len(move.forward):
            fixed[index] = [(old - 1) % len(row) for old in row]
    return fixed


def main(variant, input_path, root_path, output_path, seconds, limit):
    started = awake()
    deadline = started + seconds
    case = parse(input_path)
    assert all(x is not None for body in case.crib for x in body)
    root = read(root_path)
    domains = root["root_domains"]
    with Cadical300(with_proof=True) as solver:
        solver.configure({"seed": 1408})
        formula = Formula(solver)
        if root["status"] == "UNSAT":
            formula.add()
            names, moves = None, []
            topology, checker = {}, None
        else:
            assert root["status"] == "ROOT_COMPLETE"
            names, moves = key_variables(formula, case, domains)
            topology = direct(formula, case, domains, names, moves) if variant == "A" else {}
            checker = Trajectories(case, names, moves) if variant == "B" else None
        solver.set_phases(formula.phases)
        initial = formula.counts()
        # A limited solve returns to the root. Leave room for a complete
        # assignment even when a control has many unobserved move variables.
        decision_budget = max(12000, 3 * formula.variables)
        build_proof_additions, _, _ = binary_proof(solver)
        build_seconds = awake() - started
        keys = []
        theory_clauses = theory_literals = models = 0
        sizes = defaultdict(int)
        last_snapshot = 0
        first_model = None
        status = "CAPPED"

        def snapshot(final=False):
            nonlocal last_snapshot
            last_snapshot = awake()
            details = dict(variant=variant, status=status, input_cnf=initial, topology=topology,
                           build_seconds=build_seconds, elapsed=last_snapshot - started,
                           sat=solver.accum_stats(), keys=keys, models=models,
                           explicit_theory_clauses=theory_clauses,
                           explicit_theory_literals=theory_literals,
                           explicit_theory_clause_sizes=sizes,
                           first_model_seconds=first_model, fixed_rows_root=fixed_rows(moves, set()),
                           peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
            if final:
                proof, units, proof_bytes = binary_proof(solver)
                details.update(proof_additions=proof, proof_additions_during_build=build_proof_additions,
                               proof_bytes=proof_bytes,
                               proof_units=len(units), fixed_rows_final=fixed_rows(moves, units))
            write(output_path, details)

        snapshot()
        while awake() < deadline:
            solver.conf_budget(300)
            solver.dec_budget(decision_budget)
            result = solver.solve_limited()
            if result is False:
                status = "EXHAUSTED" if keys else "UNSAT"
                break
            if result is True:
                models += 1
                model = set(solver.get_model())
                q = names.selected(model)
                pushes = [move.selected(model) for move in moves]
                if checker:
                    failure = checker.failed(names.selected(model, inverse=True), pushes)
                    for clause in failure:
                        solver.add_clause(list(clause))
                        theory_clauses += 1
                        theory_literals += len(clause)
                        sizes[len(clause)] += 1
                    if failure:
                        if awake() - last_snapshot >= 5:
                            snapshot()
                        continue
                rows = [[(old - 1) % case.n for old in move.selected(model, inverse=True)] for move in moves]
                keys.append(dict(q=q, T=rows))
                if first_model is None:
                    first_model = awake() - started
                if limit and len(keys) >= limit:
                    status = "KEY_LIMIT"
                    break
                choices = [names.forward[slot][glyph] for slot, glyph in enumerate(q)]
                for move, push in zip(moves, pushes, strict=True):
                    choices.extend(move.forward[old][new] for old, new in enumerate(push))
                solver.add_clause([-lit for lit in choices if lit > 1])
            if awake() - last_snapshot >= 5:
                snapshot()
        snapshot(final=True)


if __name__ == "__main__":
    variant, inp, root, out, seconds, limit = sys.argv[1:]
    main(variant, inp, root, out, float(seconds), int(limit))

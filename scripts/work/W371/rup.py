"""Check a Z3 text trace by reverse unit propagation on rebuilt literal clauses."""

from collections import defaultdict
from time import process_time


class RUP:
    def __init__(self, base):
        self.units = []
        self.empty = False
        self.watches = defaultdict(list)
        for clause in base:
            self.add(clause)

    def add(self, clause):
        row = list(clause)
        if not row:
            self.empty = True
        elif len(row) == 1:
            self.units.append(row[0])
        else:
            self.watches[row[0]].append(row)
            self.watches[row[1]].append(row)

    def conflicts(self, assumptions):
        if self.empty:
            return True
        assignment = set()
        queue = []

        def assign(literal):
            if -literal in assignment:
                return False
            if literal not in assignment:
                assignment.add(literal)
                queue.append(literal)
            return True

        for literal in (*self.units, *assumptions):
            if not assign(literal):
                return True
        for true in queue:
            false = -true
            watched = self.watches[false]
            i = 0
            while i < len(watched):
                row = watched[i]
                if row[0] == false:
                    row[0], row[1] = row[1], row[0]
                assert row[1] == false
                if row[0] not in assignment:
                    for j in range(2, len(row)):
                        if -row[j] not in assignment:
                            row[1], row[j] = row[j], row[1]
                            self.watches[row[1]].append(row)
                            watched[i] = watched[-1]
                            watched.pop()
                            break
                    else:
                        if not assign(row[0]):
                            return True
                        i += 1
                    continue
                i += 1
        return False


def verify(formula, trace_path, deadline=float('inf')):
    """Use all regenerated clauses, ignore deletions, and require a checked empty clause."""
    marker = formula.size + 1
    registration = tuple(range(1, marker + 1))
    all_base = [registration, (marker,), *formula.clauses]
    original = set(map(frozenset, all_base))
    checker = RUP(all_base)
    derived = inputs = deletions = 0
    mapping = None
    with trace_path.open() as trace:
        for line in trace:
            if process_time() >= deadline:
                raise TimeoutError('RUP replay CPU limit')
            fields = line.split()
            if not fields or fields[0] == 'c':
                continue
            mode = ''
            if fields[0] in ('i', 'd'):
                mode = fields.pop(0)
            row = tuple(map(int, fields))
            assert row and row[-1] == 0 and 0 not in row[:-1]
            row = row[:-1]
            if mapping is None:
                assert mode == 'i' and len(row) == marker
                assert len(set(map(abs, row))) == marker
                mapping = {abs(v): i * (1 if v > 0 else -1) for i, v in enumerate(row, 1)}
            mapped = tuple(mapping[abs(v)] if v > 0 else -mapping[abs(v)] for v in row)
            if mode == 'i':
                assert frozenset(mapped) in original, ('foreign axiom', mapped)
                inputs += 1
            elif mode == 'd':
                deletions += 1
            else:
                assert checker.conflicts(tuple(-v for v in mapped)), ('not RUP', derived, mapped)
                derived += 1
                if not mapped:
                    return {'input_lines': inputs, 'derived_lines': derived, 'ignored_deletions': deletions}
                checker.add(tuple(dict.fromkeys(mapped)))
    raise AssertionError('missing empty clause')

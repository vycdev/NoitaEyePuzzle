"""Exact sparse row reduction over a small prime field with provenance."""


def add_scaled(destination, source, scale, modulus):
    for column, value in source.items():
        result = (destination.get(column, 0) + scale * value) % modulus
        if result:
            destination[column] = result
        else:
            destination.pop(column, None)


class Basis:
    def __init__(self, modulus=83):
        self.modulus = modulus
        self.pivots = {}
        self.conflict = None

    @property
    def rank(self):
        return len(self.pivots)

    def reduce(self, terms):
        """Return residual plus the combination of originals subtracted from terms."""
        row = dict(terms)
        used = {}
        value = 0
        for column in sorted(self.pivots):
            if column not in row:
                continue
            scale = row[column]
            pivot_row, provenance, rhs = self.pivots[column]
            add_scaled(row, pivot_row, -scale, self.modulus)
            add_scaled(used, provenance, scale, self.modulus)
            value = (value + scale * rhs) % self.modulus
        return row, used, value

    def feed(self, terms, rhs, index):
        row, used, predicted = self.reduce(terms)
        value = (rhs - predicted) % self.modulus
        if not row:
            if value and self.conflict is None:
                trace = {index: 1}
                add_scaled(trace, used, -1, self.modulus)
                self.conflict = {"at": index, "rhs": value, "weights": sorted(trace.items())}
            return
        col = min(row)
        inverse = pow(row[col], -1, self.modulus)
        trace = {index: inverse}
        add_scaled(trace, used, -inverse, self.modulus)
        self.pivots[col] = (
            {col: value * inverse % self.modulus for col, value in row.items()},
            trace,
            value * inverse % self.modulus,
        )

    def witness(self):
        """Use free variables zero. Appropriate for supplied synthetic controls."""
        assert self.conflict is None
        solution = {}
        for column, (row, _, rhs) in sorted(self.pivots.items(), reverse=True):
            other = sum(weight * solution.get(j, 0) for j, weight in row.items() if j != column)
            solution[column] = (rhs - other) % self.modulus
        return solution

    def consistency_proof(self):
        """A triangular basis proves existence for its right sides, without a key."""
        assert self.conflict is None
        result = []
        for col, (row, sources, rhs) in sorted(self.pivots.items()):
            assert min(row) == col and row[col] == 1
            result.append({"pivot": col, "terms": sorted(row.items()), "rhs": rhs,
                           "weights": sorted(sources.items())})
        return result


def system(rows, values, subset=None, modulus=83):
    basis = Basis(modulus)
    for index in range(len(rows)) if subset is None else subset:
        basis.feed(rows[index], values[index], index)
    return basis

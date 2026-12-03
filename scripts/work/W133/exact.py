"""Exact common-chart feasibility and glyph consensus over a prime field."""

from itertools import combinations


def subtract(left, right, q):
    return tuple((a - b) % q for a, b in zip(left, right))


def displacement_forms(actions, slopes, q, initial_multiplier=1):
    """Coefficients of the selectors in successive emitted coordinates."""
    coeffs = [0] * len(slopes)
    u = initial_multiplier
    for action in actions:
        coeffs[action] = (coeffs[action] + u) % q
        yield tuple(coeffs)
        u = u * pow(slopes[action], -1, q) % q


def reduce_equations(equations, size, q):
    """Return one affine form in the free variables for each original variable."""
    matrix = [[value % q for value in row] for row in equations]
    pivots = []
    for column in range(size):
        rank = len(pivots)
        pivot = next((i for i in range(rank, len(matrix)) if matrix[i][column]), None)
        if pivot is None:
            continue
        matrix[rank], matrix[pivot] = matrix[pivot], matrix[rank]
        inverse = pow(matrix[rank][column], -1, q)
        matrix[rank] = [value * inverse % q for value in matrix[rank]]
        for i, row in enumerate(matrix):
            if i != rank and row[column]:
                factor = row[column]
                matrix[i] = [(a - factor * b) % q for a, b in zip(row, matrix[rank])]
        pivots.append(column)
    rank = len(pivots)
    if any(row[-1] for row in matrix[rank:]):
        return None, rank
    free = [j for j in range(size) if j not in pivots]
    forms = [None] * size
    for i, pivot in enumerate(pivots):
        row = matrix[i]
        forms[pivot] = (row[-1], *(-row[j] % q for j in free))
    for free_index, column in enumerate(free):
        forms[column] = (0, *(int(j == free_index) for j in range(len(free))))
    return forms, rank


def substitute(linear_form, parameters, q):
    return tuple(sum(a * b for a, b in zip(linear_form, column)) % q
                 for column in zip(*parameters))


def evaluate(form, point, q):
    return (form[0] + sum(a * b for a, b in zip(form[1:], point))) % q


def normalize_forbidden(form, q):
    """Return the last variable and normalized coefficients of a zero to avoid."""
    for j in range(len(form) - 1, 0, -1):
        if form[j]:
            inverse = pow(form[j], -1, q)
            return j - 1, tuple(value * inverse % q for value in form[:j])
    return None


class FiniteSpace:
    def __init__(self, dimension, forbidden, q):
        self.q = q
        self.groups = [set() for _ in range(dimension)]
        self.impossible = False
        for form in forbidden:
            if not any(form):
                self.impossible = True
                break
            entry = normalize_forbidden(form, q)
            if entry is not None:
                depth, leading = entry
                self.groups[depth].add(leading)

    def points(self, extra=None):
        if self.impossible or (extra is not None and not any(extra)):
            return
        groups = [tuple(sorted(group)) for group in self.groups]
        if extra is not None:
            entry = normalize_forbidden(extra, self.q)
            if entry is not None:
                depth, leading = entry
                groups[depth] = (*groups[depth], leading)
        q = self.q

        def visit(prefix):
            if len(prefix) == len(groups):
                yield prefix
                return
            forbidden = {-(form[0] + sum(a * b for a, b in zip(form[1:], prefix))) % q
                         for form in groups[len(prefix)]}
            for value in range(q):
                if value not in forbidden:
                    yield from visit((*prefix, value))

        yield from visit(())


class Problem:
    def __init__(self, packet, indices, multipliers=None):
        self.indices = tuple(indices)
        self.q = q = packet["q"]
        self.slopes = slopes = packet["slopes"]
        windows = [packet["windows"][i] for i in indices]
        if multipliers is None:
            multipliers = (1,) * len(windows)
        resets = [tuple(int(i == j) for j in range(len(windows))) for i in range(len(windows))]
        self.raw_forms = [
            [(*row, *offset) for row in displacement_forms(window["actions"], slopes, q, multiplier)]
            for window, offset, multiplier in zip(windows, resets, multipliers)
        ]
        self.lengths = [len(window["seen"]) for window in windows]
        self.multipliers = tuple(multipliers)
        first_occurrence = {}
        equations = []
        for window, forms in zip(windows, self.raw_forms):
            for label, form in zip(window["seen"], forms):
                if label in first_occurrence:
                    equations.append((*subtract(form, first_occurrence[label], q), 0))
                else:
                    first_occurrence[label] = form
        self.names = list(first_occurrence)
        if len(self.names) < 2:
            raise ValueError("two distinct disclosed glyphs are required for the affine gauge")
        for anchor, form in enumerate(list(first_occurrence.values())[:2]):
            equations.append((*form, anchor))
        size = len(slopes) + len(windows)
        self.parameters, self.rank = reduce_equations(equations, size, q)
        self.dimension = size - self.rank
        if self.parameters is None:
            return

        self.names_at = {label: substitute(form, self.parameters, q)
                         for label, form in first_occurrence.items()}
        self.forms = [[substitute(form, self.parameters, q) for form in segment]
                      for segment in self.raw_forms]
        selectors = self.parameters[:len(slopes)]
        forbidden = [*selectors, *(subtract(a, b, q) for a, b in combinations(selectors, 2))]
        forbidden.extend(subtract(a, b, q) for a, b in combinations(self.names_at.values(), 2))
        self.space = FiniteSpace(self.dimension, forbidden, q)

    def witness(self, point):
        return {
            "selectors_and_resets": [evaluate(form, point, self.q) for form in self.parameters],
            "multipliers": list(self.multipliers),
            "partial_chart": [[label, evaluate(form, point, self.q)]
                              for label, form in self.names_at.items()],
            "emitted_coordinates": [[evaluate(form, point, self.q) for form in forms]
                                    for forms in self.forms],
        }

    def solve(self):
        output = {"rank": self.rank, "dimension": self.dimension, "names": len(self.names)}
        if self.parameters is None:
            return {**output, "status": "UNSAT", "reason": "linear inconsistency"}
        first = next(self.space.points(), None)
        if first is None:
            reason = "forced forbidden equality" if self.space.impossible else "exhausted legal domain"
            return {**output, "status": "UNSAT", "reason": reason}

        witnesses = {first: self.witness(first)}
        by_coordinate = {coord: label for label, coord in witnesses[first]["partial_chart"]}
        forecasts = []
        proofs = []
        counterexample_cache = {}
        for forms, length in zip(self.forms, self.lengths):
            names, evidence = [], []
            for emitted in forms[length:]:
                candidate = by_coordinate.get(evaluate(emitted, first, self.q))
                if candidate is None:
                    names.append(None)
                    evidence.append("unnamed in first witness")
                    continue
                difference = subtract(emitted, self.names_at[candidate], self.q)
                if not any(difference):
                    names.append(candidate)
                    evidence.append("linear identity")
                    continue
                if difference not in counterexample_cache:
                    counterexample_cache[difference] = next(self.space.points(difference), None)
                alternative = counterexample_cache[difference]
                if alternative is None:
                    names.append(candidate)
                    evidence.append("no legal counterexample")
                    continue
                names.append(None)
                if alternative not in witnesses:
                    witnesses[alternative] = self.witness(alternative)
                evidence.append({"refuted_label": candidate, "point": list(alternative)})
            forecasts.append(names)
            proofs.append(evidence)
        return {
            **output,
            "status": "SAT",
            "forecasts": forecasts,
            "proofs": proofs,
            "counterexample_queries": len(counterexample_cache),
            "witnesses": [{"point": list(point), **witness} for point, witness in witnesses.items()],
        }

    def census(self):
        if self.parameters is not None:
            for point in self.space.points():
                yield self.witness(point)

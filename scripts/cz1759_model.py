"""Ciphertext-only window constraints for the L1249 practice puzzle."""

from collections import defaultdict, deque
from itertools import combinations

from rs1752_solver import Formula


def arrows(cipher, window):
    i, s, j, t, width = window
    return sorted(set(zip(cipher[i][s:s + width], cipher[j][t:t + width], strict=True)))


def unlettered(packet):
    return [[None] * len(body) for body in packet["ciphertext"]]


def encode(solver, packet, windows=(), tick=lambda: None):
    """Keep the 1752 bit encoding and add copied reads and chart anchors."""
    formula = Formula(solver, packet, unlettered(packet), "bit", tick)
    formula.bind_reset()
    cipher = packet["ciphertext"]
    formula.grow(list(map(len, cipher)))
    for window in windows:
        tick()
        i, s, j, t, width = window
        run = arrows(cipher, window)
        if len(dict(run)) != len(run) or len({h for _, h in run}) != len(run):
            formula.add(())
            continue
        for offset in range(width):
            a = formula.reads[tuple(cipher[i][:s + offset + 1])]
            b = formula.reads[tuple(cipher[j][:t + offset + 1])]
            for left, right in zip(a, b, strict=True):
                if left != right:
                    formula.add((-left, right))
                    formula.add((left, -right))
        # Equal reads apply identical position permutations. The glyph map
        # established at either anchor is therefore constant along the run.
        for offset in sorted({0, width - 1}):
            a = formula.states[tuple(cipher[i][:s + offset])]
            b = formula.states[tuple(cipher[j][:t + offset])]
            for slot in range(formula.n):
                for g, h in run:
                    left = formula.at(a, slot, g)
                    right = formula.at(b, slot, h)
                    for source, target in ((left, right), (right, left)):
                        for bit in target:
                            if bit not in source:
                                formula.add((*(-fact for fact in source), bit))
    return formula


def fixed_key(formula, key):
    indices = [bank.index(tuple(row)) for bank, row in
               zip(formula.banks, key["T"], strict=True)]
    return [formula.selectors[x][index] for x, index in enumerate(indices)] + [
        bit for pos, glyph in enumerate(key["q"])
        for bit in formula.at(formula.states[()], pos, glyph)
    ]


def physical_windows(packet, key, windows):
    """Check every full-deck relabelling, including the end state."""
    states = []
    for body in key["plaintext"]:
        path = [key["q"]]
        for letter in body:
            path.append([path[-1][(src + 1) % packet["n"]] for src in key["T"][letter]])
        states.append(path)
    failures = []
    for index, window in enumerate(windows):
        i, s, j, t, width = window
        a, b = states[i], states[j]
        mapping = dict(zip(a[s], b[t], strict=True))
        check = [k for k in range(width + 1)
                 if any(mapping[g] != h for g, h in zip(a[s + k], b[t + k], strict=True))]
        text = key["plaintext"]
        mismatches = [k for k in range(width) if text[i][s + k] != text[j][t + k]]
        wrong_arrows = [(g, h) for g, h in arrows(packet["ciphertext"], window)
                        if mapping[g] != h]
        if check or mismatches or wrong_arrows:
            failures.append(dict(index=index, window=window, wrong_letter_offsets=mismatches,
                                 changing_map_offsets=check, wrong_entry_arrows=wrong_arrows))
    return failures


class RootPropagation:
    """Measure exactly the selector domains after unit propagation, before a decision."""

    def __init__(self):
        self.clauses = []

    def add_clause(self, clause):
        unique = tuple(dict.fromkeys(clause))
        if not any(-lit in unique for lit in unique):
            self.clauses.append(unique)

    def domains(self, selectors):
        watching = defaultdict(list)
        remaining = list(map(len, self.clauses))
        if 0 in remaining:
            return None
        queue = deque(clause[0] for clause in self.clauses if len(clause) == 1)
        for index, clause in enumerate(self.clauses):
            for lit in clause:
                watching[lit].append(index)
        assigned = set()
        while queue:
            literal = queue.popleft()
            if literal in assigned:
                continue
            if -literal in assigned:
                return None
            assigned.add(literal)
            for index in watching[literal]:
                remaining[index] = -1
            for index in watching[-literal]:
                if remaining[index] <= 0:
                    continue
                remaining[index] -= 1
                if remaining[index] == 0:
                    return None
                if remaining[index] == 1:
                    queue.append(next(lit for lit in self.clauses[index] if -lit not in assigned))
        return [[i for i, lit in enumerate(bank) if -lit not in assigned] for bank in selectors]


def prefix_lengths(cipher):
    def common(a, b):
        return next((k for k, (left, right) in enumerate(zip(a, b)) if left != right),
                    min(len(a), len(b)))
    return [(i, j, common(cipher[i], cipher[j])) for i, j in combinations(range(len(cipher)), 2)]


def signature_hits(cipher):
    """Independent equality-pattern replay of the frozen core751 detector."""
    def signature(row):
        first = {}
        return tuple(first.setdefault(g, i) for i, g in enumerate(row))

    minimum = 24
    cuts = [0] * len(cipher)
    for i, j, depth in prefix_lengths(cipher):
        cuts[j] = max(cuts[j], depth)
    starts = defaultdict(list)
    for message, body in enumerate(cipher):
        for offset in range(cuts[message], len(body) - minimum + 1):
            starts[signature(body[offset:offset + minimum])].append((message, offset))
    hits = []
    for cells in starts.values():
        for (i, s), (j, t) in combinations(cells, 2):
            if i == j:
                continue
            left, right = cipher[i], cipher[j]
            maximum = min(len(left) - s, len(right) - t)
            width = minimum
            while width < maximum and (signature(left[s:s + width + 1])
                                       == signature(right[t:t + width + 1])):
                width += 1
            a, b = left[s:s + width], right[t:t + width]
            if width - len(set(a)) < 3 or 4 * sum(g == h for g, h in zip(a, b)) > width:
                continue
            if s > cuts[i] and t > cuts[j] and (signature(left[s - 1:s + width])
                                                 == signature(right[t - 1:t + width])):
                continue
            hits.append((i, s, j, t, width))
    return sorted(hits)

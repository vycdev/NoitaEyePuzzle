"""Turn public practice packet positions into native hidden-letter priorities."""
from collections import defaultdict
from hashlib import sha256
import ctypes
import json

ORDERS = ("O1", "O2", "O3")
WINDOW = 9
REPEATS = 3


def relabelled_positions(ciphertext):
    """Mark matching disjoint nine-card windows with at least three repeats."""
    matches = defaultdict(list)
    for message, text in enumerate(ciphertext):
        for start in range(len(text) - WINDOW + 1):
            labels = {}
            signature = tuple(labels.setdefault(glyph, len(labels))
                              for glyph in text[start:start + WINDOW])
            if WINDOW - len(labels) >= REPEATS:
                matches[signature].append((message, start))
    starts = set()
    for windows in matches.values():
        for message, start in windows:
            if any(message != other or abs(start - index) >= WINDOW for other, index in windows):
                starts.add((message, start))
    return {(message, pos) for message, start in starts for pos in range(start, start + WINDOW)}, starts


def positions(case, order):
    hidden_by_message = [[(message, i) for i, letter in enumerate(line) if letter is None]
                         for message, line in enumerate(case.crib)]
    default = [pair for line in hidden_by_message for pair in line]
    if order == "O1":
        return [pair for line in hidden_by_message for pair in reversed(line)]
    if order == "O2":
        messages = sorted(range(len(hidden_by_message)), key=lambda i: (-len(hidden_by_message[i]), i))
        return [pair for message in messages for pair in hidden_by_message[message]]
    if order == "O3":
        repeated, _ = relabelled_positions(case.ciphertext)
        return sorted(default, key=lambda pair: pair not in repeated)
    assert order == "stock", order
    return default


def receipt(case, order):
    ranked = positions(case, order)
    matched, starts = relabelled_positions(case.ciphertext) if order == "O3" else (set(), set())
    return dict(order=order, positions=len(ranked), first_positions=ranked[:12],
                ranked_positions_sha256=sha256(json.dumps(ranked).encode()).hexdigest(),
                matched_windows=len(starts), hidden_in_windows=len(matched.intersection(ranked)))


class NativeOrder:
    def __init__(self, fixed):
        self.pointer = fixed.pointer
        lib = fixed.library
        self.install = lib.so1519_install
        self.install.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int),
                                 ctypes.POINTER(ctypes.c_int), ctypes.c_int]
        self.install.restype = None
        self.count = lib.so1519_count
        self.count.argtypes = [ctypes.c_int]
        self.count.restype = ctypes.c_uint64
        self.trace = lib.so1519_trace
        self.trace.argtypes = [ctypes.c_int, ctypes.c_int]
        self.trace.restype = ctypes.c_int

    def set(self, encoding, order):
        groups, added, representatives = [], set(), []
        if encoding.names is not None and order != "stock":
            for message, position in positions(encoding.case, order):
                edge = encoding.paths[message][position + 1]
                if edge in added or edge in encoding.known:
                    continue
                added.add(edge)
                choices = list(encoding.letters[edge].values())
                if len(choices) > 1:
                    assert all(lit > 1 for lit in choices)
                    groups.append(choices)
                    representatives.append((message, position))
        literals = [var for group in groups for var in group]
        assert len(literals) == len(set(literals))
        ends = [0]
        for group in groups:
            ends.append(ends[-1] + len(group))
        self.install(self.pointer, (ctypes.c_int * len(ends))(*ends),
                     (ctypes.c_int * len(literals))(*literals), len(groups))
        self.representatives = representatives
        self.metadata = receipt(encoding.case, order) | dict(groups=len(groups), variables=len(literals))

    def stats(self):
        changed = self.count(1)
        prefix = [[self.trace(index, field) for field in range(4)] for index in range(min(changed, 16))]
        return dict(self.metadata, encountered=self.count(0), changed=changed,
                    first_changes=[dict(old_rank=old, new_rank=new, old_var=variable, new_var=replacement,
                                        old_position=self.representatives[old], new_position=self.representatives[new])
                                   for old, new, variable, replacement in prefix])

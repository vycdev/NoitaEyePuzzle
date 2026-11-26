"""Delete known letter/glyph cells and proposed moves from W4 prefix proofs."""

from collections import Counter
import ctypes
from dataclasses import dataclass
from fractions import Fraction
from itertools import chain
from subprocess import run

from ft1578_runtime import ROOT, awake, free_disk

PROOF_SECONDS = 0.45
REFUTED, OPEN, CAPPED = "UNSAT", "NO_PROOF", "CAP"


def build(source, work):
    code = source.read_text()
    replacements = {
        ' void read(string path){\n  ifstream in(path);': ' void read(istream& in){\n  ',
        'loadtracker(trackpath);': 'if(trackpath!="-")throw runtime_error("proof does not track expansions");',
        'if(!ok){status="UNSAT";rootdone=true;rootok=false;rootfixed=fixed();rootseconds=elapsed();save_root();output();return;}':
            'if(!ok){status="UNSAT";rootdone=true;rootok=false;return;}',
    }
    for before, after in replacements.items():
        assert code.count(before) == 1, before
        code = code.replace(before, after)
    # The old file-based entry point is unused and expects the old signature.
    code = code[:code.index("template<typename Mask> int decode(int argc,char**argv)")]
    (work / "sc1823_sound_root.inc").write_text(code)
    library = work / "sc1823_proof.dylib"
    free_disk()
    run(["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations", "-dynamiclib",
         "-I", str(work), "-I", str(ROOT / "scripts"),
         str(ROOT / "scripts/sc1823_native.cpp"), "-o", str(library)], check=True, timeout=120)
    return library


@dataclass(frozen=True)
class Scope:
    cells: frozenset
    pins: frozenset


class PrefixGraph:
    def __init__(self, packet, proposal):
        self.n, self.a = packet["n"], packet["a"]
        self.sites = packet["sites"]
        self.names, self.moves = dict(packet["names"]), dict(packet["moves"])
        self.proposal = proposal
        self.lines, self.hidden = [], []
        offset = 0
        for crib, body in zip(packet["crib"], packet["ciphertext"], strict=True):
            cut = next((i for i, letter in enumerate(crib) if letter is None), len(crib))
            assert all(letter is None for letter in crib[cut:])
            self.lines.append(tuple((offset + i, crib[i], body[i]) for i in range(cut)))
            self.hidden.append(tuple(body[cut:]))
            offset += cut
        self.cells = frozenset(range(offset))

    def runs(self, cells):
        """Yield consecutive retained cells. Only runs starting at zero share the reset."""
        for line, hidden in zip(self.lines, self.hidden, strict=True):
            start = None
            for i, (cell, _, _) in enumerate(line):
                if cell in cells:
                    if start is None:
                        start = i
                elif start is not None:
                    yield start == 0, line[start:i], ()
                    start = None
            if start is not None:
                yield start == 0, line[start:], hidden

    def encode(self, scope, seconds):
        edges, observations, bans, tails = [], set(), set(), set()
        children = {}
        states = 1
        for reset, line, hidden in self.runs(scope.cells):
            state = 0 if reset else states
            states += not reset
            for i, (_, letter, glyph) in enumerate(line):
                observations.add((state, self.sites[letter], glyph))
                if i + 1 < len(line):
                    _, following, next_glyph = line[i + 1]
                    if glyph != next_glyph:
                        bans.add((letter, following))
                elif not hidden:
                    break
                key = state, letter
                if key not in children:
                    children[key] = states
                    edges.append((state, states, letter))
                    states += 1
                state = children[key]
            if hidden:
                tails.add((state, len(hidden), *hidden))

        fixed = self.moves | {x: self.proposal[x] for x in scope.pins}
        unknown = [-1] * self.n
        lines = [(self.n, self.a, 4, seconds, 1, 1350, 0), unknown,
                 *(fixed.get(x, unknown) for x in range(self.a)), self.sites,
                 (len(bans),), *sorted(bans), (states, len(edges), len(observations)),
                 *edges, *sorted(observations), (0, 0), ("-", 0, "-", "-", 20000, "-", 0, "frequent"),
                 ("names", len(self.names)), *sorted(self.names.items())]
        wire = "\n".join(" ".join(map(str, line)) for line in lines).encode()
        return wire, tuple(chain.from_iterable(sorted(tails)))


class Prover:
    def __init__(self, library, graph, deadline, seconds=PROOF_SECONDS):
        self.graph, self.deadline, self.seconds = graph, deadline, seconds
        self.prove = ctypes.CDLL(str(library)).sc1823_prove
        self.prove.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.POINTER(ctypes.c_int), ctypes.c_int]
        self.prove.restype = ctypes.c_int
        self.saved = {}
        self.counts = Counter()

    def __call__(self, scope):
        if scope in self.saved:
            self.counts["CACHE_HIT"] += 1
            return self.saved[scope]
        if awake() + self.seconds >= self.deadline:
            raise TimeoutError("prefix proof stage reached its awake deadline")
        wire, tails = self.graph.encode(scope, self.seconds)
        args = (ctypes.c_int * len(tails))(*tails)
        verdict = self.prove(self.graph.n, wire, args, len(tails))
        if verdict not in (0, 1, 2):
            raise RuntimeError(f"native prefix proof returned {verdict}")
        status = (OPEN, REFUTED, CAPPED)[verdict]
        self.saved[scope] = status
        self.counts[status] += 1
        return status


def remove(scope, kind, items):
    if kind == "cells":
        return Scope(scope.cells.difference(items), scope.pins)
    return Scope(scope.cells, scope.pins.difference(items))


def shrink(prove, original):
    """Try blocks first, then certify the surviving single deletions at a fixed point."""
    initial = prove(original)
    if initial != REFUTED:
        return initial, None, {}
    scope = original

    def blocks(kind, items):
        nonlocal scope
        if not items:
            return
        proposal = remove(scope, kind, items)
        if prove(proposal) == REFUTED:
            scope = proposal
        elif len(items) > 1:
            halfway = len(items) // 2
            blocks(kind, items[:halfway])
            blocks(kind, items[halfway:])

    for kind in ("cells", "pins"):
        blocks(kind, sorted(getattr(scope, kind)))
    while True:
        start = scope
        deletions = {}
        for kind in ("cells", "pins"):
            for item in sorted(getattr(scope, kind)):
                proposal = remove(scope, kind, (item,))
                verdict = prove(proposal)
                if verdict == REFUTED:
                    scope = proposal
                else:
                    deletions[kind, item] = verdict
        if scope == start:
            assert prove(scope) == REFUTED
            return initial, scope, deletions


def rank(common, cores, suffix_score):
    """Credit each distinct proof once, giving small sets of blamed rows more weight."""
    votes = dict.fromkeys(common, Fraction())
    for core in set(cores):
        for row in core.pins:
            votes[row] += Fraction(1, len(core.pins))

    def ordering(objectives):
        ordered = sorted(common, key=lambda row: (objectives[row], -row), reverse=True)
        ranks = {row: 1 + sum(value > objectives[row] for value in objectives.values()) +
                 (sum(value == objectives[row] for value in objectives.values()) - 1) / 2
                 for row in common}
        return ordered, ranks

    core_order, core_ranks = ordering(votes)
    order, ranks = ordering({row: (votes[row], suffix_score[row]) for row in common})
    return dict(order=order, core_order=core_order,
                rows={row: dict(core_weight=str(votes[row]), suffix_gain=suffix_score[row],
                                core_rank=core_ranks[row], rank=ranks[row]) for row in common})

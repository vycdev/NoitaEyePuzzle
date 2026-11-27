"""Count single-row W4 completions under reset, glyph and sparse-copy constraints."""

import ctypes
from itertools import accumulate, chain, permutations
from math import comb
from random import Random
import subprocess
from time import process_time

import numpy as np

from cp1876_pilot import clean_prefix, cuts
from ds1484_packets import encrypt
from ft1578_runtime import ROOT
from ls1812_rows import RowList
from rg1797_rows import constraints
from w83_1758_build import replace_once
from wr1784_rule import bans, row_legal

SOURCE = ROOT / "scripts/ls1812_rows.cpp"
MENU_LIMIT = 256
ROW_SECONDS = 12


def build(directory):
    """Use the step 1812 complete enumerator with its sparse-crib checks filled in."""
    code = SOURCE.read_text()
    code = replace_once(code, "const int *sites_, const int *text_, const int *cipher_, const int *held,",
                        "const int *sites_, const int *text_, const int *cipher_, const int *held,\n"
                        "         const int *names, int named,")
    code = replace_once(code, "        // Before the first target",
                        "        for (int i = 0; i < named; ++i)\n"
                        "            consistent &= base.observe(names[2*i], names[2*i+1]);\n"
                        "        // Before the first target")
    code = replace_once(code, "                    if (x < 0)\n",
                        "                    if (x < 0 || (text[at] >= 0 && x != text[at]))\n")
    code = replace_once(code, "                    if (names.glyph[from] >= 0)\n",
                        "                    if (names.glyph[from] >= 0 || (text[at] >= 0 && x != text[at]))\n")
    code = replace_once(code, "double seconds, int *output, int *tried) {",
                        "double seconds, int *output, int *tried,\n"
                        "                           const int *names, int named, int *accepted) {")
    code = replace_once(code, "sites, text, cipher, held, seconds);",
                        "sites, text, cipher, held, names, named, seconds);")
    code = replace_once(code, "    *tried = listing.tried;",
                        "    *tried = listing.tried;\n    *accepted = listing.count;")
    source = directory / "am1894_sparse.cpp"
    source.write_text(code)
    library = directory / "am1894_sparse.dylib"
    subprocess.run(["clang++", "-O3", "-std=c++17", "-Wall", "-Wextra", "-Werror", "-dynamiclib",
                    str(source), "-o", str(library)], check=True, timeout=120)
    return source, library


class Counter(RowList):
    def __init__(self, library):
        super().__init__(library)
        ints = np.ctypeslib.ndpointer(np.intc, flags="C_CONTIGUOUS")
        self.call.argtypes += [ints, ctypes.c_int, ctypes.POINTER(ctypes.c_int)]

    def list(self, packet, rows, target, *, hidden=True, seconds=ROW_SECONDS,
             limit=MENU_LIMIT, only=None):
        """Project complete legal keys onto one row while holding the other rows fixed."""
        started = process_time()
        n, a, sites = (packet[key] for key in ("n", "a", "sites"))
        held = {x: row for x, row in enumerate(rows) if x != target}
        if not hidden:
            packet = clean_prefix(packet)
        fixed = dict(packet["moves"])
        known = bans(packet["crib"], packet["ciphertext"], a)
        if any(not row_legal(row, x, sites, n, known[x]) or
               (x in fixed and list(row) != fixed[x]) for x, row in held.items()):
            return [], dict(status="EXACT", count=0, lower_bound=0, tested=0,
                            reason="held row violates supplied W4 restrictions", cpu_seconds=0)
        if target in fixed:
            if only is not None and list(only) != fixed[target]:
                return [], dict(status="EXACT", count=0, lower_bound=0, tested=0,
                                reason="specified replacement violates fixed row", cpu_seconds=0)
            only = fixed[target]
        anchored = clean_prefix(packet)
        problem = constraints(anchored, held, target)
        for y in known[target]:
            problem.allowed[sites[y], (sites[target] - 1) % n] = 0
        accepted = ctypes.c_int()
        tried = ctypes.c_int()
        output = np.empty((limit, n), dtype=np.intc)
        if only is not None:
            if not problem.accepts(list(only)):
                return [], dict(status="EXACT", count=0, lower_bound=0, tested=0,
                                reason="replacement violates a necessary supplied constraint", cpu_seconds=0)
            problem.allowed.fill(0)
            problem.allowed[np.arange(n), only] = 1
        if problem.detail["anchor_conflicts"]:
            code = 0
        else:
            beginnings = list(accumulate(map(len, packet["crib"]), initial=0))
            ends = [start + cut for start, cut in zip(beginnings, cuts(packet["crib"]))]
            arrays = (beginnings, ends, sites,
                      list(chain.from_iterable([-1 if x is None else x for x in body]
                                               for body in packet["crib"])),
                      list(chain.from_iterable(packet["ciphertext"])), rows)
            arrays = [np.asarray(array, dtype=np.intc) for array in arrays]
            names = np.asarray(packet["names"], dtype=np.intc)
            code = self.call(n, a, target, len(ends), problem.width, limit, *arrays, problem.allowed,
                             problem.states, problem.terms, len(problem.terms), hidden, seconds,
                             output, ctypes.byref(tried), names, len(names), ctypes.byref(accepted))
        if code < -2 or code == -1:
            raise ValueError(f"W4 enumeration error {code}")
        count = accepted.value
        assert code in (count, -2)
        status = "TIME_CAPPED" if code == -2 else "COUNT_CAPPED" if count > limit else "EXACT"
        values = output[:min(count, limit)].tolist()
        return values, dict(status=status, count=count if status == "EXACT" else None, lower_bound=count,
                            tested=tried.value, anchors=problem.detail["fixed_prefix_reads"],
                            anchor_conflicts=problem.detail["anchor_conflicts"],
                            cpu_seconds=round(process_time() - started, 6))


def local_count(packet, x):
    """Exact width-four count using only constraints on this row's observed arcs."""
    n, sites = packet["n"], packet["sites"]
    known = bans(packet["crib"], packet["ciphertext"], packet["a"])[x]
    fixed = dict(packet["moves"])
    if x in fixed or x == 0:
        return int(row_legal(fixed.get(x, list(range(n))), x, sites, n, known))
    total = 1 + comb(n, 2) + 2 * comb(n, 3) + 9 * comb(n, 4)
    per_off_diagonal = 1 + comb(n - 2, 1) + 3 * comb(n - 2, 2)
    if (sites[x] - 1) % n in {sites[y] for y in known}:
        return (n - len(known)) * per_off_diagonal
    return total - len(known) * per_off_diagonal


def toy_checks(native):
    """Compare with independently replayed complete move/reset permutations."""
    rng = Random(18940001)
    checked = sparse = controls = 0
    for n in (4, 5, 6):
        sites = [0, n - 1]
        all_decks = list(permutations(range(n)))
        identity = list(range(n))
        choices = [list(row) for row in all_decks if sum(i != x for i, x in enumerate(row)) <= 4]
        for trial in range(4):
            q = rng.choice(all_decks)
            actual = [identity, rng.choice(choices)]
            text = [[rng.randrange(2) for _ in range(k)] for k in (5, 6)]
            cipher = encrypt(text, q, actual, sites)
            if trial == 3:
                cipher[1][-1] = (cipher[1][-1] + 1) % n
            crib = [[x if i == 0 or i >= 3 and rng.randrange(2) else None
                     for i, x in enumerate(body)] for body in text]
            packet = dict(n=n, a=2, sites=sites, names=[[0, q[0]]] if trial % 2 else [],
                          moves=[[0, identity]], ciphertext=cipher, crib=crib)
            expected = set()
            known = bans(crib, cipher, 2)[1]
            eligible = [row for row in choices if row_legal(row, 1, sites, n, known)]
            assert len(eligible) == local_count(packet, 1)
            for row in eligible:
                for reset in all_decks:
                    if packet["names"] and reset[0] != q[0]:
                        continue
                    checked += 1
                    if literal_fits(packet, reset, [identity, row]):
                        expected.add(tuple(row))
            actual_rows, info = native.list(packet, actual, 1)
            assert info["status"] == "EXACT" and set(map(tuple, actual_rows)) == expected, (n, trial, info)
            one, direct = native.list(packet, actual, 1, only=actual[1])
            assert direct["status"] == "EXACT" and bool(one) == (tuple(actual[1]) in expected)
            prefix_rows, prefix_info = native.list(packet, actual, 1, hidden=False)
            assert prefix_info["status"] == "EXACT" and expected <= set(map(tuple, prefix_rows))
            sparse += sum(x is not None for body in crib for x in body[2:])
            controls += 1
    return dict(decks=controls, sparse_cells=sparse, independently_replayed_schedules=checked,
                direct_membership_checks=controls, prefix_supersets=controls)


def literal_fits(packet, reset, moves):
    for body, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
        deck = list(reset)
        for glyph, specified in zip(body, crib, strict=True):
            possible = [x for x, site in enumerate(packet["sites"]) if deck[site] == glyph]
            if not possible or specified is not None and possible[0] != specified:
                return False
            position = possible[0]
            rotated = deck[1:] + deck[:1]
            deck = [rotated[source] for source in moves[position]]
    return True

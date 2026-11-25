"""Sound adjacent-glyph constraints for an explicit W4 practice layout."""

from collections import defaultdict
from contextlib import ExitStack, contextmanager
import ctypes
from math import comb
from unittest.mock import patch

from ft1578_runtime import ROOT
from lw1780_layout import native_request, physical
from w83_1758_build import replace_once

WORK = ROOT / "generated/w4repair_1784"
OUT = ROOT / "results/w4repair_1784_20261125"
ASSETS = WORK / "assets"
SOUND_ROOT = ASSETS / "sound-root.dylib"


def bans(crib, ciphertext, alphabet):
    """Only an observed unequal glyph pair can forbid its supplied arc."""
    result = [set() for _ in range(alphabet)]
    for text, glyphs in zip(crib, ciphertext, strict=True):
        for x, y, left, right in zip(text, text[1:], glyphs, glyphs[1:]):
            if x is not None and y is not None and left != right:
                result[x].add(y)
    return tuple(tuple(sorted(row)) for row in result)


def row_legal(row, x, sites, n, known_bans=()):
    return (len(row) == n and sorted(row) == list(range(n))
            and sum(i != old for i, old in enumerate(row)) <= (4 if x else 0)
            and all((row[sites[y]] + 1) % n != sites[x] for y in known_bans))


def request(case, path, cap):
    native_request(4, case, path, cap)
    lines = path.read_text().splitlines(keepends=True)
    pairs = [(x, y) for x, ys in enumerate(bans(case.crib, case.ciphertext, case.a)) for y in ys]
    lines.insert(case.a + 3, f"{len(pairs)}\n" + "".join(f"{x} {y}\n" for x, y in pairs))
    path.write_text("".join(lines))


def conditional_pairs(pool, before, after):
    """Forbid a same-card arc only under the selected consecutive letters."""
    added = 0
    for x, left in before.items():
        for y, right in after.items():
            arc = pool.moves[x].inverse[pool.readers[y]].get(pool.readers[x], pool.false)
            if arc != pool.false:
                pool.formula.add(-left, -right, -arc)
                added += 1
    return added


@contextmanager
def exact():
    """Replace just the W4 arc filter and guard each materialized hidden pair."""
    import ch1704_native
    import ch1704_solver
    import kn25_1493_eager as eager
    import nm1399_run
    import rr1702_solver
    import sc1409_sat
    import sp1710_search
    import w83_1758_sat as wide
    from dc1483_lean import CompactPool
    from hw1772_worker import wide_repair
    from sc1409_replay_sat import FALSE
    from s83_1739_work import replace
    from wt1694_solver import stock

    base_variables = replace(wide.key_variables, ((
        "                if new in case.readers and old == case.readers[letter]:\n                    continue\n", ""),))

    def variables(formula, case, root):
        return base_variables(formula, case, root, 4)

    class SoundPool(wide.WidePool):
        width_limit = 4
        false = FALSE
        move_deck = CompactPool.move_deck

        def compact_suffix(self, edge, choices):
            if choices:
                return CompactPool.compact_suffix(self, edge, choices)
            self.decks[edge] = self.decks[edge[:-1]]

        def emit(self, edge):
            first = edge not in self.letters
            choices = super().emit(edge)
            parent = edge[:-1]
            if first and parent and parent[-1] != edge[-1] and parent in self.letters:
                with self.formula.section("adjacent_distinct_glyphs"):
                    count = conditional_pairs(self, self.letters[parent], choices)
                self.topology["adjacent_distinct_glyph_clauses"] += count
            return choices

    def layout(mode, case, root):
        return SoundPool, (0,), {}, True, {}

    # The old structural filter also appears in fixed-row validation and replay.
    def structural(row, x, sites, n):
        return row_legal(row, x, sites, n)

    def replay(packet, key, text, names=None, moves=None):
        return physical(dict(packet, sites=list(packet["readers"]),
                             names=sorted((names or {}).items()), moves=sorted((moves or {}).items())),
                        dict(key, plaintext=text), frozen_law=False)

    def decode(packet, key):
        replay(packet, key, key["plaintext"])
        return bytes(x for line in key["plaintext"] for x in line)

    with wide_repair(), ExitStack() as stack:
        for module, attr, value in (
            (ch1704_native, "prefix_packet", request),
            (sc1409_sat, "key_variables", variables),
            (eager, "compact_layout", layout),
            (sp1710_search, "compact_layout", layout),
            (rr1702_solver, "legal_row", structural),
            (ch1704_solver, "legal_row", structural),
            (rr1702_solver, "physical", replay),
            (nm1399_run, "legal_row", lambda row, n, sites, x: structural(row, x, sites, n)),
            (eager, "replay", decode),
            (stock, "replay", decode),
        ):
            stack.enter_context(patch.object(module, attr, value))
        # The inherited copy of restrict_root binds its legality function in a
        # separate namespace. Keep its certified width and replace that binding.
        for function in {rr1702_solver.restrict_root, ch1704_solver.restrict_root}:
            stack.enter_context(patch.dict(function.__globals__, legal_row=structural))
        yield


def root_source(old):
    old = replace_once(old,
        "  for(int x=0;x<a;++x)for(int j=0;j<a;++j)ok=reduce(ix(x,readers[j]),full&~(Mask(1)<<readers[x]))&&ok;\n", "")
    old = replace_once(old, "  int edges,obs;in>>states>>edges>>obs;",
        """  int pair_count;in>>pair_count;
  vector<pair<int,int>> bans(pair_count);
  for(auto& [x,y]:bans)if(!(in>>x>>y)||x<0||x>=a||y<0||y>=a)
   throw runtime_error("invalid supplied distinct-glyph pair");
  int edges,obs;in>>states>>edges>>obs;""")
    return replace_once(old, "  for(int i=0;i<obs;++i)", """  for(auto [x,y]:bans)
   ok=reduce(ix(x,readers[y]),full&~(Mask(1)<<readers[x]))&&ok;
  for(int i=0;i<obs;++i)""")


def rank_source():
    code = (ROOT / "scripts/w83_1758_rank.cpp").read_text()
    code = replace_once(code, "const int* readers, int reader_count,",
                        "const int* banned_sites, int banned_count, int forbidden,")
    code = replace_once(code, "for (int i = 0; i < reader_count; ++i) is_reader[readers[i]] = true;\n"
                              "    const int forbidden = (readers[letter] + n - 1) % n;",
                        "for (int i = 0; i < banned_count; ++i) is_reader[banned_sites[i]] = true;")
    return code


def ranking(packet):
    """Keep the existing score, width, tie rules and menu size."""
    import numpy as np
    import wt1694_solver
    from ds1484_packets import legal_row as old_legal
    import ds1484_packets
    import ji1728_continue

    known_bans = bans(packet["crib"], packet["ciphertext"], packet["a"])
    ints = np.ctypeslib.ndpointer(np.intc, flags="C_CONTIGUOUS")
    doubles = np.ctypeslib.ndpointer(np.float64, flags="C_CONTIGUOUS")
    native = ctypes.CDLL(str(ASSETS / "sound-rank.dylib")).w83_rank
    native.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ints, ctypes.c_int,
                       ctypes.c_int, doubles, ctypes.c_int, ints]
    native.restype = ctypes.c_int

    def rank(n, letter, sites, a, weights, limit, mode, seed, truth, output, count):
        assert mode == 0 and n == 83 and 0 < limit <= 128
        forbidden_sites = np.asarray([sites[y] for y in known_bans[letter]], dtype=np.intc)
        total = 1 if letter == 0 else (
            1 + comb(n, 2) + 2 * comb(n, 3) + 9 * comb(n, 4) -
            len(forbidden_sites) * (1 + (n - 2) + 3 * comb(n - 2, 2)))
        count._obj.value = total
        size = native(n, 4, letter, forbidden_sites, len(forbidden_sites),
                      (sites[letter] - 1) % n, weights, min(limit, total), output)
        assert size == min(limit, total)
        return size

    original_init = wt1694_solver.NativeRanking.__init__

    def init(self):
        original_init(self)
        self.rank = rank

    def checked_row(row, x, sites, n):
        return row_legal(row, x, sites, n, known_bans[x])

    assert ji1728_continue.legal_row in (old_legal, checked_row)
    wt1694_solver.NativeRanking.__init__ = init
    ds1484_packets.legal_row = ji1728_continue.legal_row = checked_row

    return known_bans


def proposal_masks(known_bans):
    """Adapt the three frozen initializer call sites to packet evidence."""
    import ast
    import ji1728_continue
    import ji1728_joint
    import ms1705_worker
    import wt1694_solver

    # This archived initializer is loaded by several proposal starts. Make its
    # partial permutation mask use the same observed pair ban as the ranker.
    path = ROOT / "scripts/rx1254_soft.py"
    node = next(node for node in ast.parse(path.read_text()).body
                if isinstance(node, ast.FunctionDef) and node.name == "initialise")
    source = ast.unparse(node)
    source = replace_once(source,
        "list(range(0, 81, 3)) if (n, a) == (83, 27) else [n * i // a for i in range(a)]",
        "model_banks(n, a)")
    source = replace_once(source, "mask[j, rs, rs[j]] = 0",
                          "mask[j, [rs[y] for y in known_bans[j]], rs[j]] = 0")

    def bind(scope):
        scope["known_bans"] = known_bans
        exec(compile(source, str(path), "exec"), scope)
        return scope

    original_scope = ji1728_joint.floor_scope
    ji1728_joint.floor_scope = ji1728_continue.floor_scope = lambda case: bind(original_scope(case))

    original_start = ms1705_worker.start

    def start(*args):
        import ms1705_moves

        scope = ms1705_moves.archived_scope
        with patch.object(ms1705_moves, "archived_scope", lambda case: bind(scope(case))):
            original_start(*args)

    ms1705_worker.start = start
    # The archive fallback dynamically executes its adapted initializer.
    smooth = wt1694_solver.smooth
    from s83_1739_work import replace

    patched = replace(smooth, ((
        '    exec(text.replace(old, "model_banks(n, a)"), scope)', '    bind(scope)'),))
    patched.__globals__["bind"] = bind

    def smooth_with_current_limit(case, destination):
        # The work scheduler changes this setting after installing the native adapter.
        patched.__globals__["SMOOTH_SECONDS"] = wt1694_solver.SMOOTH_SECONDS
        return patched(case, destination)

    wt1694_solver.smooth = smooth_with_current_limit

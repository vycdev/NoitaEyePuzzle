"""Exact batched scoring for the 32-clock literal reset screen."""
from collections import Counter
import ctypes as ct
from contextlib import AbstractContextManager
from functools import cache
import hashlib
import os
from random import Random
import subprocess

from kr2090_pool import INPUT, OUT, ROOT, WORK, describe, recipe, word_lists
import kf2088_run as historical

N = 83
CELLS = 179
ADVANCES = 82
IDENTITY = bytes(range(N))
CLOCKS = historical.TIMES
TOTAL = 34_561_994
SOURCE = ROOT/'scripts/kr2090_score.cpp'
LIBRARY = WORK/'kr2090.dylib'
U8 = ct.c_uint8
U8P = ct.POINTER(U8)
I32P = ct.POINTER(ct.c_int)


def seed(*parts):
    return int.from_bytes(hashlib.sha256('/'.join(('kr2090-v1', *map(str, parts))).encode()
                                         ).digest()[:16], 'big')


def renames(draws, *parts):
    rng = Random(seed('global-relabel', *parts))
    return [bytes(rng.sample(range(N), N)) for _ in range(draws)]


def design(glyphs, permutations):
    glyphs = glyphs[:CELLS]
    assert len(glyphs) == CELLS
    assert all(sorted(perm) == list(IDENTITY) for perm in permutations)
    return b''.join(glyphs.translate(perm+bytes(range(N, 256))) for perm in permutations)


def build():
    h = historical
    h.environment(WORK/'tmp')
    subprocess.run(['clang++', '-O3', '-std=c++17', '-ffp-contract=off',
                    '-Wno-deprecated-declarations', '-dynamiclib', str(SOURCE), '-o', str(LIBRARY)],
                   check=True, timeout=60)


class Hit(ct.Structure):
    _fields_ = [('score', ct.c_int), ('index', ct.c_int), ('advance', ct.c_int)]


@cache
def library():
    dll = ct.CDLL(str(LIBRARY))
    for name, result, args in (
        ('open', ct.c_void_p, (ct.c_char_p, ct.c_char_p)),
        ('close', None, (ct.c_void_p,)),
        ('size', ct.c_size_t, (ct.c_void_p,)),
        ('ranks', None, (ct.c_void_p, I32P, ct.c_int, U8P, ct.POINTER(ct.c_uint32))),
        ('scan', None, (ct.c_char_p, ct.c_char_p, ct.c_int, ct.c_char_p, ct.c_int,
                        ct.c_int, U8P, U8P, I32P)),
        ('block', None, (ct.c_void_p, ct.c_char_p, ct.c_char_p, ct.c_int,
                         ct.c_int, ct.c_int, ct.c_int, U8P, ct.POINTER(Hit), I32P)),
    ):
        fn = getattr(dll, f'kr2090_{name}')
        fn.argtypes, fn.restype = args, result
    return dll


class Pool(AbstractContextManager):
    def __init__(self):
        self.dll = library()
        self.handle = self.dll.kr2090_open(os.fsencode(INPUT), os.fsencode(WORK/'native-replay.bin'))
        if not self.handle:
            raise RuntimeError('Could not regenerate the reset deck stream')
        self.count = self.dll.kr2090_size(self.handle)

    def __exit__(self, *exc):
        self.dll.kr2090_close(self.handle)
        return False

    def ranks(self, indices, include_ids=False):
        count = len(indices)
        ranks = (U8*(N*count))()
        orders = (ct.c_uint32*count)() if include_ids else None
        self.dll.kr2090_ranks(self.handle, (ct.c_int*count)(*indices), count, ranks, orders)
        return bytes(ranks), list(orders) if include_ids else None

    def full(self, rows, limit, *, workers=2, top=False, cutoffs=None, block=25000,
             restore=None, checkpoint=None):
        assert len(rows)%CELLS == 0
        draws = len(rows)//CELLS
        state = restore or dict(index=0, scores=[0]*draws, top=[])
        maxima = (U8*draws)(*state['scores'])
        cutoffs = (ct.c_int*draws)(*cutoffs) if cutoffs else None
        hits = (Hit*10)() if top else None
        leaders = [tuple(row) for row in state['top']]
        for start in range(state['index'], self.count, block):
            if cutoffs and all(cutoff and maxima[i] >= cutoff for i, cutoff in enumerate(cutoffs)):
                return dict(index=start, scores=list(maxima), top=leaders, threshold_complete=True)
            historical.tick(limit)
            length = min(block, self.count-start)
            self.dll.kr2090_block(self.handle, rows, CLOCKS, draws, start, length, workers,
                                  maxima, hits, cutoffs)
            if hits:
                leaders = sorted(leaders+[(h.score, h.index, h.advance) for h in hits],
                                 key=lambda row: (-row[0], row[1], row[2]))[:10]
            if checkpoint:
                checkpoint(dict(index=start+length, scores=list(maxima), top=leaders))
        return dict(index=self.count, scores=list(maxima), top=leaders)


def scan(rows, ranks, *, table=False, workers=2, cutoffs=None, initial=None):
    assert len(rows)%CELLS == len(ranks)%N == 0
    draws, decks = len(rows)//CELLS, len(ranks)//N
    maxima = (U8*draws)(*(initial or [0]*draws))
    table = (U8*(draws*decks*ADVANCES))() if table else None
    cutoffs = (ct.c_int*draws)(*cutoffs) if cutoffs else None
    library().kr2090_scan(rows, CLOCKS, draws, ranks, decks, workers, maxima, table, cutoffs)
    return list(maxima), bytes(table) if table is not None else None


def independent(glyphs, rank, advance):
    bins = Counter((rank[g]-advance*t)%N for g, t in zip(glyphs[:CELLS], CLOCKS, strict=True))
    return sum(sorted(bins.values(), reverse=True)[:27])


def annotated_top(pool, hits, glyphs):
    origins = historical.read(INPUT/'origins.json')
    words, frequent = word_lists()
    ranks, ids = pool.ranks([i for _, i, _ in hits], include_ids=True)
    rows = []
    for j, (score, i, d) in enumerate(hits):
        rank = ranks[j*N:(j+1)*N]
        order = ids[j]
        source = describe(order, origins, words, frequent)
        assert score == independent(glyphs, rank, d)
        if order//recipe.STRIDE >= 4:
            mode = source[3] if order//recipe.STRIDE == 6 else source[2]
            spelling = source[4] if order//recipe.STRIDE == 6 else source[3]
            assert rank == historical.old.rank_map(recipe.old_menu.recast(spelling, mode))
        rows.append(dict(coverage=score, deck_index=i, advance=d, declaration_id=order,
                         source=source, rank=list(rank), reset=historical.old.reset(rank, d)))
    return rows

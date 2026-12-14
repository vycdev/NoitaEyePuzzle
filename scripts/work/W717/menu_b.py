"""W717 Menu B: every columnar keyword pattern of length 2..8 (ordered partitions), 16 cells each.

Vectorized slot-by-card engine (numpy). Width test: stop at first top read or 38th distinct rank over the packet.
Rejoin test: tau fixed points (E1/W1 same slot) for the window glyphs at c29 and c37.
Usage: python -I menu_b.py build | run [packet.bin] [tag]
"""
import json
import sys
import time
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w717lib as w

OUT = w.HERE / 'out'
CELLS = list(product(('label', 'deck'), (9, 82), ('gather', 'scatter'), (1, 3)))


def build():
    t0 = time.time()
    seen = {}
    lengths = {}
    for L in range(2, 9):
        for b in w.ordered_partitions(L):
            p = w.from_blocks(b)
            if p not in seen:
                seen[p] = (L, b)
            lengths[L] = lengths.get(L, 0) + 1
    perms = list(seen)
    aff = np.array([w.is_affine(p) for p in perms], dtype=np.uint8)
    arr = np.frombuffer(b''.join(perms), dtype=np.uint8).reshape(-1, 83)
    (OUT / 'dirs.bin').write_bytes(arr.tobytes())
    (OUT / 'dirs_affine.bin').write_bytes(aff.tobytes())
    with (OUT / 'dirs_origin.tsv').open('w') as f:
        for p in perms:
            L, b = seen[p]
            f.write('%d\t%s\n' % (L, ''.join(map(str, b))))
    info = dict(patterns=lengths, patterns_total=sum(lengths.values()), distinct=len(perms),
                affine=int(aff.sum()), seconds=round(time.time() - t0, 1))
    (OUT / 'menu_b_build.json').write_text(json.dumps(info, indent=1) + '\n')
    print(info)


def cell_tables(assign, stop, orient, perms):
    pos0, dest = w.materials2(stop)
    base = w.inverse(pos0)
    if orient == 'gather':
        M = np.frombuffer(b''.join(dest), dtype=np.uint8).reshape(83, 83)
    else:
        M = np.frombuffer(b''.join(w.inverse(d) for d in dest), dtype=np.uint8).reshape(83, 83)
    N = perms.shape[0]
    dm = np.empty((N, 83), dtype=np.uint8)
    rowidx = np.broadcast_to(np.arange(83, dtype=np.uint8), (N, 83))
    cards = perms if assign == 'label' else np.frombuffer(base, dtype=np.uint8)[perms]
    np.put_along_axis(dm, cards.astype(np.int64), rowidx, axis=1)
    return np.frombuffer(pos0, dtype=np.uint8), M, dm


def start_pos(pos0, start):
    p = bytearray(pos0)
    if start == 3:
        top = p.index(0)
        p[top], p[5] = p[5], 0
    return np.frombuffer(bytes(p), dtype=np.uint8)


def step(pos, g, M, dm_act):
    r = pos[:, g].copy()
    shifted = np.where(pos == r[:, None], 0, pos + (pos < r[:, None])).astype(np.uint8)
    moved = M[dm_act[:, g]]
    return np.take_along_axis(moved, shifted.astype(np.int64), axis=1), r


def width_test(msgs, start, pos0, M, dm):
    N = dm.shape[0]
    kind = np.zeros(N, np.uint8)
    panel = np.full(N, 255, np.uint8)
    cidx = np.full(N, 255, np.uint8)
    cnt = np.zeros(N, np.uint8)
    act = np.arange(N)
    seen = np.zeros((N, 83), bool)
    sp = start_pos(pos0, start)
    for i, m in enumerate(msgs):
        pos = np.broadcast_to(sp, (len(act), 83)).copy()
        dma = dm[act]
        for t in range(start, len(m)):
            if len(act) == 0:
                break
            g = m[t]
            r = pos[:, g]
            top = r == 0
            sa = seen[act, r]
            newc = cnt[act] + (~sa)
            over = (~top) & (newc >= 38)
            dead = top | over
            ok = ~dead
            # record survivors' rank
            seen[act[ok], r[ok]] = True
            cnt[act[ok]] = newc[ok]
            if dead.any():
                d = act[dead]
                kind[d] = np.where(top[dead], 1, 2)
                panel[d] = i
                cidx[d] = t
                cnt[act[over]] = 38
                act = act[ok]
                pos = pos[ok]
                dma = dma[ok]
                r = r[ok]
            if len(act) == 0:
                break
            shifted = np.where(pos == r[:, None], 0, pos + (pos < r[:, None])).astype(np.int64)
            pos = np.take_along_axis(M[dma[:, g]], shifted, axis=1)
    return kind, panel, cidx, cnt


def rejoin_test(msgs, start, pos0, M, dm):
    """Leading count of tau-fixed window glyphs at c29 (4) and c37 (13); 255 if a top read happened first."""
    N = dm.shape[0]
    sp = start_pos(pos0, start)
    snaps = {}
    for name, m in (('E1', msgs[0]), ('W1', msgs[1])):
        pos = np.broadcast_to(sp, (N, 83)).copy()
        bad = np.zeros(N, bool)
        for t in range(start, 37):
            if t in (29,):
                snaps[(name, t)] = pos.copy()
            g = m[t]
            r = pos[:, g]
            bad |= r == 0
            shifted = np.where(pos == r[:, None], 0, pos + (pos < r[:, None])).astype(np.int64)
            pos = np.take_along_axis(M[dm[:, g]], shifted, axis=1)
        snaps[(name, 37)] = pos
        snaps[(name, 'bad')] = bad
    bad = snaps[('E1', 'bad')] | snaps[('W1', 'bad')]
    out = []
    for lo, hi in w.WINDOWS:
        a, b = snaps[('E1', lo)], snaps[('W1', lo)]
        glyphs = list(msgs[0][lo:hi + 1])
        assert glyphs == list(msgs[1][lo:hi + 1])
        fixed = np.stack([a[:, g] == b[:, g] for g in glyphs], axis=1)
        lead = np.where(fixed.all(axis=1), len(glyphs), np.argmin(fixed, axis=1)).astype(np.uint8)
        lead[bad] = 255
        tot = fixed.sum(axis=1).astype(np.uint8)
        tot[bad] = 255
        out += [lead, tot]
    return out


def run(packet=None, tag='eyes', limit=None):
    t0 = time.time()
    perms = np.frombuffer((OUT / 'dirs.bin').read_bytes(), dtype=np.uint8).reshape(-1, 83)
    if limit:
        perms = perms[:limit]
    if packet is None:
        msgs = w.messages()
    else:
        msgs = json.loads(Path(packet).read_text())['messages']
        msgs = [bytes(m) for m in msgs]
    N = perms.shape[0]
    res = np.zeros((len(CELLS), N, 8), np.uint8)
    for ci, (assign, stop, orient, start) in enumerate(CELLS):
        pos0, M, dm = cell_tables(assign, stop, orient, perms)
        kind, panel, cidx, cnt = width_test(msgs, start, pos0, M, dm)
        res[ci, :, 0], res[ci, :, 1], res[ci, :, 2], res[ci, :, 3] = kind, panel, cidx, cnt
        if packet is None or 'rejoin' in tag:
            l1, t1, l2, t2 = rejoin_test(msgs, start, pos0, M, dm)
            res[ci, :, 4], res[ci, :, 5], res[ci, :, 6], res[ci, :, 7] = l1, t1, l2, t2
        print(tag, ci, assign, stop, orient, start, 'survivors', int((kind == 0).sum()),
              'top', int((kind == 1).sum()), round(time.time() - t0, 1), flush=True)
    (OUT / ('menu_b_numpy_%s.bin' % tag)).write_bytes(res.tobytes())
    return res


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        build()
    else:
        packet = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != '-' else None
        tag = sys.argv[3] if len(sys.argv) > 3 else 'eyes'
        limit = int(sys.argv[4]) if len(sys.argv) > 4 else None
        run(packet, tag, limit)

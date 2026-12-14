"""W706 independent proof verifier (separate from cert.cpp).

Physical decks: deck is a list slot -> card, start deck = list(range(n)) (panels are normalized labels), lookups by
list.index, gather new[j] = old[q[j]]. Domains are recomputed here from the menu and the safety flag.

Proof grammar (preorder lines):  L m            leaf: panel m fails under the path bindings
                                 B r c          branch on reader slot r with c children, each child = "K k" + node
A proof is valid iff every leaf reached under its path holds and every branch on an unbound reader lists exactly the
actions of dom(r); on a reader already bound on the path only the child for the bound action is checked.
"""
import sys
import time


class VerifyFail(Exception):
    pass


class Timeout(Exception):
    pass


def legal_actions(r, menu, readers, safe):
    out = []
    for i, q in enumerate(menu):
        if safe:
            images = {q[x] for x in readers}
            if r in images:
                continue
        out.append(i)
    return out


def panel_fails(panel, path, menu, readers_set, n):
    """True iff simulating `panel` under `path` puts an observed card on a non-reader slot before an unbound reader
    is needed and before the panel ends."""
    deck = list(range(n))
    last = len(panel) - 1
    for t, card in enumerate(panel):
        slot = deck.index(card)
        if slot not in readers_set:
            return True
        if t == last:
            return False
        if slot not in path:
            return False
        q = menu[path[slot]]
        deck = [deck[q[j]] for j in range(n)]
    return False


def verify_proof(lines, n, readers, menu, safe, panels, time_cap=10.0):
    """Proof file: zero or more lemma sections "LEMMA id npairs r1 k1 ..." + node, then "MAIN" + node.
    Node grammar: "L m" | "J id" | "B r c" followed by c times ("K k" node).
    A lemma is verified once under exactly its own bindings; "J id" is valid iff that lemma was verified
    earlier and all its bindings hold on the current path. Returns stats or raises VerifyFail / Timeout."""
    t0 = time.perf_counter()
    readers_set = set(readers)
    doms = {r: legal_actions(r, menu, readers, safe) for r in readers}
    pos = [0]
    stats = {'leaves': 0, 'branches': 0, 'checked_leaves': 0, 'lemmas': 0, 'refs': 0}
    cache = {}
    verified = {}

    def nxt():
        if pos[0] >= len(lines):
            raise VerifyFail('truncated proof')
        tok = lines[pos[0]].split()
        pos[0] += 1
        return tok

    def node(path, active):
        tok = nxt()
        if tok[0] == 'L':
            stats['leaves'] += 1
            m = int(tok[1])
            if active:
                if stats['leaves'] % 256 == 0 and time.perf_counter() - t0 > time_cap:
                    raise Timeout()
                if not (0 <= m < len(panels)):
                    raise VerifyFail('bad panel index')
                key = (m, tuple(sorted(path.items())))
                res = cache.get(key)
                if res is None:
                    res = panel_fails(panels[m], path, menu, readers_set, n)
                    cache[key] = res
                stats['checked_leaves'] += 1
                if not res:
                    raise VerifyFail('leaf does not fail: panel %d' % m)
            return
        if tok[0] == 'J':
            stats['refs'] += 1
            if active:
                lid = int(tok[1])
                if lid not in verified:
                    raise VerifyFail('reference to unverified lemma %d' % lid)
                for r, k in verified[lid]:
                    if path.get(r) != k:
                        raise VerifyFail('lemma %d binding %d=%d not on path' % (lid, r, k))
            return
        if tok[0] != 'B':
            raise VerifyFail('bad token %r' % tok)
        stats['branches'] += 1
        r, c = int(tok[1]), int(tok[2])
        if r not in readers_set:
            raise VerifyFail('branch on non-reader %d' % r)
        vals = []
        for _ in range(c):
            kt = nxt()
            if kt[0] != 'K':
                raise VerifyFail('expected K')
            k = int(kt[1])
            vals.append(k)
            if not active:
                node(path, False)
            elif r in path:
                node(path, path[r] == k)
            else:
                path[r] = k
                node(path, True)
                del path[r]
        if active and sorted(vals) != doms[r]:
            raise VerifyFail('children %s do not cover dom(%d)=%s' % (sorted(vals), r, doms[r]))

    sys.setrecursionlimit(1000000)
    while True:
        tok = nxt()
        if tok[0] == 'MAIN':
            break
        if tok[0] != 'LEMMA':
            raise VerifyFail('expected LEMMA or MAIN')
        lid, npairs = int(tok[1]), int(tok[2])
        vals = list(map(int, tok[3:]))
        if len(vals) != 2 * npairs:
            raise VerifyFail('bad lemma header')
        pairs = [(vals[2 * i], vals[2 * i + 1]) for i in range(npairs)]
        path = {}
        for r, k in pairs:
            if r not in readers_set or k not in doms[r] or (r in path and path[r] != k):
                raise VerifyFail('bad lemma binding')
            path[r] = k
        node(path, True)
        verified[lid] = pairs
        stats['lemmas'] += 1
    node({}, True)
    if pos[0] != len(lines):
        raise VerifyFail('trailing data')
    stats['seconds'] = round(time.perf_counter() - t0, 3)
    stats['ok'] = True
    return stats


def replay_key(panels, readers, menu, fmap, n):
    """Independent forward re-encryption from a found key: re-derive each reader stream, then re-emit every card."""
    readers_set = set(readers)
    for w in panels:
        deck = list(range(n))
        toks = []
        for t, card in enumerate(w):
            slot = deck.index(card)
            if slot not in readers_set:
                return False
            toks.append(slot)
            if t == len(w) - 1:
                break
            if slot not in fmap:
                return False
            q = menu[fmap[slot]]
            deck = [deck[q[j]] for j in range(n)]
        deck = list(range(n))
        for t, slot in enumerate(toks):
            if deck[slot] != w[t]:
                return False
            if t == len(toks) - 1:
                break
            q = menu[fmap[slot]]
            deck = [deck[q[j]] for j in range(n)]
    return True

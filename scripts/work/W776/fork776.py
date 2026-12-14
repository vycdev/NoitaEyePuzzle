"""W776 fork length X_4 on planted text (batch 47 header definition) for the swap tape with a
random free count per letter prefix (whole-prefix dependence). Kalevala EN27/FI30, 20 letters of
shared burn-in, an edit of k = 1..4 letters at offset 20, continuation shared; random setting,
start and count salt per trial. X_Q = 1 + last differing offset before the first run of Q equal
glyphs, offsets counted from the first difference, censored at 40.
python -I fork776.py <datadir> <trials per cell>"""
import hashlib, json, random, sys, statistics
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import payload776 as pl
from plants776 import norm

def xq(a, b, Q=4, cap=40):
    first = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), None)
    if first is None: return 0
    last = first; run = 0
    for off in range(0, cap):
        i = first + off
        if i >= min(len(a), len(b)): return cap
        if a[i] == b[i]:
            run += 1
            if run == Q: return 1 + (last - first)
        else:
            run = 0; last = i
    return cap

def main(root, trials):
    d, moves0 = pl.deal(234899046)
    out = {}
    for fi in (False, True):
        text = norm((root / ('kal_fi.txt' if fi else 'kal_en.txt')).read_text(encoding='utf-8'), fi)
        alpha = list(' ABCDEFGHIJKLMNOPQRSTUVWXYZ' + ('ÅÄÖ' if fi else ''))
        for k in (1, 2, 3, 4):
            rng = random.Random(7761000 + 10 * k + fi)
            vals = []
            for _ in range(trials):
                dr = rng.choice((1, -1)); moves = moves0[::dr]
                lo = rng.randint(1, 82); step = rng.randint(1, 40)
                bank = [1 + ((lo - 1 + i * step) % 82) for i in range(37)]
                slots = bank[:]; rng.shuffle(slots); slot_of = {a: slots[i] for i, a in enumerate(alpha)}
                i0 = rng.randrange(len(text) - 80); base = text[i0:i0 + 70]
                edit = list(base)
                for j in range(20, 20 + k):
                    edit[j] = rng.choice([a for a in alpha if a != base[j]])
                edit = ''.join(edit)
                salt = rng.getrandbits(64); s0 = rng.randrange(82 * 4484)
                # warm-up by one-turn slot-map powers
                deck = list(range(83))
                for a, b in moves:
                    if b: deck[a], deck[b] = deck[b], deck[a]
                turn = [0] * 83
                for slot, card in enumerate(deck): turn[card] = slot
                def warm(pack, t):
                    q, r = divmod(t, 82); m = turn[:]
                    while q:
                        if q & 1:
                            new = [0] * 83
                            for x in range(83): new[m[x]] = pack[x]
                            pack = new
                        m = [m[m[x]] for x in range(83)]; q >>= 1
                    for kk in range(r):
                        a, b = moves[kk]
                        if b: pack[a], pack[b] = pack[b], pack[a]
                    return pack
                start = warm(d[:], s0)
                def enc(s):
                    pack = start[:]; t = s0; g = []
                    for j, ch in enumerate(s):
                        r = slot_of[ch]; g.append(pack[r]); pack[0], pack[r] = pack[r], pack[0]
                        n = int.from_bytes(hashlib.sha256(('%d|' % salt + s[:j + 1]).encode()).digest()[:4], 'little') % 83
                        for tt in range(t, t + n):
                            a, b = moves[tt % 82]
                            if b: pack[a], pack[b] = pack[b], pack[a]
                        t += n
                    return g
                vals.append(xq(enc(base), enc(edit)))
            out['%s k=%d' % ('FI30' if fi else 'EN27', k)] = dict(
                trials=trials, median=statistics.median(vals), share_le4=sum(v <= 4 for v in vals) / trials,
                censored=sum(v >= 40 for v in vals) / trials)
    print(json.dumps(out, indent=1))

if __name__ == '__main__':
    main(Path(sys.argv[1]), int(sys.argv[2]))

"""W776 control C2: nine-panel physical copy plants under random whole-prefix counts.
python -I plants776.py <datadir> <k>  -> prints payload; writes setting to stderr as JSON.
Plant k: dir = +1/-1 (k&1), frame 1/3 (k&2), preload (k&4); EN27 for even k//2... see LANG.
Counts are a random function of the panel's letter prefix (equal prefixes, equal counts),
which is a legal free count per coordinate-trie node. Panel 8 copies panel 6's letters at
raw c38..40 after a different stretch; panels 6-8 share 20 raw positions, 0-2 share 24."""
import json, random, sys, unicodedata, hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import payload776 as pl

def norm(text, fi):
    text = unicodedata.normalize('NFC', text).upper()
    ok = set('ABCDEFGHIJKLMNOPQRSTUVWXYZ' + ('ÅÄÖ' if fi else ''))
    out = []; sp = True
    for ch in text:
        if ch in ok: out.append(ch); sp = False
        elif not sp: out.append(' '); sp = True
    return ''.join(out).strip()

def plant(root, k):
    rng = random.Random(77600 + k)
    dr = 1 if k % 2 == 0 else -1
    f = 1 if (k // 2) % 2 == 0 else 3
    h = (k // 4) % 2
    fi = k in (1, 2, 5, 6)  # four EN, four FI
    text = norm((root / ('kal_fi.txt' if fi else 'kal_en.txt')).read_text(encoding='utf-8'), fi)
    alpha = list(' ABCDEFGHIJKLMNOPQRSTUVWXYZ' + ('ÅÄÖ' if fi else '')); assert set(text) <= set(alpha)
    lo = rng.randint(1, 82); step = rng.randint(1, 40)
    bank = [1 + ((lo - 1 + i * step) % 82) for i in range(37)]
    assert len(set(bank)) == 37
    slots = bank[:]; rng.shuffle(slots)
    slot_of = {a: slots[i] for i, a in enumerate(alpha)}
    eye = pl.eye(root)
    lens = [len(w) for w in eye]
    d, moves = pl.deal(234899046)
    moves = moves[::dr]
    ticks = 82 * 4484
    s0 = rng.randrange(ticks)
    def excerpt(n):
        i = rng.randrange(len(text) - n - 1); return text[i:i + n]
    # letters for raw positions f..len-1
    L = [excerpt(lens[i] - f) for i in range(9)]
    def share(dst, src, upto):  # raw positions f..upto copied
        L[dst] = L[src][:upto - f + 1] + L[dst][upto - f + 1:]
    share(1, 0, 24); share(2, 0, 24)
    share(7, 6, 20); share(8, 6, 20)
    # panel 8: raw 38..40 copy panel 6's letters (different stretch 21..37 by construction)
    L[8] = L[8][:38 - f] + L[6][38 - f:41 - f] + L[8][41 - f:]
    salt = rng.getrandbits(64)
    def count(prefix):
        hsh = hashlib.sha256(('%d|' % salt + prefix).encode('utf-8')).digest()
        return int.from_bytes(hsh[:4], 'little') % 83
    lines = []
    readers = []
    for i in range(9):
        pack = d[:]
        frame = [d[74 + i]] + ([66, 5] if f == 3 else [])
        if h:
            j = pack.index(frame[f - 1]); pack[0], pack[j] = pack[j], pack[0]
        t = 0
        def adv(n):
            nonlocal t
            for _ in range(n):
                a, b = moves[t % 82]
                if b: pack[a], pack[b] = pack[b], pack[a]
                t += 1
        adv(s0)
        out = frame[:]; rr = []
        for j, ch in enumerate(L[i]):
            r = slot_of[ch]; out.append(pack[r]); rr.append(r)
            pack[0], pack[r] = pack[r], pack[0]
            if j + 1 < len(L[i]): adv(count(L[i][:j + 1]))
        assert len(out) == lens[i]
        lines.append(out); readers.append(rr)
    assert readers[6][38 - f:41 - f] == readers[8][38 - f:41 - f]
    setting = dict(k=k, dr=dr, step=step, lo=lo, id=(f // 2) * 2 + h, f=f, h=h, s=s0, lang='FI30' if fi else 'EN27',
                   glyph_equal_c38_40=[lines[6][x] == lines[8][x] for x in (38, 39, 40)])
    return lines, setting

if __name__ == '__main__':
    root = Path(sys.argv[1]); k = int(sys.argv[2])
    lines, setting = plant(root, k)
    sys.stdout.write(pl.fmt(lines))
    sys.stderr.write(json.dumps(setting) + '\n')

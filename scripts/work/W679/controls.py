"""W679 controls: planted prefix-tree texts, forward opening reproduction per entry family, screen power,
decoder round trips, and a randomized check of the card-pairing invariance (Rcard).
python -I controls.py <kalevala_en.txt> <kalevala_fi.txt> <outdir>"""
import json, sys, os, random, re
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w679 as W

en = open(sys.argv[1], encoding='utf-8', errors='ignore').read().upper()
fi = open(sys.argv[2], encoding='utf-8', errors='ignore').read().upper()
out = sys.argv[3]
AL = {'EN': ' ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'FI': ' ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'}
def clean(t, a):
    t = re.sub(r'\s+', ' ', ''.join(ch if ch in a else ' ' for ch in t))
    return t
TXT = {'EN': clean(en, AL['EN']), 'FI': clean(fi, AL['FI'])}
# eye prefix tree: (members, shared length from c1)
SPLITS = {(0, 1, 2): 24, (6, 7, 8): 20, (4, 6, 7, 8): 9, (3, 4, 5, 6, 7, 8): 5}
LENS = [98, 102, 117, 101, 136, 123, 118, 119, 113]

def planted(rng, lang):
    t = TXT[lang]
    def passage(n):
        k = rng.randrange(0, len(t) - n - 1); return t[k:k + n]
    root = passage(30)
    texts = [None] * 9
    # build by tree: all share 2; groups as in SPLITS
    A = root[:24]; B = root[:2] + passage(28)[:3]          # B shares 2 with A then differs
    while B[2] == A[2]: B = root[:2] + passage(28)[:3]
    B1 = B + passage(10)[:4]; B2 = B1 + passage(20)[:11]
    for m in range(9):
        if m in (0, 1, 2): pre = A
        elif m in (6, 7, 8): pre = B2
        elif m == 4: pre = B1
        else: pre = B
        tail = passage(LENS[m])
        texts[m] = (pre + tail)[:LENS[m]]
    return texts

def tok(text, lang):
    a = AL[lang]; return [a.index(ch) for ch in text]

def lcp(a, b):
    k = 0
    while k < min(len(a), len(b)) and a[k] == b[k]: k += 1
    return k

PAIRS = [(i, j) for i in range(9) for j in range(i + 1, 9)]

def forward_reproduction(E, base, read, u, texts_tok, card_map):
    """encrypt planted tokens from each message's entry state; return fraction of planted shared cells reproduced."""
    cts = []
    for m in range(9):
        c0 = W.D[74 + m]
        if E.startswith('E9') or E == 'E10':
            return None
        S, ctx, pre = W.entry(E, base, m, c0, read, u)
        if S is None or (pre and pre[0] is None): return None
        x = [card_map[t] for t in texts_tok[m]] if read == 'Rpos' else texts_tok[m]
        if len(S) < 83 and read == 'Rcard' and max(x) >= len(S): return None
        try:
            cts.append(W.run_enc(read, u, list(S), dict(ctx), x))
        except ValueError:
            return None   # plaintext card removed from deck (E7)
    pl = sum(lcp(texts_tok[i], texts_tok[j]) for i, j in PAIRS)
    ct = sum(min(lcp(cts[i], cts[j]), lcp(texts_tok[i], texts_tok[j])) for i, j in PAIRS)
    return ct / pl, cts

def forward_reseed(rule, orient, read, u, texts_tok, card_map):
    cts = []
    for m in range(9):
        deck, s = W.seeded_states(rule, m, W.D[74 + m]) if rule != 'E10' else W.SNAP[74 + m]
        deck = deck if orient == 'deck' else W.inv(deck)
        ctx = {'stream': W.stream(s, 3000)[0], 'cur': 0}
        x = [card_map[t] for t in texts_tok[m]] if read == 'Rpos' else texts_tok[m]
        cts.append(W.run_enc(read, u, list(deck), ctx, x))
    pl = sum(lcp(texts_tok[i], texts_tok[j]) for i, j in PAIRS)
    ct = sum(min(lcp(cts[i], cts[j]), lcp(texts_tok[i], texts_tok[j])) for i, j in PAIRS)
    return ct / pl

def ioc(seq):
    n = len(seq); c = Counter(seq)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))

def main():
    rng = random.Random(6790)
    rep = defaultdict(list)
    roundtrip = 0; screen_hits = 0; screen_tot = 0
    for trial in range(8):
        lang = 'EN' if trial % 2 == 0 else 'FI'
        texts = planted(rng, lang)
        tt = [tok(t, lang) for t in texts]
        cards = list(range(83)); rng.shuffle(cards); card_map = cards[:len(AL[lang])]
        for read in ['Rpos', 'Rcard']:
            for u in W.UPDATES:
                for b in ['D', 'P', 'I', 'N']:
                    for E in ['E0', 'E2', 'E3', 'E4', 'E5', 'E6', 'E7', 'E8']:
                        if E == 'E7' and u in ('U9', 'U10', 'U11', 'U13', 'U14', 'U15'): continue
                        r = forward_reproduction(E, W.BASES[b], read, u, tt, card_map)
                        if r is None: rep[E].append(None); continue
                        frac, cts = r
                        rep[E].append(frac)
                        if E == 'E0' and b == 'D':
                            # decoder round trip + screen power on the planted bodies
                            for m in range(9):
                                S, ctx, pre = W.entry(E, W.BASES[b], m, W.D[74 + m], read, u)
                                toks, _, ok = W.run_dec(read, u, list(S), dict(ctx), cts[m])
                                x = [card_map[t] for t in tt[m]] if read == 'Rpos' else tt[m]
                                assert ok and toks == x
                                roundtrip += 1
                                screen_tot += 1
                                if len(set(toks)) <= 37 or ioc(toks) >= 0.045: screen_hits += 1
                for rule in ['S+m', 'S+c0', 'Sxc0', 'Sstep', 'E10']:
                    for orient in ['deck', 'inverse']:
                        rep['E9/E10:' + rule].append(forward_reseed(rule, orient, read, u, tt, card_map))
    summ = {}
    for E, v in sorted(rep.items()):
        vv = [x for x in v if x is not None]
        summ[E] = dict(runs=len(v), applicable=len(vv), mean_fraction=round(sum(vv) / len(vv), 4) if vv else None,
                       full=sum(1 for x in vv if x == 1.0), zero=sum(1 for x in vv if x == 0.0))
        print(E, summ[E])
    print('decoder round trips', roundtrip, 'screen flags planted bodies', screen_hits, '/', screen_tot)

    # card-pairing invariance: Rcard, decks differing in a card set X, identical plaintext, letter-driven actions
    rng2 = random.Random(67901); inv_checks = 0
    for trial in range(200):
        S = list(range(83)); rng2.shuffle(S)
        k = rng2.randrange(2, 6); pos = rng2.sample(range(83), k); perm = pos[:]; rng2.shuffle(perm)
        S2 = S[:]
        for a, b in zip(pos, perm): S2[a] = S[b]
        X = set(S[p] for p in pos if S[p] != S2[p])
        acts = []
        for _ in range(30):
            a = list(range(83)); rng2.shuffle(a); acts.append(a)
        sites = rng2.sample(range(83), 30)
        x = [rng2.randrange(30) for _ in range(150)]
        A, B = S[:], S2[:]
        phi = {A[i]: B[i] for i in range(83)}
        for l in x:
            r = sites[l]; ca, cb = A[r], B[r]
            assert phi[ca] == cb and ((ca == cb) == (ca not in X))
            A = [A[i] for i in acts[l]]; B = [B[i] for i in acts[l]]
            inv_checks += 1
        assert {A[i]: B[i] for i in range(83)} == phi
    print('card-pairing invariance checks', inv_checks)
    json.dump(dict(forward=summ, decoder_round_trips=roundtrip, planted_screen_flags=[screen_hits, screen_tot],
                   pairing_invariance_checks=inv_checks), open(os.path.join(out, 'controls.json'), 'w'), indent=1)

main()

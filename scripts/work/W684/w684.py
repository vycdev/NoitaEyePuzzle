"""W684: seeded deck D (or D9) as the left disk and CANON82 / a second seeded shuffle as the right disk of the
83/82 Chaocipher of scripts/tier1_chaocipher_83_82.py. Known key material only, no fitting.

Usage: python -I w684.py messages.json trigrams.csv kal_en.txt kal_fi.txt outdir
"""
import csv, json, random, sys
from collections import Counter
from pathlib import Path

P = 2147483647
S0 = 234899046
DEALT = [50, 80, 36, 76, 63, 34, 27, 77, 33]
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
SHORT = ['E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5']
INVENTORY82 = " ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789ÅÄÖåäö.,:;!?'-\"()/="
CANON82 = "".join(sorted(INVENTORY82))
assert len(CANON82) == len(set(CANON82)) == 82


# ---------------- generator, two implementations ----------------
def step_a(s):
    return 16807 * s % P

def draw_a(s, n):  # R(n) = floor(((n-1)s + floor(p/2))/p)
    return ((n - 1) * s + P // 2) // P

def step_b(s):  # Schrage
    q, r = 127773, 2836
    t = 16807 * (s % q) - r * (s // q)
    return t + P if t < 0 else t

def draw_b(s, n):  # rounding by remainder comparison
    qq, rem = divmod((n - 1) * s, P)
    return qq + (1 if 2 * rem > P else 0)

def shuffle(n, s, stop_after=None, step=step_a, draw=draw_a):
    """Descending Fisher-Yates of identity(n): for i = n-1..1, advance, j = R(i+1), swap. Returns (deck, state, draws)."""
    d = list(range(n)); used = 0
    for i in range(n - 1, 0, -1):
        if stop_after is not None and used == stop_after:
            break
        s = step(s); j = draw(s, i + 1); d[i], d[j] = d[j], d[i]; used += 1
    return d, s, used

def shuffle_indep(n, s, stop_after=None):
    """Second implementation: record destinations first, then apply in a separate pass."""
    js = []
    for i in range(n - 1, 0, -1):
        if stop_after is not None and len(js) == stop_after:
            break
        s = step_b(s); js.append((i, draw_b(s, i + 1)))
    d = list(range(n))
    for i, j in js:
        d[i], d[j] = d[j], d[i]
    return d, s


# ---------------- machine, implementation 1: lists ----------------
def update1(left, right, j, r, M):
    left = left[j:] + left[:j]; left.insert(M, left.pop(1))
    k = (r + 1) % 82; right = right[k:] + right[:k]; right.insert(M, right.pop(2))
    return left, right

def encrypt1(text, left, right, M):
    left = list(left); right = list(right); out = []
    for ch in text:
        r = right.index(ch); j = r + 1; out.append(left[j]); left, right = update1(left, right, j, r, M)
    return out, left, right

def decrypt1(cipher, left, right, M):
    """Returns (plaintext items, reserved_position or None, final left, final right). Stops at a reserved event."""
    left = list(left); right = list(right); out = []
    for t, c in enumerate(cipher):
        j = left.index(c)
        if j == 0:
            return out, t, left, right
        r = j - 1; out.append(right[r]); left, right = update1(left, right, j, r, M)
    return out, None, left, right


# ---------------- machine, implementation 2: position-of-item arrays, index formulas ----------------
def newpos_left(i, j, M):
    u = (i - j) % 83
    if u == 1: return M
    if 2 <= u <= M: return u - 1
    return u

def newpos_right(i, k, M):
    u = (i - k) % 82
    if u == 2: return M
    if 3 <= u <= M: return u - 1
    return u

class Machine2:
    def __init__(self, left, right_items, M):
        self.M = M
        self.posL = {c: i for i, c in enumerate(left)}
        self.items = list(right_items)            # initial right contents, index = slot id
        self.posR = list(range(82))               # posR[slot] = current right position
    def _move(self, j, r):
        self.posL = {c: newpos_left(i, j, self.M) for c, i in self.posL.items()}
        k = (r + 1) % 82
        self.posR = [newpos_right(i, k, self.M) for i in self.posR]
    def dec(self, c):
        j = self.posL[c]
        if j == 0:
            return None
        r = j - 1; slot = self.posR.index(r); self._move(j, r); return slot
    def enc_slot(self, slot):
        r = self.posR[slot]; j = r + 1
        c = next(card for card, i in self.posL.items() if i == j)
        self._move(j, r); return c
    def left_list(self):
        l = [None] * 83
        for c, i in self.posL.items(): l[i] = c
        return l
    def right_list(self):
        l = [None] * 82
        for s, i in enumerate(self.posR): l[i] = self.items[s]
        return l


def rot(deck, card):
    k = deck.index(card); return deck[k:] + deck[:k]


# ---------------- framing ----------------
def start_state(mode, L0, c0):
    """Returns (left state, first ciphertext index to decode as scored text, pre-event cipher list)."""
    if mode == 'A': return rot(L0, c0), 1, []
    if mode == 'B': return rot(L0, 5), 3, []
    if mode == 'C': return list(L0), 1, [c0]
    if mode == 'Z': return list(L0), 1, []
    raise ValueError(mode)


def decode_message(vals, mode, L0, R0, M):
    """Decode one message under implementation 1 with literal right disk R0 (list of chars).
    Returns dict with chars (scored, aligned to cipher positions start..), slots, reserved info."""
    left, start, pre = start_state(mode, L0, vals[0])
    right = list(R0)
    rec = dict(start=start, c0_token=None, reserved_at=None)
    if pre:
        out, res, left, right = decrypt1(pre, left, right, M)
        if res is not None:
            rec['reserved_at'] = 0; rec['chars'] = []; return rec
        rec['c0_token'] = out[0]
    out, res, left, right = decrypt1(vals[start:], left, right, M)
    rec['chars'] = out
    if res is not None:
        rec['reserved_at'] = start + res
    return rec


def slot_tape2(vals, mode, L0, M):
    """Implementation 2: slot ids only, no right contents."""
    left, start, pre = start_state(mode, L0, vals[0])
    m = Machine2(left, list(range(82)), M)
    for c in pre:
        if m.dec(c) is None: return None, 0
    tape = []
    for t in range(start, len(vals)):
        s = m.dec(vals[t])
        if s is None: return tape, t
        tape.append(s)
    return tape, None


def replay(chars, vals, mode, L0, R0, M, c0_char):
    """Forward re-encryption with both implementations; must give vals[start:] (and c0 for mode C)."""
    left, start, pre = start_state(mode, L0, vals[0])
    text = ([c0_char] if pre else []) + list(chars)
    out1, _, _ = encrypt1(text, left, list(R0), M)
    m = Machine2(left, list(R0), M)
    slot_of = {ch: i for i, ch in enumerate(R0)}
    out2 = [m.enc_slot(slot_of[ch]) for ch in text]
    want = (pre + vals[start:])
    return out1 == want and out2 == want


def main():
    msg_path, tri_path, en_path, fi_path, outdir = sys.argv[1:6]
    out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
    report = {}

    # ---- key material ----
    D, H, n = shuffle(83, S0)
    D2, H2 = shuffle_indep(83, S0)
    assert D == D2 and H == H2 == 278659395 and n == 82 and D[74:] == DEALT
    D9, S9, n9 = shuffle(83, S0, stop_after=9)
    D9b, S9b = shuffle_indep(83, S0, stop_after=9)
    assert D9 == D9b and S9 == S9b and n9 == 9 and D9[74:] == DEALT
    lefts = {'D9': (D9, S9), 'D': (D, H)}
    rights = {}
    for lname, (L0, st) in lefts.items():
        pi, st2, n81 = shuffle(82, st)
        pib, st2b = shuffle_indep(82, st)
        assert pi == pib and n81 == 81 and st2 == st2b
        inv = [0] * 82
        for k, v in enumerate(pi): inv[v] = k
        rights[lname] = {'canon': list(CANON82), 'shuf': [CANON82[v] for v in pi], 'inv': [CANON82[v] for v in inv]}
        report.setdefault('key_material', {})[lname] = dict(left=L0, state_after_left=st, right_perm=pi,
                                                            state_after_right=st2)
    report['key_material']['checks'] = dict(D_tail=D[74:], H=H, D9_tail=D9[74:], S9=S9, independent_impl_agree=True)
    starts = ['A', 'B', 'C', 'Z']; mids = [41, 42]

    # ---- controls before eye decoding ----
    ctl = Counter()
    plants = {
        'EN': "THE EYES SEE ALL THAT IS HIDDEN AND THE WORLD WILL END WHEN THE SEVEN EYES ARE OPEN AGAIN",
        'FI': "KOLMISILMÄ NÄKEE KAIKEN MITÄ MAAILMASSA ON PIILOSSA JA SILMÄT AUKEAVAT KUN AIKA ON TÄYSI",
        'mixed': "The eyes return. Noita? Kolmisilmä näkee: 1, 2, 3 (\"ÅÄÖ\") / ok = done - yes!",
        'all82': CANON82 + CANON82[::-1],
        'repeats': "AAAA    EEEE ÄÄÄÄ aaaa 1111",
    }
    for lname, (L0, _) in lefts.items():
        for rname, R0 in rights[lname].items():
            for M in mids:
                for pname, text in plants.items():
                    ciph, lf, rf = encrypt1(text, L0, R0, M)
                    dec, res, _, _ = decrypt1(ciph, L0, R0, M)
                    assert res is None and ''.join(dec) == text; ctl['roundtrip'] += 1
                    assert all(a != b for a, b in zip(ciph, ciph[1:])); ctl['no_double'] += 1
                    # implementation 2: slot tape and states at every event
                    m = Machine2(L0, R0, M); l1, r1 = list(L0), list(R0)
                    for c, ch in zip(ciph, text):
                        slot = m.dec(c)
                        assert R0[slot] == ch
                        j = l1.index(c); l1, r1 = update1(l1, r1, j, j - 1, M)
                        assert m.left_list() == l1 and m.right_list() == r1
                        ctl['event_state_agree'] += 1
                    m = Machine2(L0, R0, M)
                    assert [m.enc_slot(R0.index(ch)) for ch in text] == ciph; ctl['impl2_encrypt'] += 1
                    tape = Machine2(L0, list(range(82)), M)
                    slots = [tape.dec(c) for c in ciph]
                    assert len(set(slots)) == len(set(text)); ctl['support_equals_alphabet'] += 1
                # illegal double: duplicate a symbol -> reserved event there
                ciph, _, _ = encrypt1(plants['EN'], L0, R0, M)
                bad = ciph[:10] + [ciph[9]] + ciph[10:]
                dec, res, _, _ = decrypt1(bad, L0, R0, M)
                assert res == 10 and len(dec) == 10; ctl['illegal_double_rejected'] += 1
                m = Machine2(L0, R0, M)
                assert [m.dec(c) for c in bad[:11]][-1] is None; ctl['illegal_double_rejected_impl2'] += 1
    # framing controls: planted nine-message prefix trees, does the opening survive each start mode?
    msgs = json.loads(Path(msg_path).read_text('utf-8'))['messages']
    assert list(msgs) == NAMES
    vals = {nm: msgs[nm]['values'] for nm in NAMES}
    rows = list(csv.DictReader(open(tri_path, encoding='utf-8')))
    for nm in NAMES:
        tv = [int(r['value']) for r in rows if r['message'] == nm]
        assert tv == vals[nm], nm
        assert all(a != b for a, b in zip(vals[nm], vals[nm][1:]))
    assert [vals[nm][0] for nm in NAMES] == DEALT
    lcp = {}
    for a in range(9):
        for b in range(a + 1, 9):
            x, y = vals[NAMES[a]][1:], vals[NAMES[b]][1:]
            k = 0
            while k < min(len(x), len(y)) and x[k] == y[k]: k += 1
            lcp[(a, b)] = k
    report['shared_runs_c1'] = {f'{SHORT[a]}-{SHORT[b]}': v for (a, b), v in lcp.items()}

    def clean(path):
        t = Path(path).read_text('utf-8-sig').upper()
        return ''.join(ch if ch in CANON82 and ch.isalpha() else ' ' for ch in t)
    import re
    corpora = {'EN': re.sub(' +', ' ', clean(en_path)), 'FI': re.sub(' +', ' ', clean(fi_path))}
    lens = [len(vals[nm]) for nm in NAMES]
    rng = random.Random(684)

    def planted_packet(lang):
        txt = corpora[lang]; pts = []
        for m in range(9):
            o = rng.randrange(20000, len(txt) - 400)
            pts.append(list(txt[o:o + lens[m] - 1]))
        for b in range(9):
            for a in range(b):
                k = lcp[(a, b)]
                pts[b][:k] = pts[a][:k]
        for b in range(9):  # siblings must differ at their split
            for a in range(b):
                k = lcp[(a, b)]
                if k < len(pts[b]) and k < len(pts[a]) and pts[b][k] == pts[a][k]:
                    pts[b][k] = 'Q' if pts[a][k] != 'Q' else 'X'
        return pts

    framing = Counter()
    for lang in ['EN', 'FI']:
        for rep in range(4):
            pts = planted_packet(lang)
            for lname, (L0, _) in lefts.items():
                R0 = rights[lname]['canon']
                for M in mids:
                    for mode in starts:
                        ciphers = []
                        for m in range(9):
                            left, start, pre = start_state(mode, L0, DEALT[m])
                            # plant: header cells c1..c(start-1) copied from the eyes for mode B
                            text = pts[m][start - 1:] if mode == 'B' else pts[m]
                            pre_txt = []
                            if pre:
                                # c0 must be emitted from the unrotated deck: choose its right char
                                j0 = L0.index(DEALT[m]); pre_txt = [R0[j0 - 1]]
                            ct, _, _ = encrypt1(pre_txt + text, left, R0, M)
                            if pre: assert ct[0] == DEALT[m]; ct = ct[1:]
                            ciphers.append(ct)
                            dec = decode_message([DEALT[m]] + ([66, 5] if mode == 'B' else []) + ct, mode, L0, R0, M)
                            assert dec['reserved_at'] is None and dec['chars'] == text
                        kept = tot = 0
                        for (a, b), k in lcp.items():
                            off = 2 if mode == 'B' else 0
                            for t in range(max(0, k - off)):
                                tot += 1; kept += ciphers[a][t] == ciphers[b][t]
                        framing[(lang, mode)] += 0
                        framing.setdefault  # noqa
                        report.setdefault('framing_controls', {}).setdefault(f'{lang}_{mode}', []).append(round(kept / tot, 4))
    report['controls'] = dict(ctl)
    print('controls pass', dict(ctl), flush=True)

    # ---- eye decoding ----
    lines = []; settings = []; packets_seen = {}
    tapes = {}
    for lname, (L0, _) in lefts.items():
        for M in mids:
            for mode in starts:
                tp = {}
                for m, nm in enumerate(NAMES):
                    tape, res = slot_tape2(vals[nm], mode, L0, M)
                    tp[nm] = (tape, res)
                tapes[(lname, M, mode)] = tp
                for rname, R0 in rights[lname].items():
                    sid = f'{lname}/{rname}/M{M}/{mode}'
                    rec_all = {}; ok_all = True
                    for m, nm in enumerate(NAMES):
                        rec = decode_message(vals[nm], mode, L0, R0, M)
                        tape, res = tp[nm]
                        slots1 = [R0.index(ch) for ch in rec['chars']]
                        assert slots1 == tape and rec['reserved_at'] == res, (sid, nm)
                        complete = rec['reserved_at'] is None
                        if complete:
                            c0c = rec['c0_token']
                            assert replay(rec['chars'], vals[nm], mode, L0, R0, M, c0c)
                        ok_all &= complete
                        rec_all[nm] = rec
                    # opening test
                    first_fail = None
                    for (a, b), k in lcp.items():
                        ra, rb = rec_all[NAMES[a]], rec_all[NAMES[b]]
                        st = ra['start']
                        for t in range(st, k + 1):  # cipher positions st..k (c1..ck shared)
                            if t - st >= min(len(ra["chars"]), len(rb["chars"])) or ra["chars"][t - st] != rb["chars"][t - st]:
                                if first_fail is None or t < first_fail[0]:
                                    first_fail = (t, SHORT[a], SHORT[b])
                                break
                    key = tuple(''.join(rec_all[nm]['chars']) for nm in NAMES)
                    alias = packets_seen.get(key)
                    if alias is None: packets_seen[key] = sid
                    settings.append(dict(setting=sid, left=lname, right=rname, M=M, start=mode, complete=ok_all,
                                         reserved=[rec_all[nm]['reserved_at'] for nm in NAMES],
                                         opening_pass=first_fail is None, opening_first_fail=first_fail,
                                         alias_of=alias))
                    lines.append(f'=== {sid}  opening={"PASS" if first_fail is None else "FAIL at c%d %s/%s" % first_fail}'
                                 f'{"  ALIAS of " + alias if alias else ""}')
                    for m, nm in enumerate(NAMES):
                        rec = rec_all[nm]
                        s = ''.join(rec['chars'])
                        if mode == 'B':
                            show = s
                        else:
                            show = s[:2] + '|' + s[2:]
                        lines.append(f'{SHORT[m]} [{len(s)}] {show}')
    (out / 'readings.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    report['settings'] = settings

    # ---- support certificate (independent of right contents) ----
    sup = []
    for (lname, M, mode), tp in tapes.items():
        st = 1 if mode in 'ACZ' else 3
        per3 = {}; per16 = {}; u3 = set(); u16 = set(); complete = True
        for nm in NAMES:
            tape, res = tp[nm]
            complete &= res is None
            from3 = tape[3 - st:]; from16 = tape[16 - st:]
            per3[nm] = len(set(from3)); per16[nm] = len(set(from16)); u3 |= set(from3); u16 |= set(from16)
        sup.append(dict(left=lname, M=M, start=mode, complete=complete,
                        support_c3={SHORT[i]: per3[nm] for i, nm in enumerate(NAMES)},
                        support_c16={SHORT[i]: per16[nm] for i, nm in enumerate(NAMES)},
                        min_c3=min(per3.values()), min_c16=min(per16.values()), union_c3=len(u3), union_c16=len(u16),
                        certified_excluded_all_right_disks=min(per3.values()) > 37))
    report['support'] = sup

    # ---- null: random left decks keeping the dealt tail ----
    nrng = random.Random(684); null = {}
    rest = [c for c in range(83) if c not in DEALT]
    for it in range(200):
        head = rest[:]; nrng.shuffle(head); L0 = head + DEALT
        for M in mids:
            for mode in starts:
                st = 1 if mode in 'ACZ' else 3
                mins = []
                for nm in NAMES:
                    tape, res = slot_tape2(vals[nm], mode, L0, M)
                    if res is not None:
                        mins.append(None); continue
                    mins.append(len(set(tape[3 - st:])))
                good = [x for x in mins if x is not None]
                null.setdefault(f'M{M}/{mode}', []).append(min(good) if good else None)
    report['null_min_support_c3'] = {k: dict(min=min(x for x in v if x is not None),
                                              mean=round(sum(x for x in v if x is not None) / len([x for x in v if x is not None]), 2),
                                              max=max(x for x in v if x is not None),
                                              incomplete=sum(x is None for x in v)) for k, v in null.items()}
    # plant-side reference: support of the planted Kalevala bodies under the same machines
    (out / 'summary.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: report[k] for k in ['shared_runs_c1', 'controls', 'null_min_support_c3']}, ensure_ascii=False))
    for s in sup:
        print(s['left'], s['M'], s['start'], 'complete' if s['complete'] else 'INCOMPLETE', 'min_c3', s['min_c3'],
              'min_c16', s['min_c16'], 'union_c3', s['union_c3'], s['support_c3'])
    for s in settings:
        print(s['setting'], 'complete' if s['complete'] else 'INCOMPLETE', 'opening', 'PASS' if s['opening_pass'] else s['opening_first_fail'],
              ('alias ' + s['alias_of']) if s['alias_of'] else '')
    fc = report['framing_controls']
    print({k: (min(v), max(v)) for k, v in fc.items()})


if __name__ == '__main__':
    main()

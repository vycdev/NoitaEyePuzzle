"""Batch 43 input checks and literal menu. No search for unknown names."""
import itertools
import json
from pathlib import Path
import random
import sys
import time
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / 'results/work/W741'
GEN = ROOT / 'generated/work_W741'
sys.path[1:1] = [str(HERE.parent / w) for w in ('W722', 'W709')]
import load, phys, plants, w709lib
sys.path.insert(0,str(HERE))
DECKS = load.decks()
STOPS = [('D9',1465118639), ('D',278659395), ('D',1914101305)]
P = load.P
ALPH = [plants.EN, plants.FI]


def check_deal():
    ref = json.loads((ROOT/'results/work/W671/deck.json').read_text())
    assert (ref['p'],ref['initial_state'],ref['multiplier']) == (P,load.S0,16807)
    assert len(ref['j']) == len(ref['raw_draws']) == 82
    cards = list(range(83))
    state = load.S0
    for t, i in enumerate(range(82, 0, -1)):
        state = advance(state)
        j = round(i * state / P)
        assert j == ref['j'][t] and state == ref['raw_draws'][t]
        cards[i],cards[j] = cards[j],cards[i]
        if i == 74:
            assert cards == DECKS['D9'] and state == STOPS[0][1]
    assert cards == ref['deck'] == DECKS['D']
    assert state == ref['state_after_shuffle'] == STOPS[1][1]
    assert advance(state) == STOPS[2][1]
    assert cards[74:] == ref['c0_by_id']


def eyes():
    rows = load.messages()
    assert rows == w709lib.load_wires()
    assert [r[0] for r in rows] == DECKS['D9'][74:] == DECKS['D'][74:]
    assert all(r[1:3] == [66,5] for r in rows)
    for k,n in [(0,24), (6,20)]:
        assert next(i for i, x in enumerate(zip(*(r[1:] for r in rows[k:k+3]))) if len(set(x))>1) == n
    for f in (1,3):
        assert [len(r)-f for r in rows] == plants.LENS['c'+str(f)]
    return rows


def advance(s):
    # Schrage recurrence for the independent physical implementation
    a,b = divmod(s,127773)
    z = 16807*b-2836*a
    return z if z > 0 else z+P


def texts():
    return [plants.norm(ROOT/'data/reference_texts'/file, alpha).strip()
            for file,alpha in zip(('kalevala_english_pg5186.txt','kalevala_finnish_pg7000.txt'),ALPH)]


def excerpt(book, n, rng):
    while True:
        t = rng.randrange(1,len(book)-n)
        if book[t-1] == ' ' and book[t] != ' ':
            return book[t:t+n]


def inverse(payload, deck, s, alpha):
    q = {v:k for k,v in enumerate(deck)}
    u,d,length,total = 0,1,0,0
    plain = ''
    for g in payload:
        r = (q[g]-u)%83
        if r%2 or r//2 >= len(alpha):
            return plain,'outside'
        j = r//2
        if j == len(alpha)-1:
            if not length:
                return plain,'empty'
            s = (16807*s)%P
            d = 1-2*((total+(s+P//2)//P)%2)
            total = length = 0
        else:
            total += j
            length += 1
        plain += alpha[j]
        u = (u+d)%83
    return plain,'complete'


def physical(x, deck, state, alphabet, encode=False):
    """Emit physically or enumerate the next glyph of every legal letter."""
    live = deck[:]
    step = 1
    word = []
    ans, plain, speeds = [], '', set()
    for symbol in x:
        if encode:
            ch = symbol
            assert word or ch != ' '
        else:
            cand = {live[2*k]:a for k,a in enumerate(alphabet)}
            if symbol not in cand:
                return plain,'outside'
            ch = cand[symbol]
            if ch == ' ' and not word:
                return plain,'empty'
        plain += ch
        rank = alphabet.index(ch)
        ans.append(live[rank*2])
        if ch != ' ':
            word.append(rank)
        else:
            state = advance(state)
            step = 1 if sum(word)%2 == int(2*state>P) else -1
            word = []
        speeds.add(step)
        live = live[step:] + live[:step]
    if encode:
        return ans,speeds
    assert x == ans
    return plain,'complete'


def run():
    start = time.process_time()
    check_deal()
    rng = random.Random(741)
    books = texts()
    menu = []
    for frame,(b,s),a,key in itertools.product((1,3),STOPS,ALPH,w709lib.KEYWORDS):
        alpha = ''.join(dict.fromkeys(c for c in key+a if c in a))
        assert alpha[-1]==' ' and sorted(alpha)==sorted(a)
        menu.append((frame,b,s,alpha,key))
    for f,b,s,a,k in menu:
        deck = DECKS[b]
        p = excerpt(books[len(a)==30],130,rng).rstrip()+' '
        enc,speeds = physical(p,deck,s,a,True)
        assert speeds=={-1,1}
        assert inverse(enc,deck,s,a)==physical(enc,deck,s,a)==(p,'complete')
        h = 2*(len(a)-1)
        u = 2 if 2*advance(s)<P else 0
        consecutive = [deck[0],deck[1+h],deck[u+h]]
        for bad,pre in [([deck[h]],''),(consecutive,a[0]+' ')]:
            assert inverse(bad,deck,s,a)==physical(bad,deck,s,a)==(pre,'empty')
    print('literal controls',len(menu))
    rows = eyes()
    results = []
    for f,b,s,a,k in menu:
        deck = DECKS[b]
        checks = []
        for name,row in zip(load.NAMES,rows):
            payload = row[f:]
            plain,why = inverse(payload,deck,s,a)
            assert physical(payload,deck,s,a) == (plain,why)
            out,_ = physical(plain,deck,s,a,True)
            assert row[:f]+out == row[:f+len(plain)]
            checks.append([len(plain),why])
            if why=='complete':
                assert row[:f]+out==row
                print('READ',f,b,s,a,k,name,plain)
        results.append([f,b,s,len(a),k,checks])
    from collections import Counter
    counters = Counter((f,b,l,w) for f,b,s,n,k,checks in results for l,w in checks)
    summary = dict(settings=len(menu),distinct=len(set(x[:4] for x in menu)),
                   checks=[[list(k),v] for k,v in sorted(counters.items())],cpu=time.process_time()-start)
    print(summary)
    (OUT/'literal.json').write_text(json.dumps(dict(summary=summary,rows=results),ensure_ascii=False)+'\n')


if __name__ == '__main__':
    run()

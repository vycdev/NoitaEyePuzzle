"""Run from root with python3 -B scripts/work/W590/trial.py."""
from pathlib import Path
import hashlib, json, random, re, sys, time
from functools import lru_cache

sys.path[:0] = ['scripts/work','scripts/work/W372']
from W567.screen import load, legal, ALPHABET as A, LENGTHS
from samples import audit_books

OUT = Path('results/work/W590')
ROOT = Path('generated/work_W590')
PAIR = ('NORMAL','HIDDEN')
ARMS = [(swap,snake) for swap in range(2) for snake in range(2)]
SHIFT = [A.index(ch) for ch in 'ENDGAME']
RUN = re.compile('[A-Za-zÅÄÖ ]+')
SIZES = [x-1 for x in LENGTHS]


def rng(tag,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W590|{tag}|{i}'.encode()).digest(),'big'))


def route(n,pair,arm):
    swap,snake = arm
    r,c = (sorted(range(10),key=lambda j:w[j%len(w)]) for w in pair[::1-2*swap])
    return [10*i+j for k,j in enumerate(c) for i in (r[::-1] if snake and k%2 else r)
            if 10*i+j<n]


@lru_cache(maxsize=256)
def plan(n,pair,arm):
    return [(s+i, SHIFT[t%7]) for s in range(0,n,100)
            for t,i in enumerate(route(min(n-s,100),pair,arm))]


def inverse(w,pair,arm):
    p = bytearray(len(w))
    for x,(i,k) in zip(w,plan(len(w),pair,arm)):
        p[i] = (x-k)%83
    return bytes(p)


def ranks(word):
    # Number of strictly smaller (letter,index) pairs.
    keys = list(zip((word*2)[:10],range(10)))
    return [sum(a<b for a in keys) for b in keys]


def replay(p,pair,arm):
    # Give each occupied plaintext cell a numeric priority, then compress gaps.
    y,x = pair if arm[0]==0 else reversed(pair)
    ry,rx = ranks(y),ranks(x)
    w = []
    for s in range(0,len(p),100):
        buckets = [None]*100
        for i,v in enumerate(p[s:s+100]):
            r,c = divmod(i,10)
            col = rx[c]
            row = 9-ry[r] if arm[1] and col&1 else ry[r]
            buckets[10*col+row] = v
        for t,v in enumerate(a for a in buckets if a is not None):
            w.append((v+(4,13,3,6,0,12,4)[t%7])%83)
    return bytes(w)


def controls(books):
    count = 0
    for a in ARMS:
        for n in range(1,101):
            pos = route(n,PAIR,a)
            assert sorted(pos)==list(range(n))
            for base in (0,1):
                p = bytes((i//83 if base else i%83) for i in range(n))
                assert inverse(replay(p,PAIR,a),PAIR,a)==p
        for v in range(83):
            p = bytes([v])*135
            assert inverse(replay(p,PAIR,a),PAIR,a)==p
        for book in books.values():
            for n in SIZES:
                p = book[1][:n]
                w = replay(p,PAIR,a)
                assert inverse(w,PAIR,a)==p
                for j,(i,k) in enumerate(plan(n,PAIR,a)):
                    d = bytearray(w)
                    d[j]=(d[j]+1)%83
                    z = bytearray(p)
                    z[i]=(z[i]+1)%83
                    assert inverse(d,PAIR,a)==z
                    count+=1
    return count


def shuffle(wires,tag,i):
    g = rng(tag,i)
    packet = []
    for row in wires:
        while True:
            x = list(row)
            g.shuffle(x)
            if legal(x):
                packet.append(bytes(x))
                break
    return packet


def axes(tag,i):
    g = rng(tag,i)
    words = []
    for word in PAIR:
        q = list(word)
        g.shuffle(q)
        words.append(''.join(q))
    return tuple(words)


def plant(i,books):
    src = books[('EN','FI')[i//4%2]][i+1]
    a = ARMS[i%4]
    g = rng('plant',i)
    packet = []
    for n in SIZES:
        starts = list(range(len(src)-n+1))
        g.shuffle(starts)
        for t in starts:
            p = src[t:t+n]
            w = replay(p,PAIR,a)
            if legal(list(w)):
                assert inverse(w,PAIR,a)==p
                packet.append(w)
                break
        else:
            raise ValueError((i,n))
    return packet


def texts(wires,pair,a):
    return [''.join(map(A.__getitem__,inverse(w,pair,a))) for w in wires]


def scores(wires,pair):
    return [max((len(m) for row in texts(wires,pair,a) for m in RUN.findall(row)),default=0)
            for a in ARMS]


def test(wires,tag='',inspect=False):
    obs = scores(wires,PAIR)
    row = dict(scores=obs)
    tails = []
    for family in ['N1','axes']:
        def draw(i):
            return ((shuffle(wires,tag+family,i),PAIR) if family=='N1'
                    else (wires,axes(tag+family,i)))
        tab = [scores(*draw(i)) for i in range(199)]
        top = sorted(range(199),key=lambda i:(-max(tab[i]),str(i)))[0]
        tails.append(1+sum(max(s)>=max(obs) for s in tab))
        if inspect:
            w,pair = draw(top)
            j = tab[top].index(max(tab[top]))
            show(w,pair,j,family+str(top))
            row[family] = dict(table=tab,top=top,pair=pair,arm=j)
    row.update(numerators=tails,hit=min(tails)<=5 and max(tails)<=10)
    return row


def show(wires,pair,j,label):
    t = texts(wires,pair,ARMS[j])
    assert [replay(bytes(map(A.index,x)),pair,ARMS[j]) for x in t]==list(map(bytes,wires))
    print(label,pair,j)
    print('\n'.join(t))


def main():
    start = time.perf_counter()
    books = audit_books()
    result = dict(corruptions=controls(books),plant=[],negative=[])
    for i in range(24):
        w = plant(i,books)
        result['plant'].append(test(w,f'plant-{i}-'))
        result['negative'].append(test(shuffle(w,'negative',i),f'negative-{i}-'))
    for tag in ('plant','negative'):
        print(tag,sum(x['hit'] for x in result[tag]))
    panels,chart,wires = load()
    for j,a in enumerate(ARMS):
        show(wires,PAIR,j,'actual')
        for panel,w in zip(panels,wires):
            assert panel==[panel[0],66]+[chart[v] for v in replay(inverse(w,PAIR,a),PAIR,a)]
    result['E']=test(wires,inspect=True)
    print(result['E']['scores'],result['E']['numerators'])
    result['seconds']=time.perf_counter()-start
    print(result['seconds'])
    (OUT/'trial.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__=='__main__':
    main()

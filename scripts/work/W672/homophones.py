"""G: fixed homophone books, including an independently verified selector."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from time import perf_counter

from literal import PM,S,A,M,I,HEAD,PANELS,GEN,ROOT,data,inv,digest,save
from replay import draws,shuffle
from reserved import initial

SOURCES = ("english_pg5186","finnish_pg7000")
CHARTS = ("group","layers","cycle")
MOVES = ("fixed","bottom","swap","gather")
PICKS = ("round","floor","rotate")


@lru_cache(maxsize=2)
def source(lang):
    alphabet = HEAD if lang else HEAD[:26]+" "
    path = ROOT/"data/reference_texts"/("kalevala_"+SOURCES[lang]+".txt")
    return alphabet,Counter(path.read_text().upper())


@lru_cache(maxsize=12)
def allocation(lang,n,chart):
    a,f = source(lang)
    if chart == "cycle":
        book = (a*4)[:n]
    else:
        total = sum(f[c] for c in a)
        units = {c:divmod(f[c]*(n-len(a)),total) for c in a}
        left = n-len(a)-sum(q for q,r in units.values())
        extra = sorted(a,key=lambda c:-units[c][1])[:left]
        depth = {c:1+units[c][0]+int(c in extra) for c in a}
        order = sorted(a,key=lambda c:-f[c])
        if chart == "group":
            book = "".join(c*depth[c] for c in order)
        else:
            book = "".join(c for j in range(max(depth.values())) for c in order if j<depth[c])
    assert len(book) == n and set(book) == set(a)
    return book,{c:[i for i,x in enumerate(book) if x==c] for c in a}


def witness(wires,book,groups,d):
    result = []
    pos = inv(d)
    for row in wires:
        text,occ = "",[]
        for c in row[1:]:
            r = pos[c]
            ch = book[r]
            occ.append(groups[ch].index(r))
            text += ch
        assert [d[groups[ch][k]] for ch,k in zip(text,occ)] == row[1:]
        result.append(text)
    return result


@lru_cache(maxsize=2)
def common(n):
    _,s = initial(n)
    r = PM(s)
    row = r.shuffle()
    assert row == shuffle(draws(S,n),I)
    return row,inv(row)


def selector(n,mode,move):
    k = n+82*(move=="gather")
    rng = PM(S*pow(A,k,M)%M)
    other = draws(S,k)
    counts = Counter()
    def choose(ch,b):
        nonlocal k
        if mode == "rotate":
            v = counts[ch] % b
            counts[ch] += 1
            return v
        k += 1
        j = rng.draw(b-1)
        assert j == other(b)
        if mode == "round":
            return j
        x = rng.state*b//M
        assert x == int((pow(A,k,M)*S % M)/M*b)
        return x
    return choose


def walk(start,n,book,groups,pick,move,last,wire=None,text=None):
    """Stop at a violated choice. Check by physical encoding on every tick."""
    d = start[:]
    pos = inv(start)
    q,back = common(n)
    choose = selector(n,pick,move)
    encoded,letters = [],[]
    first = None
    for v in (wire if wire is not None else text):
        if wire is not None:
            r = pos[v]
            assert d[r] == v
            if r >= len(book):
                first = "reserved"
                break
            ch = book[r]
        else:
            ch = v
        possible = [j for j in groups[ch] if j != pos[last]]
        direct = [c for t,c in enumerate(d[:len(book)]) if book[t] == ch and c != last]
        assert [d[j] for j in possible] == direct
        if not possible:
            first = "blocked"
            break
        sample = choose(ch,len(possible))
        slot = possible[sample]
        actual = direct[sample]
        assert pos[actual] == slot
        if wire is not None and actual != v:
            first = "choice"
            break
        assert actual != last
        letters.append(ch)
        encoded.append(actual)
        last = actual
        if move == "bottom":
            d.append(d.pop(slot))
            pos = [82 if x==slot else x-(x>slot) for x in pos]
        elif move == "swap":
            d[slot],d[-1] = d[-1],d[slot]
            pos = [82 if x==slot else slot if x==82 else x for x in pos]
        elif move == "gather":
            d = [d[x] for x in q]
            pos = [back[x] for x in pos]
    assert inv(d) == pos
    return "".join(letters),encoded,first


def controls():
    tested = 0
    for lang,chart,size,pick,move in product((0,1),CHARTS,(74,83),PICKS,MOVES):
        text = ("THE DAY IS WARM AND THE SUN IS HIGH" if not lang
                else "PÄIVÄ ON LÄMIN JA AURINKO PAISTAA")
        d = list(initial(82)[0])
        book,groups = allocation(lang,size,chart)
        # Plants use characters with at least two slots to avoid a blocked
        # singleton after a card movement.
        known = "".join(c if len(groups[c]) > 1 else " " for c in text)
        assert len(groups[" "]) > 1
        args = d,82,book,groups,pick,move,d[74]
        t,wire,err = walk(*args,text=known)
        assert t == known and not err
        assert walk(*args,wire=wire) == (t,wire,None)
        assert walk(*args,wire=[d[74]])[2] is not None
        tested += 1
    return tested


def main():
    before = perf_counter()
    plants = controls()
    print("plants",plants)
    wires = data()
    hist = defaultdict(Counter)
    top = {}
    count = 0
    failures = Counter()
    books = {}
    d = list(initial(82)[0])
    path = GEN/"homophones.txt"
    GEN.mkdir(exist_ok=True,parents=True)
    with path.open("w") as f:
        for lang,chart in product((0,1),CHARTS):
            print(lang,chart,file=f)
            for tag,t in zip(PANELS,witness(wires,*allocation(lang,83,chart),d)):
                print(tag,t[:15]+"|"+t[15:],file=f)
    full = []
    for n,start,nonce,lang,size,chart,pick,move in product(
            (9,82),(1,2,16),(False,True),(0,1),(74,83),CHARTS,PICKS,MOVES):
        spec = (n,start,nonce,lang,size,chart,pick,move)
        book,groups = allocation(lang,size,chart)
        books[str((lang,size,chart))] = book
        count += 1
        for m,wire in enumerate(wires):
            deck = list(initial(n)[0])
            if nonce:
                deck[0],deck[74+m] = deck[74+m],deck[0]
            args = deck,n,book,groups,pick,move,wire[start-1]
            t,enc,reason = walk(*args,wire=wire[start:])
            assert enc == wire[start:start+len(t)]
            assert walk(*args,text=t) == (t,enc,None)
            hist[pick][len(t)] += 1
            if len(t) > top.get(pick,[-1])[0]:
                top[pick] = [len(t),spec,PANELS[m]]
            if reason:
                failures[reason] += 1
            else:
                assert enc == wire[start:]
                full.append((spec,PANELS[m],t))
                print(full[-1])
    stats = dict(witness_settings=6,settings=count,panels=9*count,controls=plants,
                 books=books,histograms=hist,top=top,failures=failures,solutions=full,
                 file=digest(path),seconds=round(perf_counter()-before,5))
    save("homophones.json",stats)
    print(count,len(full),top,failures,stats["seconds"])


if __name__ == "__main__":
    main()

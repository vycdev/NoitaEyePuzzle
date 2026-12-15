"""SD, physical spellings, comparison packets and W719 reference functions."""
from pathlib import Path
import ast, json, os, random, sys
from itertools import product
from functools import lru_cache
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / 'results/work/W813'
GEN = ROOT / 'generated/work_W813'
os.environ['W709_WORK'] = str(GEN)
sys.path[1:1] = [str(HERE.parent/x) for x in ('W709','W719')]
import w709lib as W
import check as C
del sys.path[1:3]
assert Path(C.__file__).resolve().parent == HERE.parent/'W719'
assert Path(W.__file__).resolve().parent == HERE.parent/'W709'

# The system python3 has no numpy. Use the original pure-Python functions
# without the unused array code or module-level filesystem side effects.
def scalar_functions(path, names, **bindings):
    mod = ast.parse((HERE.parent/path).read_text())
    mod.body = [f for f in mod.body if isinstance(f,ast.FunctionDef) and f.name in names]
    assert len(mod.body)==len(names)
    exec(compile(mod,path,'exec'),bindings)
    return SimpleNamespace(**bindings)

L = scalar_functions('W719/w719lib.py', ['cell_events','fval','by_entry','single_chain','chain_ok'],
                     P=W.P,G=W.G)
CTRL = scalar_functions('W719/controls.py', ['set_partitions','arc_count','random_book','encode_fault'],
                        W=W,L=SimpleNamespace(NB=82))
SD = scalar_functions('W721/w721lib.py', ['y_sd'])
STOPS = [W.STOP9,W.STOP82,W.SINGLE]
CELLS = list(product(range(3),(1,3),'RF'))
LENS = [99,103,118,102,137,124,119,120,114]

def save(name, value):
    (OUT/(name+'.json')).write_text(json.dumps(value,separators=(',',':'))+'\n')

def decks():
    decks = W.decks()
    ref = json.loads((ROOT/'results/work/W671/deck.json').read_text())
    s=W.S0
    assert len(ref['raw_draws'])==len(ref['j'])==82
    for i in range(82):
        s=C.nxt(s)
        assert s==ref['raw_draws'][i] and C.rnd(s,83-i)==ref['j'][i]
    assert C.nxt(s)==STOPS[2]
    for n,name in [(9,'D9'),(82,'D')]:
        assert C.deck(n)==(list(decks[name]),STOPS[int(n==82)])
    return [decks['D9'],decks['D'],decks['D']]

def packets():
    ws = C.wires(ROOT/'data/derived/messages.json',ROOT/'data/derived/trigrams.csv')
    B = decks()
    assert ws==W.load_wires() and [len(w) for w in ws]==LENS
    assert all(w[1:3]==[66,5] for w in ws)
    for i,k in ((0,24),(6,20)):
        assert len({tuple(w[1:k+1]) for w in ws[i:i+3]})==1
        assert len({w[k+1] for w in ws[i:i+3]})>1
    assert all(list(d[74:])==[w[0] for w in ws] for d in B)
    yield 'eye',ws,B
    rng=random.Random(813)
    for i in range(8):
        r=list(range(83)); rng.shuffle(r)
        yield 'labels'+str(i),[[w[0]]+[r[x] for x in w[1:]] for w in ws],B
    for i in range(8):
        j=list(range(74)); rng.shuffle(j)
        yield 'deck'+str(i),ws,[tuple(d[t] for t in j)+d[74:] for d in B]

def ranks(ws,B,f,route):
    if any(w[f]==(B[0] if f==1 else w[2]) for w in ws):
        return None
    ys=[SD.y_sd(B,w,f)[0] for w in ws]
    pos={x:i for i,x in enumerate(B)}
    alt=[]
    for w in ws:
        prev=B[0] if f==1 else w[2]
        row=[]
        for x in w[f:]:
            assert x!=prev
            row.append(pos[x]-int(pos[x]>pos[prev]))
            prev=x
        alt.append(row)
    assert ys==alt
    return (ys,alt)[route]

@lru_cache(None)
def source(lang):
    path=W.dpath(('kalevala_english_pg5186.txt','kalevala_finnish_pg7000.txt')[lang])
    return W.normalize_text(path.read_text(encoding='utf-8'),W.ALPHA[lang])

def word(rng,n,L):
    while True:
        w=[rng.randrange(n) for _ in range(L)]
        if sum(w)%n: return w

def encode(text,B,f,stop,samp,book,w,previous=5):
    """Literal left rotation of the book, read copies in order."""
    out=[]
    prev=B[0] if f==1 else previous
    b=0
    s=stop
    for t,x in enumerate(text):
        s=C.nxt(s)
        a=(b+w[t%len(w)])%len(book)
        choices=[j for j,c in enumerate(book[a:]+book[:a]) if c==x]
        which=samp if samp!='X' else ('R' if (b+t+ord(x))%2 else 'F')
        q=C.rnd(s,len(choices)) if which=='R' else (s*len(choices))//W.P
        y=choices[q]
        prev=[g for g in B if g!=prev][y]
        b=(a+y)%len(book)
        out.append(prev)
    return out

def events(ys,w,stop):
    for row in ys:
        b=0
        s=stop
        for t,y in enumerate(row):
            a=(b+w[t%len(w)])%82
            b=(a+y)%82
            s=s*W.G%W.P
            yield t,y,b,s

def line(n,stop,samp,ys,lengths,limit,mode,extra=()):
    # 0 exhaustive target, 1 supplied practice word, 2 exhaustive tiny,
    # 3 and 4 anonymous practice inputs (no supplied word or groups)
    parts=[n,stop,samp,len(ys),*lengths,limit,mode]
    for r in ys: parts.extend([len(r),*r])
    return ' '.join(map(str,parts+list(extra)))+'\n'

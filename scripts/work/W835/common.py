"""Exact public inputs, controls and build helpers for W835. Run at repository root."""
from pathlib import Path
import hashlib, json, os, random, subprocess, sys, time, unicodedata
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TMP = ROOT/'generated/work_W835'
OUT = ROOT/'results/work/W835'
TMP.mkdir(parents=True,exist_ok=True)
OUT.mkdir(parents=True,exist_ok=True)
assert Path.cwd() == ROOT
os.environ.update(TMPDIR=str(TMP),CLANG_MODULE_CACHE_PATH=str(TMP/'clang'),
                  W721_ROOT=str(ROOT), W721_OUT=str(TMP))
sys.path[:0] = [str(HERE.parent/x) for x in ('W714','W721')]
import inputs, search, verify, w721lib as w
from inputs import S,G,P,STOPS,sha
sys.path.insert(0,str(HERE))

def save(name,obj):
    data=json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n'
    assert len(data.encode()) < 2**20
    (OUT/(name+'.json')).write_text(data)

def build(name):
    exe=TMP/name
    subprocess.run(['clang++','-std=c++17','-Wall','-Wextra','-O3',HERE/(name+'.cpp'),'-o',exe],check=True)
    return exe

def stream(arm):
    return random.Random('W835/'+arm)

def load_books():
    books={}
    for lang,book,starts,rec in inputs.books():
        # W714/verify.py word tokenizer, independent of the regex.
        path=Path(w.KAL_EN if lang=='EN' else w.KAL_FI)
        alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if lang=='FI' else '')+' '
        words=''.join(c if c in alphabet else ' ' for c in unicodedata.normalize('NFC',path.read_text().upper())).split()
        norm=' '.join(words)
        assert sha(norm.encode())==rec['normalized_sha']==verify.sha(norm.encode())
        assert book==bytes(map(alphabet.index,norm))
        pos=0
        check=[]
        for word in words:
            if pos+64<=len(book):check.append(pos)
            pos+=1+len(word)
        assert check==starts
        (TMP/lang).write_bytes(book)
        rec.pop('restricted_last')
        rec.update(alphabet=alphabet,thousandth=starts[999],
                   distinct_64=len(set(book[i:i+64] for i in starts)))
        books[lang]=(book,starts,rec)
    return books

def deals():
    bases=inputs.decks()
    rec=json.loads((ROOT/'results/work/W671/deck.json').read_text())
    # Independent jump-ahead construction as in W714/verify.py.
    states=[S*pow(G,i,P)%P for i in range(1,84)]
    js=[round(i*s/P) for i,s in zip(range(82,-1,-1),states)]
    assert states[:82]==rec['raw_draws'] and js[:-1]==rec['j']
    alt=list(range(83))
    for k,i in enumerate(range(82,0,-1)):
        j=states[k]*(i+1)//P
        assert j==rec['random_inclusive_j'][k]
        alt[i],alt[j]=alt[j],alt[i]
    assert alt[-9:]==rec['inclusive_tail']
    for name,n in STOPS.items():
        d,s=w.shuffle(n)
        assert bytes(d)==bases[name] and s==states[n-1]
        assert list(bases[name][74:])==rec['c0_by_id']
    return bases

def eyes():
    panels,info=inputs.panels()
    rows=w.load_messages()
    assert rows==w.load_trigrams() and panels==tuple(bytes(rows[k]) for k in (0,6))
    for key in ('F2U0','F3U0'):
        for b in deals().values():
            for i in (0,6):
                ranks,fail=w.y_machine(b,rows[i],key)
                frame=w.start_of('M',key)
                assert fail is None and w.enc_machine(b,ranks,key,rows[i][:frame])==rows[i]
    return panels,info

def packets():
    yield 'eye',None,None
    for kind,n in [('label',83),('head',74)]:
        rng=stream(kind)
        for i in range(8):
            order=list(range(n))
            rng.shuffle(order)
            yield kind+str(i),bytes(order) if n==83 else None,order if n==74 else None

def settings(panels=None,lab=None,head=None):
    for name,b in deals().items():
        if head:b=bytes(b[j] for j in head)+b[74:]
        for frame in (1,3):
            c2=lab[5] if lab else 5
            d=bytearray(b)
            if frame==3:
                i=d.index(c2)
                d[0],d[i]=d[i],d[0]
            wires=()
            if panels:
                wires=tuple(bytes(lab[x] if lab else x for x in row[frame:frame+64]) for row in panels)
            for extra in (0,1):
                yield f'{name}.{frame}.{extra}',bytes(d),S*pow(G,STOPS[name],P)%P,extra,wires

def key_for(rng,alphabet):
    return [2*r+rng.randrange(2) for r in rng.sample(range(1,83),alphabet)]

def encode(text,key,d,s,extra,check=False):
    a=list(d)
    out,cost=[],[0]
    start=s
    for l in text:
        r,e=divmod(key[l],2)
        out.append(a[r])
        a[0],a[r]=a[r],a[0]
        lo,stop=(r,83) if e else (1,r+1)
        if check:
            ref=inputs.replay.shuffled(s,a[lo:stop])
        for i in range(stop-1,lo-extra,-1):
            s=G*s%P
            j=lo+((i-lo)*s+P//2)//P
            a[i],a[j]=a[j],a[i]
        cost.append(cost[-1]+stop-lo-1+extra)
        if check:
            assert ref==a[lo:stop] and s==start*pow(G,cost[-1],P)%P
    return bytes(out),cost

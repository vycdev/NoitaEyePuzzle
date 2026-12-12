"""From repository root: python3 -B scripts/work/W544/screen.py"""
import csv
import hashlib
import json
import random
import re
import sys
import time
import unicodedata
from collections import Counter
from pathlib import Path

sys.path.insert(0, 'scripts')
import corpus

OUT = Path('results/work/W544')
BULK = Path('generated/work_W544')
BOOK = {k: Path('data/reference_texts/kalevala_'+f+'.txt')
        for k,f in [('EN','english_pg5186'),('FI','finnish_pg7000')]}
NAMES = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
VOW = 'AEIOUYÄÖ'
V, D = -1, -2
END, CUT, OK = 255, 254, 253


def write(name, obj):
    (OUT/(name+'.json')).write_text(json.dumps(obj, indent=1)+'\n')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def eyes():
    messages = corpus.load()
    result = []
    with open('data/derived/trigrams.csv') as f:
        rows = csv.DictReader(f)
        for name in corpus.NAMES:
            msg = messages[name]
            physical = msg['rows']
            assert corpus.triangles(physical) == msg['trigrams']
            raw = []
            for p,(a,b) in enumerate(zip(physical[::2],physical[1::2])):
                wire = []
                for i in range(max(len(a),len(b))):
                    wire.extend([a[i],b[i]] if i%3==0 else
                                ([a[i],b[i]] if i%3==1 and i<len(b)
                                 else [a[i]] if i%3==1 else [b[i],a[i]]))
                # Stack order A0,B0,A1,B1,B2,A2 -> A0,A1,B0,B2,B1,A2.
                assert len(wire)%3==0
                for j in range(0,len(wire),3):
                    x,y,z = wire[j:j+3]
                    ds = (x,z,y) if j%6==0 else (y,x,z)
                    s = ''.join(map(str,ds))
                    n = int(s,5)
                    r = next(rows)
                    assert list(r.values()) == [name,str(len(raw)),str(p),
                        'down' if j%6 else 'up',s,str(n)]
                    raw.append(n)
            assert raw==msg['values'] and raw[1]==66
            assert all(a!=b for a,b in zip(raw[1:],raw[2:]))
            result.append(raw[2:])
        assert next(rows,None) is None
    assert [len(y)+1 for y in result]==[98,102,117,101,136,123,118,119,113]
    return result


def verse(lang):
    en = lang=='EN'
    lines = unicodedata.normalize('NFC',BOOK[lang].read_text('utf-8-sig')).splitlines()
    runs = []
    for i,line in enumerate(lines):
        if line.startswith('*** END') or (en and line=='EPILOGUE'):
            break
        if re.fullmatch(r'RUNE [IVXL]+\.' if en else r' +\w+ runo *',line):
            runs.append([])
            title = i+1 if en else i
        elif runs and i>title and line.strip()!='BOOK II':
            runs[-1].extend(re.findall(r'[^\W\d_]+',line.upper()))
    assert len(runs)==50
    return [[ord(ch)*4+j%4 for w in words for j,ch in enumerate(w)] for words in runs]


def escape(x,arm):
    return (chr(x//4) in VOW)==(arm=='V')


def stream(seq,i,arm):
    while i<len(seq):
        x = seq[i]
        if escape(x,arm):
            yield V
        yield x
        i += 1
        if i<len(seq) and seq[i]//4==x//4:
            yield D
            i += 1


def compare(t,y):
    # Previous equal token and previous equal sign must coincide.
    left,right = {},{}
    for j,b in enumerate(y):
        if j==len(t):
            return j,END
        a = t[j]
        p,q = left.get(a,-1),right.get(b,-1)
        if p!=q:
            return j,max(p,q)
        left[a]=right[b]=j
    return len(y), CUT if t[len(y)-1]==V else OK


def brute(seq,i,arm):
    s = ''.join(chr(x//4) for x in seq[i:i+135])
    out = []
    for m in re.finditer(r'(.)\1|.',s):
        tag = seq[i+m.start()]
        if (m[0][0] in 'AEIOUYÄÖ') != (arm=='C'):
            out.append(-1)
        out.append(tag)
        if len(m[0])==2:
            out.append(-2)
    return out


def pairs(t,y):
    for j in range(min(len(t),len(y))):
        for k in range(j-1,-1,-1):
            if (t[k]==t[j])!=(y[k]==y[j]):
                return j,k
    if len(t)<len(y):
        return len(t),END
    return len(y), CUT if t[len(y)-1]==V else OK


def controls(runs,setting):
    arm = setting[-1]
    assert list(stream([260,261,262,263],0,'V'))==[V,260,D,V,262,D]
    assert list(stream([260,261,262],0,'C'))==[260,D,262]
    assert list(stream([260,261,262,263],1,'V'))==[V,261,D,V,263]
    assert compare([V,260],[66])==(1,CUT)
    rows = []
    for c in range(6):
        rng = random.Random(int(digest(f'W544|{setting}|{c}'.encode()),16))
        r = rng.randrange(50)
        seq = runs[r]
        i = rng.randrange(len(seq)-140) if c else len(seq)-60
        t = brute(seq,i,arm)
        if c:
            t = t[:97+5*c]
            if t[-1]==V:
                t.pop()
        assert len(set(t))<83
        alphabet = list(range(83))
        rng.shuffle(alphabet)
        if alphabet[0]==66:
            alphabet.reverse()
        table = dict(zip(dict.fromkeys(t),alphabet))
        y = [table[x] for x in t]
        j = next(j for j in range(len(t)-1,0,-1) if t[j] in t[:j])
        bad = y[:]
        bad[j] = alphabet[len(table)]
        for a,b in ((y,OK),(bad,t[:j][::-1].index(t[j]))):
            assert all(x!=z for x,z in zip([66]+a,a))
            target = (len(y),OK) if b==OK else (j,j-1-b)
            assert compare(t,a)==pairs(t,a)==target
        k = max(j for j,x in enumerate(t) if x==V)
        assert compare(t,y[:k+1])==pairs(t,y[:k+1])==(k+1,CUT)
        rows.append([r+1,i,len(t),j,k])
    return rows


def scan(runs,ys,setting):
    arm = setting[-1]
    records = bytearray()
    hist = [Counter() for y in ys]
    best = [[-1] for y in ys]
    closed = [[-1] for y in ys]
    fits = []
    for r,seq in enumerate(runs,1):
        for i in range(len(seq)):
            g = stream(seq,i,arm)
            t = []
            if i<100:
                ref = brute(seq,i,arm)
            for h,y in enumerate(ys):
                # Grow only to the next requested comparison, shared among panels.
                left,right = {},{}
                for j,b in enumerate(y):
                    if j==len(t):
                        x = next(g,None)
                        if x is None:
                            k = END
                            break
                        t.append(x)
                    x = t[j]
                    p,q = left.get(x,-1),right.get(b,-1)
                    if p!=q:
                        k = max(p,q)
                        break
                    left[x]=right[b]=j
                else:
                    j = len(y)
                    k = CUT if t[j-1]==V else OK
                if i<100:
                    assert ref[:len(t)]==t and (j,k)==pairs(ref,y)
                records.extend((j,k))
                hist[h][j] += 1
                dangling = j>0 and t[j-1]==V
                if j>best[h][0]:
                    best[h] = [j,r,i,k,dangling]
                if j-dangling>closed[h][0]:
                    closed[h] = [j-dangling,r,i]
                if k==OK:
                    fits.append([h,r,i])
    (BULK/(setting+'.bin')).write_bytes(records)
    return dict(bytes=len(records),sha256=digest(records),best=best,closed=closed,
                fits=fits,hist=hist)


if __name__=='__main__':
    start = time.perf_counter()
    ys = eyes()
    books = {lang:verse(lang) for lang in BOOK}
    inputs = dict(panels=NAMES,support=[len(set(y)) for y in ys],
                  files={str(p):digest(p.read_bytes()) for p in list(BOOK.values())+
                         [Path('data/derived/'+n) for n in ('messages.json','trigrams.csv')]})
    for lang,runs in books.items():
        terms = set().union(*map(set,runs))
        inputs[lang] = dict(lengths=list(map(len,runs)),letters=sum(map(len,runs)),
                            alphabet=''.join(sorted({chr(x//4) for x in terms})),
                            types=len(terms)+2)
    print(inputs,flush=True)
    write('inputs',inputs)
    settings = [lang+arm for lang in BOOK for arm in 'VC']
    write('controls',{s:controls(books[s[:2]],s) for s in settings})
    for s in settings:
        result = scan(books[s[:2]],ys,s)
        print(s,result['best'],len(result['fits']),time.perf_counter()-start,flush=True)
        write(s,result)

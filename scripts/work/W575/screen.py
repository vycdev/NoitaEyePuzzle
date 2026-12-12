"""Run from repository root with -B. No chart is inferred."""
import csv, hashlib, itertools, json, random, re, subprocess, sys, time, unicodedata
from pathlib import Path
import numpy as np
sys.path.append('scripts')
from corpus import NAMES, triangles

OUT = Path('results/work/W575')
TMP = Path('generated/work_W575')
J = Path('data/derived/messages.json')
CSV = J.with_name('trigrams.csv')
K = dict(EN=Path('data/reference_texts/kalevala_english_pg5186.txt'),
         FI=Path('data/reference_texts/kalevala_finnish_pg7000.txt'))
LENS = [98,102,117,101,136,123,118,119,113]
MODES = [''.join(m) for m in itertools.product(K,'FR','OU','PC')]


def rng(arm, rep):
    return random.Random(int.from_bytes(hashlib.sha256(f'W575|{arm}|{rep}'.encode()).digest(),'big'))


def eyes():
    data = json.loads(J.read_text())['messages']
    bodies = []
    with CSV.open() as f:
        rows = csv.reader(f)
        next(rows)
        for name,n in zip(NAMES,LENS):
            item = data[name]
            physical = item['rows']
            ts = triangles(physical)
            assert ts == item['trigrams']
            digits = []
            for a,b in zip(physical[::2],physical[1::2]):
                for i in range(len(a)):
                    if i%3==0:
                        digits.append([a[i],a[i+1],b[i]])
                    elif i%3==2:
                        digits.append([b[i],b[i-1],a[i]])
            values = [int(''.join(map(str,d)),5) for d in digits]
            assert values == item['values'] and len(values)==n+1 and values[1]==66
            for i,t in enumerate(ts):
                assert t['digits']==digits[i] and t['value']==values[i]
                assert next(rows)==[name,str(i),str(t['row_pair']),t['type'],
                                    ''.join(map(str,digits[i])),str(values[i])]
            bodies.append(values[1:])
        assert next(rows,None) is None
    abc = sorted(set(sum(bodies,[])))
    assert len(abc)==83
    return [[abc.index(x) for x in b[1:]] for b in bodies]


def books():
    out = {}
    for lang,path in K.items():
        s = path.read_text(encoding='utf-8-sig')
        if lang=='EN':
            parts = re.split(r'(?m)^RUNE [IVXL]+\.[ \t]*$',s.split('\nEPILOGUE\n')[0])[1:]
            parts = [p.lstrip().split('\n',1)[1] for p in parts]
        else:
            parts = re.split(r'(?m)^ {2,4}[A-ZÄÖÅ][a-zäöå]+ runo[ \t]*$',
                             s.split('\n*** END OF THE PROJECT GUTENBERG')[0])[1:]
        words = [re.findall(r'[^\W\d_]+',unicodedata.normalize('NFC',p).upper()) for p in parts]
        audit = []
        skip = False
        for line in s.splitlines():
            if line=='EPILOGUE' or line.startswith('*** END OF THE PROJECT GUTENBERG'):
                break
            if lang=='EN' and line.startswith('RUNE ') and line.rstrip().endswith('.'):
                audit.append([])
                skip = True
            elif skip:
                assert line.strip()
                skip = False
            elif lang=='FI' and 2<=len(line)-len(line.lstrip(' '))<=4 and line.strip().endswith(' runo') and len(line.split())==2 and line.split()[0].istitle():
                audit.append([])
            elif audit:
                audit[-1].extend(''.join(c if c.isalpha() else ' ' for c in unicodedata.normalize('NFC',line).upper()).split())
        assert len(words)==50 and audit==words
        out[lang]=words
    return out


def code(seq):
    seen={}
    return [seen.setdefault(x,len(seen)) for x in seq]


def tokens(s, mode):
    pairs = [a+b if mode[3]=='O' or a<=b else b+a for a,b in zip(s,s[1:])]
    if mode[4]=='P':
        return pairs
    return [(x,i%2) for x,group in itertools.groupby(pairs) for i,_ in enumerate(group)]


def direct(s, mode, target):
    t = tokens(s,mode)
    ok = code(t)==code(target)
    assert ok == all((t[i]==t[j])==(target[i]==target[j]) for i in range(len(t)) for j in range(i))
    return ok


def repeats(t):
    last={}
    for i,x in enumerate(t):
        if x in last:
            yield last[x],i
        last[x]=i


def scan(strings, mode, targets):
    # Concatenation is storage only. Validity mask removes every cross-runo span.
    s = ''.join(strings)
    x = np.frombuffer(s.encode('utf-32le'),dtype='<u4')
    a,b=x[:-1],x[1:]
    if mode[3]=='U':
        a,b=np.minimum(a,b),np.maximum(a,b)
    pairs=(a<<16)+b
    ends=np.cumsum(list(map(len,strings)))
    result=[]
    for target in targets:
        n=len(target)
        ij=list(repeats(target))
        i,j=ij[0]
        index=np.flatnonzero(pairs[i:len(s)-n+i]==pairs[j:len(s)-n+j])
        count=len(index)
        for i,j in ij[1:]:
            index=index[pairs[index+i]==pairs[index+j]]
            if not len(index):
                break
        valid=[int(k) for k in index if k+n<ends[np.searchsorted(ends,k,side='right')]]
        hits=[k for k in valid if direct(s[k:k+n+1],mode,target)]
        result.append([len(s)-50*n if len(strings)==50 else len(s)-n,count,len(valid),hits])
    return result


def pack(strings,mode,targets):
    return ' '.join(map(str,[mode[3:],len(strings),*strings,len(targets),
                              *(x for t in targets for x in [len(t),*t])]))+'\n'


def replay(batch):
    raw=subprocess.check_output([str(TMP/'rolling')],input=''.join(batch).encode())
    return [json.loads(line) for line in raw.splitlines()]


def plants(strings,mode):
    g=rng('plants',mode)
    records=[]
    used=set()
    pool=[]
    if mode[3:]=='UP':
        for r,s in enumerate(strings):
            cuts=[-1]+[i for i in range(len(s)-2) if s[i]==s[i+2]]+[len(s)-2]
            for a,b in zip(cuts,cuts[1:]):
                for length in LENS:
                    pool.extend((r,k,length-1) for k in range(a+1,b-length+3))
        g.shuffle(pool)
    for case in range(24):
        for attempt in range(10000):
            r=g.randrange(50)
            n=g.choice(LENS)-1
            s=strings[r]
            k=[0,len(s)-n-1,g.randrange(len(s)-n)][case%3 if attempt<100 else 2]
            if pool:
                r,k,n=pool.pop()
                s=strings[r]
            if (r,k) in used:
                continue
            span=s[k:k+n+1]
            t=code(tokens(span,mode))
            if max(t)<83 and list(repeats(t)) and all(a!=b for a,b in zip(t,t[1:])):
                break
        else:
            raise RuntimeError(mode)
        used.add((r,k))
        alphabet=g.sample(range(83),83)
        good=[alphabet[x] for x in t]
        bad=good.copy()
        i,j=g.choice(list(repeats(t)))
        bad[j]=g.choice(sorted(set(range(83))-{good[i],good[j-1],*good[j+1:j+2]}))
        trials=[good,bad]
        assert [row[-1] for row in scan([span],mode,trials)]==[[0],[]]
        assert replay([pack([span],mode,trials)])==[[[0],[]]]
        full=[row[-1] for row in scan([s],mode,trials)]
        assert full==replay([pack([s],mode,trials)])[0] and k in full[0] and k not in full[1]
        records.append([r+1,k,n,i,j,max(t)+1])
    for end in (False,True):
        for s in strings:
            k=len(s)-17 if end else 0
            t=code(tokens(s[k:k+17],mode))
            if list(repeats(t)) and all(a!=b for a,b in zip(t,t[1:])):
                hits=scan([s],mode,[t])[0][-1]
                assert k in hits and replay([pack([s],mode,[t])])==[[hits]]
                break
        else:
            raise AssertionError(mode)
    return records


def main():
    start=time.monotonic()
    sources=books()
    abc=sorted(set(''.join(w for book in sources.values() for r in book for w in r)))
    assert len(abc)<90
    trans=str.maketrans({ch:chr(33+i) for i,ch in enumerate(abc)})
    info=dict(alphabet=abc,inputs={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [J,CSV,*K.values()]},
              books={l:[[len(r),sum(map(len,r))] for r in book] for l,book in sources.items()})
    results=[]
    controls={}
    for rep in range(40):
        g=rng('words',rep)
        books_rep={}
        for lang,book in sources.items():
            runs=[]
            for words in book:
                w=words.copy()
                if rep:
                    g.shuffle(w)
                runs.append(''.join(w).translate(trans))
            books_rep[lang]=runs
        batch=[]
        rows={}
        for mode in MODES:
            strings=[s if mode[2]=='F' else s[::-1] for s in books_rep[mode[:2]]]
            if not rep:
                controls[mode]=plants(strings,mode)
            if not batch and not rep:
                targets=eyes()
                info['repeats']=[len(list(repeats(t))) for t in targets]
            rows[mode]=scan(strings,mode,targets)
            batch.append(pack(strings,mode,targets))
        assert replay(batch)==[[r[-1] for r in rows[m]] for m in MODES]
        results.append(rows)
        print(rep,sum(len(r[-1]) for a in rows.values() for r in a),round(time.monotonic()-start,2),flush=True)
    info.update(seconds=time.monotonic()-start,controls=controls,scans=results)
    (OUT/'screen.json').write_text(json.dumps(info,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()

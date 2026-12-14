"""Run from repository root with python3 -B scripts/work/W645/screen.py."""
from pathlib import Path
import sys, csv, json, re, unicodedata, time, hashlib
from itertools import product, groupby
from collections import Counter

sys.path.insert(0, str(Path('scripts').resolve()))
import corpus

BOOK = Path("data/reference_texts/kalevala_finnish_pg7000.txt")
CSV = Path("data/derived/trigrams.csv")
OUT = Path("results/work/W645")
V = 'AEIOUYÄÖÅ'
RULES = list(product(('group','single'), ('next','previous')))
NAMES = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()


def read_eyes():
    docs = corpus.load()
    with CSV.open() as f:
        rows = list(csv.DictReader(f))
    panels = []
    for name in corpus.NAMES:
        doc = docs[name]
        assert corpus.triangles(doc['rows']) == doc['trigrams']
        physical = doc['rendered_stream'].rstrip('5').split('5')
        assert [list(map(int,r)) for r in physical] == doc['rows']
        cells = []
        for pair,(a,b) in enumerate(zip(physical[::2],physical[1::2])):
            stream = ''
            for j in range(0,len(a),3):
                stream += a[j:j+2]+b[j:j+1]+b[j+1:j+3][::-1]+a[j+2:j+3]
            assert len(stream)==len(a)+len(b) and len(stream)%3==0
            for k in range(0,len(stream),3):
                s=stream[k:k+3]
                cells.append((len(cells),pair,'down' if k%2 else 'up',s,int(s,5)))
        assert cells==[(int(r['index']),int(r['row_pair']),r['type'],r['digits_base5'],int(r['value']))
                       for r in rows if r['message']==name]
        values=[x[-1] for x in cells]
        assert values==doc['values']==[x['value'] for x in doc['trigrams']]
        assert values[1]==66
        panels.append(values[1:])
    chart=sorted(set(sum(panels,[])))
    assert len(chart)==83 and sum(map(len,panels))+9==len(rows)
    return [[chart.index(x) for x in p[1:]] for p in panels]


def book():
    sections=[]
    for i,line in enumerate(BOOK.read_text(encoding="utf-8-sig").splitlines(),1):
        if line.startswith("*** END OF THE PROJECT GUTENBERG"):
            break
        if re.fullmatch(r' {2,4}\S+ runo *',line) and line.split()[0].istitle():
            sections.append([])
        elif sections:
            sections[-1].extend((w,i) for w in re.findall(r'[^\W\d_]+',unicodedata.normalize("NFC",line).upper()))
    assert len(sections)==50
    return sections


def split(w,kind,side):
    runs=list(re.finditer('['+V+']'+('+' if kind=='group' else ''),w))
    cuts=[0]+[b.start() if side=='previous' else a.end() for a,b in zip(runs,runs[1:])]+[len(w)]
    return [w[a:b] for a,b in zip(cuts,cuts[1:])]


def reverse(w,kind,side):
    # Scan right to left. Hold the consonant gap until another vowel arrives.
    out=[]
    edge=len(w)
    right=None
    for i in reversed(range(len(w))):
        if w[i] in V:
            if right is not None and (kind=='single' or right!=i+1):
                cut=i+1 if side=='next' else right
                out.append(w[cut:edge])
                edge=cut
            right=i
    return [w[:edge]]+out[::-1]


def tape(words,rule):
    raw=[]
    boundary={0}
    loc=[]
    for n,(w,line) in enumerate(words):
        chunks=split(w,*rule)
        assert chunks==reverse(w,*rule) and ''.join(chunks)==w and all(chunks)
        raw.extend(chunks)
        loc.extend((line,n,j) for j in range(len(chunks)))
        boundary.add(len(raw))
    tokens=[(s,i%2) for s,g in groupby(raw) for i,_ in enumerate(g)]
    check=[]
    for s in raw:
        check.append((s,int(bool(check) and check[-1]==(s,0))))
    assert check==tokens
    return tokens,boundary,loc


def code(seq):
    seen={}
    return [seen.setdefault(x,len(seen)) for x in seq]


def prefix(x,start,c):
    seen={}
    for i,v in enumerate(c):
        if seen.setdefault(x[start+i],len(seen))!=v:
            return i
    return len(c)


def pair_prefix(x,start,y):
    for j in range(1,len(y)):
        for i in range(j):
            if (x[start+i]==x[start+j]) != (y[i]==y[j]):
                return j,i
    return len(y),None


def controls():
    counts=Counter()
    for i in range(24):
        rule=RULES[i%4]
        tokens,_,_=tape([ (w,1) for w in 'KS YÖ YÖ YÖ YÖ Å Ä Ö KALEVALA LAULAA KALEVALA'.split()],rule)
        m=len(tokens)
        y=[(7*r+11*i)%83 for r in code(tokens)]
        assert all(a!=b for a,b in zip(y,y[1:]))
        pos=[0,5,10][i%3]
        wire=[v for v in range(83) if v not in y][:10]
        wire[pos:pos]=y
        for bad in (False,True):
            if bad:
                if i%2:
                    wire[pos+3]=next(v for v in range(83) if v not in wire)
                else:
                    wire[pos+3]=wire[pos]
            window=wire[pos:pos+m]
            assert all(a!=b for a,b in zip(wire,wire[1:]))
            assert prefix(tokens,0,code(window))==pair_prefix(tokens,0,window)[0]==(3 if bad else m)
            counts['negative' if bad else 'positive']+=1
    return counts


def blank():
    return dict(n=0,best=-1,ties=0,hits=[],hist=Counter())


def scan(t,b,loc,r,wire,records):
    dictionary={}
    x=[dictionary.setdefault(k,len(dictionary)) for k in t]
    for name,y in zip(NAMES,wire):
        c=code(y)
        m=len(c)
        both=records[name]
        for s in range(len(x)-m+1):
            h=prefix(x,s,c)
            aligned=s in b and s+m in b
            for rec in (both if aligned else both[:1]):
                rec['n']+=1
                rec['hist'][h]+=1
                if h==m:
                    rec['hits'].append([r,s])
                if h>rec['best']:
                    assert pair_prefix(t,s,y)[0]==h
                    i=pair_prefix(t,s,y)[1]
                    conflict=None if i is None else [i,h,t[s+i],t[s+h],y[i],y[h]]
                    rec.update(best=h,ties=1,at=[r,s,*loc[s]],conflict=conflict)
                elif h==rec['best']:
                    rec['ties']+=1


def main():
    start=time.monotonic()
    report=dict(controls=controls(),hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest()
                                           for p in (BOOK,CSV,CSV.with_name('messages.json'))})
    sections=book()
    wire=read_eyes()
    report.update(lengths=list(map(len,wire)),words=sum(map(len,sections)),rules={})
    for rule in RULES:
        records={n:[blank(),blank()] for n in NAMES}
        totals=Counter()
        for r,words in enumerate(sections,1):
            t,b,loc=tape(words,rule)
            totals.update(chunks=len(t),flags=sum(f for _,f in t))
            scan(t,b,loc,r,wire,records)
        report['rules']['_'.join(rule)]=dict(totals=totals,panels=records)
        print(rule,totals,[[v['best'] for v in vs] for vs in records.values()],flush=True)
    report['seconds']=time.monotonic()-start
    (OUT/'screen.json').write_text(json.dumps(report,indent=1)+'\n')
    print(report['seconds'])


if __name__=='__main__':
    main()

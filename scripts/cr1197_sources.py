"""Independent public-book acquisition and COLRED source laws.

No prior source/statistic generator is imported. Continuous-law bodies are actual
single corpus windows; a finite prefix index conditions their opening tree.
"""
import collections, json, random, re, unicodedata, urllib.request
from cr1197_common import *
from cr1197_stat import geometry

ALPHABETS={'A26':'abcdefghijklmnopqrstuvwxyz','A27':'abcdefghijklmnopqrstuvwxyz ',
           'A30':'abcdefghijklmnopqrstuvwxyzåäö '}
NAMES,FORKS,EDGES=geometry()

def fetch():
    clock('stage2_sources')
    rows=[]
    for b in json.loads((OUT/'RESERVATIONS1197.json').read_text())['books']:
        i=b['book'];url=f'https://www.gutenberg.org/cache/epub/{i}/pg{i}.txt'
        p=BULK/f'books/pg{i}.txt'
        if not p.exists():
            req=urllib.request.Request(url,headers={'User-Agent':'COLRED public puzzle research'})
            p.write_bytes(urllib.request.urlopen(req,timeout=45).read())
        s=p.read_text(encoding='utf-8-sig');header=s[:s.find('*** START')]
        lang=re.search(r'^Language:\s*(.+)',header,re.M)
        expected={'EN':'English','FI':'Finnish','FR':'French','DE':'German'}[b['language']]
        assert lang and expected in lang.group(1),(i,lang.group(1) if lang else 'missing header')
        rows.append(b|dict(url=url,header_language=lang.group(1).strip(),source=pin(p)))
        print('SOURCE',i,expected,len(s),flush=True)
    dump('SOURCES1197',dict(utc=utc(),books=rows))

def body_text(book):
    s=(BULK/f'books/pg{book}.txt').read_text(encoding='utf-8-sig')
    start=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n',s,re.I)
    end=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',s,re.I)
    assert start and end,book
    return s[start.end():end.start()]

def normalize(s,alphabet):
    s=s.lower()
    if alphabet=='A30':s=unicodedata.normalize('NFC',s)
    else:s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode()
    allowed=ALPHABETS[alphabet].replace(' ','')
    spaced=re.sub('[^'+allowed+']+',' ',s).strip()
    # A26 removes spaces after defining the word-boundary sample coordinates.
    if alphabet=='A26':
        words=spaced.split();starts=[];n=0
        for w in words:starts.append(n);n+=len(w)
        return ''.join(words),starts
    return spaced,[m.start() for m in re.finditer(r'(?<!\S)\S',spaced)]

class Segmented:
    def __init__(self,text,starts):
        self.text=text;self.starts=[s for s in starts if s+200<len(text)]
        assert self.starts
    def take(self,rng,n):
        s=rng.choice(self.starts);return self.text[s:s+n],s
    def packet(self,rng):
        rows=[];provenance=[]
        for a in range(9):
            f=max((FORKS[b,a] for b in range(a)),default=0)
            parent=next((b for b in range(a) if FORKS[b,a]==f),None)
            prefix=rows[parent][:f] if parent is not None else ''
            for attempt in range(100000):
                suffix,offset=self.take(rng,49-f);row=prefix+suffix
                if any(row[ff]==rows[b][ff] for b in range(a) if (ff:=FORKS[b,a])==f):continue
                break
            else:raise RuntimeError('Segmented source rejection cap')
            rows.append(row);provenance.append(dict(suffix_start=offset,copied_prefix=f,attempts=attempt+1))
        # Mask blocks are separate word-boundary suffix draws, exactly the
        # segmented-law interpretation; copied tails start beyond this statistic.
        for lo,hi,eq in [(24,28,False),(28,32,True),(32,36,False),(36,49,True)]:
            if eq:piece=rows[0][lo:hi]
            else:
                for _ in range(100000):
                    piece,_=self.take(rng,hi-lo)
                    if all(x!=y for x,y in zip(piece,rows[0][lo:hi])) and (lo!=24 or piece[0]!=rows[2][24]):break
                else:raise RuntimeError('Mask segment sampling cap')
            rows[1]=rows[1][:lo]+piece+rows[1][hi:]
        assert_tree(rows)
        return rows,provenance

def assert_tree(rows):
    for (a,b),f in FORKS.items():
        assert rows[a][:f]==rows[b][:f] and rows[a][f]!=rows[b][f]

class Continuous:
    def __init__(self,text):
        self.text=text
        # Retain only genuinely branching prefixes at the four needed depths.
        # Window starts may be mid-word; every emitted body remains one unedited
        # normalized 49-character corpus window, never a join or overwrite.
        indexes={d:collections.defaultdict(dict) for d in [5,9,20,24]}
        for s in range(len(text)-49):
            for d,idx in indexes.items():
                prefix=text[s:s+d];c=text[s+d]
                idx[prefix].setdefault(c,[]).append(s)
        self.idx=indexes
        self.a=[p for p,m in indexes[24].items() if len(m)>=3]
        good20=[p for p,m in indexes[20].items() if len(m)>=3]
        good9=collections.defaultdict(list)
        for p in good20:
            q=p[:9]
            if len(indexes[9][q])>=2:good9[q].append(p)
        self.b=collections.defaultdict(list)
        for q in good9:
            p=q[:5]
            if len(indexes[5][p])>=3:self.b[p].append(q)
        self.good9=good9
        self.roots=[]
        for a in self.a:
            for b in self.b:
                if a[:2]==b[:2] and a[2]!=b[2]:self.roots.append((a,b))
        self.support=dict(A24=len(self.a),B5=len(self.b),root_pairs=len(self.roots),
                          window_starts=len(text)-49,continuous=True,mask_imposed=False)
    def packet(self,rng):
        if not self.roots:raise ValueError('EMPTY_CONTINUOUS_TREE_SUPPORT')
        a,b=rng.choice(self.roots);slots=[None]*9
        def pick(prefix,c):return rng.choice(self.idx[len(prefix)][prefix][c])
        ac=rng.sample(list(self.idx[24][a]),3)
        for i,c in enumerate(ac):slots[i]=pick(a,c)
        q=rng.choice(self.b[b]);p=rng.choice(self.good9[q])
        bc=q[5];others=rng.sample([c for c in self.idx[5][b] if c!=bc],2)
        slots[3]=pick(b,others[0]);slots[5]=pick(b,others[1])
        slots[4]=pick(q,rng.choice([c for c in self.idx[9][q] if c!=p[9]]))
        for i,c in zip([6,7,8],rng.sample(list(self.idx[20][p]),3)):slots[i]=pick(p,c)
        rows=[self.text[s:s+49] for s in slots];assert_tree(rows)
        return rows,[dict(continuous_start=s) for s in slots]

if __name__=='__main__':fetch()

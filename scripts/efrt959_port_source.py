"""Exact public-book windows on the committed openings-only tree."""
from efrt959_port_common import *
import urllib.request

TOPO = ([0,1,2,3,4,5,6,7,8],2,[([0,1,2],24,[0,1,2]),
    ([3,4,5,6,7,8],5,[3,5,([4,6,7,8],9,[4,([6,7,8],20,[6,7,8])])])])
BOOKS = {}

def fetch(bid):
    rawpath = G/'books'/f'pg{bid}.txt'
    url = f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
    if not rawpath.exists():
        req = urllib.request.Request(url,headers={'User-Agent':'Public domain synthetic cipher research'})
        rawpath.write_bytes(urllib.request.urlopen(req,timeout=40).read())
    raw = rawpath.read_text(encoding='utf-8-sig')
    start = re.search(r'\*\*\* START OF .*?\*\*\*',raw)
    end = re.search(r'\*\*\* END OF .*?\*\*\*',raw)
    assert start and end
    text = ' '.join(re.sub('[^a-zäöå]+',' ',raw[start.end():end.start()].lower()).split())
    (G/'books'/f'text{bid}.txt').write_text(text)
    title = re.search(r'^Title:\s*(.*)',raw,re.M)
    return dict(book=bid,url=url,title=title[1].strip() if title else '',
        raw_sha256=sha(rawpath),normalized_sha256=sha(G/'books'/f'text{bid}.txt'),
        characters=len(text))

class Book:
    def __init__(self,bid):
        self.bid = bid
        self.text = (G/'books'/f'text{bid}.txt').read_text()
        self.starts = [m.start() for m in re.finditer(r'(?<!\S)\S',self.text)]
        self.cache = {}

    def choose(self,n,trailing,rng,exclude):
        k = (n,trailing)
        if k not in self.cache:
            self.cache[k] = [s for s in self.starts if s+n<len(self.text) and
                ((self.text[s+n-1]==' ') if trailing else
                 (self.text[s+n-1]!=' ' and self.text[s+n]==' '))]
        starts = [s for s in self.cache[k] if self.text[s] not in exclude]
        if not starts:
            raise RuntimeError(('NO_WORD_WINDOW',self.bid,n,trailing,exclude))
        off = starts[rng.randrange(len(starts))]
        return self.text[off:off+n],dict(book=self.bid,offset=off,length=n,trailing_space=trailing)

def natural(bid,seed):
    if bid not in BOOKS:
        BOOKS[bid] = Book(bid)
    bk = BOOKS[bid]
    rng = random.Random(seed)
    texts = ['']*9
    windows = []
    def grow(node,start,exclude=()):
        if isinstance(node,int):
            ids,end,children,trailing = [node],L[node],[],False
        else:
            ids,end,children = node
            trailing = True
        s,w = bk.choose(end-start,trailing,rng,exclude)
        for b in ids:
            texts[b] += s
            windows.append(dict(body=b,target_start=start,**w))
        used = []
        for child in children:
            used.append(grow(child,end,used))
        return s[0]
    grow(TOPO,0)
    pt = [[ABC.index(c) for c in s] for s in texts]
    validate_framing(pt)
    for w in windows:
        assert texts[w['body']][w['target_start']:w['target_start']+w['length']] == bk.text[w['offset']:w['offset']+w['length']]
    return dict(plaintext=pt,windows=windows,book=bid,source_seed=seed,
        framing='OPENINGS_ONLY_WORD_WINDOWS',verbatim_characters=1027,
        semantics='Concatenated word-aligned book windows; not continuous document prose.')

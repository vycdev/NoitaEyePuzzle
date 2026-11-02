"""Exact public-book windows on the committed openings-only tree."""
from marathon59_decode_common import *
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
    text = ' '.join(re.sub('[^a-z]+',' ',raw[start.end():end.start()].lower()).split())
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

def null_from(parent,seed):
    """K927: histogram-preserving conditional suffix permutations, bounded."""
    rng = random.Random(seed)
    out = []
    tries = []
    for b,body in enumerate(parent):
        fixed = OPEN[b]+1
        tail = body[fixed:]
        for attempt in range(1000):
            newtail = tail.copy()
            rng.shuffle(newtail)
            candidate = body[:fixed]+newtail
            if all(x!=y for x,y in zip(candidate,candidate[1:])) and candidate!=body:
                out.append(candidate)
                tries.append(attempt+1)
                break
        else:
            raise RuntimeError(('NULL_BUILD_BLOCKED',b))
    return out,tries

def certify_null(parent,null):
    # Certifier reconstructs invariants from actual outputs; no flags are trusted.
    validate_framing(parent)
    validate_framing(null)
    rows=[]
    for b,(old,new) in enumerate(zip(parent,null)):
        assert collections.Counter(old)==collections.Counter(new)
        assert old[:OPEN[b]+1]==new[:OPEN[b]+1]
        assert all(x!=y for x,y in zip(new,new[1:]))
        changed=sum(x!=y for x,y in zip(old,new))
        assert changed>0
        rows.append(dict(body=b,length=len(new),histogram_preserved=True,
            fixed_prefix_including_fork=OPEN[b]+1,changed_positions=changed,
            no_adjacent_doubles=True))
    return dict(pass_certificate=True,rows=rows,pairwise_opening_forks=36,
        isomorph_blocks_used_by_test='Only identical shared opening prefixes; all values fixed.',
        late_isomorph_blocks_used=0,complete_18_relation_framing=False,
        kernel='K927: uniform Fisher-Yates tail permutations with rejection of adjacent doubles and identity, maximum1000 per body.',
        equivalence_to_904='Equivalent for the declared openings-only invariant set, not byte-identical904/759 or an assertion about its stationary law.',
        discriminated_feature='Chronological membership in the crib-conditioned transducer image, not a source-only score.')

if __name__=='__main__':
    checkpoint('stage2_source_and_throwaway_construction_before')
    started=time.monotonic()
    rows=[fetch(bid) for bid in [11,84,98]]
    prior=read(ROOT/'results/small_key_gate_20261102/BOOKS.json')
    for row in rows:
        expected=next(x for x in prior['rows'] if x['book']==row['book'])
        assert row['normalized_sha256']==expected['normalized_sha256'],row['book']
    write(R/'SOURCES.json',dict(rows=rows,readability_training=[11,84],
        throwaway_control=98,main_books_preselected=[161,105]))
    from marathon59_decode_encoder import encode
    p=natural(98,9270001)
    checks=[]
    for model,key in [('C1',[5,7,3,11,17]),('K1',[731,11,17])]:
        ct=encode(model,key,p['plaintext'])
        checks.append(dict(model=model,public_key=key,
            plaintext_framing=validate_framing(p['plaintext']),
            ciphertext_framing=validate_framing(ct),
            no_doubles=all(x!=y for b in ct for x,y in zip(b,b[1:])),
            ciphertext_sha256=digest(ct)))
        null,tries=null_from(ct,9270002)
        checks[-1]['null']=certify_null(ct,null)
    write(R/'CONSTRUCTION.json',dict(checks=checks,secret_recovery_credit=False,
        source='Public fixed-key throwaway only; before fresh secret cases.'))
    charge('stage2_source_and_construction',time.monotonic()-started)
    checkpoint('stage2_throwaway_construction_complete',models=2)

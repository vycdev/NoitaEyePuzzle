"""Reserved public prose fragments with explicit joins, before puzzle search."""
from ks1119_solver import *
import ctypes
import numpy as np
PILOT_CANDIDATES=[275,651,1008,1584,1640,1646,1951,2145,2323,2530,2834,4499,5201,5684,5998,6768]
GATE_CANDIDATES=[8905,9371,9551,10558,13505,16878,17701,19633]
BOUNDS=[0,2,5,9,20,24,28,32,36,49]
def fetch(book):
    assert book in read(R/'RESERVATIONS1119.json')['reserved_ids']
    rawp=G/f'books/PG{book}.raw.txt';rawp.parent.mkdir(parents=True,exist_ok=True);url=f'https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt'
    if not rawp.exists():rawp.write_bytes(urllib.request.urlopen(url,timeout=25).read())
    raw=rawp.read_text(encoding='utf-8-sig');language=re.search(r'^Language:\s*(.+)$',raw,re.M);title=re.search(r'^Title:\s*(.+)$',raw,re.M);assert language and language[1].strip()=='English'
    assert title and not re.search(r'poem|poetr|verse|songs|lyrics|ballads|sonnet|comedy|traged|shakespeare|milton|homer|dante|virgil|plays|drama|beowulf',title[1],re.I),'NONPROSE_TITLE_FILTER'
    lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert lo and hi
    text=''.join(c for c in unicodedata.normalize('NFKD',raw[lo.end():hi.start()].lower())if not unicodedata.combining(c));text=' '.join(re.sub('[^a-z]+',' ',text).split());assert len(text)>=20000
    p=G/f'books/A27_{book}.txt';p.write_text(text);prior=read(G/'freshness_inventory.json');hashes=[sha(rawp),sha(p),hashlib.sha256(text.replace(' ','').encode()).hexdigest()];assert not set(hashes)&set(prior['hashes']),'SOURCE_HASH_REUSE'
    return dict(book=book,title=title[1].strip(),url=url,characters=len(text),raw=pin(rawp),normalized=pin(p),source_hashes=hashes)
def fragmented(m,seed,books):
    """Never invent a source character: disclose every sampled fragment and join."""
    rng=random.Random(seed);deck=list(range(83));rng.shuffle(deck);h=[a%3 for a in range(27)];rng.shuffle(h);U=actions(m)
    texts={b:(G/f'books/A27_{b}.txt').read_text()for b in books}
    # Prefer one reserved book per case, falling back only in the fixed pool.
    book=rng.choice(books);s=texts[book];windows=[];ct=[[]for _ in L];pt=[[]for _ in L];D=[deck[:]for _ in L];rejections=[]
    def groups(lo,hi):
        roots=list(range(9))
        def root(a):
            while roots[a]!=a:a=roots[a]
            return a
        for i,j,f in TREE:
            if f>=hi:roots[root(i)]=root(j)
        if lo in [28,36]:roots[root(0)]=root(1)
        d=collections.defaultdict(list)
        for b in range(9):d[root(b)].append(b)
        return sorted(d.values(),key=lambda bs:min(bs))
    def attempt(bs,lo,hi):
        length=hi-lo
        for trial in range(100000):
            off=rng.randrange(len(s)-length);frag=[ABC.index(c)for c in s[off:off+length]];newct={};newD={};valid=True
            for b in bs:
                dd=D[b][:];row=[]
                for a in frag:
                    g=dd[m['bank'][a]]
                    if (row and row[-1]==g)or(not row and ct[b]and ct[b][-1]==g):valid=False;break
                    row.append(g);dd=[dd[x]for x in U[h[a]]]
                if not valid:break
                newct[b]=row;newD[b]=dd
            if valid:
                for b in bs:
                    for j in range(9):
                        if j==b:continue
                        other=newct[j]if j in newct else ct[j][lo:hi]
                        if len(other)!=length:continue
                        f=fork(min(b,j),max(b,j))
                        for k,(x,y)in enumerate(zip(newct[b],other)):
                            t=lo+k;eq=(x==y)
                            if (t<f and not eq)or(t==f and eq)or({b,j}=={0,1}and t<49 and eq!=MASK[t]):valid=False;break
                        if not valid:break
                    if not valid:break
            if valid:
                for b in bs:pt[b]+=frag;ct[b]+=newct[b];D[b]=newD[b];windows.append(dict(book=book,body=b,body_start=lo,offset=off,length=length,starts_inside_word=off>0 and s[off-1]!=' '))
                rejections.append(dict(bodies=bs,start=lo,length=length,rejected=trial));return
        raise RuntimeError(('FRAGMENT_SUPPORT_EXHAUSTED',seed,bs,lo,hi))
    for lo,hi in zip(BOUNDS,BOUNDS[1:]):
        for bs in groups(lo,hi):attempt(bs,lo,hi)
    for b,ln in enumerate(L):attempt([b],49,ln)
    assert encrypt(m,pt,deck,h)==ct
    assert all(lcp(ct[i],ct[j])==f for i,j,f in TREE)
    actual=[a==b for a,b in zip(ct[0][:49],ct[1][:49])];assert actual==MASK
    assert not any(a==b for row in ct for a,b in zip(row,row[1:]))
    return dict(seed=seed,model=m,books=[book],naming=deck,h=h,plaintext=pt,ciphertext=ct,source=dict(law='Verbatim normalized public natural-prose fragments; no invented characters. Explicit joins at clocks2,5,9,20,24,28,32,36,49, followed by one continuous natural-prose tail in each body. Fragments can begin inside words. Seeded rejection depends only on public framing, planted member/map, exact36forks, no ciphertext doubles and first49 sharing mask; never search or language scores.',windows=windows,joins=BOUNDS[1:],fragment_rejections=rejections,mask49=actual,mask49_matches_frozen=True,qualification='Framing-qualified joined-prose parent under the explicitly requested joins; not one continuous prose passage. Recovery or language performance is not presumed.'))
def prepare_nulls():subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/rt1065_native.cpp'),'-dynamiclib','-o',str(G/'independent.dylib')],check=True)
def strict_null(parent,seed):
    ns=dict(globals(),MASK=[a==b for a,b in zip(parent[0][:49],parent[1][:49])]);defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},ns);defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},ns)
    child,cert=ns['make_null'](None,parent,seed,truth=None);cert['parent_mask49']=ns['MASK'];cert['historical_mask49']=MASK;cert['matches_historical_mask49']=ns['MASK']==MASK;return child,cert

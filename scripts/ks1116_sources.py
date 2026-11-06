"""Fresh verbatim natural-prose windows; no pasted fragments or source repair."""
from ks1116_solver import *
import ctypes
import numpy as np
PILOT_BOOKS=[7469,9032,1840,21690]
GATE_BOOKS=[913,28749,27587,28809]
FALLBACK_BOOKS=[21180,640,26563,26953,12345,36028,22180,25430,27920,9320,27690,25772,8933,2441]
def fetch(book):
    assert book in read(R/'RESERVATIONS1116.json')['reserved_ids'],'UNRESERVED_SOURCE'
    rawp=G/f'books/PG{book}.raw.txt';rawp.parent.mkdir(parents=True,exist_ok=True);url=f'https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt'
    if not rawp.exists():rawp.write_bytes(urllib.request.urlopen(url,timeout=30).read())
    raw=rawp.read_text(encoding='utf-8-sig');language=re.search(r'^Language:\s*(.+)$',raw,re.M);title=re.search(r'^Title:\s*(.+)$',raw,re.M);assert language and language[1].strip()=='English'
    lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert lo and hi
    text=''.join(c for c in unicodedata.normalize('NFKD',raw[lo.end():hi.start()].lower())if not unicodedata.combining(c));text=' '.join(re.sub('[^a-z]+',' ',text).split());assert len(text)>=20000
    p=G/f'books/A27_{book}.txt';p.write_text(text);prior=read(G/'freshness_inventory.json');hashes=[sha(rawp),sha(p),hashlib.sha256(text.replace(' ','').encode()).hexdigest()];assert not set(hashes)&set(prior['hashes']),'SOURCE_HASH_REUSE'
    return dict(book=book,title=title[1].strip(),url=url,characters=len(text),raw=pin(rawp),normalized=pin(p),source_hashes=hashes)
def natural(m,seed,book):
    rng=random.Random(seed);deck=list(range(83));rng.shuffle(deck);h=[a%3 for a in range(27)];rng.shuffle(h)
    s=(G/f'books/A27_{book}.txt').read_text();seq=np.fromiter((ABC.index(c)for c in s),np.int16);U=actions(m)
    # Consecutive equality is independent of naming and prior deck permutation.
    bad=np.asarray([[m['bank'][a]==U[h[a]][m['bank'][b]]for b in range(27)]for a in range(27)])
    adjacent=bad[seq[:-1],seq[1:]];prefix=np.concatenate(([0],np.cumsum(adjacent,dtype=np.int64)))
    positions=[p for p in range(len(s)-max(L))if (p==0 or s[p-1]==' ')and prefix[p+max(L)-1]==prefix[p]]
    by={k:collections.defaultdict(list)for k in [2,5,9,20,24]}
    for p in positions:
        for k in by:by[k][s[p:p+k]].append(p)
    def choices(ps,k):
        d=collections.defaultdict(list)
        for p in ps:d[s[p+k]].append(p)
        return d
    roots24={v:ps for v,ps in by[24].items()if len(choices(ps,24))>=3};roots20=[(v,ps)for v,ps in by[20].items()if len(choices(ps,20))>=3];rng.shuffle(roots20)
    for v,ps in roots20:
        c5=choices(by[5][v[:5]],5)
        if len(c5)<3:continue
        others5=[a for a in c5 if a!=v[5]];c9=[p for p in by[9][v[:9]]if s[p+9]!=v[9]]
        if not c9:continue
        c24=[(u,qs)for u,qs in roots24.items()if u[:2]==v[:2]and u[2]!=v[2]]
        if not c24:continue
        u,qs=rng.choice(c24);ch24=choices(qs,24);keys=rng.sample(list(ch24),3);p0,p1,p2=[rng.choice(ch24[k])for k in keys]
        ch20=choices(ps,20);keys=rng.sample(list(ch20),3);p6,p7,p8=[rng.choice(ch20[k])for k in keys];k3,k5=rng.sample(others5,2)
        offsets=[p0,p1,p2,rng.choice(c5[k3]),rng.choice(c9),rng.choice(c5[k5]),p6,p7,p8];pt=[[ABC.index(c)for c in s[p:p+ln]]for p,ln in zip(offsets,L)];ct=encrypt(m,pt,deck,h)
        assert all(lcp(ct[i],ct[j])==f for i,j,f in TREE)
        assert not any(a==b for row in ct for a,b in zip(row,row[1:]))
        actual=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]
        return dict(seed=seed,model=m,book=book,naming=deck,h=h,plaintext=pt,ciphertext=ct,source=dict(law='One continuous normalized natural-prose window per body; no joins, overlays, invented characters or language-score conditioning. Word-boundary starts; exact36reset forks. Window eligibility conditioned on public member and seeded map to forbid adjacent ciphertext repeats for136characters.',offsets=offsets,windows=[dict(book=book,body=b,offset=p,length=ln)for b,(p,ln)in enumerate(zip(offsets,L))],eligible_positions=len(positions),roots24=len(roots24),roots20=len(roots20),mask49=actual,mask49_matches_frozen=actual==MASK,qualification='A departure from the Eye49mask makes this a diagnostic cohort with zero owner-gate credit. No claim that a diagnostic success powers Eye access.'))
    return dict(status='SOURCE_NO_FULL_FORK_TREE',book=book,seed=seed,eligible_positions=len(positions),roots24=len(roots24),roots20=len(roots20))
def prepare_nulls():
    subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/rt1065_native.cpp'),'-dynamiclib','-o',str(G/'independent.dylib')],check=True)
def strict_null(parent,seed):
    ns=dict(globals(),MASK=[a==b for a,b in zip(parent[0][:49],parent[1][:49])])
    defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},ns);defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},ns)
    child,cert=ns['make_null'](None,parent,seed,truth=None);cert['parent_mask49']=ns['MASK'];cert['historical_mask49']=MASK;cert['matches_historical_mask49']=ns['MASK']==MASK
    return child,cert

def natural_pool(m,seed,books):
    """Continuous windows with body-specific eligibility from a fixed fresh pool."""
    rng=random.Random(seed);deck=list(range(83));rng.shuffle(deck);h=[a%3 for a in range(27)];rng.shuffle(h);U=actions(m)
    bad=np.asarray([[m['bank'][a]==U[h[a]][m['bank'][b]]for b in range(27)]for a in range(27)])
    texts={b:(G/f'books/A27_{b}.txt').read_text()for b in books};by={k:collections.defaultdict(list)for k in [2,5,9,20,24]};longest={};eligibility={}
    for book,s in texts.items():
        seq=np.fromiter((ABC.index(c)for c in s),np.int16);badat=bad[seq[:-1],seq[1:]];prefix=np.concatenate(([0],np.cumsum(badat,dtype=np.int64)));count=0
        for p in range(len(s)-max(L)):
            if prefix[p+min(L)-1]!=prefix[p]:continue
            key=(book,p);longest[key]=max(ln for ln in set(L)if prefix[p+ln-1]==prefix[p]);count+=1
            for k in by:by[k][s[p:p+k]].append(key)
        eligibility[book]=count
    def char(v,k):return texts[v[0]][v[1]+k]
    def groups(vs,k,ln=0):
        d=collections.defaultdict(list)
        for v in vs:
            if longest[v]>=ln:d[char(v,k)].append(v)
        return d
    def triple(vs,k,bodyids):
        chosen=[];taken=set()
        for b in sorted(bodyids,key=lambda b:-L[b]):
            opts=[(c,ps)for c,ps in groups(vs,k,L[b]).items()if c not in taken]
            if not opts:return None
            c,ps=rng.choice(opts);chosen.append((b,rng.choice(ps)));taken.add(c)
        return dict(chosen)
    r24=[(u,vs)for u,vs in by[24].items()if len(groups(vs,24))>=3];r20=[(v,vs)for v,vs in by[20].items()if len(groups(vs,20))>=3];rng.shuffle(r20);rng.shuffle(r24)
    for v,vs in r20:
        p678=triple(vs,20,[6,7,8])
        if p678 is None:continue
        opts9=[p for p in by[9][v[:9]]if char(p,9)!=v[9]and longest[p]>=L[4]]
        if not opts9:continue
        c5=groups(by[5][v[:5]],5);other5=[c for c in c5 if c!=v[5]]
        if len(other5)<2:continue
        choices35=[]
        for c3,c5v in itertools.permutations(other5,2):
            a=[p for p in c5[c3]if longest[p]>=L[3]];b=[p for p in c5[c5v]if longest[p]>=L[5]]
            if a and b:choices35.append((a,b))
        if not choices35:continue
        for u,qs in r24:
            if u[:2]!=v[:2]or u[2]==v[2]:continue
            p012=triple(qs,24,[0,1,2])
            if p012 is None:continue
            aa,bb=rng.choice(choices35);where={**p012,**p678,3:rng.choice(aa),4:rng.choice(opts9),5:rng.choice(bb)};windows=[where[b]for b in range(9)];pt=[[ABC.index(c)for c in texts[book][p:p+ln]]for (book,p),ln in zip(windows,L)];ct=encrypt(m,pt,deck,h)
            assert all(lcp(ct[i],ct[j])==f for i,j,f in TREE)
            assert not any(a==b for row in ct for a,b in zip(row,row[1:]))
            actual=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]
            return dict(seed=seed,model=m,books=sorted({b for b,p in windows}),naming=deck,h=h,plaintext=pt,ciphertext=ct,source=dict(law='Each entire body is one continuous window from the prospectively fixed fresh prose pool. No joins or overlays. Exact36reset forks and no doubles; eligibility uses each actual body length. Starts may be inside a word; this explicit source-framing departure is diagnostic only.',windows=[dict(book=book,offset=p,length=ln,body=b,starts_inside_word=(p>0 and texts[book][p-1]!=' '))for b,((book,p),ln)in enumerate(zip(windows,L))],eligible_positions=eligibility,roots24=len(r24),roots20=len(r20),mask49=actual,mask49_matches_frozen=actual==MASK,qualification='Any49maskdeparture gives zero owner-gate credit and cannot release Eye access. This cohort is diagnostic because the source preflight changed the window-start prior.'))
    return dict(status='SOURCE_POOL_NO_FULL_FORK_TREE',seed=seed,eligible_positions=eligibility,roots24=len(r24),roots20=len(r20))

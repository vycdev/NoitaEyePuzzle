"""TC puzzle model, copied pure definitions; no historical runtime imports."""
from rj1224_common import *
import functools
import unicodedata
defs('scripts/kc1152_models.py',{'readers','banks','encode','decode'},globals())
defs('scripts/tc2_1165_models.py',{'defect','endpoint','canonical_tape','legal','pulls','physical','uniform_key'},globals())
def compose(f,g):return [f[x] for x in g]
def inverse(p):
    q=[0]*len(p)
    for i,j in enumerate(p):q[j]=i
    return q
def cycle_type(p):
    seen=set();out=[]
    for i in range(len(p)):
        if i in seen:continue
        j=i;k=0
        while j not in seen:seen.add(j);j=p[j];k+=1
        out.append(k)
    return sorted(out)
def trace(pt,T,q,n=83,a=27,initials=None):
    """Literal rotate/swaps. States are site-to-glyph permutations before emit."""
    rs=banks(n,a);tapes=[canonical_tape(p) for p in T];ct=[];states=[]
    for b,row in enumerate(pt):
        D=inverse(q) if initials is None else list(initials[b]);ss=[];rr=[]
        for x in row:
            ss.append(D[:]);rr.append(D[rs[x]]);D=D[1:]+D[:1]
            for u,v in tapes[x]:D[u],D[v]=D[v],D[u]
        ss.append(D[:]);ct.append(rr);states.append(ss)
    return ct,states
def union_source(clauses,lengths=L,extra=()):
    cells=[(b,t) for b,n in enumerate(lengths) for t in range(n)];parent={p:p for p in cells}
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    def join(x,y):
        x,y=find(x),find(y)
        if x!=y:parent[max(x,y)]=min(x,y)
    for c in clauses:
        for t in range(c['length']):join((c['i'],c['start']+t),(c['j'],c['other_start']+t))
    for x,y in extra:join(tuple(x),tuple(y))
    groups=collections.defaultdict(list)
    for p in cells:groups[find(p)].append(p)
    return sorted(groups.values(),key=lambda g:g[0])
def source(lang,role,seed,clauses,lengths=L,extra=()):
    bs=[b for b in read(R/'SOURCES1224.json')['books'] if b['language']==lang and b['role']==role]
    if not bs:bs=[b for b in read(R/'SOURCES1224.json')['books'] if b['language']==lang and b['role']=='pilot']
    b=bs[seed%len(bs)];text=(ROOT/b['body']['path']).read_text()
    text=unicodedata.normalize('NFKD',text.lower()).encode('ascii','ignore').decode();text=re.sub('[^a-z]+',' ',text).strip()
    rng=random.Random(seed);start=rng.randrange(len(text)-sum(lengths)-1);s=text[start:start+sum(lengths)];pt=[];at=0
    for n in lengths:pt.append([ABC.index(x) for x in s[at:at+n]]);at+=n
    groups=union_source(clauses,lengths,extra)
    for group in groups:
        v=pt[group[0][0]][group[0][1]]
        for r,t in group:pt[r][t]=v
    assert all(pt[c['i']][c['start']:c['start']+c['length']]==pt[c['j']][c['other_start']:c['other_start']+c['length']] for c in clauses)
    return pt,dict(book=b['book'],body_hash=b['body']['sha256'],window_start=start,source_classes=len(groups),source_law='Corpus slice projected onto exact literal copy equalities; patched prose, not an uninterrupted document')
def permutation_word(letters,U,n=83):
    W=list(range(n))
    for a in letters:W=compose(W,U[a])
    return W

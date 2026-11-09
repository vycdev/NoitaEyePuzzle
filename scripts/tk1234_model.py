"""Pure scalar TC2 puzzle model and freshly reserved projected public text."""
from tk1234_common import *
import functools,unicodedata
from collections import deque
defs('scripts/kc1152_models.py',{'readers','banks','encode','decode'},globals())
defs('scripts/tc2_1165_models.py',{'defect','endpoint','canonical_tape','legal','pulls','physical','uniform_key'},globals())
defs('scripts/rj1224_models.py',{'compose','inverse','trace','union_source'},globals())
defs('scripts/rj1224_law.py',{'extract','graph','path_map','partial_cycles','constraints'},globals())
W=read(ROOT/'results/coreskel3_1225_20261109/SKELETON1225.json')['windows']
V=[(7,97),(8,95)]
def copies():
    # Exact committed predecessor coordinates; no generated provenance dependency.
    old=read(ROOT/'results/tknear2_1231_20261109/DECODE_PILOT_FREEZE1231.json')
    assert old['opening_ties']==109 and old['mask_ties']==17
    provenance=ROOT/old['noncopy_provenance']['path']
    if not provenance.exists():
        alt=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')/old['noncopy_provenance']['path']
        assert alt.exists();provenance=alt
    assert sha(provenance.read_bytes())==old['noncopy_provenance']['sha256']
    extra=[(tuple(e['source']),tuple(e['target'])) for e in read(provenance) if e['kind']!='copy'];assert len(extra)==126
    es=[((w['i'],w['start']+t),(w['j'],w['other_start']+t)) for j,w in enumerate(W) if j not in (10,11) for t in range(w['length']) if (w['j'],w['other_start']+t) not in V]
    return es+extra
def source_windows():
    out=[]
    for j,w in enumerate(W):
        if j in (10,11):continue
        start=None
        for t in range(w['length']+1):
            keep=t<w['length'] and (w['j'],w['other_start']+t) not in V
            if keep and start is None:start=t
            if not keep and start is not None:
                out.append(dict(i=w['i'],start=w['start']+start,j=w['j'],other_start=w['other_start']+start,length=t-start));start=None
    out.extend(dict(i=a[0],start=a[1],j=b[0],other_start=b[1],length=1) for a,b in copies()[-126:])
    return out
def transport(packet):
    cs=source_windows();maps=extract(packet['ciphertext'],cs);links=[]
    for w,m in zip(cs,maps):
        for t in range(w['length']):links.append(dict(source=[w['i'],w['start']+t],target=[w['j'],w['other_start']+t],map=m))
    for s in constraints(cs,maps)['segments']:
        if s['partial_map']:links.append(dict(source=s['source'],target=s['target'],map=s['partial_map']))
    return dict(packet,transport_links=links)
@functools.lru_cache(None)
def corpus(lang,role):
    out=[]
    for b in read(R/'SOURCES1234.json')['books']:
        if b['language']==lang and b['role']==role:
            s=unicodedata.normalize('NFKD',(ROOT/b['body']['path']).read_text().lower()).encode('ascii','ignore').decode()
            out.append((b['book'],re.sub('[^a-z]+',' ',s).strip()))
    assert out;return out
def plant(lang,seed,role='panel',unrelated=False):
    rng=random.Random(seed);bs=corpus(lang,role);book,s=bs[seed%len(bs)];pt=[];source=[]
    for length in L:
        off=rng.randrange(len(s)-length);pt.append([ABC.index(c) for c in s[off:off+length]]);source.append(dict(book=book,offset=off,length=length))
    ties=copies()
    if not unrelated:
        groups=union_source([],extra=ties)
        for group in groups:
            value=pt[group[0][0]][group[0][1]]
            for b,t in group:pt[b][t]=value
    k=uniform_key(seed+10000);ct=physical(pt,k['T'],k['q']);ct2,_=trace(pt,k['T'],k['q']);assert ct==ct2
    p=dict(ciphertext=ct,copies=[[a[0],a[1],b[0],b[1],1] for a,b in ties])
    answer=dict(seed=seed,language=lang,role=role,plaintext=pt,T=k['T'],q=k['q'],source=source,source_law='One reserved corpus book per packet; independently sampled body windows projected onto retained16-window plus109opening17mask ties; released incoming ties removed and their characters never supplied. Patched prose.')
    if not os.environ.get('TK1234_REPRODUCING'):
        event('PLANTS1234',dict(seed=seed,language=lang,role=role,unrelated=unrelated,ciphertext_sha256=sha(json.dumps(ct,separators=(',',':')).encode()),recipe=source))
    return p,answer
def crib(pt,rung,release=True):
    out=[]
    for b,row in enumerate(pt):
        k={'100':len(row),'50':len(row)//2,'25':len(row)//4,'opening24':24,'opening12':12,'nothing':0}[rung]
        out.append([x if t<k and (not release or (b,t) not in V) else None for t,x in enumerate(row)])
    return out
def verify(packet,key):
    n=packet.get('n',83);a=packet.get('a',27);T=key['T'];q=key['q'];pt=key['plaintext']
    assert legal(T,n,a,2)
    # Independent scalar literal rotate-and-canonical-swap checker, not table pulls.
    assert physical(pt,T,q,n,a)==packet['ciphertext']
    assert encode(pt,pulls(T,n),q,n,a)==packet['ciphertext']
    assert decode(packet['ciphertext'],pulls(T,n),q,n,a)==pt
    for b,row in enumerate(packet.get('crib',[])):
        for t,x in enumerate(row):assert x is None or pt[b][t]==x
    for b,t,c,u,k in packet.get('copies',[]):assert pt[b][t:t+k]==pt[c][u:u+k]
    return True

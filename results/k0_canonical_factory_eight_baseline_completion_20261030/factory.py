"""Step410 fresh Python translation of the frozen canonical mechanical laws.
No producer runtime, saved source/key arrays, target input, scorer, or output path.
"""
import collections
import hashlib
import itertools
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PRODUCER_ROOT = Path('/Users/vycdev/code/NoitaEyePuzzle')
LENGTHS = [98,102,117,101,136,123,118,119,113]
PREFIX = [24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
OPEN = [24,24,24,5,9,5,20,20,20]
CROSS = .015673386
MASK = 0xffffffff
HISTORICAL_IDS = [398100006,398100000,398100007,398100001,398100008,398100002,398100015,398100003]

def jsbytes(x):
    # Factory domains contain only finite numbers, ASCII keys, integer arrays,
    # and ordinary Unicode strings. Dict insertion order mirrors JS construction.
    return json.dumps(x,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')

def canonical(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')

def sha(x):
    return hashlib.sha256(jsbytes(x)).hexdigest()

class RNG:
    """JS >>>0/imul Mulberry32; below is floating multiply/floor, no modulo."""
    def __init__(self,seed):
        self.state = int(seed) & MASK
        self.calls = 0
    def word(self):
        self.state = (self.state + 0x6d2b79f5) & MASK
        z = ((self.state ^ (self.state >> 15)) * (self.state | 1)) & MASK
        z ^= (z + (((z ^ (z >> 7)) * (z | 61)) & MASK)) & MASK
        self.calls += 1
        return (z ^ (z >> 14)) & MASK
    def below(self,n):
        assert isinstance(n,int) and n >= 0
        return math.floor((self.word()/4294967296)*n)

def tagged(namespace,*tags):
    b = hashlib.sha256(jsbytes([namespace,*tags])).digest()
    return RNG(int.from_bytes(b[:4],'little'))

def shuffle(xs,r):
    a=list(xs)
    for i in range(len(a)-1,0,-1):
        j=r.below(i+1);a[i],a[j]=a[j],a[i]
    return a

def lcp(a,b):
    return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))

def tree(pt):
    return [lcp(a,b) for a,b in itertools.combinations(pt,2)]

PAIR=[[0]*9 for _ in range(9)]
for (i,j),d in zip(itertools.combinations(range(9),2),PREFIX):
    PAIR[i][j]=PAIR[j][i]=d

def nodes(t):
    done=set()
    for i in range(9):
        if i in done:continue
        parent=[j for j in range(9) if j==i or PAIR[i][j]>=t]
        done.update(parent);children=[];used=set()
        for j in parent:
            if j in used:continue
            g=[h for h in parent if h==j or PAIR[j][h]>t]
            used.update(g);children.append(g)
        yield parent,children

def forks():
    return [dict(fork=t,parent=p,children=g) for t in range(25) for p,g in nodes(t) if len(g)>1]

def normalize(raw,language):
    # Decode bytes without Python universal-newline conversion. JS UTF8 decoder
    # preserves BOM/CR, then uppercase+ASCII/Finnish regex collapses separators.
    s=raw.decode('utf-8',errors='replace') if isinstance(raw,bytes) else raw
    a=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',s,re.I)
    if a:s=s[a.end():]
    b=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,re.I)
    if b:s=s[:b.start()]
    return re.sub('[^A-Z]+' if language=='en' else '[^A-ZÄÖÅ]+',' ',s.upper()).strip()

class Books:
    def __init__(self):
        spec=json.loads((PRODUCER_ROOT/'results/fingerprint_catalogue_20261029/PROTOCOL.json').read_bytes())['source']['books']
        self.books=[];self.pins=[]
        allowed=json.loads((PRODUCER_ROOT/'results/k0_source_side_lateness_20261030/INPUTS.json').read_bytes())['paths']
        ap={q['path']:q for q in allowed}
        for q in spec:
            path=PRODUCER_ROOT/q['path'];pin=ap[str(path)]
            raw=path.read_bytes()
            assert len(raw)==pin['bytes']==q['bytes']
            assert hashlib.sha256(raw).hexdigest()==pin['sha256']==q['sha256']
            text=normalize(raw,q['language'])
            alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ '+'' if q['language']=='en' else 'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '
            assert len(text)>1000 and set(text)<=set(alphabet)
            self.books.append(dict(q,text=text,alphabet=alphabet))
            self.pins.append(dict(path=str(path),bytes=len(raw),sha256=pin['sha256'],normalized_characters=len(text),normalized_sha256=hashlib.sha256(text.encode()).hexdigest(),CR=raw.count(b'\r'),LF=raw.count(b'\n'),utf8_BOM=raw.startswith(b'\xef\xbb\xbf'),unicode_codepoints=sorted({ord(c) for c in raw.decode('utf-8',errors='replace') if ord(c)>127})))
    def __getitem__(self,trial):return self.books[trial%9]

def background(trial,b):
    r=RNG(202610292314+300000000+trial*107)
    start=r.below(len(b['text'])-400)
    base=[b['alphabet'].index(c) for c in b['text'][start:start+400]]
    pt=[base[:n] for n in LENGTHS];A=len(b['alphabet'])
    for t in range(25):
        for parent,groups in nodes(t):
            if len(groups)>1:
                letters=shuffle(range(A),r)[:len(groups)]
                for g,a in zip(groups,letters):
                    for j in g:pt[j][t]=a
            elif len(parent)>1:
                v=pt[parent[0]][t]
                for j in parent:pt[j][t]=v
    for i in range(9):
        for t in range(OPEN[i]+1,len(pt[i])):
            if r.below(100)<12:
                a=r.below(A-1)
                if a>=pt[i][t]:a+=1
                pt[i][t]=a
    assert tree(pt)==PREFIX
    return dict(pt=pt,book=dict(id=b['book'],language=b['language'],start=start),rng_calls=r.calls)

def source_A(trial,b):
    p=background(trial,b)
    r=RNG(202610290103+500000000+trial*137)
    rr=RNG(202610290201+700000000+trial*151)
    originalL=24+r.below(17);start=r.below(len(b['text'])-originalL);L=min(originalL,30)
    tokens=[b['alphabet'].index(c) for c in b['text'][start:start+L]]
    events=[];optional=0
    for i in range(9):
        on=r.below(1000000)<600000
        if on:
            optional+=1;at=OPEN[i]+1+r.below(len(p['pt'][i])-OPEN[i]-originalL)
            if i not in (1,2):events.append(dict(phrase=0,body=i,at=at,source=start,tokens=tokens[:]))
    for body,lag in ((1,30),(2,35)):
        lo=OPEN[body]+1;hi=len(p['pt'][body])-L-lag
        assert hi>=lo
        at=lo+rr.below(hi-lo+1)
        for pos in (at,at+lag):events.append(dict(phrase=0,body=body,at=pos,source=start,tokens=tokens[:]))
    for e in events:p['pt'][e['body']][e['at']:e['at']+L]=e['tokens']
    assert tree(p['pt'])==PREFIX
    p.update(events=events,optional_count=optional,motif_length=L,original_motif_length=originalL)
    return p

def source(trial,books,max_attempts=100000,edit_rng=None):
    b=books[trial];a=source_A(trial,b);r=edit_rng or tagged(271000000,'source','TB3',trial)
    rejects=dict(opening_tree=0,doubles=0);rejected=[]
    for attempt in range(1,max_attempts+1):
        pt=[s[:] for s in a['pt']];edits=[]
        for f in forks():
            members=f['children'][r.below(len(f['children']))];L=3;at=f['fork']+1
            start=r.below(len(b['text'])-L+1)
            tokens=[b['alphabet'].index(c) for c in b['text'][start:start+L]]
            changed=0
            for i in members:
                changed+=sum(x!=y for x,y in zip(pt[i][at:at+L],tokens))
                pt[i][at:at+L]=tokens
            edits.append(dict(f,members=members,L=L,at=at,start=start,tokens=tokens,changed=changed,masked=0))
        if tree(pt)!=PREFIX:
            rejects['opening_tree']+=1;rejected.append(dict(attempt=attempt,reason='opening_tree',edits=edits));continue
        return dict(pt=pt,book=a['book'],alphabet=b['alphabet'],baseline_events=a['events'],baseline_source_hash=sha(a['pt']),edits=edits,rejected_plans=rejected,structural_attempts=attempt,rejections=rejects,background_rng_calls=a['rng_calls'])
    raise RuntimeError('source structural cap')

def pull(n,pairs):
    T=list(range(n))
    for x,y in pairs:T[x],T[y]=T[y],T[x]
    return T

def inverse(p):
    inv=[0]*len(p)
    for x,y in enumerate(p):inv[y]=x
    return inv

def cyclebase(A,r):
    read=shuffle(range(83),r)[:A]
    out=shuffle([x for x in range(83) if x not in read],r);rr=shuffle(read,r)
    gaps=shuffle(range(len(out)),r)[:A];insert=dict(zip(gaps,rr));cy=[]
    for i,x in enumerate(out):
        cy.append(x)
        if i in insert:cy.append(insert[i])
    S=[0]*83
    for i,x in enumerate(cy):S[x]=cy[(i+1)%83]
    return dict(read=read,deck=shuffle(range(83),r),S=S)

def mixing_base(A,trial):
    r=RNG(202610290543+400000000+trial*109);base=cyclebase(A,r)
    actions=[];enabled=[];perturbations=[]
    for a in range(A):
        on=r.below(100)<100
        for attempt in range(1,10000):
            ps=shuffle(range(83),r)[:2] if on else []
            T=pull(83,[ps]) if ps else list(range(83))
            if all(base['S'][T[p]]!=base['read'][a] for p in base['read']):break
        else:raise RuntimeError('base perturbation cap')
        actions.append([base['S'][p] for p in T]);enabled.append(on);perturbations.append([ps] if ps else [])
    # Although parent level3 retains only base.read, reconstruct the complete
    # inherited factory and its discarded action draws for transitive fidelity.
    mixing=[];attempts=[]
    for a in range(A):
        for attempt in range(1,10001):
            pairs=[]
            for _ in range(16):
                x=r.below(83);y=r.below(82);y+=y>=x;pairs.append([x,y])
            T=pull(83,pairs)
            if all(base['S'][T[p]]!=base['read'][a] for p in base['read']):break
        else:raise RuntimeError('mixing base cap')
        mixing.append([base['S'][p] for p in T]);attempts.append(attempt)
    return dict(family='near_class',declared_family='mixing_dial_16',deck=base['deck'],read=base['read'],S=base['S'],actions=mixing,enabled=enabled,perturbations=perturbations,attempts=attempts)

def parent_key(A,trial):
    r=tagged(109000000,'key',16,3,trial);base=mixing_base(A,trial);read=base['read'][:]
    regionF=read+shuffle([x for x in range(83) if x not in read],r)[:41-A]
    fs=set(regionF);regionN=[x for x in range(83) if x not in fs]
    favorites=shuffle(range(83),r)[:41];favs=set(favorites);deck=[None]*83
    for p,v in zip(shuffle(regionF,r),favorites):deck[p]=v
    remaining=[x for x in range(83) if x not in favs]
    for p,v in zip(shuffle(regionN,r),remaining):deck[p]=v
    S=list(range(83));sf=shuffle(regionF,r);sn=shuffle(regionN,r)
    for p,v in zip(regionF,sf):S[p]=v
    for p,v in zip(regionN,sn):S[p]=v
    xf=shuffle(regionF,r);xn=shuffle(regionN,r);shuffleCross=[]
    for i in range(41):
        if r.below(1000000000)/1000000000<CROSS:
            S[xf[i]],S[xn[i]]=S[xn[i]],S[xf[i]];shuffleCross.append([xf[i],xn[i]])
    actions=[];pairs=[];attempts=[]
    for a in range(A):
        for attempt in range(1,10001):
            ps=[]
            for _ in range(16):
                x=r.below(83);cross=r.below(1000000000)/1000000000<CROSS
                region=(regionN if cross else regionF) if x in fs else (regionF if cross else regionN)
                ys=[y for y in region if y!=x];y=ys[r.below(len(ys))];ps.append([x,y])
            T=pull(83,ps)
            if all(S[T[p]]!=read[a] for p in read):break
        else:raise RuntimeError('parent rejection cap')
        actions.append([S[p] for p in T]);pairs.append(ps);attempts.append(attempt)
    k=dict(family='near_class',declared_family='two_class_fixed',deck=deck,read=read,S=S,actions=actions,pairs=pairs,attempts=attempts,favorites=favorites,regionF=regionF,regionN=regionN,shuffleCross=shuffleCross,trial=trial,m=16,c=CROSS,guard_universally_inactive=True)
    return k,base

def k0(A,trial):
    parent,base=parent_key(A,trial);k=dict(parent,id='RA12',H=12);r=tagged(271000000,'core8',trial)
    actions=[];core_pairs=[];core_attempts=[]
    for a in range(A):
        for attempt in range(1,100001):
            ps=[]
            for _ in range(8):
                x=r.below(83);cross=r.below(1000000000)/1000000000<CROSS
                pool=(k['regionN'] if cross else k['regionF']) if x in k['regionF'] else (k['regionF'] if cross else k['regionN'])
                ys=[y for y in pool if y!=x];ps.append([x,ys[r.below(len(ys))]])
            U=[k['S'][p] for p in pull(83,ps)]
            if all(U[p]!=k['read'][a] for p in k['read']):break
        else:raise RuntimeError('core8 cap')
        actions.append(U);core_pairs.append(ps);core_attempts.append(attempt)
    k['actions']=actions;k['core_pairs']=core_pairs;k['core_attempts']=core_attempts
    k['id']='K0';k['H']=0;k['tapes']=[[pair[:] for pair in ps] for ps in core_pairs]
    legal(k)
    return k,dict(mixing_base=base,parent=parent)

def legal(k):
    assert sorted(k['deck'])==list(range(83))
    assert len(set(k['read']))==len(k['read']) and all(0<=p<83 for p in k['read'])
    assert sorted(k['S'])==list(range(83))
    assert len(k['actions'])==len(k['read'])
    for a,U in enumerate(k['actions']):
        assert sorted(U)==list(range(83))
        assert all(U[p]!=k['read'][a] for p in k['read'])
        assert U==[k['S'][p] for p in pull(83,k['tapes'][a])]

# Independent physical representations. Neither calls the other.
def deck_codec(k,seq,decode=False,with_trace=False):
    D=k['deck'][:];prev=-1;out=[];trace=[];guards=0
    for v in seq:
        bank=[D[p] for p in k['read']]
        assert len(set(bank))==len(bank)
        if prev in bank:
            spare=next(p for p in range(len(D)) if p not in k['read']);bank[bank.index(prev)]=D[spare];guards+=1
        a=bank.index(v) if decode else v;c=bank[a]
        assert c!=prev
        out.append(a if decode else c)
        D=[D[p] for p in k['actions'][a]];prev=c
        if with_trace:trace.append(dict(a=a,c=c,deck=D[:]))
    return dict(out=out,guards=guards,trace=trace)

def location_codec(k,seq,decode=False,with_trace=False):
    loc=[0]*len(k['deck'])
    for p,face in enumerate(k['deck']):loc[face]=p
    inv=[]
    for U in k['actions']:
        v=[0]*len(U)
        for dest,src in enumerate(U):v[src]=dest
        inv.append(v)
    read_to_a={p:a for a,p in enumerate(k['read'])};prev=None;out=[];trace=[];guards=0
    for v in seq:
        face_at={p:face for face,p in enumerate(loc)}
        faces={a:face_at[p] for a,p in enumerate(k['read'])}
        if prev is not None and loc[prev] in read_to_a:
            spare=min(set(range(len(loc)))-set(read_to_a));faces[read_to_a[loc[prev]]]=face_at[spare];guards+=1
        if decode:
            found=[a for a,c in faces.items() if c==v]
            if len(found)!=1:raise ValueError('invalid face')
            a=found[0];c=v
        else:a=v;c=faces[a]
        if c==prev:raise ValueError('double')
        out.append(a if decode else c);loc=[inv[a][p] for p in loc];prev=c
        if with_trace:trace.append(dict(a=a,c=c,locations=loc[:]))
    return dict(out=out,guards=guards,trace=trace)

def qprofile(pt):
    starts=[0]*64;occupancy=[0]*64;runs=[]
    for i,j in itertools.combinations(range(9),2):
        d=lcp(pt[i],pt[j]);L=1;n=min(len(pt[i]),len(pt[j]))
        while d+L<n:
            if pt[i][d+L]!=pt[j][d+L]:L+=1;continue
            at=L
            while d+L<n and pt[i][d+L]==pt[j][d+L]:L+=1
            length=L-at;runs.append(dict(i=i,j=j,start=at,length=length))
            if length>=3 and at<=64:starts[at-1]+=1
            for h in range(at,min(L,65)):occupancy[h-1]+=1
    return dict(r=3,starts=starts,rate=[x/36 for x in starts],occupancy=occupancy,runs=runs)

def packet(trial,books,stage='pilot'):
    p=source(trial,books);key,layers=k0(len(p['alphabet']),trial)
    S=[]
    for pt in p['pt']:
        z=deck_codec(key,pt);w=location_codec(key,pt)
        assert z['out']==w['out'] and z['guards']==w['guards']==0
        assert location_codec(key,z['out'],True)['out']==pt
        assert deck_codec(key,z['out'],True)['out']==pt
        S.append(z['out'])
    assert tree(S)==tree(p['pt'])==PREFIX and list(map(len,S))==LENGTHS
    hist=[[collections.Counter(s)[a] for a in range(len(key['read']))] for s in p['pt']]
    q=dict(id='NAT',trial=trial,stage=stage,control=False,language=p['book']['language'],book=p['book'],S=S,pt=p['pt'],key=key,source_hash=sha(p['pt']),base_source_hash=sha(p['pt']),histograms=hist,base_histograms=hist,key_hash=sha(key),gap=None,source_attempts=1,Q=qprofile(p['pt']))
    audit=dict(source={k:v for k,v in p.items() if k!='pt'},key_layers=layers)
    return q,audit

# Step430 separately written face-location implementation.
from face_location import codec as location_codec

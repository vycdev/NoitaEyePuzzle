"""Task-owned916 word-window builder with its three-letter-context repair.

Fresh pilot books are2701/98 English and13580/13593 Finnish, disjoint from
916/919/920/921. This is copied-field segmented prose, not an intact document.
"""
from arc_frontend_common import *
from arc_frontend_check import check, equality_plan, input_plan
from arc_frontend_engine import encrypt
import re,random
BOOKIDS=[2701,13580,98,13593]
TOPO=([0,1,2,3,4,5,6,7,8],2,[([0,1,2],24,[0,1,2]),([3,4,5,6,7,8],5,[3,5,([4,6,7,8],9,[4,([6,7,8],20,[6,7,8])])])])
CACHE={}
def book(bid):
    if bid not in CACHE:
        p=G/'books'/f'text{bid}.txt'
        if not p.exists():
            src=ROOT/f'results/small_key_gate_20261102/generated/text{bid}.txt'
            p.write_text(src.read_text())
        text=p.read_text().lower().translate(str.maketrans({'ä':'a','å':'a','ö':'o'}))
        assert set(text)<=set(ABC)
        CACHE[bid]=text
    return CACHE[bid]
def choose(bid,n,trailing,rng,exclude=()):
    text=book(bid);k=(bid,n,trailing)
    if k not in CACHE:
        ss=[]
        for m in re.finditer(r'(?<!\S)\S',text):
            s=m.start();e=s+n
            if e>=len(text):continue
            if (text[e-1]==' ') if trailing else (text[e-1]!=' ' and text[e]==' '):ss.append(s)
        CACHE[k]=ss
    ss=CACHE[k]
    if exclude:ss=[s for s in ss if ABC.index(text[s]) not in exclude]
    assert ss, ('NO_WORD_WINDOW',bid,n,trailing,exclude)
    s=rng.choice(ss);return text[s:s+n],dict(book=bid,offset=s,length=n,trailing_space=trailing)
def context_groups():
    extra=[]
    for h in FORM['passages']:
        w=dict(h);w.update(start=h['start']-3,other_start=h['other_start']-3,length=h['length']+3)
        extra.append(w)
    return equality_plan(L,FORM['tree'],extra)
def draw(index,seed):
    bid=BOOKIDS[index%4];rng=random.Random(seed)
    for attempt in range(100):
        texts=['']*9;windows=[]
        def grow(node,start,exclude=()):
            if isinstance(node,int):ids=[node];end=L[node];children=[];trailing=False
            else:ids,end,children=node;trailing=True
            s,w=choose(bid,end-start,trailing,rng,exclude)
            for b in ids:texts[b]+=s;windows.append(dict(body=b,target_start=start,**w))
            used=[]
            for child in children:used.append(grow(child,end,used))
            return ABC.index(s[0])
        grow(TOPO,0)
        base=[[ABC.index(c) for c in s] for s in texts];flat=sum(base,[]);out=flat[:]
        for g in context_groups():
            for q in g:out[q]=flat[g[0]]
        pt=[out[o:o+n] for o,n in zip(OFF,L)]
        if any(pt[i][f]==pt[j][f] for i,j,f in FORM['tree']):continue
        assert all(pt[i][:f]==pt[j][:f] for i,j,f in FORM['tree'])
        return dict(pt=pt,base=base,windows=windows,seed=seed,book=bid,language='en' if index%2==0 else 'fi',
                    attempts=attempt+1,book_A27_sha256=hashlib.sha256(book(bid).encode()).hexdigest())
    raise RuntimeError('SOURCE_FORK_REPAIR_CAP')
def packet(ident,index,seed):
    src=draw(index,seed);key=KEY.build_key(seed+924000000000)
    ct=encrypt(key,src['pt']);assert all(PH.encode(key,b)==c for b,c in zip(src['pt'],ct))
    audit=check(ct);assert audit['passed'] and audit['relations_passed']==18
    p=dict(id=ident,N=83,A=27,K=3,cipher=ct,tree=FORM['tree'],passages=FORM['passages'],
           full_size=True,solver_seed=seed+12345,language=src['language'])
    p['class_digest']=digest(input_plan(p))
    truth=dict(source=src,key=key,input_digest=digest(p),framing=audit)
    write(G/'inputs'/f'{ident}.json',p);write(G/'answers'/f'{ident}.json',truth)
    return p,truth
def arm_input(p,pt,arm):
    q=dict(p);q['crib']=[[-1]*n for n in L]
    if arm=='O6+E':masks=[list(range(6)) if b in (0,1,2) else [] for b in range(9)]
    elif arm=='H+E':masks=FORM['header']
    else:assert arm=='E';masks=[[] for _ in L]
    for b,mask in enumerate(masks):
        for t in mask:q['crib'][b][t]=pt[b][t]
    q['class_digest']=digest(input_plan(q))
    return q

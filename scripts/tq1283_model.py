"""Public-prose letter model and eye-shaped synthetic puzzle generator."""
from tq1283_common import *
import numpy as np
def train():
    receipt=[]
    for lang in ('en','fi'):
        books=[b for b in read(R/'SOURCES.json')['books'] if b['language']==lang]
        texts=[]
        for b in books:
            assert pin(ROOT/b['body']['path'])==b['body']
            if b['role']=='train':texts.append(normalize((ROOT/b['body']['path']).read_text()))
        grams=[]
        for order in range(1,5):
            c=np.zeros(27**order,dtype=np.int64)
            for text in texts:
                seq=np.fromiter((ABC.index(v) for v in text),np.int64);ix=np.zeros(len(seq)-order+1,np.int64)
                for j in range(order):ix=ix*27+seq[j:j+len(ix)]
                c+=np.bincount(ix,minlength=len(c))
            grams.append(c.reshape((27,)*order))
        prob=(grams[0]+.1)/(grams[0].sum()+2.7);tables=[np.log(prob)]
        for order in range(2,5):
            prob=(grams[order-1]+10*np.expand_dims(prob,0))/(grams[order-1].sum(axis=-1,keepdims=True)+10)
            tables.append(np.log(prob))
        np.savez(G/f'lm_{lang}.npz',**{f'lp{i+1}':x for i,x in enumerate(tables)})
        np.concatenate([x.ravel() for x in tables]).astype(np.float64).tofile(G/f'lm_{lang}.bin')
        b=next(b for b in books if b['role']=='heldout');held=normalize((ROOT/b['body']['path']).read_text());seq=np.fromiter((ABC.index(c) for c in held),np.int64)
        lp=tables[3][seq[:-3],seq[1:-2],seq[2:-1],seq[3:]]
        receipt.append(dict(language=lang,training=[b['id'] for b in books if b['role']=='train'],training_letters=sum(map(len,texts)),heldout=b['id'],heldout_letters=len(seq),heldout_bits_per_letter=float(-lp.mean()/math.log(2)),tables=pin(G/f'lm_{lang}.npz'),native_table=pin(G/f'lm_{lang}.bin')))
    dump('LM',dict(order=4,smoothing='recursive interpolation, concentration 10; unigram alpha .1',models=receipt,training_plant_disjoint=True))
def lm_score(pt,lang):
    tables=np.load(G/f'lm_{lang}.npz');s=0
    for row in pt:
        for i,x in enumerate(row):
            k=min(i+1,4);s+=float(tables[f'lp{k}'][tuple(row[i-k+1:i+1])])
    return s
class Union:
    def __init__(self,n):self.p=list(range(n))
    def find(self,x):
        while self.p[x]!=x:self.p[x]=self.p[self.p[x]];x=self.p[x]
        return x
    def join(self,x,y):self.p[self.find(y)]=self.find(x)
def source(body,seed,shuffled=False):
    rng=random.Random(seed);seq=[ABC.index(v) for v in normalize(body)];m=max(L)
    if shuffled:rng.shuffle(seq)
    draws=[]
    def fresh():
        i=rng.randrange(len(seq)-m);draws.append(i);return seq[i:i+m]
    rows=[fresh()]*9
    for depth,children in NODES:
        parent=rows[children[0][0]][:];used=set()
        for child in children:
            row=parent[:depth]+fresh()[depth:]
            if row[depth] in used:row[depth]=rng.choice([a for a in range(27) if a not in used])
            used.add(row[depth])
            for b in child:rows[b]=row
    text=[r[:n] for r,n in zip(rows,L)]
    # Public geometry only. The sealed EYEGEOM dev answers are never opened.
    geo=read(ROOT/'results/eyegeom_1279_20261110/EYE_GEOMETRY.json')['S3'];edges=list(geo['fixed_background'])
    for w in geo['windows']:edges.extend([[[w['i'],w['s']+k],[w['j'],w['t']+k]] for k in range(w['n'])])
    off=[sum(L[:b]) for b in range(9)];u=Union(sum(L));cells=[(b,t) for b,n in enumerate(L) for t in range(n)]
    for (b,t),(c,v) in edges:u.join(off[b]+t,off[c]+v)
    groups=collections.defaultdict(list)
    for i,cell in enumerate(cells):groups[u.find(i)].append(cell)
    projected=[row[:] for row in text]
    for group in groups.values():
        b,t=min(group);v=text[b][t]
        for b,t in group:projected[b][t]=v
    erng=random.Random(seed+3*10**12)
    for b,t in geo['edit_cells']:
        old=projected[b][t];v=erng.randrange(26);projected[b][t]=v+(v>=old)
    for (b,t),(c,v) in geo['fixed_background']+geo['retained_copy_equalities']:assert projected[b][t]==projected[c][v]
    for depth,children in NODES:
        for child in children:
            for b in child:
                for c in child:assert projected[b][:depth]==projected[c][:depth]
    def opening(i,j):
        if i<3:return 24 if j<3 else 2
        if i>=6:return 20
        if i in (4,6,7,8) and j in (4,6,7,8):return 9
        return 5
    for i in range(9):
        for j in range(i+1,9):
            depth=next((t for t,(x,y) in enumerate(zip(projected[i],projected[j])) if x!=y),min(L[i],L[j]))
            assert depth==opening(i,j),(i,j,depth,opening(i,j))
    return projected,draws
def make(tag,n,lang,seed,kind='plant',fraction=0,book_index=0):
    books=[b for b in read(R/'SOURCES.json')['books'] if b['language']==lang and b['role']=='plant'];b=books[book_index%2]
    assert pin(ROOT/b['body']['path'])==b['body'];pt,draws=source((ROOT/b['body']['path']).read_text(),seed,kind=='shuffled')
    law='C0nd' if kind=='free' else 'L1249';key,tries=keygen(seed+10**13,n,law=law);ct=encrypt(pt,key,n)
    assert decrypt(ct,key,n)==pt and all(x!=y for row in ct for x,y in zip(row,row[1:]))
    crib=[[x if t<int(len(row)*fraction) else None for t,x in enumerate(row)] for row in pt]
    p=dict(n=n,a=27,readers=readers(n),ciphertext=ct,crib=crib,language=lang)
    ans=dict(key=key,plaintext=pt,seed=seed,law=law,book=b['id'],draw_offsets=draws,rejection_attempts=tries)
    write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans)
    event('INPUTS',dict(tag=tag,n=n,language=lang,kind=kind,fraction=fraction,input=pin(G/'inputs'/(tag+'.json')),answer=pin(G/'answers'/(tag+'.json'))))
    return p
if __name__=='__main__':train()

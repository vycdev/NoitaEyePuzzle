"""One fixed seed schedule. No trial decryptions of any Eye input."""
import hashlib
import json
import subprocess
import time
import itertools as it
import math
import numpy as np
from scipy.stats import binomtest

import benchmark as b
from conditional import packets, slot_paths, scores, Darray


class Stream:
    def __init__(self):
        self.x=234899046
        self.count=0

    def draw(self,n):
        self.x=self.x*16807%2147483647
        self.count+=1
        return ((n-1)*self.x+1073741823)//2147483647

    def shuffle(self,items):
        a=list(items)
        for i in range(len(a)-1,0,-1):
            j=self.draw(i+1)
            a[i],a[j]=a[j],a[i]
        return bytes(a)


def construct(fi,n,historical):
    stream=Stream()
    assert stream.shuffle(b.ID)==b.D and stream.x==b.H
    mix=stream.shuffle
    read=b.ID[1:n+1]
    if fi==0:
        tail=mix(b.ID[1:])
        rows=[bytes([r])+bytes(0 if i==r else i for i in tail) for r in read]
    elif fi==1:
        all_rows=[bytes([r])+mix(a for a in b.ID if a!=r) for r in b.ID]
        rows=all_rows[1:n+1]
    else:
        read=mix(b.ID)[:n]
        mix([0]*n)
        image=mix(b.complement(read))[:n]
        fill=mix(b.complement(image))
        lut=dict(zip(read+b.complement(read),image+fill))
        shared=bytes(lut[i] for i in b.ID)
        rows=[]
        for r in read:
            if fi==2 or stream.draw(100)>=50:
                rows.append(shared)
            else:
                while True:
                    i,j=mix(b.ID)[:2]
                    q=b.swap(shared,i,j)
                    if r not in [q[t] for t in read]:
                        rows.append(q)
                        break
    assert all(sorted(q)==list(b.ID) and q[t]!=r for r,q in zip(read,rows) for t in read)
    pt=[bytes(it.chain.from_iterable(it.product(range(n),repeat=2)))]
    wire=b.encrypt(b.D,read,rows,pt,fi<2)
    assert b.decode(b.D,read,rows,wire)==pt
    fam=b.FAMS[fi]
    if fi<2:
        assert b.replay.encrypt(fam,pt)==[list(wire[0])]
        dest=b.replay.moves(fam,b.replay.draws(234899046,82))
        assert rows==[bytes(b.replay.scatter(b.ID,d)) for d in dest[1:n+1]]
    else:
        ref=next(k for k in historical if k['n']==n and k['fam']==fam)
        assert ref['deck']==list(b.D) and ref['read']==list(read)
        assert ref['count']==stream.count and ref['state']==stream.x
        assert list(map(list,rows))==ref['rows'] and ref['ct']==list(wire[0])
    meta=dict(draws_including_deck=stream.count,state=stream.x,
              bank_sha256=b.digest(read+b''.join(rows)))
    return read,rows,meta


def paired(a,c):
    d=a-c
    neg=int((d<0).sum())
    pos=int((d>0).sum())
    n=neg+pos
    tail=binomtest(neg,n,.5,alternative='greater').pvalue if n else 1.
    # Exact integer tail by recurrence, including the observed count.
    term=math.comb(n,neg)
    total=term
    for i in range(neg,n):
        term=term*(n-i)//(i+1)
        total+=term
    assert math.isclose(tail,total/(2**n),rel_tol=1e-10)
    l,h=b.interval(a)['central95']
    return dict(D=b.interval(a),control=b.interval(c),delta=b.interval(d),
                negative=neg,ties=len(d)-n,positive=pos,sign_p=float(tail),
                target_inside=l<=78<=h,target_below=78<b.interval(c)['central95'][0])


def experiment():
    start=time.monotonic()
    keys=json.loads(subprocess.check_output(['node',str(b.HERE/'stream.cjs')]))
    books=b.read_books()
    result={'cells':{},'keys':{}}
    cells=result['cells']
    d9=np.frombuffer(b.D9,'u1')
    for fi,fam in enumerate(b.FAMS):
        for li,lang in enumerate(b.LANG):
            key=fam+'_'+lang
            read,rows,meta=construct(fi,len(b.ALPH[li]),keys)
            result['keys'][key]=meta
            pairs=[]
            for batch in range(8):
                rng=b.rng_for(4,fi,li,batch)
                lines=packets(rng,books[li])
                controls=np.tile(Darray,(b.N,1))
                controls[:,:74]=rng.permuted(controls[:,:74],axis=1)
                path=slot_paths(lines,read,rows)
                triple=scores(path,[Darray,d9,controls])
                j=19*batch
                text=[line[j].tobytes() for line in lines]
                for deck,values in zip((b.D,b.D9,controls[j].tobytes()),triple):
                    wire=b.encrypt(deck,read,rows,text,fi<2)
                    assert b.decode(deck,read,rows,wire)==text
                    assert b.score(wire)==values[j]
                pairs.append(np.array(triple))
            table=np.hstack(pairs)
            meta['triples_sha256']=hashlib.sha256(table.astype('<u2').tobytes()).hexdigest()
            for v,ref in zip(table[1:],('D9','shuffle')):
                cell=paired(table[0],v)
                cells[key+'_'+ref]=cell
                print(key,ref,cell['D'],cell['delta'],cell['sign_p'],flush=True)
    ptr=0.
    for j,key in enumerate(sorted(cells,key=lambda k:cells[k]['sign_p'])):
        c=cells[key]
        ptr=max(ptr,min(1.,(len(cells)-j)*c['sign_p']))
        c.update(holm=ptr,meets_cell=ptr<=.01 and c['delta']['median']<0
                 and c['target_inside'] and c['target_below'])
    result['passed']=[fam for fam in b.FAMS if all(
        cells[fam+'_'+lg+'_'+ref]['meets_cell'] for lg in b.LANG for ref in ('D9','shuffle'))]
    result['seconds']=round(time.monotonic()-start,3)
    b.dump('stream.json',result)


if __name__=='__main__':
    experiment()

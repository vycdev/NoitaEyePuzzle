"""Finite supplied word menus, arbitrary two-card tables."""
from model834 import Packet, base, cell, compare, prepare, save, OUT, ROOT, P, rng, bits
from slots import process, edges, synthetic
import json
from time import process_time, monotonic
from collections import defaultdict, Counter
import unicodedata
import sys
import re
from itertools import product
from hashlib import sha256


def vocabulary():
    spellings=set()
    counts=[]
    for title in ('kalevala_english_pg5186.txt','kalevala_finnish_pg7000.txt'):
        s=(ROOT/'data/reference_texts'/title).read_text()
        tokens=base.normalize_text(s,base.ALPHA['FI30']).split()
        assert tokens==re.findall('[A-ZÅÄÖ]+',unicodedata.normalize('NFC',s).upper())
        good={t for t in tokens if 6<=len(t)<=27}
        counts.append([len(tokens),len(good)])
        spellings.update(good)
    return sorted(spellings),counts


def encode(word,m):
    return bytes(65+(ord(x)-ord(word[0]))%m for x in word)


def build(spellings,l,m,expand):
    subset=[w for w in spellings if len(w)==l]
    original={encode(w,m) for w in subset}
    menu=original.copy()
    if expand:
        for word in subset:
            for seq in (word,word[::-1]):
                for i in range(l):
                    menu.add(encode(seq[i:]+seq[:i],m))
    # Check by cyclic first differences then cumulative summation.
    check=set()
    for word in subset:
        differences=[(ord(word[(i+1)%l])-ord(word[i]))%m for i in range(l)]
        for direction in ([1,-1] if expand else [1]):
            for i in (range(l) if expand else [0]):
                item=[65]
                for j in range(l-1):
                    offset=i+j if direction==1 else i-1-j
                    item.append(65+(item[-1]-65+direction*differences[offset%l])%m)
                check.add(bytes(item))
    assert check==menu
    data=b''.join(sorted(original)+sorted(menu-original))
    return data,dict(tokens=len(subset),original=len(original),unique=len(menu),
                     sha256=sha256(data).hexdigest())


def finite(p,m,n,l,a,b,menu,sec,limit=2000000):
    assert a=={e:bits(v) for e,v in b.items()}
    if not all(a.values()):
        return dict(status='edge',local=0),None
    assert len(menu)%l==0
    size=len(menu)//l
    if not size:
        return dict(status='empty',local=0),None
    text=[f'{m} {n} {l} {sec} {limit} {size}']
    for data in (a,b):
        groups=defaultdict(list)
        for (g,h,i),s in data.items():
            groups[g,h].append((i,s if data is a else bits(s)))
        text.append(str(len(groups)))
        for g,h in sorted(groups,reverse=data is b):
            rows=groups[g,h]
            text.append(f'{g} {h} {len(rows)} '+' '.join(f'{i} {v}' for i,v in rows))
    text.append(menu.decode('ascii'))
    p.stdin.write('\n'.join(text)+'\n')
    p.stdin.flush()
    st,number,legal,proved,branched,nodes,replay,splits,sec,*xs=p.stdout.readline().split()
    z=dict(status={'0':'no','1':'yes','-1':'cap'}[st],scanned=int(number),local=int(legal),proved=int(proved),
           branched=int(branched),nodes=int(nodes),replay=int(replay),splits=int(splits),cpu=float(sec))
    if st=='0':
        assert int(number)==size and legal==proved and nodes==replay
    if st!='1':
        return z,None
    values=list(map(int,xs))
    w,x,y=values[:l],values[l:l+n],values[l+n:]
    assert bytes(v+65 for v in w)==menu[(int(number)-1)*l:int(number)*l]
    assert all((x[g]-y[h]+w[i])%m in allowed for (g,h,i),allowed in b.items())
    return z,(x,y,w)


def test(p,d,l,menu,sec,limit=2000000):
    a,b=edges(d,83,l)
    z,wit=finite(p,d.c.A,83,l,a,b,menu,sec,limit)
    if wit:
        x,y,w=wit
        h={(g,h):(x[d.B.index(g)]-y[d.B.index(h)])%d.c.A for _,_,(g,h),_ in d.raw}
        d.physical(min(d.reset),w,h,l)
    return z


def practice(p):
    r=rng('catalogue')
    tally=Counter()
    for m in (4,6):
        for _ in range(300):
            l=r.randrange(2,7)
            menu=sorted({bytes([65]+[65+r.randrange(m) for i in range(l-1)]) for j in range(r.randint(1,10))})
            b={(x,y,i):set(r.sample(range(m),r.randint(1,m-1))) for x,y,i in product(range(2),range(2),range(l))}
            a={k:bits(v) for k,v in b.items()}
            z,sol=finite(p,m,2,l,a,b,b''.join(menu),1)
            truth=any(all((u[x]-v[y]+word[i]-65)%m in s for (x,y,i),s in b.items())
                      for word in menu for u1,v0,v1 in product(range(m),repeat=3)
                      for u,v in [((0,u1),(v0,v1))])
            assert z['status']!='cap' and (sol is not None)==truth
            tally[z['status']]+=1
    words,_=vocabulary()
    rows=[]
    for cid in range(48):
        m=cell(cid).A
        l=6+cid%22
        group=[v for v in words if len(v)==l]
        if not group:
            group=words
        word=r.choice(group)
        direction=r.choice([1,-1])
        shift=r.randrange(len(word))
        rotated=(word[shift:]+word[:shift])[::direction]
        l=len(word)
        d=synthetic(cid,83,0,rotated,tag='catalogue')
        samples=[word]+r.sample(group,min(10,len(group)))
        menu,_=build(samples,l,m,True)
        z=test(p,d,l,menu,1)
        assert z['status'] in ('yes','cap')
        rows.append([cid,l,z])
    print(tally,Counter(z['status'] for _,_,z in rows),flush=True)
    return dict(toy=tally,plants=rows)


def run(p,eyes):
    start=process_time()
    w,_=prepare(True)
    words,inputs=vocabulary()
    previous=json.loads((OUT/'main.json').read_text())
    splits={(tag,cid) for tag,cid,_ in previous['comparisons']}
    jobs={}
    for tag,v,perm in compare(w):
        if (tag=='eyes')!=eyes:
            continue
        ids=P.IDS if eyes else [min(cid for name,cid in splits if tag==name)]
        for cid in ids:
            jobs[tag,cid]=Packet(cell(cid,perm),v,perm)
    records,menus=[],{}
    native=0
    cap=600 if eyes else 140
    counts=Counter()
    for l in range(6,28):
        for m in sorted(set(d.c.A for d in jobs.values())):
            data,stats=build(words,l,m,eyes)
            menus[f'{m}_{l}']=stats
            for (tag,cid),d in jobs.items():
                if d.c.A!=m:
                    continue
                rem=cap-native-(process_time()-start)
                if rem<1:
                    z=dict(status='skipped')
                else:
                    z=test(p,d,l,data,min(rem-.75,16 if eyes else 1))
                records.append([tag,cid,l,z])
                native+=z.get('cpu',0)
                counts[z['status']]+=1
        print(l,stats['tokens'],stats['unique'],counts,round(native+process_time()-start,2),flush=True)
    return dict(inputs=inputs,menus=menus,rows=records,cpu=native+process_time()-start)


if __name__=='__main__':
    mode=sys.argv[1]
    wall=monotonic()
    with process('book') as p:
        if mode=='controls':
            prepare()
            output=practice(p)
        else:
            output=run(p,mode=='eyes')
    save('books_'+mode,dict(wall=monotonic()-wall,**output))

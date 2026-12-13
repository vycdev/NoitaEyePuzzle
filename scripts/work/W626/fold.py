"""W626 primary scanner. Run from repository root with python3 -B."""
import sys, random, json
from pathlib import Path
from hashlib import sha256
from time import perf_counter
from itertools import product, groupby
from collections import Counter
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'scripts/work/W602'))
from common import verse, eyes, BOOKS, PANELS, W
sys.path.insert(0,str(Path(__file__).resolve().parent))
OUT=ROOT/'results/work/W626'
TMP=ROOT/'generated/work_W626'

def save(name,data):
    s=json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n'
    assert len(s.encode())<1048576
    (OUT/(name+'.json')).write_text(s)

def rng(arm,i):
    return random.Random(int.from_bytes(sha256(f'W626|{arm}|{i}'.encode()).digest(),'big'))

def fold(w,sort,reverse):
    pairs=[]
    for j in range(len(w)//2):
        a,b=w[j],w[-j-1]
        pairs.append(b+a if sort and b<a else a+b)
    if len(w)%2:
        pairs.append(w[len(w)//2])
    return pairs[::-1] if reverse else pairs

def stream(words,s,r):
    seq=[]
    bounds={0}
    for w in words:
        seq.extend(fold(w,s,r))
        bounds.add(len(seq))
    return [(x,j%2) for x,g in groupby(seq) for j,_ in enumerate(g)],bounds

def literal(words,s,r):
    # Destructive outside removal, insertion at front when reversing.
    out=[]
    raw=None
    flag=False
    cuts=[0]
    for w in words:
        z=[]
        while w:
            x=(w[0],w[-1]) if len(w)>1 else (w[0],)
            w=w[1:-1]
            z.insert(0 if r else len(z),''.join(sorted(x) if s else x))
        for x in z:
            flag=(raw==x and not flag)
            raw=x
            out.append((x,int(flag)))
        cuts.append(len(out))
    return out,set(cuts)

def dist(z):
    last={}
    a=[]
    for i,x in enumerate(z):
        a.append(i-last.get(x,i))
        last[x]=i
    return a

def prefix(d,i,p):
    for j,x in enumerate(p):
        t=d[i+j]
        if (t if t<=j else 0)!=x:
            return j
    return len(p)

def codes(a):
    table={}
    return [table.setdefault(x,len(table)) for x in a]

def brute(a,b):
    ca,cb=codes(a),codes(b)
    for j in range(len(b)):
        fail=any((a[i]==a[j])!=(b[i]==b[j]) for i in range(j))
        assert fail==(ca[j]!=cb[j])
        if fail:
            return j
    return len(b)

def controls():
    small=0
    for s,r in product(range(2),repeat=2):
        for n in range(1,8):
            for chars in product('ABC',repeat=n):
                w=''.join(chars)
                assert stream([w],s,r)==literal([w],s,r)
                assert stream(['A',w,w,'AA','AA','AA'],s,r)==literal(['A',w,w,'AA','AA','AA'],s,r)
                small+=1
    plants=[]
    for k in range(24):
        lang=['EN','FI'][k//12]
        s,r=(k//6)%2,(k//3)%2
        edge=k%3
        gen=rng('plant',k)
        vv=verse(lang)
        order=list(range(50))
        gen.shuffle(order)
        L=W[0]
        for h in order:
            z,b=literal(vv[h],s,r)
            starts=([0],[len(z)-L],list(range(1,len(z)-L)))[edge]
            gen.shuffle(starts)
            for i in starts:
                t=z[i:i+L]
                if len(t)==L and len(set(t))<=83 and (edge!=2 or i not in b and i+L not in b):
                    break
            else:
                continue
            break
        else:
            raise AssertionError('no plant')
        ranks=list(range(83))
        gen.shuffle(ranks)
        y=[ranks[c] for c in codes(t)]
        if y[0]==66:
            y=[0 if x==66 else 66 if x==0 else x for x in y]
        assert all(x!=u for x,u in zip([66]+y,y))
        bad=y.copy()
        bad[-1]=next(x for x in y if x not in y[-2:])
        a,b0=stream(vv[h],s,r)
        assert b0==b
        for obs,want in [(y,L),(bad,L-1)]:
            p=dist(obs)
            lengths=[prefix(dist_a,j,p) for dist_a in [dist(a)] for j in range(len(a)-L+1)]
            assert lengths[i]==brute(t,obs)==want
        plants.append([lang,s,r,h+1,i,i in b,i+L in b,len(set(t))])
    return dict(tiny=small,paired_plants=plants)

def main():
    start=perf_counter()
    info=controls()
    print('controls OK',flush=True)
    head,yy,pins=eyes()
    assert head==66
    info.update(pins=pins,books={l:sha256(p.read_bytes()).hexdigest() for l,p in BOOKS.items()})
    rows={}
    for lang in BOOKS:
        vv=verse(lang)
        for s,r in product(range(2),repeat=2):
            key=f'{lang}-{s}{r}'
            stats=[[[0]*(L+1) for L in W] for _ in range(2)]
            best=[[None]*9 for _ in range(2)]
            hits=[]
            n=0
            flags=0
            for h,words in enumerate(vv,1):
                a,b=stream(words,s,r)
                assert (a,b)==literal(words,s,r)
                n+=len(a)
                flags+=sum(f for x,f in a)
                d=dist(a)
                for k,y in enumerate(yy):
                    L=len(y)
                    p=dist(y)
                    for i in range(len(a)-L+1):
                        c=int(i not in b or i+L not in b)
                        j=prefix(d,i,p)
                        stats[c][k][j]+=1
                        if best[c][k] is None or j>best[c][k][0]:
                            best[c][k]=[j,h,i]
                        if j==L:
                            hits.append([c,k,h,i])
            for c,k in product(range(2),range(9)):
                j,h,i=best[c][k]
                z,_=literal(vv[h-1],s,r)
                assert brute(z[i:i+W[k]],yy[k])==j
            rows[key]=dict(tokens=n,flags=flags,hist=stats,best=best,hits=hits)
            print(key,n,flags,[(sum(map(sum,g)),[x[0] for x in m]) for g,m in zip(stats,best)],len(hits),flush=True)
    info.update(rows=rows,elapsed=perf_counter()-start)
    save('primary',info)
    print(info['elapsed'])
if __name__=='__main__':
    main()

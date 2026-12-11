"""One arbitrary source omission, compressed by unchanged endpoint partitions."""
from collections import defaultdict, Counter
import itertools, json, random, time
from screen import OUT, BOOKS, readbook
from replay import constraints, pairs, physical
from distance import direct

def plans(n,edges):
    groups=defaultdict(list)
    for h in range(1,n):
        left=tuple((a,b) for a,b in edges if b<h)
        right=tuple((a,b) for a,b in edges if a>=h)
        links=tuple((a,b) for a,b in edges if a<h<=b)
        groups[left,right,links].append(h)
    return groups

def scan(s,n,menus):
    size=len(s)-n+1
    assert size>0
    universe=(1<<size)-1
    atom={c:int(''.join('1' if x==c else '0' for x in reversed(s)),2) for c in set(s)}
    adj={}
    for menu in menus:
        for (left,right,links),cuts in menu.items():
            l=r=universe
            for i,j in left+right:
                if (i,j) not in adj: adj[i,j]=sum((p>>i)&(p>>j) for p in atom.values())
                if (i,j) in left: l&=adj[i,j]
                else: r&=adj[i,j]
            if not (l and r): continue
            reverse=len(right)>len(left)
            a,b=(r,l) if reverse else (l,r)
            while a:
                low=a&-a
                a-=low
                i=low.bit_length()-1
                valid=b&(low-1) if reverse else b&(-2*low)
                for x,y in links:
                    u,v=(y,x) if reverse else (x,y)
                    valid &= atom[s[i+u]]>>v
                    if not valid: break
                while valid:
                    lo=valid&-valid
                    valid-=lo
                    j=lo.bit_length()-1
                    for h in cuts:
                        yield id(menu),min(i,j),h,abs(i-j)

def checks(e):
    rng=random.Random(464407)
    for _ in range(300):
        n=rng.randrange(3,10)
        s=''.join(rng.choices('abca',k=rng.randrange(n,4*n)))
        edges=pairs(rng.choices('abcd',k=n))
        observed={(i,h,g) for _,i,h,g in scan(s,n,[plans(n,edges)])}
        expect=set()
        for i,j in itertools.combinations(range(len(s)-n+1),2):
            for h in range(1,n):
                t=s[i:i+h]+s[j+h:j+n]
                if all(t[a]==t[b] for a,b in edges): expect.add((i,h,j-i))
        assert observed==expect
    t=''.join(chr(256+c) for c in e)
    for h in range(1,46):
        g=rng.randrange(1,100)
        s='abc'+t[:h]+'z'*g+t[h:]+'abc'
        assert (3,h,g) in {(i,k,m) for _,i,k,m in scan(s,46,[plans(46,pairs(e))])}

def run():
    start=time.monotonic()
    e=constraints()[0]
    checks(e)
    v=physical()
    fixed=[(a,b) for a,b in pairs(e) if not a<28<=b]
    refs=json.loads((OUT/'bridges.json').read_text())['menu']
    menus=[plans(46,fixed+[tuple(p) for p in r['bridges']]) for r in refs]
    index={id(m):k for k,m in enumerate(menus)}
    hits=[]
    result=[dict(count=0,join=0,minimum=None,minimum_join=None) for _ in refs]
    for lang in BOOKS:
        for ri,(s,cuts,ln) in enumerate(readbook(lang),1):
            for key,i,h,g in scan(s,46,menus):
                k=index[key]
                row=result[k]
                row['count']+=1
                row['minimum']=min(g,row['minimum'] or g)
                if h==28:
                    row['join']+=1
                    row['minimum_join']=min(g,row['minimum_join'] or g)
                a=i+h
                b=a+g
                t=s[i:a]+s[b:i+46+g]
                assert len(t)==46
                assert all(t[x]==t[y] for x,y in fixed+refs[k]['bridges'])
                if k==0:
                    direct(t,v)
                    hits.append([lang,ri,i,h,g,int(cuts[a] and cuts[b]),int(a in ln and b in ln)])
        print(lang,len(hits),time.monotonic()-start,flush=True)
    stats={key:sum((r[key] or float('inf'))<=(result[0][key] or float('inf')) for r in result)
           for key in ['minimum','minimum_join']}
    print(result,stats)
    (OUT/'omission.json').write_text(json.dumps(dict(hits=hits,menu=result,inclusive=stats,
        seconds=time.monotonic()-start,random_cases=300,plants=45))+'\n')
if __name__=='__main__': run()

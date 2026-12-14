"""Run from repository root with python3 -B."""
import sys, itertools as it, re, unicodedata, hashlib, random, json, time
from pathlib import Path
from collections import Counter
from array import array
sys.path.insert(0,'scripts/work/W532')
from prepare import eyes,lens,names
O=Path('results/work/W652')
D=Path('generated/work_W652')
def rng(a,i):
    return random.Random(int(hashlib.sha256(f'W652|{a}|{i}'.encode()).hexdigest(),16))

def book(lang,clean=False):
    en=lang=='EN'
    path='english_pg5186' if en else 'finnish_pg7000'
    runs=[]
    for i,line in enumerate(Path('data/reference_texts/kalevala_'+path+'.txt').read_text(encoding='utf-8-sig').splitlines(),1):
        if line=='EPILOGUE' or line.startswith('*** END OF THE PROJECT GUTENBERG'):break
        if re.fullmatch(r'RUNE [IVXL]+\. *' if en else r' {2,4}[A-ZÄÖÅ][a-zäöå]+ runo *',line):
            runs.append([])
            title=en
        elif runs:
            if title:
                assert line.strip()
                title=False
                continue
            if clean and line.strip()=='BOOK II': continue
            s=''.join(c for c in unicodedata.normalize('NFC',line).upper() if c.isalpha())
            if s:runs[-1].append((i,s))
    assert len(runs)==50
    return runs

def choices(runs,n,allpos=False):
    for r,lines in enumerate(runs,1):
        s=''.join(x for _,x in lines)
        k=0
        for line,x in lines:
            if k+n>len(s):break
            for j in range(min(len(x),len(s)-n-k+1) if allpos else 1):
                yield (r,line,j),s[k+j:k+j+n]
            k+=len(x)

def triples(x,s):
    assert len(x)==len(s)+1
    return list(zip(s,x,x[1:]))

def sorted_check(t):
    # Sort on the two known coordinates, then time. Earliest difference
    # within each group always conflicts with its first member.
    hits=[]
    for d in (2,1,0):
        last=None
        for key,i in sorted(((row[d-2],row[d-1]),i) for i,row in enumerate(t)):
            if key!=last:
                first=i
                last=key
            elif t[first][d]!=t[i][d]:
                hits.append((i,first,2-d))
                # continue for other groups
    return [min((h for h in hits if h[2]<m),default=(len(t),-1,-1)) for m in (2,3)]

def complete(t,strict):
    assert sorted_check(t)[strict][0]==len(t)
    for c in set(a for a,_,_ in t):
        p={u:v for a,u,v in t if a==c}
        p.update(zip(sorted(set(range(83))-p.keys()),sorted(set(range(83))-set(p.values()))))
        assert sorted(p.values())==list(range(83))
        assert all(p[u]==v for a,u,v in t if a==c)

def matches(a,b,strict):
    for c,u,v in a:
        for d,w,z in b:
            if c==d and ((u==w)!=(v==z)) or strict and c!=d and (u,v)==(w,z):
                return False
    return True

def join(dom,strict):
    nodes=0
    def visit(rest,sel):
        nonlocal nodes
        if nodes>=2000000:raise TimeoutError
        nodes+=1
        if not rest:return sel
        a=min(rest,key=lambda i:(len(rest[i]),i))
        for j in rest[a]:
            sub={b:[k for k in rest[b] if matches(dom[a][j],dom[b][k],strict)]
                 for b in rest if b!=a}
            if all(sub.values()):
                ans=visit(sub,sel+[(a,j)])
                if ans is not None:return ans
    try:return visit({i:range(len(x)) for i,x in dom.items()},[]),nodes
    except TimeoutError:return 'cap',nodes

def controls():
    for lang in ('EN','FI'):
        runs=book(lang)
        sets=[list(choices(runs,n)) for n in lens]
        for k in range(12):
            g=rng(lang,k)
            texts=[s[0 if k==0 else -1 if k==1 else g.randrange(len(s))][1] for s in sets]
            alphabet=sorted(set(''.join(texts)))
            delta=dict(zip(alphabet,g.sample(range(1,83),len(alphabet))))
            dom={}
            for i,s in enumerate(texts):
                x=list(it.accumulate((delta[c] for c in s),lambda u,d:(u+d)%83,initial=66))
                dom[i]=[triples(x,s)]
                assert sorted_check(dom[i][0])==[(len(s),-1,-1)]*2
            t=sum((v[0] for v in dom.values()),[])
            for m in range(2):
                assert len(join(dom,m)[0])==9
                complete(t,m)
            c,u,v=t[k]
            w=min(set(range(83))-{u,v})
            for d,z in enumerate([(c,u,w),(c,w,v),('?',u,v)]):
                two=[t[k],z]
                for m in range(2):
                    ok=d==2 and not m
                    assert (sorted_check(two)[m][0]==2)==ok==matches(two[:1],two[1:],m)
                    assert (join({0:[two[:1]],1:[two[1:]]},m)[0] is not None)==ok
    counts=Counter()
    for k in range(300):
        g=rng('tiny',k)
        dom={i:[[(g.choice('AB'),*g.sample(range(4),2))] for j in range(3)] for i in range(4)}
        if k%10==0:dom[3]=dom[0]
        for m in range(2):
            def valid(t):
                return all(len({(r[d-2],r[d-1]) for r in t})==len(set(t)) for d in range(2,-m,-1))
            possible=any(valid(sum(p,[])) for p in it.product(*dom.values()))
            ans,_=join(dom,m)
            assert possible==(ans is not None)
            if possible:assert valid(sum((dom[i][j] for i,j in ans),[]))
            counts[str((m,possible))]+=1
    return dict(packets=24,forced_pairs=72,tiny=dict(counts))

def edges(x):
    for i,(u,v) in enumerate(zip(x,x[1:])):
        for j,(a,b) in enumerate(zip(x[:i],x[1:i+1])):
            if u==a or v==b:yield i,j,2 if (u,v)==(a,b) else int(v==b)

def scan(x,opts):
    n=len(x)-1
    rules=list(edges(x))
    out=[[],[]]
    for _,s in opts:
        first=[(n,-1,-1)]*2
        for i,j,d in rules:
            if (s[i]==s[j])!=(d==2):
                if first[1][2]<0:first[1]=(i,j,d)
                if d!=2:
                    first[0]=(i,j,d)
                    break
        for a,b in zip(out,first):a.append(b)
    return out

def paths():
    chart,y=eyes()
    return [[chart.index(66)]+s for s in y]

def subsets(dom,m):
    good=[];bad=[];cap=[];nodes=0
    for k in range(1,10):
        for p in it.combinations(range(9),k):
            if any(set(q)<=set(p) for q in bad):continue
            ans,c=join({i:dom[i] for i in p},m)
            nodes+=c
            if ans=='cap':cap.append(p)
            elif ans is None:bad.append(p)
            else:
                complete(sum((dom[i][j] for i,j in ans),[]),m)
                good.append((p,sorted(ans)))
    return dict(maximal=[a for p,a in good if not any(set(p)<set(q) for q,_ in good)],
                minimal=bad,caps=cap,nodes=nodes)

def main():
    start=time.monotonic()
    report={'controls':controls()}
    print(report,flush=True)
    for lang,clean in [('EN',False),('FI',False),('EN',True)]:
        label=lang+('clean' if clean else '')
        runs=book(lang,clean)
        panels=[];dom=[{},{}]
        for p,x in enumerate(paths()):
            opts=list(choices(runs,len(x)-1))
            out=scan(x,opts)
            (D/(label+names[p]+'.bin')).write_bytes(array("h",(z for a in out for r in a for z in r)).tobytes())
            if not clean:
                check=[sorted_check(triples(x,s)) for _,s in opts]
                assert check==list(map(list,zip(*out)))
            row=[]
            for m,a in enumerate(out):
                idx=[i for i,r in enumerate(a) if r[0]==len(x)-1]
                dom[m][p]=[triples(x,opts[i][1]) for i in idx]
                b=max(range(len(a)),key=lambda i:a[i][0])
                i,j,d=map(int,a[b])
                t=triples(x,opts[b][1])
                row.append(dict(total=len(opts),hits=len(idx),starts=[opts[i][0] for i in idx],
                                prefix=i,start=opts[b][0],conflict=[] if d<0 else [j,t[j],i,t[i]],
                                first_types=[sum(r[2]==d for r in a) for d in range(-1,3)]))
            panels.append(row)
            print(label,names[p],[(r['hits'],r['prefix']) for r in row],flush=True)
        report[label]=dict(panels=panels,joins=[subsets(dom[m],m) for m in range(2)])
    report['seconds']=time.monotonic()-start
    (O/'main.json').write_text(json.dumps(report)+'\n')
if __name__=='__main__':main()

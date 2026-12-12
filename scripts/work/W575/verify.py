"""Standard library driver and compiled tree checker. Verify small source-free contradictions against CSV."""
import csv, subprocess, sys
import json
from itertools import product,groupby
from pathlib import Path
from time import monotonic

OUT=Path('results/work/W575')


def collision(t,links,flips,u):
    # Assign fresh colors to every vertex. Merge only the required equalities.
    colors=list(range(len(t)+1))
    for (i,j),flip in zip(links,flips):
        assert i<j and t[i]==t[j]
        for a,b in [(i,j+flip),(i+1,j+1-flip)]:
            colors=[c if c!=colors[b] else colors[a] for c in colors]
    seen={}
    def odd(a,b):
        return all(k>0 and t[k-1]==b for k,x in enumerate(t) if x==a)
    for k,x in enumerate(t):
        edge=tuple(colors[k:k+2])
        if u:
            edge=tuple(sorted(edge))
        for y,i in seen.setdefault(edge,{}).items():
            if x!=y and not odd(x,y) and not odd(y,x):
                return [i,k]
        seen[edge][x]=k
    return None


def control(s,u,flag):
    p=[(a,b) if not u or a<=b else (b,a) for a,b in zip(s,s[1:])]
    t=[(x,(i%2 if flag else 0)) for x,g in groupby(p) for i,_ in enumerate(g)]
    last={}
    links=[]
    flips=[]
    for j,x in enumerate(t):
        if x in last:
            i=last[x]
            links.append((i,j))
            flips.append(int(s[i]!=s[j]))
        last[x]=j
    assert collision(t,links,flips,u) is None


def check_tree(rule,t,links):
    data=' '.join(map(str,[rule,len(t),len(links),*t,*(x for link in links for x in link)]))
    row=subprocess.check_output(['generated/work_W575/tree'],input=data.encode(),timeout=180)
    ok,leaves,*values=map(int,row.split())
    return ok,leaves,list(zip(values[::2],values[1::2]))


def main():
    start=monotonic()
    with open('data/derived/trigrams.csv') as f:
        rows=csv.reader(f)
        next(rows)
        panels=[[int(r[-1]) for r in group][2:] for _,group in groupby(rows,lambda r:r[0])]
    cert=json.loads((OUT/'links.json').read_text())
    out={}
    signed='signed' in sys.argv
    if signed:
        cert={'S':json.loads((OUT/'signed.json').read_text())['signed']}
    for rule in cert.keys() if signed else 'OU':
        proofs=[]
        assert len(cert[rule])==len(panels)==9
        for t,links in zip(panels,cert[rule]):
            if links is None:
                proofs.append(None)
                continue
            u=rule=='U'
            def walk(f):
                bad=collision(t,links,f,u)
                if bad:
                    yield bad
                    return
                assert len(f)<len(links)
                for flip in range(1+u):
                    yield from walk(f+[flip])
            ok,leaves,examples=check_tree(rule,t,links)
            assert ok
            if len(links)<=12 and not signed:
                conflicts=list(walk([]))
                assert all(conflicts) and len(conflicts)==leaves
            proofs.append([leaves,examples])
            print(rule,len(links),leaves,flush=True)
        out[rule]=proofs
    if signed:
        out['seconds']=monotonic()-start
        (OUT/'signed_verified.json').write_text(json.dumps(out)+'\n')
        return
    for s in product('ABCDEF',repeat=6):
        for u,flag in product(range(2),repeat=2):
            control(s,u,flag)
    # Rebuild natural plants from the reference texts without solver imports.
    import re,unicodedata
    inputs=json.loads((OUT/'screen.json').read_text())
    books={}
    for lang in ('EN','FI'):
        path=next(p for p in inputs['inputs'] if ('english' if lang=='EN' else 'finnish') in p)
        s=Path(path).read_text(encoding='utf-8-sig')
        if lang=='EN':
            runs=re.split(r'(?m)^RUNE [IVXL]+\.\s*[^\n]+',s.split('\nEPILOGUE\n')[0])[1:]
        else:
            runs=re.split(r'(?m)^ +\w+ runo *$',s.split('*** END OF')[0])[1:]
        books[lang]=[''.join(c for c in unicodedata.normalize('NFC',r).upper() if c.isalpha()) for r in runs]
        assert list(map(len,books[lang]))==[r[1] for r in inputs['books'][lang]]
    for m,plants in inputs['controls'].items():
        for r,k,n,*_ in plants:
            s=books[m[:2]][r-1][::1 if m[2]=='F' else -1][k:k+n+1]
            control(s,m[3]=='U',m[4]=='C')
    out.update(synthetic=6**6*4,natural=384,seconds=monotonic()-start)
    print(out)
    (OUT/'verified.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()

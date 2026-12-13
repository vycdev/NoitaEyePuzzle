"""Small independent K certificate. Standard library only, no compiled modules."""
from itertools import combinations
from pathlib import Path
import sys
import re
import unicodedata
import json
from time import perf_counter

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'scripts/work/W117'))
from screen import read_eyes,BOOKS
OUT=ROOT/'results/work/W587'


def sources():
    for lang in ('EN','FI'):
        lines=BOOKS[lang].read_text(encoding='utf-8-sig').splitlines()
        pieces=[]
        skip=False
        for line in lines:
            if line=='EPILOGUE' or line.startswith('*** END OF THE PROJECT GUTENBERG'):break
            if (re.fullmatch(r'RUNE [IVXLCDM]+\.',line.strip()) if lang=='EN' else
                 len(line)-len(line.lstrip(' ')) in (2,3,4) and line.strip().endswith(' runo')
                 and len(line.split())==2 and line.split()[0].istitle()):
                pieces.append([])
                skip=lang=='EN'
            elif skip:skip=False
            elif pieces:
                pieces[-1].extend(re.findall(r'[^\W\d_]+',unicodedata.normalize('NFC',line).upper()))
        assert len(pieces)==50
        for prefix in [True,False]:
            for five in [False,True]:
                cell=lang+'-'+('pre' if prefix else 'post')+('5' if five else '')
                for ri,words in enumerate(pieces,1):
                    values=[]
                    for w in words:
                        mark=-(1+(len(w)%5 if five else len(w)))
                        if prefix:values.append(mark)
                        for i,c in enumerate(w):
                            if not i or c!=w[i-1]:first=i
                            values.append(2*ord(c)+(i-first)%2)
                        if not prefix:values.append(mark)
                    yield cell,ri,values


def same(x,y,subset):
    return all((x[i]==x[j])==(y[i]==y[j]) for i,j in combinations(subset,2))


def replay(y,subset):
    # Fast reject on the required repeats, then test all pairs.
    pairs=[(i,j) for i,j in combinations(subset,2) if y[i]==y[j]]
    counts={}
    for cell,r,x in sources():
        result=counts.setdefault(cell,[0,0])
        result[0]+=len(x)-14
        for s in range(len(x)-14):
            if all(x[s+i]==x[s+j] for i,j in pairs) and same(x[s:s+15],y,subset):
                result[1]+=1
    assert all(v[1]==0 for v in counts.values())
    return counts


def search(y):
    # Each bit represents a complete crop in one of the eight cells.
    windows=[]
    offset=0
    sizes=[]
    for cell,r,x in sources():
        sizes.append((offset,cell,r,len(x)-14))
        offset+=len(x)-14
        windows.append(x)
    full=(1<<offset)-1
    eq={}
    for d in range(1,15):
        vectors=[int(''.join('1' if a==b else '0' for a,b in zip(x,x[d:]))[::-1],2) for x in windows]
        for i in range(15-d):
            # concatenate runo masks in a balanced tree
            parts=[((v>>i)&((1<<n)-1),n) for v,(_,_,_,n) in zip(vectors,sizes)]
            while len(parts)>1:
                parts=[(a|(b<<k),k+l) for (a,k),(b,l) in zip(parts[::2],parts[1::2])]+(parts[-1:] if len(parts)%2 else [])
            eq[i,i+d]=parts[0][0]
    positives=[p for p in eq if y[p[0]]==y[p[1]]]
    required=full
    for p in positives:required&=eq[p]
    def candidates(js):
        v=full
        for i,j in positives:
            if i in js and j in js:
                v&=eq[i,j]
                if not v:return 0
        for i,j in combinations(js,2):
            if y[i]!=y[j]:
                v&=~eq[i,j]
                if not v:return 0
        return v
    start=tuple(range(15))
    todo={start}
    failures=set()
    seen=set()
    while todo:
        js=todo.pop()
        seen.add(js)
        if candidates(js):continue
        failures.add(js)
        for sub in combinations(js,len(js)-1):
            if sub not in seen:todo.add(sub)
    best=min(failures,key=lambda v:(len(v),v))
    witnesses=[]
    for sub in combinations(best,len(best)-1):
        v=candidates(sub)
        pos=(v&-v).bit_length()-1
        ix=max(i for i,row in enumerate(sizes) if row[0]<=pos)
        base,cell,r,_=sizes[ix]
        s=pos-base
        assert same(windows[ix][s:s+15],y,sub)
        witnesses.append([next(iter(set(best)-set(sub))),cell,r,s])
    return dict(subset=best,equalities=positives,equalityOnly=required.bit_count() if hasattr(int,'bit_count') else bin(required).count('1'),
                failures=len(failures),visited=len(seen),deletions=witnesses)


if __name__=='__main__':
    t=perf_counter()
    a,b,_=read_eyes()
    y=a['E4'][50:65]
    assert same(y,b['E5'][51:66],range(15))
    if '--verify' in sys.argv:
        proof=json.loads((OUT/'local.json').read_text())
        assert replay(y,proof['subset'])==proof['replay']
    else:
        proof=search(y)
        proof['replay']=replay(y,proof['subset'])
        proof['seconds']=perf_counter()-t
        print(proof)
        (OUT/'local.json').write_text(json.dumps(proof)+'\n')
    print('verified',perf_counter()-t)

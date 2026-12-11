"""Independent row geometry, extraction and equality checks for W464."""
import itertools as it
import json, random, re, time, unicodedata
from collections import Counter, defaultdict
from pathlib import Path
import screen

def physical():
    doc=json.loads(screen.JS.read_text())['messages']
    out={}
    for k,m in doc.items():
        v=[]
        for i in range(0,len(m['rows']),2):
            u,d=m['rows'][i:i+2]
            for j in range(0,len(u),3):
                v.append(25*u[j]+5*u[j+1]+d[j])
                if j+2<len(d):
                    v.append(25*d[j+2]+5*d[j+1]+u[j+2])
        assert v==[t['value'] for t in m['trigrams']]
        out[k]=v
    return out

def pairs(s):
    return [(i,j) for j in range(len(s)) for i in range(j) if s[i]==s[j]]

def constraints():
    v=physical()
    e=v['east3'][63:109]
    for k,i in zip(('east4','west4','east5'),(72,75,73)):
        assert pairs(e[:28])==pairs(v[k][i:i+28])
    for k,i in zip(('east1','west1','east2'),(58,60,70)):
        assert pairs(e[28:])==pairs(v[k][i:i+18])
        assert pairs(v[k][i:i+19])==pairs(e[28:]+[6])
    assert v['east3'][109]==79
    return e,pairs(e[:28]),pairs(e[28:]),[(i,j-28) for i,j in pairs(e) if i<28<=j]

def independent(lang):
    text=screen.BOOKS[lang].read_text(encoding='utf-8-sig')
    if lang=='en': text=text.replace('BOOK II'+chr(10),chr(10))
    pat=r'^RUNE [IVXL]+\.\n[^\n]+(?:\n[A-Z][^\na-z]+)*$' if lang=='en' else r'^[ ]*\w+ runo$'
    heads=list(re.finditer(pat,text,re.M))
    assert len(heads)==50
    finish=text.index('\nEPILOGUE\n' if lang=='en' else '\n*** END OF',heads[-1].end())
    for a,b in zip(heads,[m.start() for m in heads[1:]]+[finish]):
        letters=[]
        offsets={}
        cut=bytearray()
        first=text.count('\n',0,a.end())+1
        for n,line in enumerate(text[a.end():b].split('\n'),first):
            words=re.findall(r'[^\W\d_]+',unicodedata.normalize('NFC',line.casefold()))
            if words: offsets[len(cut)]=n
            for w in words:
                letters.append(w)
                cut.extend([1]+[0]*(len(w)-1))
        yield ''.join(letters),cut,offsets

def plants(books):
    rng=random.Random(464402)
    totals=Counter()
    for lang,runes in books.items():
        strata=[[],[]]
        for ri,(s,cuts,_) in enumerate(runes):
            for i in range(len(s)-45):
                strata[cuts[i+28]].append(ri*65536+i)
        def window(z):
            return runes[z//65536][0][z%65536:z%65536+46]
        for split,case in it.product([False,True],range(12)):
            z,w=rng.sample(strata[case%2],2)
            x=window(z)[:28]+window(w if split else z)[28:]
            for t in [x]+[x[:28]]*3+[x[28:]]*3:
                # Allocate two labels per recurrent letter whenever possible,
                # retaining at least one repeated class and one split.
                groups=defaultdict(list)
                for j,c in enumerate(t): groups[c].append(j)
                reps=sorted((g for g in groups.values() if len(g)>=2),key=len,reverse=True)
                assert len(reps)>=2 or len(reps[0])>=3
                lab=rng.sample(range(83),len(t))
                y=lab[:]
                for g in reps:
                    for j in g[2:]: y[j]=rng.choice([lab[g[0]],lab[g[1]]])
                y[reps[0][-1]]=y[reps[0][0]]
                eq=pairs(y)
                assert eq and all(t[i]==t[j] for i,j in eq)
                assert len(set(y))>len(set(t))
                bad=list(t)
                bad[eq[0][1]]='!'
                assert not all(bad[i]==bad[j] for i,j in eq)
                totals['mutations']+=1
            totals['split' if split else 'continuous']+=1
    return totals

def search(books):
    e,L,R,B=constraints()
    assert len(L+R+B)==9 and len(set(e))==37
    report=dict(edges=[L,R,B],late_fixed=len(set(j for i,j in B)),strata={})
    rng=random.Random(464400)
    cond=random.Random(464401)
    banks=[0]*399
    cbanks=[0]*399
    hits=[]
    for lang,runes in books.items():
        rec=[dict(n=0,left={},right={},both=[],hist=Counter(),stages=[0]*5,
                  max_types=[0,0,0],exact=[0,0,0]) for _ in range(2)]
        for ri,(s,cuts,_) in enumerate(runes,1):
            for i in range(len(s)-45):
                x=s[i:i+28]
                y=s[i+28:i+46]
                row=rec[cuts[i+28]]
                z=row['n']
                row['n']+=1
                u,v,w=len(set(x)),len(set(y)),len(set(x+y))
                mx=row['max_types']
                mx[0]=max(mx[0],u)
                mx[1]=max(mx[1],v)
                mx[2]=max(mx[2],w)
                l=sum(x[a]!=x[b] for a,b in L)
                r=sum(y[a]!=y[b] for a,b in R)
                h=sum(x[a]!=y[b] for a,b in B)
                row['hist'][l+r+h]+=1
                if not l:
                    row['left'][z]=''.join(x[a] for a,b in B)
                    row['exact'][0]+=int(u==25)
                if not r:
                    row['right'][z]=''.join(y[b] for a,b in B)
                    row['exact'][1]+=int(v==16)
                if not l+r:
                    row['both'].append(z)
                    row['stages'][0]+=1
                    for j,(a,b) in enumerate(B,1):
                        if x[a]!=y[b]: break
                        row['stages'][j]+=1
                    if not h:
                        assert all(len({(x+y)[t] for t,c in enumerate(e) if c==val})==1 for val in set(e))
                        row['exact'][2]+=int(w==37)
                        hits.append([lang,ri,i,x+y])
        for cut,row in enumerate(rec):
            left,right,both=[row.pop(k) for k in ('left','right','both')]
            n=row['n']
            a,b=Counter(left.values()),Counter(right.values())
            row.update(early=len(left),late=len(right),eligible=len(both),
                       pair_count=sum(v*b[k] for k,v in a.items()),
                       all_pairs=n*n,conditional_pairs=sum(left[i]==right[j] for i in both for j in both))
            for j in range(399):
                banks[j]+=sum(x==right.get(t) for x,t in zip(left.values(),rng.sample(range(n),len(left))))
                cbanks[j]+=sum(left[i]==right[t] for i,t in zip(both,cond.sample(both,len(both))))
            report['strata'][lang+str(cut)]=row
    report.update(hits=hits,nulls=[dict(hist=Counter(q),p=(1+sum(v>=len(hits) for v in q))/400)
                                  for q in (banks,cbanks)])
    return report

if __name__=='__main__':
    start=time.monotonic()
    books={k:list(independent(k)) for k in screen.BOOKS}
    for k in books: assert books[k]==list(screen.readbook(k))
    p=plants(books)
    result=search(books)
    result.update(plants=p,seconds=time.monotonic()-start)
    print(result)
    (screen.OUT/'replay.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')

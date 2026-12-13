"""Every SILM context in the held edition. One entry per verse occurrence."""
from screen import verses,pattern,base,OUT,K,info,NAMES
from replay import tokens,read,prefix,windows
import itertools as it,json,time,re,unicodedata
from collections import defaultdict,Counter

def source():
    v=verses()
    cases=[];last=[]
    for n,r in enumerate(v,1):
        ids=list(r)
        for k,j in enumerate(ids):
            if any('SILM' in w for w in r[j]):
                if k+1==len(ids):last.append((n,j));continue
                cases.append((n,j,r[j]+r[ids[k+1]],any(w.startswith('SILM') for w in r[j])))
    t=unicodedata.normalize('NFC',K.read_text('utf-8-sig').split('*** END OF THE PROJECT GUTENBERG')[0])
    sections=re.split(r'(?m)^ {2,4}[A-ZÄÖÅ][a-zäöå]+ runo *$',t)[1:]
    verify=[]
    for n,s in enumerate(sections,1):
        lines=[re.findall('[A-ZÄÖÅ]+',line.upper()) for line in s.splitlines() if line.strip()]
        for a,b in zip(lines,lines[1:]):
            if any('SILM' in w for w in a):verify.append((n,a+b))
    assert [(n,w) for n,j,w,u in cases]==verify
    return cases,last

def run():
    start=time.monotonic()
    cases,last=source()
    x=base.eyes();raw=read()
    sizes=[len(''.join(w)) for _,_,w,_ in cases]
    assert max(sizes)<=min(map(len,x))
    menus={}
    for name,ids in [('all',range(len(cases))),('prefix',[i for i,e in enumerate(cases) if e[-1]])]:
        totals=[sum(len(r)+1-sizes[i] for i in ids) for r in x]
        joint=sum(a*b for p,a in enumerate(totals) for q,b in enumerate(totals) if p!=q)
        joint-=sum((len(r)+1-sizes[i])*(len(s)+1-sizes[i]) for i in ids
                   for p,r in enumerate(x) for q,s in enumerate(x) if p!=q)
        assert joint==sum((sum(map(len,x))+9*(1-sizes[i]))*(sum(map(len,x))+9*(1-sizes[j]))
                         -sum((len(r)+1-sizes[i])*(len(r)+1-sizes[j]) for r in x)
                         for i,j in it.permutations(ids,2))
        menus[name]=dict(sources=len(ids),pairs=len(ids)*(len(ids)-1),local=sum(totals),joint=joint)
    results=[]
    for m in range(2):
        index=defaultdict(list)
        for l in set(sizes):
            for p,i,y in windows(raw,l):
                index[tuple(base.code(y))].append((p,i))
        loc=[];summ=Counter();best=0
        for (n,j,w,u),l in zip(cases,sizes):
            a=pattern(w,m)[0]
            direct=tokens(w,m)
            matches=[]
            for h,row in enumerate(x):
                for i in range(len(row)+1-l):
                    k=prefix(direct,row[i:i+l])
                    best=max(best,k)
                    if k==l:matches.append((NAMES[h],i))
            assert matches==index[tuple(base.code(a))]
            for p,i in matches:
                loc.append((j,p,i,a,[('SILM' not in word) for word in w for _ in word],u))
                summ['local']+=1;summ['prefix_local']+=u
        for (j,p,i,a,f,u),(k,q,h,b,g,v) in it.permutations(loc,2):
            if p==q or j==k:continue
            y=raw[p][i:i+len(a)]+raw[q][h:h+len(b)]
            ok=base.code(a+b)==base.code(y)
            assert ok==(prefix(a+b,y)==len(y))
            if ok:
                hit=info((a,f),(b,g))['qualifies']
                summ['joint']+=1;summ['qualified']+=hit
                summ['prefix_qualified']+=hit and u and v
                summ['anchored']+=hit and (j==2390 or k==13766)
        results.append(dict(counts=summ,best=best,locations=[s[:3] for s in loc]))
    report=dict(menus=menus,chapters=len(set(s[0] for s in cases)),range=[min(sizes),max(sizes)],
                last=last,results=results,seconds=time.monotonic()-start)
    print(report)
    (OUT/'book.json').write_text(json.dumps(report,indent=1)+'\n')
if __name__=='__main__':run()

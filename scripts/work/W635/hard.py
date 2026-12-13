"""Supply the closest letter as the foil. Compare pairs sharing one sign."""
from common import OUT,TMP,t,CELLS
from stats635 import sign,holm,vowel,describe
from fresh import event
from balance import analyze
from collections import Counter,defaultdict
from itertools import permutations
from math import sqrt,fsum
import json,time,sys

index={p:j for j,p in enumerate(t.PAIRS)}
links=[[(b,index[tuple(sorted((a,b)))]) for b in t.K if b!=a] for a in t.K]

def closest(lang):
    poems,seats=t.verse.book(lang)
    vv=vowel(lang)
    counts=Counter((a,b) for row in poems[:16] for a,b in zip(row,row[1:]))
    vec={c:[sqrt(counts[p]/seats[c]) for j in seats for p in ((c,j),(j,c))] for c in seats}
    res={}
    for c in seats:
        res[c]=min((fsum((x-y)**2 for x,y in zip(vec[c],vec[d])),d) for d in seats
                   if d!=c and (c in vv)==(d in vv))[1]
    # Separate scan by center. Equivalent norm via inner products.
    profiles=defaultdict(Counter)
    for row in poems[:16]:
        for j,c in enumerate(row):
            if j: profiles[c][-1,row[j-1]]+=1
            if j+1<len(row): profiles[c][1,row[j+1]]+=1
    for c in seats:
        def distance(d):
            a,b=profiles[c],profiles[d]
            prod=fsum(sqrt(a[k]*b[k]/(seats[c]*seats[d])) for k in a)
            return sum(a.values())/seats[c]+sum(b.values())/seats[d]-2*prod
        assert min([d for d in seats if d!=c and (c in vv)==(d in vv)],key=distance)==res[c]
    return res

def pick(key,c,r,other):
    top=set(t.select(r))
    opts=[]
    for a in t.K:
        true=[(b,p) for b,p in links[a] if key[b]==key[a]]
        foil=[(d,q) for d,q in links[a] if key[d]==other[key[a]]]
        for b,p in true:
            for d,q in foil:
                if p not in top and q not in top: continue
                gap=abs(r[p]-r[q])
                cost=abs(c[b]-c[d])
                if cost<=2 and gap*2<=199:
                    opts.append((cost,gap,min(p,q),max(p,q),p,q))
    result=[]
    used=set()
    for *_,p,q in sorted(opts):
        if p not in used and q not in used:
            result.append((p,q))
            used.update([p,q])
    return result

def verify(key,c,r,other):
    options={}
    top=sorted(zip((-v for v in r),t.PAIRS))[:34]
    for _,pair in top:
        for pivot,x in permutations(pair):
            for y in t.K:
                if y==pivot or y==x: continue
                if sorted([key[x],key[y]])!=sorted([key[pivot],other[key[pivot]]]): continue
                pair2=tuple(sorted([pivot,y]))
                p,q=sorted([index[pair],index[pair2]])
                if abs(c[x]-c[y])<3 and abs(r[p]-r[q])<=99:
                    options[abs(c[x]-c[y]),abs(r[p]-r[q]),p,q]=(index[pair],index[pair2]) if key[x]==key[pivot] else (index[pair2],index[pair])
    result=[]
    while options:
        edge=options[min(options)]
        result.append(edge)
        options={k:v for k,v in options.items() if not set(v).intersection(edge)}
    return result

def run(tag,other):
    tic=time.monotonic()
    rows=[]
    for line in (TMP/('fresh-'+tag+'.jsonl')).open():
        key,vec=json.loads(line)
        row={}
        for z,held in [('A','BC'),('D','E')]:
            args=(key,*vec[z],other)
            pairs=pick(*args)
            assert verify(*args)==pairs
            row[z]=[event(key,vec,z,held,p,q) for p,q in pairs]
        rows.append(row)
    assert len(rows)==256
    tests={}
    for z,h,j in [('A','B',10),('A','C',12),('D','E',10)]:
        k='hard-'+tag+'-'+h
        m=[v[z] for v in rows]
        letters=defaultdict(list)
        for group in m:
            for x in group: letters[x[2]].append(x[j]-x[j+1])
        tests[k]={**sign(k,[[x[j]-x[j+1] for x in a] for a in m]),**describe(tag,m,j),
                  'choices':analyze(tag,rows,z,j)['all'],
                  'byLetter':{a:[len(d),sum(d)/len(d)/199] for a,d in sorted(letters.items())}}
    (OUT/('hard-'+tag+'.json')).write_text(json.dumps(rows,separators=(',',':'))+'\n')
    return tests,time.monotonic()-tic

if __name__=='__main__':
    others={lang:closest(lang) for lang in ['EN','FI']}
    tests={}
    seconds={}
    for tag in CELLS:
        res,seconds[tag]=run(tag,others[tag[:2]])
        tests.update(res)
    holm(tests)
    for k,v in tests.items():
        print(k,v['held']['n'],v['empty'],v['keys'],*[round(v[q],5) for q in ('delta','p','holm','countL1','trainGap','trainAbs')],
              *[round(v['choices'][a]['choice'],4) for a in ('train','held')])
    (OUT/'hard-summary.json').write_text(json.dumps(dict(seconds=seconds,closest=others,tests=tests),indent=1)+'\n')

"""Anonymous support lower bounds and punctuated source sensitivity."""
from collections import Counter
import itertools
import json
from pathlib import Path
import re
import time
import unicodedata

from powers import laws
from screen import ALPHABET, LENGTHS, MENU, OUT, book, physical

groups=list(itertools.combinations(range(9),3))+[tuple(range(9))]


def punctuated(lang):
    path={'EN':'english_pg5186','FI':'finnish_pg7000'}[lang]
    text=Path(f'data/reference_texts/kalevala_{path}.txt').read_text(encoding='utf-8-sig')
    if lang=='EN':
        chunks=re.split(r'(?m)^RUNE [IVXL]+\.[ \t]*$',text.split('\nEPILOGUE\n')[0])[1:]
        chunks=[c.lstrip().split('\n',1)[1] for c in chunks]
    else:
        text=text.split('\n*** END OF THE PROJECT GUTENBERG')[0]
        chunks=re.split(r'(?m)^ {2,4}[A-ZÄÖÅ][a-zäöå]+ runo[ \t]*$',text)[1:]
    assert len(chunks)==50
    for raw,clean in zip(chunks,book(lang)):
        s=' '.join(unicodedata.normalize('NFC',raw).upper().split())
        assert ' '.join(re.findall('[A-ZÅÄÖ]+',s))==''.join(ALPHABET[x] for x in clean)
        yield bytes(ch not in ALPHABET[:30] for ch in s)


def windows(lang):
    hist={n-1:Counter() for n in LENGTHS}
    for v in punctuated(lang):
        pref=list(itertools.accumulate(v,initial=0))
        for n,counts in hist.items():
            direct=Counter(y-x for x,y in zip(pref,pref[n:]))
            tot=sum(v[:n])
            slide=Counter([tot])
            for i in range(n,len(v)):
                tot+=v[i]-v[i-n]
                slide[tot]+=1
            assert direct==slide
            counts.update(direct)
    return {n:[sum(counts.values()),sum(v for k,v in counts.items() if k*10>n),max(counts)]
            for n,counts in hist.items()}


def frequency(row,key):
    a,b,c,d,mode=key
    table=[0]*83
    for diff in range(83):
        table[(a+b*diff**d)%83]=diff
    h=[0]*83
    p=66
    for t,y in enumerate(row):
        x=(p+table[(y-c*t)%83])%83
        h[x]+=1
        p=x if mode=='P' else y
    # Second route: prefix sum or predecessor, Fermat inverse.
    exp=pow(d,-1,82)
    inv=pow(b,81,83)
    steps=[pow((y-a-t*c)*inv,exp,83) for t,y in enumerate(row)]
    if mode=='P':
        z=Counter((s+66)%83 for s in itertools.accumulate(steps))
    else:
        z=Counter((s+last)%83 for s,last in zip(steps,[66]+row))
    assert h==[z[i] for i in range(83)]
    return h


def measure(hist,indices):
    h=[sum(values) for values in zip(*(hist[i] for i in indices))]
    n=sum(LENGTHS[i]-1 for i in indices)
    target=n-sum((LENGTHS[i]-1)//10 for i in indices)
    assert sum(h)==n
    prefix=list(itertools.accumulate(sorted(h,reverse=True)))
    need=next(i+1 for i,x in enumerate(prefix) if x>=target)
    # Layer cake: the top r counts cover min(r, count >= j) at layer j.
    bands=Counter(h)
    layers=[]
    live=83
    for j in range(max(h)):
        live-=bands[j]
        layers.append(live)
    def area(r):
        return sum(min(r,k) for k in layers)
    assert area(need-1)<target<=area(need)
    assert area(30)==prefix[29] and area(45)==prefix[44]
    return (need,target-prefix[29],target-prefix[44])


def controls():
    checked=0
    for lang in ('EN','FI'):
        source=list(book(lang))
        for i,k in enumerate(laws):
            a,b,c,d=k
            for f in 'PC':
                h=[]
                for j,n in enumerate(LENGTHS):
                    p=66
                    wire=[]
                    for t,z in enumerate(source[(i+j)%50][:n-1]):
                        x=((i%82+1)*z+i)%83
                        y=(a+b*pow(x-p,d,83)+c*t)%83
                        wire.append(y)
                        p=x if f=='P' else y
                    h.append(frequency(wire,(*k,f)))
                assert measure(h,groups[-1])[0]<=30
                checked+=1
    return checked


def main():
    start=time.monotonic()
    report={'windows':{lang:windows(lang) for lang in ('EN','FI')},'controls':controls()}
    print(report,flush=True)
    eyes=physical()[0]
    aggregates={}
    for law in laws:
        for f in 'PC':
            key=(*law,f)
            h=[frequency(list(row),key) for row in eyes]
            for indices in groups:
                result=measure(h,indices)
                for menu in (['all','literal'] if key in MENU else ['all']):
                    name=menu+f+str(len(indices))
                    item=aggregates.setdefault(name,dict(trials=0,minima=[1024]*3,
                                                        pass30=0,pass45=0))
                    item['trials']+=1
                    item['minima']=list(map(min,item['minima'],result))
                    item['pass30']+=result[1]<=0
                    item['pass45']+=result[2]<=0
    report['aggregate']=aggregates
    report['seconds']=time.monotonic()-start
    print(aggregates,report['seconds'])
    (OUT/'mass.json').write_text(json.dumps(report)+'\n')


if __name__=='__main__':
    main()

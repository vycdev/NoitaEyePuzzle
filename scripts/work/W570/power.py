"""Known-key legal first-runo packets. A tied maximum requires a perfect E3."""
import json, time, unicodedata
from pathlib import Path
from itertools import product
import trial570 as t
import replay as r
LENGTHS=tuple(n-1 for n in t.old.LENS)

def texts():
    for label,book,start,end in [('EN','english_pg5186',1242,1516),('FI','finnish_pg7000',98,447)]:
        path=Path(f'data/reference_texts/kalevala_{book}.txt')
        block=''.join(path.read_text().splitlines()[start-1:end-1])
        v=[t.A.index(c) for c in unicodedata.normalize('NFC',block).upper() if c.isalpha()]
        sample=list(t.old.verse())[int(label=='FI')]
        assert sample[:len(v)]==v[:len(sample)]
        yield label,v

def make(v,k,b):
    s=0
    xs=[]
    starts=[]
    for n in LENGTHS:
        while s+n<=len(v):
            p=v[s:s+n]
            x=t.enc(p,k,b)
            if t.old.legal(x):
                break
            s+=1
        else: raise ValueError('runo exhausted')
        assert x==t.independent(p,k,b) and r.read(x,k,b)==t.old.render(p)
        xs.append(x)
        starts.append(s)
        s+=n
    return starts,xs

def main():
    before=time.monotonic()
    report=[]
    for lang,v in texts():
        for k,b in product(t.keys,t.routes):
            first=next(i for i in range(len(v)-134) if t.old.legal(t.enc(v[i:i+135],k,b)))
            starts,xs=make(v,k,b)
            data=t.evaluate(xs,t.keys)
            assert max(LENGTHS)==135 and LENGTHS.index(135)==4
            assert next(a for a in data if (a['key'],a['kind'])==(k,b))['score']==135
            row=dict(lang=lang,key=k,kind=b,first=first,starts=starts,
                wrong_route=max(a['score'] for a in data if a['key']==k and a['kind']!=b),
                wrong_title=max(a['score'] for a in data if a['key']!=k and a['kind']==b),
                wrong_both=max(a['score'] for a in data if a['key']!=k and a['kind']!=b))
            for arm in ('N1','Title'):
                hits=[]
                for i in range(199):
                    packet,menu=t.null(arm,i,xs)
                    tie=any(t.pat.fullmatch(r.read(packet[4],w,f)) for w,f in product(menu,t.routes))
                    if i==0 or tie:
                        assert tie==(max(a['score'] for a in t.evaluate(packet,menu))==135)
                    if tie: hits.append(i)
                row[arm]=hits
            a,c=sorted([len(row['N1']),len(row['Title'])])
            row['pass']=a<=4 and c<=9
            report.append(row)
    result=dict(rows=report,seconds=time.monotonic()-before)
    for attr in ('wrong_route','wrong_title','wrong_both','first','pass','N1','Title'):
        v=[len(d[attr]) if attr in ('N1','Title') else d[attr] for d in report]
        print(attr,min(v),max(v),sum(v))
    print(result['seconds'])
    (t.out/'plants.json').write_text(json.dumps(result)+'\n')

if __name__=='__main__': main()

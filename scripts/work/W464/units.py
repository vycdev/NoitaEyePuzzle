"""All constant-width consecutive groups, with necessary first-atom projection."""
from collections import Counter
import json, random, time
from screen import readbook, BOOKS, OUT, eyes, same
from replay import pairs, independent

def atoms(rune,unit):
    s,cuts,ln=rune
    if unit=='letters': return s
    bounds=[i for i,c in enumerate(cuts) if c] if unit=='words' else list(ln)
    return [s[i:j] for i,j in zip(bounds,bounds[1:]+[len(s)])]

def projected(s,n,P):
    # For long high-diversity sequences use a sparse position list per atom.
    pos={}
    for i,c in enumerate(s):
        pos[c]=pos.get(c,0)|(1<<i)
    masks=list(pos.values())
    for d in range(1,len(s)//n+1):
        m=(1<<(len(s)-n*d+1))-1
        for a,b in P:
            if len(masks)<128:
                m &= sum(((p>>a*d)&(p>>b*d)) for p in masks)
            else:
                rem=m
                m=0
                while rem:
                    low=rem&-rem
                    i=low.bit_length()-1
                    rem-=low
                    if s[i+a*d]==s[i+b*d]: m|=low
            if not m: break
        while m:
            low=m&-m
            yield d,low.bit_length()-1
            m-=low

def direct_projection(s):
    # Hard-coded independent first-coordinate test from published slots.
    for d in range(1,len(s)//46+1):
        for i in range(len(s)-46*d+1):
            if (s[i]==s[i+42*d] and s[i+7*d]==s[i+28*d] and
                s[i+14*d]==s[i+31*d] and s[i+27*d]==s[i+36*d] and
                s[i+d]==s[i+5*d] and s[i+18*d]==s[i+22*d] and
                s[i+12*d]==s[i+25*d] and s[i+38*d]==s[i+45*d] and
                s[i+40*d]==s[i+43*d]):
                yield d,i

def check(s,i,d,e):
    y=[tuple(s[j:j+d]) for j in range(i,i+len(e)*d,d)]
    good=all(y[a]==y[b] for a,b in pairs(e))
    exact=good and len(set(y))==len(set(e))
    assert same(y,e)==exact
    return good,exact

def audit(e):
    rng=random.Random(464404)
    for n in range(3,10):
        for _ in range(50):
            s=[rng.randrange(3) for _ in range(rng.randrange(n,7*n))]
            t=[rng.randrange(3) for _ in range(n)]
            test=list(projected(s,n,pairs(t)))
            direct=[]
            for d in range(1,len(s)//n+1):
                for i in range(len(s)-n*d+1):
                    y=[tuple(s[j:j+d]) for j in range(i,i+n*d,d)]
                    valid=all(len({z[0] for z,c in zip(y,t) if c==a})==1 for a in set(t))
                    if valid: direct.append((d,i))
                    ok=all(len({z for z,c in zip(y,t) if c==a})==1 for a in set(t))
                    assert ok==((d,i) in test and check(s,i,d,t)[0])
            assert test==direct
    for form in ('letters','words','lines'):
        for d in (1,2,3,7):
            table={a:chr(0x400+j) for j,a in enumerate(sorted(set(e)))}
            seq=['x']*5
            for c in e:
                sym=table[c]
                if form!='letters': sym=sym*5 if form=='words' else sym*24
                seq.extend([sym]*d)
            if form=='letters': seq=''.join(seq)
            assert (d,5) in set(projected(seq,46,pairs(e)))
            assert check(seq,5,d,e)==(True,True)
            assert (d,5) in set(direct_projection(seq))

def main():
    start=time.monotonic()
    e=eyes()[0][0]
    audit(e)
    result={}
    for lang in BOOKS:
        runes=list(readbook(lang))
        for unit in ('letters','words','lines'):
            rows=[]
            for ri,r in enumerate(runes,1):
                s=atoms(r,unit)
                n=len(s)
                maxd=n//46
                row=dict(runo=ri,n=n,maxd=maxd,windows=(n+1)*maxd-23*maxd*(maxd+1),
                         projection=[],weak=[],exact=[])
                proj=list(projected(s,46,pairs(e)))
                for d,i in proj:
                    row['projection'].append([d,i])
                    good,exact=check(s,i,d,e)
                    if good: row['weak'].append([d,i])
                    if exact: row['exact'].append([d,i])
                rows.append(row)
            result[lang+'_'+unit]=rows
            print(lang,unit,sum(r['windows'] for r in rows),max(r['maxd'] for r in rows),
                  [sum(len(r[k]) for r in rows) for k in ('projection','weak','exact')],flush=True)
    mid=time.monotonic()
    for lang in BOOKS:
        for i,r in enumerate(independent(lang)):
            for unit in ('letters','words','lines'):
                s=atoms(r,unit)
                assert [list(t) for t in direct_projection(s)]==result[lang+'_'+unit][i]['projection']
    (OUT/'units.json').write_text(json.dumps(dict(menu=result,tests=350,plants=12,
        scan=mid-start,replay=time.monotonic()-mid),indent=1)+'\n')
if __name__=='__main__': main()

"""Classify all public count pairs at the 135-event horizon."""
from fractions import Fraction
import json
from time import perf_counter
from audit import out,lookup,labels,A

N=135


def ranks(label):
    ws=['MUISTIINPANOT','LUONNOSKIRJA']
    if label[1]=='S':
        ws.reverse()
    return [[ord(ch)-65 for ch in w] for w in ws]


def paths(label,target):
    # Reverse starts with the two terminal pages, sketch first.
    rev=label[0]=='R'
    sign=1 if label[2]=='+' else -1
    w=ranks(label)
    mod=[(sign*target[1-s]-w[s][0])%83 for s in (0,1)] if rev else None
    pending=[('',0,0)]
    accepted=[]
    while pending:
        path,x,y=pending.pop()
        t=x+y
        if t==len(target):
            accepted.append(path)
            continue
        for s,k in enumerate((x,y)):
            if rev and t<2 and s!=1-t:
                continue
            p=mod[s]-k if rev else k+1
            if (p+w[s][k%len(w[s])]-sign*target[t])%83==0:
                pending.append((path+str(s),x+1-s,y+s))
    return accepted,mod


def region(path,rev):
    # Forward notes iff ratio >= (x+1)/(y+1), reverse notes iff ratio > x/y.
    lo,hi=Fraction(0),None
    x=y=0
    for ch in path:
        a,b=(x,y) if rev else (x+1,y+1)
        if b:
            if ch=='0':
                lo=max(lo,Fraction(a,b))
            else:
                hi=min(hi,Fraction(a,b)) if hi is not None else Fraction(a,b)
        else:
            assert ch=='1'
        x+=ch=='0'
        y+=ch=='1'
    assert hi is not None and lo>0
    return lo,hi


def covers(bounds,rev,mod,a,b):
    if rev and [a%83,b%83]!=mod:
        return False
    r=Fraction(a,b)
    return any(l<r<=h if rev else l<=r<h for l,h in bounds)


def events(a,b):
    # Position of each event in the forward cycle by counting predecessors.
    p=[None]*(a+b)
    for i in range(1,a+1):
        p[i-1+(i*b-1)//a]=(0,i)
    for j in range(1,b+1):
        p[j-1+j*a//b]=(1,j)
    return p


def common(p,label,target,words):
    n=[0,0]
    for t,z in enumerate(target):
        j=t%len(p)
        s,page=p[-1-j if label[0]=='R' else j]
        d=page+words[s][n[s]%len(words[s])]
        if (d if label[2]=='+' else -d)%83!=z:
            return t
        n[s]+=1
    return len(target)


def run():
    start=perf_counter()
    ref=json.loads((out/'counts.json').read_text())
    targets={l:[A.index(x[0]) for x in lookup(l)] for l in ['FM+','RM+']}
    words={l:ranks(l) for l in labels}
    classes={}
    result={}
    for name,v in targets.items():
        result[name]={}
        for label in labels:
            routes,mod=paths(label,v[:N])
            rev=label[0]=='R'
            bounds=[region(route,rev) for route in routes]
            classes[name,label]=(bounds,rev,mod)
            if routes:
                print(name,label,mod,[(str(l),str(h)) for l,h in bounds])
                result[name][label]=dict(paths=routes,mod=mod,
                    intervals=[[str(l),str(h)] for l,h in bounds])
    matches={name:{l:[] for l in labels} for name in targets}
    last=(-1,None)
    for total in range(2,228):
        for a in range(1,total):
            b=total-a
            p=events(a,b)
            for name,v in targets.items():
                for label in labels:
                    prefix=common(p,label,v,words[label])
                    if total>=N:
                        assert (prefix>=N)==covers(*classes[name,label],a,b)
                    if prefix>=N:
                        matches[name][label].append([a,b])
                    if name==label=='FM+' and (a,b)!=(81,146):
                        last=max(last,(prefix,[a,b]))
    assert matches==ref['aliases']
    assert last==(ref['last_equal_length'],ref['last_pairs'][0])
    (out/'classes.json').write_text(json.dumps(result,indent=2)+'\n')
    print(last,perf_counter()-start)


if __name__=='__main__':
    run()

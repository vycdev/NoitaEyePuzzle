"""Controlled copy loads conditional on the observed N margins."""
from run import *


def insert(row,r,roles,d):
    start=r.randrange(24,len(row)-29)
    for attempt in range(1,10001):
        stock=Counter(row[24:])
        labels=[]
        for k in range(30-d):
            n=1+(k<d)
            x=r.choice(sorted(x for x,v in stock.items() if v>=n and x not in labels))
            labels.append(x)
            stock[x]-=n
        rest=list(stock.elements())
        r.shuffle(rest)
        copy=tuple(labels[k] for k in roles)
        z=start-24
        out=row[:24]+tuple(rest[:z])+copy+tuple(rest[z:])
        if all(a!=b for a,b in zip(out,out[1:])):
            assert Counter(row)==Counter(out) and row[:24]==out[:24]
            assert all((copy[i]==copy[j])==(roles[i]==roles[j])
                       for i,j in combinations(range(30),2))
            return out,start,attempt
    raise RuntimeError("leg packing")


def plant(rows,arm,k):
    packet=list(draw(rows,arm+"-fill",k))
    r=rng(arm,k)
    panels=list(range(9))
    r.shuffle(panels)
    d={"weak":1,"distinct":0}.get(arm,5)
    size=3 if arm=="triple" else 2
    count={"control":0,"single":1,"triple":1}.get(arm,4)
    copies=[]
    attempts=[]
    for group in range(count):
        roles=list(range(30-d))+list(range(d))
        while True:
            r.shuffle(roles)
            if all(a!=b for a,b in zip(roles,roles[1:])):
                break
        starts=[]
        for i in panels[group*size:(group+1)*size]:
            packet[i],s,n=insert(rows[i],r,roles,d)
            starts.append((i,s))
            attempts.append(n)
        copies.extend(combinations(sorted(starts),2))
    return packet,copies,max(attempts,default=0)


def call(scores,ref):
    p=sorted((1+sum(v for y,v in t.items() if int(y)>=s))/1000
             for s,t in zip(scores,ref))
    return p[0]<=.025 and p[1]<=.05


def main():
    start=time.monotonic()
    ref=json.loads((OUT/"structure.json").read_text())["results"]["N"]["tests"]
    rows=load_corpus()
    rep=Replay()
    result={}
    for arm in ["control","single","spread","triple","distinct","weak"]:
        data=[]
        for k in range(256):
            packet,copies,worst=plant(rows,arm,k)
            full,hits=rep.check(packet)
            found=0
            for (i,s),(j,t) in copies:
                def covers(h):
                    a,x,b,y,n=h
                    return a==i and b==j and s-x==t-y and x<=s<=x+n-30
                assert any(map(covers,full))
                if min(s,t)>=cuts(packet)[i,j]:
                    assert any(map(covers,hits))
                    found+=1
            row=[len(copies),found,worst]
            for offset,selected in [(0,hits),(4,[h for h in hits if screens(packet,h)[0]>=3])]:
                scores=score(selected)
                row.extend([*scores,int(call(scores,[t["distribution"] for t in ref[offset:offset+2]]))])
            data.append(row)
        cols=list(zip(*data))
        print(arm,sum(cols[0]),sum(cols[1]),max(cols[2]),*[sum(col) for col in cols[3:]])
        result[arm]=data
    rep.close()
    out=dict(columns="copies found max_attempts total deleted call repeat repeat_deleted repeat_call",
             seconds=time.monotonic()-start,data=result)
    (OUT/"power.json").write_text(json.dumps(out)+"\n")
    print(out["seconds"])


if __name__=="__main__":
    main()

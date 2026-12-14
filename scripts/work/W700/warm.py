"""Unlimited pre-body tape use. Independent cycle-power and plant checks."""
import random
import subprocess
from collections import Counter
from tape import (D,T,GEN,ALPHA,Rule,save,books,physical,from_csv,data,
                  check_deal,support,failure)


def initial(kind,offset,prefix):
    deck=list(D)
    if kind==2:
        i=deck.index(prefix[-1])
        deck[i],deck[0]=deck[0],deck[i]
    p=list(range(83))
    for a,b in T:
        if kind!=2 or b:
            p[a],p[b]=p[b],p[a]
    turns,phase=divmod(offset,82)
    while turns:
        if turns%2:
            deck=[deck[x] for x in p]
        p=[p[x] for x in p]
        turns//=2
    for a,b in T[:phase]:
        if kind!=2 or b:
            deck[a],deck[b]=deck[b],deck[a]
    if kind==1:
        i=deck.index(prefix[-1])
        deck[i],deck[0]=deck[0],deck[i]
    return deck


def encode(tag,prefix,z):
    kind,offset,dr,first,comp,f,reset=tag[:7]
    d=initial(kind,offset,prefix)
    line=list(prefix)
    origin=(offset-(dr<0))%82
    t=origin
    for r in z:
        glyph=d[r]
        line.append(glyph)
        if first:
            d[0],d[r]=d[r],d[0]
        for _ in range(83-r if comp else r):
            a,b=T[t]
            if not first or b:
                d[a],d[b]=d[b],d[a]
            t=(t+dr)%82
        if not first:
            u=d.index(glyph)
            d[0],d[u]=d[u],d[0]
        if reset:
            t=origin
    return line


def controls():
    rng=random.Random(700)
    prose=books()
    for i in range(60):
        f=rng.choice([1,3])
        kind=i%3
        period=(316 if kind<2 else 4484)*82
        off=[0,period-1,period-82,period-73,rng.randrange(period)][min(i//3,4)]
        tag=[kind,off,rng.choice([-1,1]),rng.randrange(2),rng.randrange(2),f,rng.randrange(2)]
        src=prose[i%2]
        alpha=list(ALPHA.values())[2*(i%2)+(i//2%2)]
        x=rng.randrange(len(src)-90)
        z=[alpha.index(c)+1 for c in src[x:x+90]]
        if i>=40:
            z=rng.sample(range(1,83),38)
        line=encode(tag,[50,66,5][:f],z)
        yield [*tag,len(line),*line],z


def inspect(tag,wires):
    kind,offset,dr,first,comp,f,reset,m=tag
    wire=wires[m]
    d=initial(kind,offset,wire[:f])
    rule=Rule(f,False,(offset-(dr<0))%82,dr,comp,reset,first)
    z=[r for r,_,_ in physical(rule,wire,deck=d)]
    assert encode(tag,wire[:f],z)==wire
    return z


def run():
    partial=check_deal()
    wires=from_csv()
    assert data()==wires
    assert initial(0,316*82-73,[])==partial
    assert initial(0,316*82-82,[])==list(range(83))
    expected=list(controls())
    rows=[[len(x),*x] for x in wires]+[[len(expected)]]+[x for x,_ in expected]
    inp=''.join(' '.join(map(str,row))+'\n' for row in rows)
    process=subprocess.Popen([GEN/'warm'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    process.stdin.write(inp)
    process.stdin.close()
    c=0
    survivors=[]
    report=[]
    for line in process.stdout:
        name,key,*rest=line.split()
        if name=='control':
            assert int(key)==c and list(map(int,rest))==expected[c][1]
            c+=1
        elif name=='controls':
            assert int(key)==c==len(expected)
            print('controls',c,flush=True)
        elif name=='pass':
            tag=list(map(int,key.split(',')))
            ranks=inspect(tag,wires)
            assert len(set(ranks))==int(rest[0])
            display={a:''.join(b[r-1] for r in ranks) for a,b in ALPHA.items() if max(ranks)<=len(b)}
            survivors.append([tag,len(set(ranks)),display])
            print('survivor',tag,display,flush=True)
        else:
            if name=='maxima':
                for j in range(3):
                    tag=list(map(int,rest[2*j+1].split(',')))
                    z=inspect(tag,wires)
                    f=tag[5]
                    assert [support(z,f),failure(z,f,27),failure(z,f,30)][j]==int(rest[2*j])
            report.append(line.strip())
    assert process.wait()==0 and len(report)==273 and report[-1].startswith('elapsed')
    save('warm.json',dict(controls=c,columns='kind,offset,dir,first,comp,f,reset,panel',
                          survivors=survivors,report=report))
    print(report[-1],'survivors',len(survivors))


if __name__=='__main__':
    run()

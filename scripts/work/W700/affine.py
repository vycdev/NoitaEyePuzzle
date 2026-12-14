"""Cross-check the affine count scan, including sampled synthetic packets."""
import random
import subprocess
from collections import Counter
from tape import (D,T,GEN,ALPHA,Rule,save,books,physical,from_csv,data,
                  check_deal,support,failure)


def simulate(tag, prefix, symbols, encrypt):
    a,b,step,t,first,f,h,reset=tag
    deck=list(D)
    if h:
        x=deck.index(prefix[-1])
        deck[0],deck[x]=deck[x],deck[0]
    out=[]
    k=t
    for v in symbols:
        r=v if encrypt else deck.index(v)
        assert r
        glyph=deck[r]
        out.append(glyph if encrypt else r)
        if first:
            deck[r],deck[0]=deck[0],deck[r]
        for _ in range(1+((r-1)*a+b)%82):
            i,j=T[k]
            if j or not first:
                deck[i],deck[j]=deck[j],deck[i]
            k=(k+step)%82
        if not first:
            z=deck.index(glyph)
            deck[z],deck[0]=deck[0],deck[z]
        if reset:
            k=t
    return out


def controls():
    rng=random.Random(700)
    prose=books()
    for i in range(48):
        f=rng.choice([1,3])
        tag=[rng.randrange(82),rng.randrange(82),rng.choice([-1,1]),rng.randrange(82),
             rng.randrange(2),f,rng.randrange(2),rng.randrange(2)]
        if i<8:
            tag[:2]=[0,81*(i%2)]
        src=prose[i%2]
        alpha=list(ALPHA.values())[2*(i%2)+(i//2%2)]
        off=rng.randrange(len(src)-90)
        z=[alpha.index(x)+1 for x in src[off:off+90]]
        if i>=32:
            z=rng.sample(range(1,83),38)
        prefix=[50,66,5][:f]
        line=prefix+simulate(tag,prefix,z,True)
        yield [*tag,len(line),*line],z


def run():
    check_deal()
    wires=from_csv()
    assert data()==wires
    expected=list(controls())
    rows=[[len(x),*x] for x in wires]+[[len(expected)]]+[x for x,_ in expected]
    inp=''.join(' '.join(map(str,row))+'\n' for row in rows)
    process=subprocess.Popen([GEN/'affine'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    process.stdin.write(inp)
    process.stdin.close()
    c,p=0,0
    survivors=[]
    report=[]
    original=Counter()

    def inspect(tag,m):
        f=tag[5]
        prefix=wires[m][:f]
        symbols=wires[m][f:]
        z=simulate(tag,prefix,symbols,False)
        assert simulate(tag,prefix,z,True)==symbols
        return z

    for line in process.stdout:
        name,key,*rest=line.split()
        if name=='control':
            assert int(key)==c and list(map(int,rest))==expected[c][1]
            c+=1
        elif name=='controls':
            assert int(key)==c==len(expected)
            print('controls',c,flush=True)
        elif name=='direct':
            a,b,step,t,first,f,h,reset=map(int,key.split(','))
            q=Rule(f,h,t,step,a==81,reset,first)
            ranks=[r for r,_,_ in physical(q,wires[0])]
            actual=[support(ranks,f) or 0,failure(ranks,f,27),failure(ranks,f,30)]
            assert actual==list(map(int,rest))
            original[str(f),actual[0]]+=1
            p+=1
        elif name in ('pass','literal'):
            tag=list(map(int,key.split(',')))
            ranks=[inspect(tag,m) for m in range(9)]
            display=[[m,a,''.join(b[r-1] for r in z)] for m,z in enumerate(ranks)
                     for a,b in ALPHA.items() if max(z)<=len(b)]
            survivors.append([name,tag,len(set(sum(ranks,[]))),display])
            print('survivor',tag,display,flush=True)
        else:
            if name=='maxima':
                for j in range(3):
                    tag=list(map(int,rest[2*j+1].split(',')))
                    z=inspect(tag,0)
                    assert [support(z,tag[5]),failure(z,tag[5],27),
                            failure(z,tag[5],30)][j]==int(rest[2*j])
            report.append(line.strip())
            if name=='counts':
                assert int(rest[0])==8821888
                print(line.strip())
    assert process.wait()==0 and p==5248 and report[-1].startswith('elapsed')
    save('affine.json',dict(controls=c,embedded=p,columns='a,b,dir,t,first,f,h,reset',
                            original=sorted([f,k,v] for (f,k),v in original.items()),
                            survivors=survivors,report=report))
    print(report[-1],'survivors',len(survivors))


if __name__=='__main__':
    run()

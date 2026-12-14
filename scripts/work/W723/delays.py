"""Generate and independently validate the delayed retry menu, then run A and B."""
import itertools
import random
import subprocess
import sys
from collections import Counter,defaultdict
from boundary import GEN,OUT,P,S,G,H,save


def menu(c):
    checks=defaultdict(Counter)
    def add(family,points):
        lengths=[c]*82
        cut=c
        for tick in range(82,0,-1):
            if tick in points:
                cut=tick
            lengths[tick-1]=cut
        checks[tuple(lengths)][family]+=1
    for m in range(3):
        for v in itertools.combinations(range(1,c),m):
            add(0,set(v))
    for k in range(1,83):
        for j in range(k):
            add(1,{i for i in range(1,c) if i%k==j})
    for start in range(1,c):
        for end in range(start,c):
            add(2,set(range(start,end+1)))
    for latency in range(c):
        charges=list(range(1+latency,c))+[c]*(83-c+latency)
        assert len(charges)==82
        checks[tuple(charges)][3]+=1
    return checks


def encoded(t,records):
    return f'{t} {t*pow(G,-H,P)%P}\n'+''.join(' '.join(map(str,[c,k,*v]))+'\n' for c,k,v in records)


def parse(line):
    c,k,n,*seq=map(int,line.split())
    assert len(seq)==n+seq[n]+1
    return c,k,seq[:n],seq[n+1:]


def prepare():
    from verify import bank,regenerate
    tiny=subprocess.run([GEN/'delays','tiny'],check=True,capture_output=True,text=True).stderr
    print(tiny)
    receipt={}
    records=[]
    cpp=subprocess.check_output([GEN/'delays','menu'],text=True).splitlines()
    for c in (82,83):
        table=menu(c)
        receipt[c]=dict(declared=[sum(v[i] for v in table.values()) for i in range(4)],
                        union=len(table),immediate=sorted(table).index(tuple(range(1,83))),
                        whole=sorted(table).index((c,)*82))
        for k,(v,tags) in enumerate(sorted(table.items())):
            line=list(map(int,cpp[len(records)].split()))
            assert line==[c,k]+[tags[i] for i in range(4)]+list(v)
            records.append((c,k,v))
    assert len(records)==len(cpp)
    print(receipt,flush=True)
    rng=random.Random(723)
    plants=[]
    for c in (82,83):
        choices=[v for v in records if v[0]==c]
        for j,(k,a) in enumerate(itertools.product([0,len(choices)//3,len(choices)//2,len(choices)-1],[74,82])):
            _,_,s=choices[k]
            while True:
                x=rng.randrange(1,P)
                v=bank(x,c,a,H,s)
                if v and any(op=='abort' for op,_,_ in v[2]):
                    break
            t,rows,trace=v
            d=trace[-1][-1]
            check,summary=regenerate(t,c,a,d,s)
            assert check==rows
            pkt=encoded(t,[(c,k,s)])
            hits=[]
            for mode in 'AB':
                line=subprocess.check_output([GEN/'delays',mode],input=pkt,text=True,stderr=subprocess.PIPE)
                hits.append(parse(line))
            assert hits[0]==hits[1] and d in hits[0][2+(a==82)]
            plants.append(dict(summary,menu_id=k,hits=len(hits[0][2+(a==82)])))
    save('schedules',dict(menu=receipt,plants=plants,tiny=tiny))
    (GEN/'tables.txt').write_text(encoded(S,records))


def run(mode):
    with (GEN/'tables.txt').open() as data,(GEN/(mode+'.txt')).open('w') as stream:
        subprocess.run([GEN/'delays',mode],stdin=data,stdout=stream,check=True)


if __name__=='__main__':
    if len(sys.argv)==1:
        prepare()
    else:
        run(sys.argv[1])

"""Different first-word sums for subsets of panels. Decisions only."""
import itertools as it
import random
import time
import subprocess
from collections import Counter
import model as m
import practice


def run(jobs,seconds):
    data="".join(" ".join(map(str,[k,*(x for row in pk for x in [len(row),*row])]))+"\n"
                 for k,pk in jobs)
    outputs=[]
    for i in range(2):
        lines=subprocess.check_output([m.BULK/"initial",str(i),str(seconds)],
                                      input=data,text=True).splitlines()
        assert len(lines)==len(jobs)
        records=[]
        for line in lines:
            *numbers,cpu=line.split()
            records.append([*map(int,numbers),float(cpu)])
        outputs.append(records)
    return list(zip(*outputs))


def literal_positions(rows):
    # Direct small oracle: enumerate candidate first delimiters on every row,
    # even if no two rows use the same one. Examine future common digits
    # only after the complete first choice.
    def options(row,p):
        for d in range(82):
            s,sep,tail=row[p:].partition(bytes([d]))
            if 1<=len(s)<=32:
                v=[(x-d)%82 for x in s]
                yield d,(len(row)-len(tail),sum(v)%82),set(v)
    def later(state,used):
        if all(len(row)==t for row,(t,h) in zip(rows,state)):
            return True
        edges=[(h,list(options(row,t))) for row,(t,h) in zip(rows,state)]
        for a in range(82):
            choices=[{(d-h*a)%82:(value,mask) for d,value,mask in row}
                     if t<len(r) else {k:((t,0),set()) for k in range(82)}
                     for (h,row),r,(t,s) in zip(edges,rows,state)]
            for k in set.intersection(*(set(tab) for tab in choices)):
                new=used.union(*(tab[k][1] for tab in choices))
                if len(new)<=36 and later([tab[k][0] for tab in choices],new):
                    return True
        return False

    best=10
    for group in it.product(*(options(row,0) for row in rows)):
        nd=len({b for b,edge,mask in group})
        if nd>=best or nd>3:
            continue
        union=set.union(*(mask for b,edge,mask in group))
        if len(union)<=36 and later([edge for b,edge,mask in group],union):
            best=nd
    return best


def examples():
    rng=random.Random(82813)
    jobs,expected=[],[]
    for j in range(30):
        pk=[]
        colors=rng.sample(range(82),1+j%3)
        for i in range(9):
            b=colors[i%len(colors)]
            v=rng.randint(1,81)
            letter=(v+b)%82
            word=[letter]*32
            if j%5==1 and i in (0,3):
                word[1]=rng.choice([x for x in range(82) if x not in (letter,b)])
            d=(13+41*sum(x-b for x in word)+int(i==3 and j%2==1))%82
            pk.append(bytes(word+[b]+[(d+3)%82]*32+[d]))
        best=literal_positions(pk)
        for q in (1,2,3):
            jobs.append((q,pk))
            expected.append(int(q>=best))
    # Exactly two or three different shifts, then the ordinary constant slope.
    for j,(frame,texts,code,digits,a,lang) in enumerate(practice.sample_packets()):
        q=2+(j//2)%2
        # The nonunit 41 can collapse distinct incoming sums to fewer shifts.
        pk=[]
        for i,text in enumerate(texts):
            key=digits[:]
            key[0]=(key[0]+a*(i%q))%82
            pk.append(m.encode(text,code,key,a))
        jobs.append((q,pk))
        expected.append(1)
    return jobs,expected


def controls():
    t0=time.process_time()
    jobs,expected=examples()
    records=run(jobs,55)
    stats=Counter()
    for i,((x,y),want) in enumerate(zip(records,expected)):
        if min(x[0],y[0])<0:
            stats["unknown"]+=1
        else:
            assert x[0]==y[0]==want,(i,x,y,want)
            stats["forced_"+str(want) if i<90 else "prose"]+=1
    return dict(counts=stats,cpu=[time.process_time()-t0,x[-1],y[-1]])


def main():
    c=controls()
    print(c,flush=True)
    pk=m.inputs()[1]
    result={}
    names=list(pk)
    budget=80.
    for k in (2,3):
        if not names or budget<1:
            break
        pairs=run([(k,pk[name][1]) for name in names],budget)
        for x,y in pairs:
            if min(x[0],y[0])>=0:
                assert x[0]==y[0]
                if not x[0]:
                    assert x[2:5]==y[2:5]
        result[k]=dict(zip(names,pairs))
        budget-=max(v[-1] for v in pairs[-1])
        print(k,Counter((x[0],y[0]) for x,y in pairs),budget,flush=True)
        names=[name for name,(x,y) in result[k].items() if x[0]==y[0]==0]
        m.save("initial.json",dict(controls=c,cases=result))


if __name__=="__main__":
    main()

"""When exactly does a space advance the digit and update the previous sum?"""
from collections import Counter
import itertools as it
import time
import subprocess
import model as m
import practice


def encoded(values,digits,law,a,n):
    h=w=run=0
    z=[]
    for x in values:
        j=w+int(x==0 and law&1)
        source=run if x==0 and law&2 else h
        z.append((x+digits[j%len(digits)]+a*source)%n)
        if not x:
            w+=1
            h,run=run,0
        else:
            run+=x
    return bytes(z)


def oracle(n,lens,cap,k,law,a):
    def texts(length):
        for v in it.product(range(cap+1),repeat=length):
            sizes=list(map(len,"".join("L" if x else " " for x in v).split(" ")))
            if sizes[-1]==0:
                sizes.pop()
            if all(1<=x<=k for x in sizes):
                yield v
    allowed=set()
    for pk in it.product(*(texts(length) for length in lens)):
        power=1+max(row.count(0) if law&1 else row[:-1].count(0) for row in pk)
        for base in it.permutations(range(1,n),cap):
            chart=(0,)+base
            for key in it.product(range(n),repeat=power):
                allowed.add(tuple(encoded([chart[x] for x in word],key,law,a,n) for word in pk))
    return allowed


def job(n,k,cap,law,a,pk):
    return " ".join(map(str,[n,k,cap,len(pk),law,a,*(x for row in pk for x in [len(row),*row])]))+"\n"


def invoke(jobs,limit):
    text="".join(jobs)
    answers=[]
    for i in range(2):
        result=subprocess.check_output([m.BULK/"timing",str(i),str(limit)],input=text,text=True)
        records=[]
        for line in result.splitlines():
            ok,branches,nodes,depth,cpu=line.split()
            records.append([int(ok),int(branches),int(nodes),int(depth)])
        assert len(records)==len(jobs)
        answers.append((records,float(cpu)))
    return list(zip(answers[0][0],answers[1][0])),[q[1] for q in answers]


def controls():
    t0=time.process_time()
    counts=Counter()
    for n,lens in ((3,(4,3)),(4,(3,3))):
        for law in range(4):
            jobs,expected=[],[]
            for cap,a in it.product(range(1,n),range(n)):
                ok=oracle(n,lens,cap,2,law,a)
                for pk in it.product(*(map(bytes,it.product(range(n),repeat=k)) for k in lens)):
                    jobs.append(job(n,2,cap,law,a,pk))
                    expected.append(pk in ok)
            records,times=invoke(jobs,10)
            for (p,q),value in zip(records,expected):
                assert p[0]==q[0]==value
                counts["tiny_yes" if value else "tiny_no"]+=1
            for i,t in enumerate(times):
                counts["tiny_cpu"+str(i)]+=t
    jobs=[]
    for frame,texts,code,digits,a,lang in practice.sample_packets():
        for law in range(4):
            rows=[encoded([code[x] for x in s],digits,law,a,82) for s in texts]
            jobs.append(job(82,32,len(code)-1,law,a,rows))
    # For D and DS the first marker can equal the opening letter, a
    # direct counterexample to treating every marker as an old-shift hit.
    for law in (1,2,3):
        a=1
        key=[6,9 if law==1 else 6,1]
        z=encoded([3,0,2,0],key,law,a,82)
        assert z[0]==z[1]
        jobs.append(job(82,1,2,law,a,[z]*9))
    records,times=invoke(jobs,55)
    for i,(x,y) in enumerate(records):
        assert x[0]!=0 and y[0]!=0
        counts["pass" if x[0]==y[0]==1 else "unknown"]+=1
    counts["python"]=time.process_time()-t0
    return dict(counts=counts,times=times)


def main():
    c=controls()
    print(c,flush=True)
    pk=m.inputs()[1]
    result={}
    times=[0.,0.]
    for law in range(4):
        args=[(name,a,job(82,32,36,law,a,rows)) for name,(_,rows) in pk.items() for a in range(82)]
        answers,cpu=invoke([z for _,_,z in args],max(.001,78-max(times)))
        times=[x+y for x,y in zip(times,cpu)]
        cells={name:[] for name in pk}
        for (name,a,_),(x,y) in zip(args,answers):
            if min(x[0],y[0])>=0:
                assert x[0]==y[0]
            if law==0:
                assert x[0]==y[0]==0
            cells[name].append(x+y)
        result[law]=cells
        print(law,Counter((x[0],y[0]) for x,y in answers),cpu,flush=True)
        m.save("timing.json",dict(controls=c,times=times,cases=result))


if __name__=="__main__":
    main()

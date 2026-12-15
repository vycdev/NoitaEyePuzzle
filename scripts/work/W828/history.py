"""Full history grouping, exact forward control and comparison."""
import itertools as it
import time
from collections import Counter
import subprocess
import model as m
import practice


def rows_to_text(n, longest, cap, rows):
    return " ".join(map(str,[n,longest,cap,len(rows),
        *(v for row in rows for v in [len(row),*row])]))+"\n"


def invoke(jobs, limit, drop=False):
    body = "".join(jobs)
    pair = []
    for mode in range(2):
        lines = subprocess.check_output([m.BULK/"history",str(mode+2*drop),str(limit)],
                                        input=body,text=True).splitlines()
        assert len(lines)==len(jobs)
        records = []
        for line in lines:
            ok,branches,nodes,maxdepth,cpu=line.split()
            records.append([int(ok),int(branches),int(nodes),int(maxdepth),float(cpu)])
        pair.append(records)
    return list(zip(*pair))


def direct(n, lens, limit, cap):
    def texts(length):
        for v in it.product(range(cap+1),repeat=length):
            sizes = list(map(len,"".join("L" if x else " " for x in v).split(" ")))
            if sizes[-1]==0:
                sizes.pop()
            if all(1<=x<=limit for x in sizes):
                yield v

    found=set()
    for words in it.product(*(texts(k) for k in lens)):
        # Histories are plaintext prefixes ending just after a space.
        histories=set()
        prefixes=[]
        for row in words:
            p=0
            refs=[]
            for j,x in enumerate(row):
                refs.append(row[:p])
                histories.add(row[:p])
                if x==0:
                    p=j+1
            prefixes.append(refs)
        for letter in it.permutations(range(1,n),cap):
            chart=(0,)+letter
            for values in it.product(range(n),repeat=len(histories)):
                function=dict(zip(histories,values))
                pk=tuple(bytes((chart[x]+function[prev])%n for x,prev in zip(row,refs))
                         for row,refs in zip(words,prefixes))
                found.add(pk)
    return found


def controls():
    t0=time.process_time()
    counts=Counter()
    jobs=[]
    truth=[]
    for n,lens in [(2,(4,4,3)),(3,(4,4)),(4,(3,3))]:
        for cap in range(1,n):
            longest=2
            possible=direct(n,lens,longest,cap)
            for packet in it.product(*(map(bytes,it.product(range(n),repeat=k)) for k in lens)):
                jobs.append(rows_to_text(n,longest,cap,packet))
                truth.append(packet in possible)
    for (a,b),yes in zip(invoke(jobs,30),truth):
        assert a[0]==b[0]==yes
        counts["tiny_yes" if yes else "tiny_no"]+=1
    counts["tiny_cpu"]=[a[-1],b[-1]]
    jobs=[]
    for frame,texts,code,digits,factor,lang in practice.sample_packets():
        # Force legal endpoints after 32 equal letters. The shift depends
        # on the full preceding history. Include equal prefixes, independent
        # splits and a return to the same word after different earlier words.
        rows=[]
        for i in range(9):
            chosen=[1+i//3, 5+i, 4, 17+i]
            history=0
            row=[]
            for x in chosen:
                b=(factor*history+digits[1])%82
                row.extend([(x+b)%82]*32+[b])
                history=(11*history+32*x)%82
            rows.append(bytes(row))
        jobs.append(rows_to_text(82,32,36,rows))
        pk=[m.encode(t,code,digits,factor) for t in texts]
        jobs.append(rows_to_text(82,32,len(code)-1,pk))
    for j,(a,b) in enumerate(invoke(jobs,60)):
        key="prose" if j%2 else "forced"
        assert a[0]!=0 and b[0]!=0
        counts[key+"_pass" if a[0]==b[0]==1 else key+"_unknown"]+=1
    counts["packet_cpu"]=[a[-1],b[-1]]
    counts["python"]=time.process_time()-t0
    return counts


def main():
    c=controls()
    print(c,flush=True)
    pk=m.inputs()[1]
    result={}
    remaining=[175.,175.]
    names=list(pk)
    for cap in (36,29,26):
        if not names or min(remaining)<1:
            break
        jobs=[rows_to_text(82,32,cap,pk[name][1]) for name in names]
        records=dict(zip(names,invoke(jobs,min(remaining))))
        result[cap]=records
        for r in range(2):
            remaining[r]-=records[names[-1]][r][-1]
        for name,(a,b) in records.items():
            if min(a[0],b[0])>=0:
                assert a[0]==b[0],name
        print(cap,Counter((a[0],b[0]) for a,b in records.values()),remaining,flush=True)
        names=[name for name,(a,b) in records.items() if not a[0]==b[0]==0]
        m.save("history.json",dict(controls=c,remaining=remaining,cases=result))


if __name__=="__main__":
    main()

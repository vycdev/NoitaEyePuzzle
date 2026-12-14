"""Follow-up 4. Generate traces and controls. Compare two native searches."""
from collections import Counter
import json
import random
import subprocess
import time
import sys
import numpy as np
import frames as F

LAST=6889
GAP=6806


def deck(s):
    if s==83:
        s=82
    bank,stop=F.T.shuffle(s)
    alt,check=F.K.deal(s)
    assert bank==alt and stop==check and bank[74:]==F.K.C0
    return bank


def read_by_position(bank,rule,wire):
    kind,frame=rule
    start=F.T.start_of(*rule)
    prev=bank[0] if start==1 else 5
    output=[]
    if kind=="SD":
        for glyph in wire[start:]:
            assert glyph!=prev
            output.append(bank.index(glyph) - int(bank.index(prev)<bank.index(glyph)))
            prev=glyph
    else:
        pos=[bank.index(x) for x in range(83)]
        z=pos[prev]
        pos=[0 if x==z else z if x==0 else x for x in pos]
        for glyph in wire[start:]:
            r=pos[glyph]
            assert r>0
            output.append(r-1)
            rot=r if frame.endswith("U1") else 0
            pos=[0 if x==r else 1+((x or r)-1-rot)%82 for x in pos]
    return bytes(output)


def all_traces():
    wires=F.eyes()
    packets={}
    banks=set()
    rejected=[]
    for s in range(9,84):
        bank=deck(s)
        banks.add(tuple(bank))
        for rule in F.T.YRULES:
            start=F.T.start_of(*rule)
            y,faults=F.T.y_streams(bank,wires,rule)
            if any(t is not None for t in faults):
                rejected.append([s,rule[1],faults])
                continue
            rows=tuple(map(bytes,y))
            for wire,row in zip(wires,rows):
                assert row==read_by_position(bank,rule,wire)
                assert F.forward(bank,rule,wire[:start],row)==wire
            packets.setdefault(rows,[]).append([s,rule[1]])
    work=[]
    aliases=[]
    for rows,group in packets.items():
        low=group[0][0]
        top=group[-1][0]+GAP
        # All gaps from each origin are contiguous. Adjacent intervals overlap.
        assert all(low<=s<=low+GAP for s,_ in group)
        work.append((low,top,rows))
        aliases.append([low,top,group])
    return work,dict(decks=len(banks),groups=aliases,top_reads=rejected)


def mask(start,stride,typ):
    # Plain Python row construction with the optional singleton call.
    state=pow(16807,start,F.K.P)*F.K.S0%F.K.P
    out=[]
    prev=list(range(82))
    for j in range(136):
        q=list(range(82))
        for i in range(81,81-stride,-1):
            state,b=F.K.draw_round(state,i+1)
            q[i],q[b]=q[b],q[i]
        if typ>=2:
            q=[q[x] for x in prev]
            prev=q
        if typ%2:
            q=np.argsort(q).tolist()
        out.append(q)
    return out


def controls(free):
    rng=random.Random(753)
    sources=[F.K.normalize_text(b.read_text(),F.K.ALPHA[i]) for i,b in enumerate(F.BOOKS)]
    tests=[]
    args=[]
    expect=[]
    for lang in (0,1):
        for stride in (81,82):
            for typ in range(4):
                for law in range(3):
                    for endpoint in (0,GAP):
                        s=9 if not endpoint else 83
                        f=mask(s+endpoint,stride,typ)
                        keyword=rng.choice(F.K.KEYWORDS)
                        a=F.K.ALPHA[lang]
                        codes=dict(zip(a,rng.sample(range(82),len(a))))
                        source=sources[lang]
                        rows=[]
                        for i in range(9):
                            t=source.index(" ",rng.randrange(len(source)-160))+1
                            text=source[t:t+rng.randint(80,135)]
                            if i==0:
                                text=text[:text.rindex(" ")+1]
                            assert max(map(len,text.split()))<=32
                            if free:
                                text="  "+("Z"*34+"  "+text[:85] if i==0 else text[:124])+"   "
                            w=j=0
                            y=[]
                            for u,ch in enumerate(text):
                                z=(codes[ch]+ord(keyword[w%len(keyword)]))%82
                                y.append(f[(u,u-w,j)[law]][z])
                                j=0 if ch==" " else j+1
                                w+=ch==" "
                            rows.append(bytes(y))
                        args.append((len(tests),s+endpoint,stride,typ,law))
                        tests.append((0,0,rows))
                        expect.append(2 if free else 3)
    # Construct rows that cannot share any initial delimiter within 32,
    # for all 3 clocks at the first word. Also exercise both later filters.
    for typ in range(4):
        for law in range(3):
            start=rng.randint(9,LAST)
            stride=rng.choice([81,82])
            f=mask(start,stride,typ)
            def add(rows,out):
                args.append((len(tests),start,stride,typ,law))
                tests.append((0,0,rows))
                expect.append(out)
            if free:
                # The nine disjoint groups have 40 forced letters even
                # with a leading separator in one group. Test one exact
                # count below this boundary using a 36-letter packet.
                for length in (4,5):
                    add([bytes(f[t][v*length+t] for t in range(length)) for v in range(9)],
                        2 if length==4 else 0)
                continue
            # A constant row longer than 32 is impossible.
            add([bytes(f[t][v] for t in range(33)) for v in range(9)],0)
            # Even after removing any one group the others need 40 letters.
            add([bytes(f[t][v*5+t] for t in range(5)) for v in range(9)],1)
            # Each ordinal forces 36 letters. Distinct second alphabet
            # with no common translation. First hit at 32 forced by length
            # and the absence of other common delimiters in 33 events.
            # Repeated use of the same four letters avoids a longer menu.
            rows=[]
            for i in range(9):
                first=[4*i+j for j in range(4)]
                second=[4*i+j+int(i==8) for j in range(4)]
                row=[]
                for w0,word in enumerate((first,second)):
                    for j0,z in enumerate(word*8+[81]):
                        c=(len(row),len(row)-w0,j0)[law]
                        row.append(f[c][z])
                rows.append(bytes(row))
            add(rows,2)
    if free:
        # Exact reference on short packets, including correlations among
        # phases and packets that need different alphabets at different words.
        for rep in range(90):
            start=rng.randint(9,LAST)
            stride=81+rep%2
            typ=rep%4
            law=rep%3
            f=mask(start,stride,typ)
            v=[bytes(rng.choices(range(82),k=rng.randrange(7,15))) for i in range(9)]
            if rep%3==0:
                v=[bytes([f[0][31]])+r for r in v]
            add(v,reference(v,f,law))
    return tests,args,expect


def reference(rows,f,law):
    inv=[{y:x for x,y in enumerate(row)} for row in f]
    def feasible(at,w,prior,fixed):
        if all(j==len(row) for j,row in zip(at,rows)):
            return True
        events=[[inv[(u,u-w,u-p)[law]][row[u]] for u in range(p,len(row))]
                for p,row in zip(at,rows)]
        for space in range(82):
            new=set(prior)
            after=[]
            for pos,segment in zip(at,events):
                hit=segment.index(space) if space in segment else len(segment)
                new.update((x-space)%82 for x in segment[:hit])
                after.append(pos+min(len(segment),hit+1))
            if len(new)<=36 and feasible(after,w+1,new if fixed else set(),fixed):
                return True
        return False
    if not feasible([0]*9,0,set(),False):
        return 0
    return 1+int(feasible([0]*9,0,set(),True))


def audit_masks(audit,jobs):
    from functools import lru_cache

    @lru_cache(maxsize=256)
    def code(start,stride,typ):
        h=0
        for perm in mask(start,stride,typ):
            for x in np.argsort(perm):
                h=(h*257+int(x))%(2**64)
        return h

    assert audit==[code(s,stride,typ) for _,s,stride,typ,_ in jobs]


def block(jobs):
    data=[str(len(jobs))]
    for lo,hi,rows in jobs:
        data.append(f"{lo} {hi}")
        for row in rows:
            data.append(" ".join(map(str,[len(row),*row])))
    return "\n".join(data)+"\n"


def parse(path):
    d=dict(cases=[],summary=[],cap=None,audit=[])
    for line in path.read_text().splitlines():
        tag,*values=line.split()
        if tag=="mask":
            d["audit"].append(int(values[0]))
        elif tag=="case":
            d["cases"].append(list(map(int,values)))
        elif tag=="summary":
            total,caps,*cells=map(int,values)
            d["summary"].append(dict(total=total,caps=caps,pass_counts=cells[:3],
                                     nodes=cells[3:6],dead_depth={j:k for j,k in enumerate(cells[6:]) if k}))
        elif tag=="cpu":
            d["cpu"]=float(values[0])
        elif tag=="cap":
            d["cap"]=int(values[0])
    assert len(d["summary"])==25
    return d


def native(jobs,free,plans=None):
    data=block(jobs)
    if plans:
        data+="".join(" ".join(map(str,p))+"\n" for p in plans)
    logs=[F.BULK/f"gaps_{free}_{bool(plans)}_{i}.log" for i in range(2)]
    procs=[]
    for i,log in enumerate(logs):
        inp=F.BULK/f"gaps_{free}_{bool(plans)}.in"
        if i==0:
            inp.write_text(data)
        with log.open("w") as dst,inp.open() as src:
            procs.append(subprocess.Popen([F.BULK/"gaps",str(i),str(int(bool(plans))),*(["free"] if free else [])],
                                          stdin=src,stdout=dst))
    assert all(proc.wait()==0 for proc in procs)
    left,right=map(parse,logs)
    if plans:
        for report in (left,right):
            audit_masks(report["audit"],plans)
    assert left["cap"] is right["cap"] is None
    assert left["cases"]==right["cases"]
    for l,r in zip(left["summary"],right["summary"]):
        assert l["caps"]==0 and l["total"]==r["total"]
        for key in ("caps","pass_counts","dead_depth"):
            assert l[key]==r[key]
        if not plans and l["pass_counts"][0]==0:
            assert l["nodes"]==r["nodes"]
        l["nodesB"]=r["nodes"]
    left["cpuB"]=right["cpu"]
    return left


if __name__=="__main__":
    start=time.process_time()
    free="free" in sys.argv
    tiny,args,expect=controls(free)
    test=native(tiny,free,args)
    assert [r[-1] for r in test["cases"]]==expect
    print(Counter(expect),test["cpu"],test["cpuB"],flush=True)
    jobs,audit=all_traces()
    expected=sum(hi-lo+1 for lo,hi,rows in jobs)*24+len(jobs)
    print("traces",len(jobs),"tests",expected,flush=True)
    # Match the entire 36-packet primary menu at the no-gap settings.
    primary=json.loads((F.OUT/"decision.json").read_bytes())["packets"]
    for s,tag in [(9,"s9"),(82,"s82"),(83,"single")]:
        for typ in range(2):
            inv=np.argsort(mask(s,81,typ),axis=1)
            for _,r in F.T.YRULES:
                idx,= [i for i,(_,_,group) in enumerate(audit["groups"]) if [s,r] in group]
                _,_,rows=jobs[idx]
                zs=[bytes(int(inv[t,x]) for t,x in enumerate(row)) for row in rows]
                assert F.digest(b"|".join(zs))==primary[tag+"/"+r+"/"+"WI"[typ]]
    check=native(jobs,free)
    assert sum(o["total"] for o in check["summary"])==expected
    print("cases",len(check["cases"]),check["cpu"],check["cpuB"])
    F.save("free.json" if free else "gaps.json",dict(audit=audit,tiny_counts=Counter(expect),test_cpu=[test["cpu"],test["cpuB"]],
                            raw_cells=450*(6807*24+1),count=expected,
                            result=check,python_cpu=time.process_time()-start))

"""Follow-up 8a. Direct encodings on tiny instances and staggered prose."""
import itertools as it
import json
import random
import subprocess
import time
from collections import Counter
import frames as F


def direct(n,a,lens,law):
    # Enumerate arbitrary shared digits, local edits, letter supports and
    # nonempty words up to two letters. Zero is the space.
    depth=max((h+1)//2 for h in lens)+1
    allowed=set()
    for alphabet in it.combinations(range(1,n),a):
        def texts(h):
            for row in it.product([0,*alphabet],repeat=h):
                shapes="".join("x" if j else " " for j in row)
                if shapes.startswith(" ") or "  " in shapes or "xxx" in shapes:
                    continue
                yield [(v,row[:t].count(0)) for t,v in enumerate(row)]
        pairs=[list(texts(h)) for h in lens]
        for digits in it.product(range(n),repeat=depth):
            variants={digits}
            for w in range(depth):
                if law&1:
                    variants.add(digits[:w]+digits[w+1:])
                for b in range(n):
                    if law&2:
                        variants.add(digits[:w]+(b,)+digits[w:])
                    if law&4:
                        variants.add(digits[:w]+(b,)+digits[w+1:])
            choices=[{bytes((v+d[w])%n for v,w in text) for text in seqs for d in variants}
                     for seqs in pairs]
            allowed.update(it.product(*choices))
    for packet in it.product(*(map(bytes,it.product(range(n),repeat=h)) for h in lens)):
        yield (n,2,a,law,packet),int(packet in allowed)


def controls():
    for law in (0,1,2,4,7):
        yield from direct(3,1,[4,4],law)
        yield from direct(4,2,[3,2],law)
    rng=random.Random(753)
    for i,book in enumerate(F.BOOKS):
        a=F.K.ALPHA[i]
        source=F.K.normalize_text(book.read_text(),a)
        for law in (1,2,4,7):
            x=dict(zip(a,rng.sample(range(82),len(a))))
            b=rng.sample(range(82),75)
            packet=[]
            for j in range(9):
                pos=source.index(" ",rng.randrange(len(source)-160))+1
                text=source[pos:pos+rng.randint(95,134)]
                assert max(map(len,text.split()))<=32
                change=rng.randint(2,min(text.count(" ")-1,7))
                kind=law if law!=7 else (1,2,4)[j%3]
                digits=b[:]
                if kind==1:
                    del digits[change]
                elif kind==2:
                    digits.insert(change,b[-1])
                else:
                    digits[change]=b[-1]
                row=bytes((x[ch]+digits[text[:t].count(" ")])%82 for t,ch in enumerate(text))
                packet.append(row)
            yield (82,32,len(a)-1,law,packet),1


def pair():
    return [subprocess.Popen([F.BULK/"slip",str(i)],text=True,stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE) for i in range(2)]


def close(workers):
    for proc in workers:
        proc.stdin.close()
        assert proc.wait()==0


def check(workers,job):
    n,k,a,law,packet=job
    msg=" ".join(map(str,[n,len(packet),k,a,law]+[v for r in packet for v in (len(r),*r)]))+"\n"
    for proc in workers:
        proc.stdin.write(msg)
        proc.stdin.flush()
    rec=[]
    for proc in workers:
        *vals,clock=proc.stdout.readline().split()
        rec.append([*map(int,vals),float(clock)])
    x,y=[r[0] for r in rec]
    if min(x,y)>=0:
        assert x==y,(job,x,y)
    return min(x,y),rec


if __name__=="__main__":
    start=time.process_time()
    workers=pair()
    tests=Counter()
    for job,expect in controls():
        status,details=check(workers,job)
        if job[0]==82:
            print("plant",job[2:4],status,details,flush=True)
        assert status==expect,(job,expect,status,details)
        tests["plant" if job[0]==82 else "tiny_"+str(expect)]+=1
    ct=[d[-1] for d in details]
    print(tests,ct,flush=True)
    close(workers)
    workers=pair()
    old={(r[0],r[1]):r[2] for r in json.loads((F.OUT/"edits.json").read_text())["records"]}
    wires=F.eyes()
    packets={frame[0]:F.unmask(frame,wires) for frame in F.frames(max(map(len,wires))-1)}
    log={name:{} for name in packets}
    for law in (7,1,2,4):
        for name,rows in packets.items():
            if old[name,law]==0:
                log[name][law]=[0,"grammar"]
            elif law!=7 and log[name][7][0]==0:
                log[name][law]=[0,"union"]
            else:
                status,details=check(workers,(82,32,36,law,rows))
                print(name,law,status,details,flush=True)
                log[name][law]=[status,details]
            F.save("slip.json",dict(tests=tests,control_cpu=ct,log=log,python_cpu=time.process_time()-start))
            if max(d[-1] for d in details)+time.process_time()-start>1440:
                raise TimeoutError("remaining cells UNKNOWN")
    close(workers)

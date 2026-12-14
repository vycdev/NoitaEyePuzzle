"""Follow-up 3. Forward controls and two separate traversals."""
from collections import Counter
import itertools as it
import random
import subprocess
import time
import frames as F


def small():
    # Forward enumeration of every plaintext and every injection on lengths
    # 3 and 2, using symbol 0 as the letter and other symbols as terminals.
    for n,a,q in [(3,1,2),(4,2,2)]:
        k = 2
        letters = list(range(a))
        separators = list(range(a,a+q))
        def texts(h):
            for text in it.product(letters+separators,repeat=h):
                if text[0]>=a or all(ch<a for ch in text) and h>k:
                    continue
                if any(x>=a and y>=a for x,y in zip(text,text[1:])):
                    continue
                yield [(int(any(x>=a for x in text[:j])),ch) for j,ch in enumerate(text)]
        both = list(it.product(texts(3),texts(2)))
        def emit(out,chart0,chart1):
            charts = [chart0,chart1]
            for t1,t2 in both:
                out.add(tuple(bytes(charts[w][i] for w,i in row) for row in (t1,t2)))
        fresh, shared = set(),set()
        for chart in it.permutations(range(n),a+q):
            for other in it.permutations(range(n),a+q):
                emit(fresh,chart,other)
            for shift in range(n):
                emit(shared,chart,[(v+shift)%n for v in chart])
        # n=a+q here. Any smaller set of terminals extends into the
        # remaining unused ranks with no effect on a used letter.
        for pair in it.product(map(bytes,it.product(range(n),repeat=3)),
                               map(bytes,it.product(range(n),repeat=2))):
            for common,legal in enumerate((fresh,shared)):
                yield (pair,n,a,q,k,common),int(pair in legal)


def plants():
    rng = random.Random(753)
    for i, path in enumerate(F.BOOKS):
        source=F.K.normalize_text(path.read_text(),F.K.ALPHA[i])
        for q in (2,3,4):
            letters=F.K.ALPHA[i][:-1]
            ranks=rng.sample(range(82),len(letters)+q)
            b=rng.sample(range(82),70)
            packet=[]
            for j in range(9):
                t=source.index(" ",rng.randrange(len(source)-150))+1
                passage=source[t:t+rng.randint(80,125)]
                assert max(map(len,passage.split()))<=32
                word=0
                row=[]
                for ch in passage:
                    index=letters.index(ch) if ch!=" " else len(letters)+(word+j)%q
                    row.append((ranks[index]+b[word])%82)
                    word+=ch==" "
                packet.append(bytes(row))
            for common in (0,1):
                yield (packet,82,len(letters),q,32,common),1


def line(job):
    packet,n,a,q,k,fixed=job
    return " ".join(map(str,[n,len(packet),a,q,k,fixed]+
                        [v for row in packet for v in (len(row),*row)]))+"\n"


def open_pair():
    return [subprocess.Popen([F.BULK/"separators",str(i)],text=True,
                             stdin=subprocess.PIPE,stdout=subprocess.PIPE) for i in range(2)]


def check(pair,job):
    for proc in pair:
        proc.stdin.write(line(job))
        proc.stdin.flush()
    results=[]
    for proc in pair:
        reply=proc.stdout.readline().split()
        if not reply:
            raise TimeoutError("uncompleted cells UNKNOWN")
        results.append([*map(int,reply[:-1]),float(reply[-1])])
    x,y=[r[0] for r in results]
    if -1 in (x,y):
        return -1,results
    assert x==y,(job,x,y)
    return x,results


def close(pair):
    for child in pair:
        child.stdin.close()
        assert child.wait()==0


def main():
    start=time.process_time()
    pair=open_pair()
    checks=Counter()
    for i,(job,ans) in enumerate(it.chain(small(),plants())):
        obs,records=check(pair,job)
        assert obs==ans,(job,obs,ans,records)
        checks["plants" if job[1]==82 else "tiny_"+str(ans)]+=1
        if job[1]==82:
            print("plant",job[2:],records,flush=True)
    ct=[r[-1] for r in records]
    print(checks,ct,flush=True)
    close(pair)
    pair=open_pair()
    wires=F.eyes()
    packets={frame[0]:F.unmask(frame,wires) for frame in F.frames(max(map(len,wires))-1)}
    log={name:{} for name in packets}
    solved=set()
    for q in (2,3,4):
        for common in (0,1):
            tally=Counter()
            for name,rows in packets.items():
                key=f"{q}/"+("shared" if common else "fresh")
                if (name,common) in solved:
                    result,detail=1,"inclusion"
                elif common and log[name][f"{q}/fresh"][0]==0:
                    result,detail=0,"fresh impossible"
                else:
                    result,detail=check(pair,(rows,82,36,q,32,common))
                    if result==1:
                        solved.add((name,common))
                log[name][key]=[result,detail]
                tally[result]+=1
                print(name,key,result,detail,flush=True)
                F.save("separators.json",dict(tests=checks,control_cpu=ct,log=log,
                                                  python_cpu=time.process_time()-start))
            print("total",key,tally,flush=True)
    close(pair)


if __name__=="__main__":
    main()

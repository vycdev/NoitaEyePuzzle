"""Follow-up 8b. Enumerate alignments independently of the flag-based search."""
import itertools as it
import time
import random
from collections import Counter
import frames as F
import slip as S


def direct(n,a,lens):
    # At most ceil(L/2) actual words. Remove at most one common digit,
    # then insert one independent digit at any position in the local list.
    d=max((h+1)//2 for h in lens)+1
    legal=set()
    for alphabet in it.combinations(range(1,n),a):
        def texts(h):
            for row in it.product([0,*alphabet],repeat=h):
                shapes="".join("x" if j else " " for j in row)
                if shapes.startswith(" ") or "  " in shapes or "xxx" in shapes:
                    continue
                yield [(v,row[:t].count(0)) for t,v in enumerate(row)]
        plain=[list(texts(h)) for h in lens]
        for digits in it.product(range(n),repeat=d):
            deletions=[digits]+[digits[:j]+digits[j+1:] for j in range(d)]
            variants=set(deletions)
            for x in deletions:
                for j in range(d):
                    for y in range(n):
                        variants.add(x[:j]+(y,)+x[j:])
            choices=[{bytes((v+h[w])%n for v,w in text) for text in seqs for h in variants}
                     for seqs in plain]
            legal.update(it.product(*choices))
    for rows in it.product(*(map(bytes,it.product(range(n),repeat=h)) for h in lens)):
        yield (n,2,a,8,rows),int(rows in legal)


def plants(supplied=False):
    rng=random.Random(753)
    for i,book in list(enumerate(F.BOOKS))*2:
        a=F.K.ALPHA[i]
        text=F.K.normalize_text(book.read_text(),a)
        for reverse in [False,True]:
            ranks=dict(zip(a,rng.sample(range(82),len(a))))
            stream=rng.sample(range(82),72)
            rows=[]
            for j in range(9):
                t=text.index(" ",rng.randrange(len(text)-165))+1
                excerpt=text[t:t+rng.randint(100,134)]
                assert max(map(len,excerpt.split()))<=32
                early=rng.randint(1,3)
                after=rng.randint(5,min(9,excerpt.count(" ")-1))
                digits=stream[:]
                del digits[early if not reverse else after]
                digits.insert(after if not reverse else early,stream[-1])
                rows.append(bytes((ranks[x]+digits[excerpt[:u].count(" ")])%82 for u,x in enumerate(excerpt)))
                if supplied:
                    # Independent decoding by finding the next actual marker.
                    lookup={v:x for x,v in ranks.items()}
                    chars=[]
                    rest=rows[-1]
                    for digit in digits:
                        if not rest:
                            break
                        part,hit,rest=rest.partition(bytes([(ranks[" "]+digit)%82]))
                        assert 1<=len(part)<=32
                        chars.extend(lookup[(value-digit)%82] for value in part)
                        if hit:
                            chars.append(" ")
                    assert not rest and "".join(chars)==excerpt
            if supplied:
                yield rows,len(a)-1,[(v+ranks[" "])%82 for v in stream]
            else:
                yield (82,32,len(a)-1,8,rows),1


if __name__=="__main__":
    start=time.process_time()
    workers=S.pair()
    checks=Counter()
    for job,expect in it.chain(direct(3,1,[4,4]),direct(4,2,[3,2]),plants()):
        ok,details=S.check(workers,job)
        if job[0]==82:
            print("plant",ok,details,flush=True)
        if ok<0 and job[0]==82:
            checks["plant_caps"]+=1
        else:
            assert ok==expect
            checks["plants" if job[0]==82 else "tiny_"+str(expect)]+=1
    S.close(workers)
    ct=[d[-1] for d in details]
    print(checks,ct,flush=True)
    workers=S.pair()
    results={}
    wires=F.eyes()
    for frame in F.frames(max(map(len,wires))-1):
        packet=F.unmask(frame,wires)
        ok,details=S.check(workers,(82,32,36,8,packet))
        results[frame[0]]=[ok,details]
        print(frame[0],ok,details,flush=True)
        F.save("rejoin.json",dict(tests=checks,control_cpu=ct,log=results,python_cpu=time.process_time()-start))
        if max(x[-1] for x in details)+time.process_time()-start>1440:
            break
    S.close(workers)

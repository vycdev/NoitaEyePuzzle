"""Upper bounds from releasing a panel after a word separates it."""
import itertools as it
import time
from collections import Counter
import history
import model as m


def tiny(n,k,cap,drop):
    # Enumerate one letter set at a time, apply a common shift character
    # by character, and park completed words by their *decoded* values.
    def check(group,letters):
        if not group or (drop and len(group)==1):
            return True
        for d in range(n):
            suffix={}
            legal=True
            for row in group:
                word=[]
                for j,z in enumerate(row):
                    v=(z-d)%n
                    if v==0:
                        if k>0 and not word:
                            legal=False
                        if j+1<len(row):
                            suffix.setdefault(tuple(word),[]).append(row[j+1:])
                        break
                    if v not in letters or len(word)==abs(k):
                        legal=False
                        break
                    word.append(v)
                if not legal:
                    break
            if legal and all(check(g,letters) for g in suffix.values()):
                return True
        return False

    alphabets=list(it.combinations(range(1,n),cap))
    for pk in it.product(map(bytes,it.product(range(n),repeat=3)),repeat=2):
        yield history.rows_to_text(n,k,cap,pk),any(check(pk,abc) for abc in alphabets)


def controls():
    t0=time.process_time()
    count=Counter()
    for drop in (False,True):
        jobs=[]
        for k in (1,3,-3):
            for cap in (1,2):
                jobs.extend(tiny(3,k,cap,drop))
        for a in (2,41,81):
            for k in (32,140,-140):
                rows=[]
                for j in range(9):
                    word="A"*(32 if k==32 else 40)
                    text=word+" "+("" if k>0 else "  ")+chr(66+j)+" "+word+" "
                    chart={chr(i+65):i+1 for i in range(10)}
                    chart[" "]=0
                    rows.append(m.encode(text,chart,[13,71,26,48],a))
                jobs.append((history.rows_to_text(82,k,36,rows),True))
        answers=history.invoke([v for v,y in jobs],20,drop)
        for (_,want),(x,y) in zip(jobs,answers):
            assert x[0]==y[0]==int(want)
            count[str(drop)+"_"+str(want)]+=1
        for i,z in enumerate(answers[-1]):
            count["cpu"+str(i)]+=z[-1]
    count["python"]=time.process_time()-t0
    return count


def main():
    c=controls()
    print(c,flush=True)
    pk=m.inputs()[1]
    result={}
    for drop in (True,False):
        args=[(k,name,rows) for k in ([32,140,-140] if drop else [140,-140])
              for name,(frame,rows) in pk.items()]
        jobs=[history.rows_to_text(82,k,36,rows) for k,name,rows in args]
        answers=history.invoke(jobs,28,drop)
        for (k,name,rows),pair in zip(args,answers):
            a,b=pair
            if min(a[0],b[0])>=0:
                assert a[0]==b[0]
            result.setdefault(("release" if drop else "all")+str(k),{})[name]=pair
    for law,blocks in result.items():
        print(law,Counter((a[0],b[0]) for a,b in blocks.values()),
              [q[-1] for q in list(blocks.values())[-1]])
    m.save("release.json",dict(controls=c,cases=result))


if __name__=="__main__":
    main()

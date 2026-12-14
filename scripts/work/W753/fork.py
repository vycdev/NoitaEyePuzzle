"""Follow-up 9a: the first differing ordinal is still shared, possibly midword."""
import itertools as it
import json
import random
import time
from collections import Counter
import frames as F
import floor as D


def tests():
    n,a,k=3,2,2
    def legal(size):
        for text in it.product(range(a),repeat=size):
            phrase="".join(" " if ch==0 else "x" for ch in text)
            if "  " not in phrase and "xxx" not in phrase:
                yield text
    allowed=set()
    for x in it.permutations(range(n),a):
        for b in it.product(range(n),repeat=3):
            for pair in it.product(legal(4),legal(2)):
                allowed.add(tuple(bytes((x[ch]+b[text[:j].count(0)])%n for j,ch in enumerate(text))
                                  for text in pair))
    for pair in it.product(map(bytes,it.product(range(n),repeat=4)),map(bytes,it.product(range(n),repeat=2))):
        yield (pair,n,a,k,int(pair in allowed))
    rng=random.Random(753)
    for i,book in enumerate(F.BOOKS):
        a=F.K.ALPHA[i]
        source=F.K.normalize_text(book.read_text(),a)
        for rep in range(12):
            x=dict(zip(a,rng.sample(range(82),len(a))))
            b=rng.sample(range(82),70)
            packet=[]
            head="A COMMON" if i==0 else "SAMAT SANAT"
            for side in range(2):
                start=source.index(" ",rng.randrange(len(source)-150))+1
                text=head+(" " if side==0 else "A ")+source[start:start+100]
                assert max(map(len,text.split()))<=32
                packet.append(bytes((x[ch]+b[text[:j].count(" ")])%82 for j,ch in enumerate(text)))
            assert packet[0][:len(head)]==packet[1][:len(head)] and packet[0][len(head)]!=packet[1][len(head)]
            yield ([r[len(head):] for r in packet],82,len(a),32,1)


if __name__=="__main__":
    start=time.process_time()
    tiny=list(tests())
    got,ct=D.compare(tiny,"fork_controls","suffix")
    assert [r[0] for r in got]==[v[-1] for v in tiny]
    base=json.loads((F.OUT/"floor.json").read_bytes())["answers"]
    queries=[]
    identifiers=[]
    for name,rows in D.packets().items():
        for a,data in base.items():
            for j,(left,right) in enumerate(it.combinations(rows,2)):
                if data[name]["pairs"][j][0]>=0:
                    continue
                f=next((p for p,(x,y) in enumerate(zip(left,right)) if x!=y),0)
                if f>0:
                    queries.append(([left[f:],right[f:]],82,int(a),32,None))
                    identifiers.append((name,a,j,f))
    results,times=D.compare(queries,"fork","suffix")
    print(len(queries),Counter(r[0] for r in results),ct,times,flush=True)
    for (name,a,j,f),record in zip(identifiers,results):
        if record[0]==0:
            base[a][name]["pairs"][j]=record
    bounds={}
    for a,data in base.items():
        bounds[a]={name:D.color(item["pairs"]) for name,item in data.items()}
        print(a,Counter(bounds[a].values()),Counter(r[0] for item in data.values() for r in item["pairs"]))
    F.save("fork.json",dict(tiny=len(tiny)-24,prose=24,controls=ct,cpu=times,
                             results=list(zip(identifiers,results)),bounds=bounds,python_cpu=time.process_time()-start))

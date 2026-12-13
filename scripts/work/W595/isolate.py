from counterorders import *
from itertools import combinations_with_replacement

def run(b):
    start=time.monotonic()
    rng=Random(595810)
    attempts=[]
    for i,(w,k) in enumerate(zip(b,cutoffs(b))):
        for x in sorted(set(w)):
            if w.count(x)<5 or w[k:].count(x)!=4:continue
            opts={}
            for y in range(83):
                if y==x:continue
                safe=any(not pads(z,[x,y],True) for j,z in enumerate(b) if j!=i)
                opts[y]=[]
                for pos in combinations_with_replacement(range(5),w[k:].count(y)):
                    projected=[a for a in w[:k] if a in (x,y)]
                    for g in range(5):
                        if g:projected.append(x)
                        projected.extend([y]*pos.count(g))
                    if safe or not pads(projected,[x,y],True):opts[y].append(pos)
            forced=[a for a in opts if not opts[a]]
            attempts.append([i,x,forced])
            if forced:continue
            for trial in range(1000):
                gaps=[Counter() for _ in range(5)]
                for y,choices in opts.items():
                    for g in rng.choice(choices):gaps[g][y]+=1
                word=list(w[:k])
                for g,left in enumerate(gaps):
                    if g:word.append(x)
                    word=fill(word,left,range(83))
                    if not word:break
                if not word or any(a==c for a,c in zip(word,word[1:])):continue
                changed=list(map(list,b))
                changed[i]=word
                check(b,changed)
                return dict(isolated=dict(panel=i,sign=x,bodies=changed,trial=trial),
                            sparse=None,attempts=attempts,seconds=time.monotonic()-start)
    return dict(isolated=None,sparse=None,attempts=attempts,seconds=time.monotonic()-start)
if __name__=='__main__':
    data=run(physical_bodies())
    audit(data,csv_bodies())
    print(data['attempts'])
    save('isolate',data)

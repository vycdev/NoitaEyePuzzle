"""Cross-check all triple counts via a graph and bit-parallel book positions."""
from trial import OUT, books, MENU, load, L, ring
from windows import cells, KEYS, ALL
from verse import Corpus
import time, itertools

def possible(row,key,letters,where):
    stream=cells(row,key,letters)
    line=cells(row,key,{0})
    zero=[a for _,a in line]
    slope=[]
    counter=[0]*45
    for j,a in stream:
        slope.append((-1)**counter[j] if key[-1]=='P' else 1)
        counter[j]+=1
    for t in where:
        masks={}
        for j,a in stream[t:t+24]:
            masks[j]=masks.get(j,ALL)&a
        if all(masks.values()):
            yield t,masks,zero,slope,stream

def in_book(win,domain,k):
    t,_,zero,sign,stream=win
    candidates=k.legal[24]
    for j in range(t,t+24):
        a=zero[j]
        if a in (0,ALL):
            # A fixed output in the inventory was already required.
            continue
        slot=stream[j][0]
        shift=a.bit_length()-1
        allowed=domain[slot]
        match=0
        while allowed:
            z=allowed&-allowed
            letter=(sign[j]*(shift+1-z.bit_length()))%83
            if letter<29:
                match|=k.bits(0,letter)
            allowed-=z
        candidates &= match>>(j-t)
        if not candidates:return False
    return True

def scan(rows,key,letters,k,control=False):
    pool=[(i,x) for i,row in enumerate(rows)
          for x in possible(row,key,letters,[i+3] if control else range(len(row)-23))]
    adj=[set() for _ in pool]
    for i,(a,x) in enumerate(pool):
        for j in range(i+1,len(pool)):
            b,y=pool[j]
            if a!=b and all(mask&y[1].get(slot,ALL) for slot,mask in x[1].items()):
                adj[i].add(j)
    count=keep=0
    for i,neighbors in enumerate(adj):
        for j in neighbors:
            for z in neighbors&adj[j]:
                triple=[pool[h][1] for h in (i,j,z)]
                d=[ALL]*45
                for win in triple:
                    for idx,a in win[1].items():d[idx]&=a
                if all(d):
                    count+=1
                    keep+=all(in_book(w,d,k) for w in triple)
    return len(pool),sum(map(len,adj)),count,keep

def run():
    start=time.perf_counter()
    rows=[bytes(x[1:]) for x in load().values()]
    ref=iter((OUT/'triples.txt').read_text().splitlines())
    for book in books():
        letters=set(b''.join(book))
        print(sorted(letters),flush=True)
        k=Corpus(book)
        for i in KEYS:
            key=MENU[i]
            sample=[ring(x[:n-1],key,True)[0] for x,n in zip(book,L)]
            assert scan(sample,key,letters,k,True)==(9,36,84,84)
            v=scan(rows,key,letters,k)
            assert v[:3]==tuple(map(int,next(ref).split()[3:6]))
            print(i,v,flush=True)
            assert v[-1]==0
    print(time.perf_counter()-start)
if __name__=='__main__':run()

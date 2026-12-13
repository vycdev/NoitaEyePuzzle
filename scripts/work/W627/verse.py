"""Anonymous compatibility of individual and same-text common-clock spans."""
from bisect import bisect_right
from itertools import combinations, cycle
import json,time
from trial import OUT, BULK, books, MENU, ring, route, load, L
from windows import KEYS

class Corpus:
    def __init__(self,book):
        self.text=b''.join(book)
        self.starts=[0]
        for x in book:
            self.starts.append(self.starts[-1]+len(x))
        self.cache={}
        self.legal=[(1<<len(self.text))-1]
        for i in range(1,136):
            self.legal.append(self.legal[-1]^sum(1<<(s-i) for s in self.starts[1:]))
    def bits(self,lag,x):
        if x>56 or (lag==0 and x>28):return 0
        if lag not in self.cache:
            bins=[bytearray((len(self.text)+7)//8) for _ in range(57)]
            for j in range(lag,len(self.text)):
                v=self.text[j]+(self.text[j-lag] if lag else 0)
                bins[v][j>>3]|=1<<(j&7)
            self.cache[lag]=[int.from_bytes(b,'little') for b in bins]
        return self.cache[lag][x]

def chains(row,key):
    prev=[-1]*45
    visits=[0]*5
    vals=[]
    for t,(x,j) in enumerate(zip(row,cycle(route(key)))):
        slot=9*j+visits[j]%9
        visits[j]+=1
        u=prev[slot]
        prev[slot]=t
        z=x if u<0 else (x-(row[u] if key[-1]=='C' else vals[u][1]))%83
        vals.append((u,z))
    return vals

def scan(corpus,rows,key):
    # For equal plaintext at the same clock, the seed coefficient cancels.
    # Record the best attainable span per start on each single panel.
    P=key[-1]=='P'
    chains9=[chains(row,key) for row in rows]
    single=[]
    limits=[]
    for row,seq in zip(rows,chains9):
        best=(0,)
        ends=[]
        for t in range(len(row)):
            possible=corpus.legal[1]
            end=t
            for j in range(t,len(row)):
                u,z=seq[j]
                if u<t and (P or u<0):
                    end=j+1
                    continue
                new=possible & (corpus.bits(j-u if P else 0,row[j] if P else z)>>(j-t))
                if not new & corpus.legal[j+1-t]:break
                possible=new
                end=j+1
            ends.append(end)
            if end-t>best[0]:
                mask=possible&corpus.legal[end-t]
                s=(mask&-mask).bit_length()-1
                b=bisect_right(corpus.starts,s)-1
                best=(end-t,t,b+1,s-corpus.starts[b])
        single.append(best)
        limits.append(ends)
    triple=(0,)
    for a,b,c in combinations(range(9),3):
        end=min(len(rows[x]) for x in (a,b,c))
        for t in reversed(range(end)):
            if not (chains9[a][t]==chains9[b][t]==chains9[c][t]):
                end=t
            elif min(end,limits[a][t])-t>triple[0]:
                triple=(min(end,limits[a][t])-t,a,b,c,t)
    length,a,b,c,t=triple
    mask=corpus.legal[length]
    for j in range(t,t+length):
        u,z=chains9[a][j]
        if u>=t or (u>=0 and not P):
            mask&=corpus.bits(j-u if P else 0,rows[a][j] if P else z)>>(j-t)
    assert mask
    s=(mask&-mask).bit_length()-1
    v=bisect_right(corpus.starts,s)-1
    return single,triple+(v+1,s-corpus.starts[v])

def run():
    start=time.perf_counter()
    rows=[bytes(x[1:]) for x in load().values()]
    result={}
    with (BULK/'verse.txt').open('w') as f:
        for lang,book in zip(['EN','FI'],books()):
            k=Corpus(book)
            print(lang,len(book),file=f)
            for x in book:print(''.join(chr(c+65) for c in x),file=f)
            for idx in KEYS:
                key=MENU[idx]
                d=key[0][::key[2]]
                # Same-runo controls, all panels share the full prefix.
                sample=[ring(book[20][:n-1],key,True)[0] for n in L]
                toy=Corpus([book[20][:200]])
                pos=scan(toy,sample,key)
                assert [v[0] for v in pos[0]]==[n-1 for n in L] and pos[1][0]==118
                broken=[bytes([i])+r[1:] for i,r in enumerate(sample)]
                assert scan(toy,broken,key)[1][0]<118
                single,triple=scan(k,rows,key)
                print(lang,idx,[v[0] for v in single],triple,flush=True)
                result[f'{lang}-{idx}']=[single,triple]
                print(d,key[-1],file=f)
                for row,s in zip(rows,single):print(len(row),*row,*s,file=f)
                print(*triple,file=f)
    result['seconds']=time.perf_counter()-start
    print(result['seconds'])
    (OUT/'verse.json').write_text(json.dumps(result)+'\n')
if __name__=='__main__':run()

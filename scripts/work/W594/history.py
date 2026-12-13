"""Refine equality patterns by matching reachable incoming labels."""
from windows import stream
from draws import *
from collections import Counter
import subprocess
import time

def graph(pair,n):
    a,b=pair
    adj=[{} for _ in range(82)]
    for x in range(n):
        y=(x*a+b)%82
        adj[x][y]=adj[y][x]=x
    comp=[]
    for x in range(82):
        row=[x]
        for u in row:
            for v in adj[u]:
                if v not in row:
                    row.append(v)
        comp.append(sum(1<<j for j in row))
    return adj,comp


def matching(sets):
    owner={}
    def augment(i,seen):
        mask=sets[i]
        while mask:
            z=mask & -mask
            mask-=z
            if z in seen: continue
            seen.add(z)
            if z not in owner or augment(owner[z],seen):
                owner[z]=i
                return True
        return False
    if not all(augment(k,set()) for k in range(len(sets))):
        return None
    return {i:z.bit_length()-1 for z,i in owner.items()}


def build(adj,targets):
    table=list(range(82))
    seq=[]
    for u,z in targets.items():
        v=table.index(z)
        if u==v: continue
        paths={u:[]}
        queue=[u]
        for j in queue:
            for k,letter in adj[j].items():
                if k not in paths:
                    paths[k]=paths[j]+[(j,k,letter)]
                    queue.append(k)
        path=paths[v]
        for j,k,letter in path+path[-2::-1]:
            table[j],table[k]=table[k],table[j]
            seq.append(letter)
    assert all(table[x]==z for x,z in targets.items())
    return seq


def main():
    start=time.process_time()
    books=samples.audit_books()
    result=[]
    for sec in read(OUT/'signature.json'):
        lang=sec['language']
        book=books[lang]
        band=next(b for b in DEVELOPMENT if b.start==sec['band'])
        graphs=[graph(p,samples.PALETTES[lang]) for p in running.PAIRS]
        raw=subprocess.check_output([BULK/'history'],input=stream(book,band),text=True)
        stats={k:dict(pairs=0,passed=0) for k in [4,5,6]}
        for line in raw.splitlines()[:-15]:
            k,r,s,i,j=map(int,line.split())
            st=stats[k]
            st['pairs']+=1
            n=sec['data'][1][k]['length']
            x=list(book[r][s:s+n])
            p,q=running.PAIRS[i],running.PAIRS[j]
            u=running.mix(x,p)
            v=running.mix(x,q)
            pairs=dict(zip(u,v))
            assert len(pairs)==len(set(v)) and all(pairs[a]==b for a,b in zip(u,v))
            masks=[graphs[i][1][a]&graphs[j][1][b] for a,b in pairs.items()]
            good=all(m<=bin(t).count('1') for t,m in Counter(masks).items())
            match=matching(masks)
            assert good==(match is not None)
            if good:
                st['passed']+=1
                if 'example' not in st:
                    first=build(graphs[i][0],{a:match[l] for l,a in enumerate(pairs)})
                    second=build(graphs[j][0],{b:match[l] for l,b in enumerate(pairs.values())})
                    assert audit.scan(first+x,*p,False)[-n:]==audit.scan(second+x,*q,False)[-n:]
                    st['example']=[r,s,i,j,first,second]
        assert all(v['pairs']==sec['data'][1][k]['pairs'] for k,v in stats.items())
        print(lang,band.start,[v['passed'] for v in stats.values()],flush=True)
        result.append(stats)
    write(OUT/'history.json',dict(cpu=time.process_time()-start,results=result))

if __name__=='__main__':
    main()

"""Re-tag arbitrary middle permutations after dividing into three words."""
from collections import Counter
from itertools import permutations,combinations
from functools import lru_cache
import screen,replay,time,json

def triples(w,x):
    # All initial triples for which the known noninitial occurrences fit.
    heading=dict(zip(screen.HEAD,x))
    for triple in sorted(set(permutations(screen.MID,3))):
        counts=Counter(screen.MID)-Counter(triple)
        need={heading[c]:n for c,n in counts.items() if c in heading and c!='O'}
        unknown={c:n for c,n in counts.items() if c not in heading or c=='O'}
        outside=sorted(Counter(v for v in w if v not in x).values(),reverse=True)
        demands=sorted([triple.count(c) for c in set(triple)-{'O'}]+list(unknown.values()),reverse=True)
        if 'O' in triple:
            need[x[0]]=1
        if any(w.count(c)<n for c,n in need.items()):
            continue
        if len(outside)<len(demands) or any(a<b for a,b in zip(outside,demands)):
            continue
        need.pop(x[0],None)
        yield triple,need,unknown

def test(w,x,triple,need,unknown):
    # Place the three initials. The three interiors need only the right
    # multiplicities, since positions within each may be freely permuted.
    seen={}
    def interior(ix):
        pools=[range(ix[0]+1,ix[1]),range(ix[1]+1,ix[2]),range(ix[2]+1,len(w))]
        room=[4,5,1]
        forbidden=set(x)|set(seen.values())
        symbols=set(w)-forbidden
        tasks=[(c,n,[v]) for c,v in zip(screen.HEAD,x) if (n:=need.get(v,0))]
        tasks.extend((c,n,[v for v in symbols if w.count(v)>=n]) for c,n in unknown.items() if n>1)
        singles=[c for c,n in unknown.items() if n==1]
        items=[]
        def go(j,taken):
            if j==len(tasks):
                def fill(r):
                    if r==len(singles):
                        return sorted(items+list(zip(ix,triple)))
                    # Any singleton can use any free sign. For each rank
                    # only its first occurrence per interval is needed.
                    h=next(z for z,n in enumerate(room) if n)
                    for i in pools[h]:
                        v=w[i]
                        if v in symbols and v not in taken:
                            items.append((i,singles[r]))
                            room[h]-=1
                            taken.add(v)
                            ans=fill(r+1)
                            taken.remove(v)
                            room[h]+=1
                            items.pop()
                            if ans:
                                return ans
                return fill(0)
            c,n,options=tasks[j]
            for v in options:
                if v in taken:
                    continue
                choices=[(h,i) for h,pool in enumerate(pools) if room[h] for i in pool if w[i]==v]
                for pick in combinations(choices,n):
                    for h,i in pick:
                        room[h]-=1
                        items.append((i,c))
                    if min(room)>=0:
                        ans=go(j+1,taken|{v})
                        if ans:
                            return ans
                    for h,i in pick:
                        room[h]+=1
                        items.pop()
        return go(0,set())
    def place(ix):
        j=len(ix)
        if j==3:
            return interior(ix)
        c=triple[j]
        lo=0 if j==0 else ix[-1]+[0,5,6][j]
        for i in range(lo,len(w)-[12,7,1][j]):
            v=w[i]
            if c=='O' and v!=x[0] or c!='O' and v in x:
                continue
            if (c in seen and seen[c]!=v) or (c not in seen and v in seen.values()):
                continue
            fresh=c not in seen
            seen[c]=v
            ans=place(ix+[i])
            if ans:
                return ans
            if fresh:
                del seen[c]
    return place([])

def oracle(w,x,triple,need,unknown):
    # Independent chronological search. Unnamed singleton cells are
    # interchangeable and are consumed in deterministic order.
    letters=Counter(screen.MID)-Counter(triple)
    base=dict(zip([(c,c=='O') for c in screen.HEAD],x))
    def go(j,start,assigned):
        if j==13:
            return True
        init=j in (0,5,11)
        opts=[triple[(0,5,11).index(j)]] if init else [c for c,n in letters.items() if n]
        tried=False
        for c in opts:
            a=(c,init)
            if not init and a not in assigned and letters[c]==1:
                if tried:
                    continue
                tried=True
            if not init:
                letters[c]-=1
            for i in range(start,len(w)-12+j):
                v=w[i]
                if a in assigned:
                    if assigned[a]!=v:
                        continue
                elif v in assigned.values():
                    continue
                new={**assigned,a:v}
                if all(w[i+1:].count(s)>=letters[b] for (b,flag),s in new.items() if not flag):
                    if go(j+1,i+1,new):
                        return True
                if a in assigned:
                    break
            if not init:
                letters[c]+=1
        return False
    return go(0,0,base)

@lru_cache(None)
def decide(w,x):
    checked=0
    for triple,need,unknown in triples(w,x):
        checked+=1
        hit=test(w,x,triple,need,unknown)
        assert bool(hit)==oracle(w,x,triple,need,unknown)
        if hit:
            mid=''.join(c for i,c in hit)
            assert Counter(mid)==Counter(screen.MID)
            assert replay.sig(list(x)+[w[i] for i,c in hit]+list(x[:7]))==replay.sig(replay.phrases(mid)[1])
            return checked,hit
    return checked,None

def main():
    start=time.monotonic()
    for mid in ['ONSYSTEMSAUNA',screen.MID,'SSSAAUNYTEMON']:
        w=replay.sig(replay.phrases(mid)[1])
        assert decide(tuple(w[8:21]),tuple(w[:8]))[1]
    packet=json.loads((screen.OUT/'reorder.json').read_text())
    out={}
    for k,b in replay.read().items():
        for j,d in enumerate(packet[k]):
            row=b[1:][::1-2*j]
            record=out[k+str(j)]=dict(paths=len(d['survivors']),eligible=0,triples=0,hits=0)
            for path in d['survivors']:
                a=path[-1][0]+1
                end=path[0][1]
                stem=tuple(row[i] for i,h in path)
                for v in sorted(set(row[a:end-13])-set(stem)):
                    u=row.index(v,a)
                    w=tuple(row[u+1:end])
                    x=stem+(v,)
                    if sum(min(w.count(s),n) for s,n in zip(x,[0,2,0,1,0,1,2,1]))<4:
                        continue
                    record['eligible']+=1
                    n,hit=decide(w,x)
                    record['triples']+=n
                    if hit:
                        record['hits']+=1
                        if 'example' not in record:
                            record['example']=dict(path=path,T=u,indices=[u+1+i for i,c in hit],middle=''.join(c for i,c in hit))
            if record['paths']:
                print(k,j,record,flush=True)
    out['seconds']=time.monotonic()-start
    print(out['seconds'])
    (screen.OUT/'retag.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    main()

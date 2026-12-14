"""Independent MIS proof by bit sets plus sparse certificate replay."""
from itertools import permutations
from time import process_time
from audit import input_pairs, expand, audit, read, root
import json


def upper(pairs):
    triples = [((a,b),(b,c),(c,a)) for a,b,c in permutations(sorted(set(sum(list(pairs),()))),3)
               if a<b and a<c and (a,b) in pairs and (b,c) in pairs and (c,a) in pairs]
    masks = {}
    for i,tri in enumerate(triples):
        for e in tri:
            masks[e] = masks.get(e,0)|(1<<i)
    # Closed neighborhoods. Contract two nonadjacent neighbors of a degree-two
    # pivot to one new representative. Independent from set-based code.
    adj = [masks[a]|masks[b]|masks[c] for a,b,c in triples]
    calls = [0]
    def bits(m):
        while m:
            t = m&-m
            yield t.bit_length()-1
            m ^= t
    def dfs(live,nb):
        calls[0]+=1
        score = 0
        while live:
            v = min(bits(live),key=lambda j:bin(nb[j]&live).count('1'))
            around = nb[v]&live
            size = bin(around).count('1')
            if size<=2:
                live ^= around
                score+=1
                continue
            if size==3:
                u,w = bits(around^(1<<v))
                if not nb[u]&(1<<w):
                    link = (nb[u]|nb[w])&live&~around
                    new = 1<<len(nb)
                    nb.append(link|new)
                    for i in bits(link):
                        nb[i] |= new
                    live |= new
                live ^= around
                score+=1
                continue
            drop = next((1<<j for i in bits(live) for j in bits(nb[i]&live&~(1<<i))
                         if not nb[i]&live&~nb[j]),0)
            if drop:
                live ^= drop
                continue
            # Branch on the neighbor of a minimum-degree pivot with the
            # largest live closed neighborhood.
            pivot = max(bits(around),key=lambda i:bin(nb[i]&live).count('1'))
            return score+max(1+dfs(live&~nb[pivot],nb.copy()),dfs(live^(1<<pivot),nb))
        return score
    return dfs((1<<len(adj))-1,adj),calls[0],len(triples)


def tiny():
    # Minimum number of distinct directed cycles covering an arc mask.
    checks = 0
    for n in (3,4):
        edges = list(permutations(range(n),2))
        tri = [sum(1<<edges.index(e) for e in ((x,y),(y,z),(z,x)))
               for x,y,z in permutations(range(n),3) if min(x,y,z)==x]
        opt = {}
        for m in range(1<<len(tri)):
            union = 0
            for j,t in enumerate(tri):
                if m>>j&1:
                    union |= t
            opt[union] = min(opt.get(union,99),bin(m).count('1'))
        for m in range(1<<len(edges)):
            a = {e for i,e in enumerate(edges) if m>>i&1}
            val,_,_ = upper(a)
            direct = max(bin(u).count('1')//3 for u,cost in opt.items()
                         if u&m==u and bin(u).count('1')==3*cost)
            assert val==direct
            assert (len(a)-val+1)//2<=min(cost for u,cost in opt.items() if u&m==m)
            checks+=1
    return checks


if __name__=='__main__':
    start = process_time()
    checks = tiny()
    records = []
    for t,pairs in enumerate(input_pairs()):
        m,calls,num = upper(pairs)
        print(m,calls,num,flush=True)
        total = (len(pairs)-m+1)//2
        for k in (19,27,30):
            groups = read(f'pair{t}_{k}')['triples']
            hist = audit(expand(groups),pairs,False,False)
            assert len(groups)==k and sum(hist.values())==total
            assert max(map(len,groups))==(total+k-1)//k
        records.append(dict(maximum=m,nodes=calls,triangles=num,total=total))
    (root/'check_sparse.json').write_text(json.dumps(dict(records=records,tiny=checks,cpu=process_time()-start))+'\n')

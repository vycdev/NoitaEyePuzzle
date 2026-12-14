from time import process_time as cpu
from itertools import permutations
from collections import Counter
from pack import save, rng, rows, verify
from minimum import load


def triangles(arcs):
    return [((x,y),(y,z),(z,x)) for x,y in sorted(arcs) if x<y
            for z in range(x+1,83) if (y,z) in arcs and (z,x) in arcs]


def maximum(T,deadline):
    adj = [sum(1<<j for j,b in enumerate(T) if i!=j and set(a)&set(b)) for i,a in enumerate(T)]
    calls = [0]
    def ids(m):
        while m:
            a = m&-m
            yield a.bit_length()-1
            m -= a
    def dfs(m):
        calls[0]+=1
        if calls[0]%500==0 and cpu()>deadline:
            raise TimeoutError
        forced = []
        while m:
            best = -1
            for i in ids(m):
                n = adj[i]&m
                if all(n&~(adj[j]|1<<j)==0 for j in ids(n)):
                    forced.append(i)
                    m ^= n|1<<i
                    break
                d = bin(n).count('1')
                if d>best:
                    best,v = d,i
            else:
                return forced+max(dfs(m&~(adj[v]|1<<v))+[v],dfs(m^(1<<v)),key=len)
        return forced
    answer = dfs((1<<len(T))-1)
    return answer,calls[0]


if __name__=='__main__':
    for t in (0,1):
        arcs = {(x,y) for b in load() for x,y in zip(b[t:],b[t+1:])}
        start = cpu()
        T = triangles(arcs)
        take,calls = maximum(T,start+850)
        rem = arcs-set(a for i in take for a in T[i])
        print(len(take),calls,cpu()-start,len(rem),sum(not any((a==y and b!=x) or (b==x and a!=y)
                      for a,b in rem) for x,y in rem),flush=True)
        save('mis'+str(t),dict(take=take,calls=calls,cpu=cpu()-start))

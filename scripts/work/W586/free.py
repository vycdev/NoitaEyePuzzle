"""Arbitrary non-overlapping starts, any panel. Separators may be unscored."""
from itertools import product,combinations,groupby
from typing import NamedTuple
from time import perf_counter
import json
from list_test import data,plant,NOUNS,MODES,OUT,rng,legal
from replay import raw

class Row(NamedTuple):
    panel:int
    start:int
    stop:int
    mode:tuple
    mask:int
    spelling:str
    glyphs:bytes
    chart:dict

    def receipt(self):
        return [self.panel,self.start,self.stop,self.mode,self.mask,self.spelling,list(self.glyphs)]


def variants(i,m,sep):
    fields = [str(i)]+['ONE']*m[0]+[('IN','IN','ON','UNDER')[i],('#' if m[1] else 'THE'),NOUNS[i]]
    for mask in range(1<<(len(fields)-1) if sep else 1):
        t = fields[0]
        for j,s in enumerate(fields[1:]):
            t += ('?' if mask>>j&1 else '')+s
        yield mask,''.join(c.lower() if k%2 else c for c,g in groupby(t) for k,_ in enumerate(g))


def pool(packet,i,m,sep,strict):
    for mask,t in variants(i,m,sep):
        for j,p in enumerate(packet):
            for a in range(1,len(p)-len(t)+1):
                x = p[a:a+len(t)]
                chart = {}
                for k,v in zip(t,x):
                    if k!='?' and chart.setdefault(k,v)!=v:
                        break
                else:
                    if not strict or len(set(chart.values()))==len(chart):
                        yield Row(j,a,a+len(t),m,mask,t,x,chart)


def disjoint(r,s):
    return r.panel!=s.panel or r.stop<=s.start or s.stop<=r.start


def solve(pools,subset,strict):
    def dfs(rest,used,chart):
        if not rest:
            return used
        for r in pools[rest[0]]:
            if any(not disjoint(r,s) for s in used):
                continue
            if any(chart.get(k,v)!=v for k,v in r.chart.items()):
                continue
            c = {**chart,**r.chart}
            if strict and len(set(c.values()))!=len(c):
                continue
            a = dfs(rest[1:],used+[r],c)
            if a:
                return a
    return dfs(sorted(subset,key=lambda i:len(pools[i])),[],{})


def positive(p,i):
    g = rng('separate',i)
    m = MODES[i%4]
    parts = [g.choice(list(variants(j,m,True)))[1] for j in range(4)]
    panels = g.sample(range(9),4)
    while True:
        t = ''.join(parts)
        names = sorted(set(t))
        lut = dict(zip(names,g.sample(range(83),len(names))))
        z = list(map(bytearray,p))
        for j,s in zip(panels,parts):
            a = g.randint(1,len(z[j])-len(s))
            z[j][a:a+len(s)] = bytes(map(lut.get,s))
        if all(map(legal,z)):
            return tuple(map(bytes,z)),m


def main():
    from free_check import verify,alternate
    start = perf_counter()
    p,_ = data()
    assert p==raw()
    for i in range(24):
        x,_,key = plant(p,i)
        y,m = positive(p,i)
        for q,mode,sep in [(x,key[0],False),(y,m,True)]:
            pools = [list(pool(q,k,mode,sep,True)) for k in range(4)]
            sol = solve(pools,range(4),True)
            assert sol
            verify(q,sol,True)
    result = []
    for sep,strict in product((False,True),repeat=2):
        allrows = [[] for _ in range(4)]
        for m in MODES+[None]:
            if m is not None:
                pools = [list(pool(p,k,m,sep,strict)) for k in range(4)]
                for k,rows in enumerate(pools):
                    allrows[k].extend(rows)
            else:
                pools = allrows
            hits = {}
            missing = []
            for n in range(1,5):
                for sub in combinations(range(4),n):
                    key = ''.join(map(str,sub))
                    sol = solve(pools,sub,strict)
                    if sol:
                        verify(p,sol,strict)
                        hits[key] = [r.receipt() for r in sol]
                    elif not any(set(b)<=set(key) for b in missing):
                        missing.append(key)
            print(sep,strict,m,list(map(len,pools)),missing,flush=True)
            result.append(dict(sep=sep,strict=strict,mode=m,counts=list(map(len,pools)),minimal=missing,hits=hits))
    alternate(raw(),result)
    (OUT/'free.json').write_text(json.dumps(dict(seconds=perf_counter()-start,tests=result))+'\n')


if __name__=='__main__':
    main()

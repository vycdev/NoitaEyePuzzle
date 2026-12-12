"""Resolve all rounded H comparisons concerning top step or head."""
from functools import lru_cache
import math
import resource
import subprocess
import time
from draws import *


def check(c,r,tables,replay):
    bank = [emit(c['plain'],(s,c['key'][1])) for s in running.ORDERS]
    @lru_cache(None)
    def terms(origin,j,s,lang):
        language = ('EN','FI')[lang]
        size = running.PALETTES[language]
        w = bank[origin][j]
        x = running.restore(running.ranks([w])[0],w,s)
        def term(q):
            return running.term(q,size,tables[language])
        return ([term(q) for q in zip(x,x[1:],x[2:],x[3:])],
                [term((h,*x[:3])) for h in range(29)])
    data = []
    for origin in range(32):
        for j in range(9):
            for s in running.ORDERS:
                columns = []
                for lang in range(2):
                    suffix,heads = terms(origin,j,s,lang)
                    v = math.fsum(suffix)
                    u = sum(round(e*1e6) for e in suffix)
                    columns.append([f'{v+x} {u+round(x*1e6)}' for x in heads])
                data.extend(' '.join(t) for t in zip(*columns))
    bad = []
    masks = [[sum(1<<x for x in set(row)) for row in w] for w in bank]
    for a in range(32):
        for b in range(a+1,32):
            for m in range(1,511):
                support = 0
                for j in range(9):
                    support |= masks[b if m>>j&1 else a][j]
                if support!=(1<<83)-1:
                    bad.append(f'{a} {b} {m}')
    assert len(bad)==r['rejected']
    raw = subprocess.check_output([BULK/'ties'],input=' '.join(data+[str(len(bad))]+bad),text=True)
    records = r['records'][:4]
    summary = [row['hist'][:4]+[0] for row in records]
    lines = raw.splitlines()
    for line,row in zip(lines[-4:],records):
        assert list(map(int,line.split()[1:]))==row['hist'][:4]
    info = []
    assert len(lines)-4==sum(sum(row['hist'][3:]) for row in records)
    for line in lines[:-4]:
        a,b,m,label,*ids = map(int,line.split())
        n = bin(m).count('1')
        k = min(n,9-n)-1
        major = b if n>4 else a
        order = [b if m>>j&1 else a for j in range(9)]
        scores = {}
        for i in ids:
            s,h,l = i//58+1,(i//2)%29,i%2
            fixed,opening = [],[]
            for j,u in enumerate(order):
                tail,heads = terms(u,j,s,l)
                fixed.extend(tail)
                opening.append(heads[h])
            scores[s,h,l] = math.fsum(fixed+opening)/1000
        keys = sorted({(s,h) for (s,h,l),v in scores.items() if v==max(scores.values())})
        if label==3:
            w = [bank[u][j] for j,u in enumerate(order)]
            out = running.solve(w,tables)
            audit.verify(w,out,replay)
            assert [list(t) for t in keys]==out['winners']
            info.append([a,b,m,keys])
            if len({s for s,h in keys})==1:
                win = keys[0][0]-1
                summary[k][3]-=1
                summary[k][0 if win==major else 1 if win in (a,b) else 2]+=1
        if len({h for s,h in keys})>1:
            summary[k][4]+=1
    terms.cache_clear()
    return dict(near=len(lines)-4,summary=summary,step_checks=info)


if __name__=='__main__':
    start = time.process_time()
    books,counts,replay = sources()
    tables = running.tables_for(counts)
    report = [check(c,r,tables,replay) for c,r in zip(generate(books,'development',False),
                                                       read(OUT/'mixed.json')['cases'])]
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    write(OUT/'ties.json',dict(cpu=time.process_time()-start,
        child_cpu=usage.ru_utime+usage.ru_stime,cases=report))

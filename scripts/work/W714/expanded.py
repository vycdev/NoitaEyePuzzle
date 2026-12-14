"""Follow-up 3. Shared checks and inverse-position search, compared to physical walks."""
from verify import build
from inputs import OUT,TMP,SEED,cells,books,panels,save,wires
from search import Position,Budget,Index,combine,Cap
from checks import toy_cell,planted_key
from collections import Counter
import subprocess
import itertools
import json
import random
import time


def vary(cell,text,sites,bits):
    d = list(cell.deck)
    w = []
    for c,a in zip(text,bits):
        r = sites[c]
        w.append(d[r])
        d[0],d[r] = d[r],d[0]
        d = [d[i] for i in cell.q[a]]
    return bytes(w)


def controls():
    rng = random.Random(SEED)
    trials = Counter()
    for _ in range(24):
        cell = toy_cell(rng,5)
        source = bytes(rng.choices(range(3),k=7))
        idx = Index(source,range(3),5)
        expected = Counter()
        for sites in itertools.permutations(range(1,5),3):
            for bits in itertools.product((0,1),repeat=5):
                for i in range(3):
                    txt = source[i:i+5]
                    value = vary(cell,txt,sites,bits)
                    # Compare all projected tables once per emitted trace.
                    if len(set(txt))==3 or all(sites[c]==min(set(range(1,5))-
                            {sites[k] for k in set(txt)|set(range(c))}) for c in set(range(3))-set(txt)):
                        expected[value] += 1
        for w in set(expected)|{bytes(5)}:
            hits,_ = Position(cell,Budget(),True).local(idx,w,5)
            assert len(hits)==expected[w]
            trials['tiny_wires'] += 1
    for lang,book,starts,_ in books():
        for cell in cells():
            sites = [r for r,a in planted_key(rng,max(book)+1).values()]
            text = bytes([0]*24)
            bits = [i%2 for i in range(24)]
            wire = vary(cell,text,sites,bits)
            idx = Index(text,[0])
            assert Position(cell,Budget(),True).local(idx,wire,24)[0]
            assert not Position(cell,Budget()).local(idx,wire,24)[0]
            trials['requires_change'] += 1
            text = book[starts[13]+2:starts[13]+26]
            wire = vary(cell,text,sites,rng.choices(range(2),k=24))
            assert Position(cell,Budget(),True).local(Index(text,[0]),wire,24)[0]
            trials[lang] += 1
    return trials


def joined(cell,free,wire,left,right,X,Y):
    budget = Budget()
    machine = Position(cell,budget,free)
    pairs = [set(),set(),set()]
    def go(t,n,i,j,x,y,key):
        pairs[t].add((i,j))
        if n==64:
            return
        end = (40,64)[t]
        if i+end>len(left) or j+end>len(right):
            return
        for extra,p in machine.extend(wire[0],left,i,n or 24,end,x,key):
            for more,q in machine.extend(wire[1],right,j,n or 20,end,y,extra):
                budget.join()
                go(t+1,end,i,j,p,q,more)
    cap = None
    try:
        for i,k,x in X:
            for j,h,y in Y:
                budget.join()
                key,why = combine(k,h)
                if why=='ok':
                    go(0,0,i,j,x,y,key)
    except Cap as e:
        cap = str(e)
    return dict(pairs=list(map(len,pairs)),visits=budget.visits,joins=budget.joins,cap=cap)


def main():
    exe = build('expanded')
    start = time.perf_counter()
    trials = controls()
    print(trials,flush=True)
    physical = {}
    for row in subprocess.check_output([exe],cwd=TMP,text=True).splitlines():
        l,s,p,c,f,*counts = map(int,row.split())
        physical[l,s,p,c,f] = counts
    print('physical',time.perf_counter()-start,flush=True)
    primary = json.loads((OUT/'full.json').read_text())['eyes']
    rows,_ = panels()
    results,joins = {},{}
    for l,(lang,book,_,_) in enumerate(books()):
        tables = {}
        space = max(book)
        sources = [book,book.replace(bytes([space]),b'')]
        for s,src in enumerate(sources):
            for p,n in enumerate((24,20)):
                idx = Index(src,range(len(src)-n+1),n)
                for c,cell in enumerate(cells()):
                    for free in (0,1):
                        name = cell.name+'-'+lang
                        pos = Position(cell,Budget(),free)
                        hits,r = pos.local(idx,wires(rows,cell)[p],n)
                        old = sum((not i or src[i-1]==space) and i+64<=len(src) for i,k,d in hits)
                        ref = [len(idx.rows),r['last'],r['starts'],r['hits'],old,r['visits']]
                        assert ref==physical[l,s,p,c,free]
                        if not s and not free:
                            assert old==primary[name]['local'][p]['hits']
                        if free:
                            fixed = tables[s,p,c,0]
                            assert {i for i,*_ in fixed}<={i for i,*_ in hits}
                        tables[s,p,c,free] = hits
                        results[f'{name}-{s}-{p}-{free}'] = ref
                del idx
                print(lang,s,p,time.perf_counter()-start,flush=True)
        for c,cell in enumerate(cells()):
            for x,y,f in itertools.product(range(2),repeat=3):
                name = cell.name+'-'+lang
                value = joined(cell,f,wires(rows,cell),sources[x],sources[y],tables[x,0,c,f],tables[y,1,c,f])
                total = value['visits']+sum(results[f'{name}-{s}-{p}-{f}'][-1] for p,s in enumerate((x,y)))
                assert total<=50_000_000 and not value['cap']
                if any(value['pairs']):
                    print('base pair',name,x,y,f,value,flush=True)
                joins[f'{name}-{x}-{y}-{f}'] = value
    save('expanded',dict(tests=trials,fields='eligible last starts hits original_paths visits',
                         local=results,joins=joins,seconds=time.perf_counter()-start))


if __name__=='__main__':
    main()

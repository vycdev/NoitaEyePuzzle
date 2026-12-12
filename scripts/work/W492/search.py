"""Convert a constructive zero to a physical key. No true keys used."""
import json,sys,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from inputs import OUT,WORK
from solver import physical
from cl1479_controls import independent_emit
from cl1479_model import emit

def recover(job,split,values):
    it=iter(map(int,values.split()))
    deck=[next(it) for _ in range(83)]
    words=[[next(it) for _ in m] for m in job['messages']]
    banks=[]
    for b in range(1+split):
        moves=[]
        for a in range(27):
            row=list(range(83))
            sites=[next(it) for _ in range(next(it))]
            if len(sites)==4:
                for i,x in enumerate(sites): row[x]=sites[i^1]
            elif sites:
                assert len(sites)==3
                for i,x in enumerate(sites): row[x]=sites[(i+1)%3]
            moves.append(row)
        readers=[None]*27
        free=set()
        which=[b] if split else [0,1]
        for h in which:
            pos=[deck.index(g) for g in range(83)]
            for a,g in zip(words[h],job['messages'][h],strict=True):
                if a<0: free.add(pos[g])
                else:
                    assert readers[a] in (None,pos[g])
                    readers[a]=pos[g]
                pos=[moves[a][(s+1)%83] if a>=0 else (s+1)%83 for s in pos]
        needed=sorted(free-set(readers))+sorted(set(range(83))-free-set(readers))
        for a in range(27):
            if readers[a] is None:
                readers[a]=needed.pop(0)
                moves[a]=list(range(83))
        assert not free-set(readers)
        for h in which:
            pos=[deck.index(g) for g in range(83)]
            for t,g in enumerate(job['messages'][h]):
                a=readers.index(pos[g])
                assert words[h][t] in (-1,a)
                words[h][t]=a
                pos=[moves[a][(s+1)%83] for s in pos]
            assert emit(words[h],deck,readers,moves)==job['messages'][h]
            assert independent_emit(words[h],deck,readers,moves)==job['messages'][h]
        banks.append([readers,moves])
    assert next(it,None) is None
    w=dict(deck=deck,banks=banks)
    return dict(w=w,verified=physical(job,w))

def run(args):
    label,j,split,seed,budget=args
    lines=[]
    for m,k in zip(j['messages'],j['known'],strict=True):
        lines+=[len(m),k.count(None),*m,*[-1 if x is None else x for x in k]]
    res=subprocess.check_output([WORK/'construct',str(budget),str(split),str(seed)]+(['v2'] if seed>=49300 else []),
                                 input=' '.join(map(str,lines)),text=True)
    stats,values=res.splitlines()
    best,calls,stages,cpu=stats.split()
    row=dict(label=label,split=split,seed=seed,budget=budget,best=int(best),
             calls=int(calls),stages=int(stages),cpu=float(cpu),status='UNKNOWN')
    if not int(best):
        row.update(status='SAT',**recover(j,split,values))
    print(label,split,best,cpu,flush=True)
    return row

def main():
    name,budget,seed,workers,*labels=sys.argv[1:]
    jobs=json.loads((WORK/'jobs.json').read_text())
    menu=[(l,j,s,int(seed)+2*i+s,float(budget)) for i,(l,j) in enumerate(jobs.items())
          for s in [0,1] if not labels or l+str(s) in labels or l in labels]
    with ThreadPoolExecutor(int(workers)) as pool, (OUT/(name+'.jsonl')).open('w') as f:
        for r in pool.map(run,menu):
            print(json.dumps(r,separators=(',',':')),file=f,flush=True)
if __name__=='__main__': main()

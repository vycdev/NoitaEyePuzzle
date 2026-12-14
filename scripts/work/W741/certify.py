"""One index in the fixed 89-window menu per necessary reset modification.
The raw support list is reconstructed, never serialized. See WORK_W741."""
from stops import *
from itertools import permutations
from collections import Counter


def pair_join(conflicts):
    pairs=list(combinations(range(83),2))
    hits=[]
    for row in conflicts:
        labels=sum(1<<x for x in row)
        possible=0
        for i,(a,b) in enumerate(pairs):
            if a in row or b in row:possible|=1<<i
        hits.append((labels,possible))
    for k in range(3):
        for head in combinations(range(83),k):
            mask=sum(1<<x for x in head)
            join=(1<<len(pairs))-1
            for labels,second in hits:
                if not labels&mask:
                    join&=second
                    if not join:break
            while join:
                v=join&-join
                tail=pairs[v.bit_length()-1]
                join^=v
                if not head or tail[0]>head[-1]:yield head+tail


def cases(deck,windows):
    for group in pair_join([set(x[1]) for x in windows]):
        # Translate labels on cards already in the physical deck. The earlier
        # program instead permuted entries of the inverse position table.
        ranked=sorted(windows,key=lambda x:sum(x[1].count(label) for label in group))
        for perm in permutations(group):
            if any(x==y for x,y in zip(group,perm)):continue
            move=dict(zip(group,perm))
            B=[move.get(c,c) for c in deck]
            yield B,ranked


def replay(daemon,k,deck,windows,cache):
    batch=list(cases(deck,windows))
    pending=list(range(len(batch)))
    codes=['']*len(batch)
    misses=0;nodes=probes=0
    for level in range(len(windows)):
        if not pending:break
        items=[]
        for i in pending:
            B,ranked=batch[i]
            window,w=ranked[level]
            q=bytes(B.index(c) for c in w)
            items.append((i,window,q))
        missing=list(dict.fromkeys(z for i,t,z in items if z not in cache))
        if missing:
            misses+=len(missing)
            msg=[k,len(missing)]+[v for z in missing for v in [len(z)]+list(z)]
            daemon.stdin.write(' '.join(map(str,msg))+'\n')
            daemon.stdin.flush()
            answers,nn,pp=daemon.stdout.readline().split()
            nodes,probes=int(nn),int(pp)
            assert len(answers)==len(missing)
            cache.update(zip(missing,map(int,answers)))
        pending=[]
        for i,window,q in items:
            if cache[q]:pending.append(i)
            else:codes[i]=chr(33+window)
    assert not pending and all(codes)
    return dict(misses=misses,nodes=nodes,probes=probes,windows=''.join(codes))


def main():
    before=time.monotonic();cpu=time.process_time()
    W=slices(eyes())
    stops=json.loads((OUT/'stops.json').read_text())
    reference=json.loads((OUT/'perturb.json').read_text())
    out={};cache={}
    for_derivation=json.loads((ROOT/'results/work/W671/deck.json').read_text())
    with subprocess.Popen([str(GEN/'certify')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as d:
        for record in reference['rows']:
            k=record[0]
            B=list(range(83))
            for i,j in enumerate(for_derivation['j'][:k]):
                B[82-i],B[j]=B[j],B[82-i]
            lengths=stops['rows'][k-9][1]
            windows=[(u,w[:L]) for u,((_,_,w),L) in enumerate(zip(W,lengths)) if L>0]
            r=replay(d,k,B,windows,cache)
            assert len(r['windows'])==record[2]
            out[k]=r
        d.stdin.close();assert d.wait()==0
    children=resource.getrusage(resource.RUSAGE_CHILDREN)
    stats=dict(wall=time.monotonic()-before,python_cpu=time.process_time()-cpu,
               native_cpu=children.ru_utime+children.ru_stime,unique=len(cache))
    print(stats)
    (OUT/'certificates.json').write_text(json.dumps(dict(times=stats,stops=out))+'\n')


if __name__=='__main__':main()

"""Event cliques for arbitrary, possibly overlapping, letter pools."""
from itertools import product, combinations
from collections import Counter
import math
from orbit import batch, LOCAL, CYCLE, multiplicative_order, subprocess
from model import *


def build(name):
    exe=TMP/('overlap_'+name)
    subprocess.run(['clang++','-std=c++17','-O3','-Wall','-Wextra','-DOVERLAP',
                    *(['-DDIRECT'] if name=='direct' else []),
                    str(LOCAL/'orbit.cpp'),'-o',str(exe)],check=True)
    return exe


def emit(tape,prev,pools,requests):
    pos=0
    out=[]
    for req in requests:
        while pos<len(tape) and (tape[pos]==prev or not pools[req]>>tape[pos]&1):
            pos+=1
        if pos==len(tape):
            return None
        prev=tape[pos]
        out.append(prev)
        pos+=1
    return tuple(out)


def conflict(a,b):
    x,s=a
    y,t=b
    return bool((s>>y|t>>x)&1)


def tiny():
    count=Counter()
    for tape in product(range(3),repeat=5):
        for prev in (-1,0,1,2):
            possible=set()
            for pools in product(range(1,8),repeat=2):
                for req in product(range(2),repeat=3):
                    count['requests']+=1
                    w=emit(tape,prev,pools,req)
                    if w:
                        possible.add(w)
            for w in product(range(3),repeat=3):
                count['words']+=1
                try:
                    es=[(x,m) for x,j,m in trace(lambda *a:sequential(tape,*a),0,prev,w)]
                except (ValueError,OverflowError):
                    assert w not in possible
                    continue
                ok=any(all(u[i]!=u[j] or not conflict(es[i],es[j])
                           for i,j in combinations(range(len(es)),2))
                       for u in product(range(2),repeat=3))
                assert ok==(w in possible)
    # Distinguish the event and label tests by direct construction.
    # An event graph can project to a triangle.
    # Test the distinction operationally with one tape and one word.
    witness=None
    for tape in product(range(3),repeat=7):
        if len(set(tape))<3:
            continue
        pools=[0b011,0b110]
        for req in product(range(2),repeat=4):
            w=emit(tape,-1,pools,req)
            if w and sum(map(pop,graph(Indexed(tape).event,0,-1,[w],3)))==6:
                witness=dict(tape=tape,word=w,requests=req,pools=pools)
                break
        if witness: break
    assert witness
    return dict(counts=count,witness=witness)


def gold(tape,words,length,repeat):
    full=bytes(tape)
    if repeat:
        full*=max(map(len,words))+2
    hist=Counter()
    for i,x in enumerate(full[:length]):
        if x!=words[0][0]:
            continue
        best={}
        for w in words:
            for a,j,s in trace(lambda *a:sequential(full,*a),i+1,x,w[1:]):
                if a not in best or pop(s)>pop(best[a][1]):
                    best[a]=(a,s)
        order=sorted(best,key=lambda a:(-pop(best[a][1]),a))
        q=[]
        for a in order:
            if all(conflict(best[b],best[a]) for b in q):
                q.append(a)
                if len(q)==38:
                    break
        if len(q)<38:
            left=sorted(best)
            while len(left)>len(q):
                degrees={a:sum(conflict(best[a],best[b]) for b in left) for a in left}
                worst=min(left,key=degrees.get)
                if degrees[worst]==len(left)-1:
                    q=left
                    break
                left.remove(worst)
        assert all(conflict(best[a],best[b]) for a,b in combinations(q,2))
        hist[min(38,len(q))]+=1
    return dict(hist)


def controls(exe):
    small=[]
    for t in product(range(3),repeat=5):
        if len(set(t))==3:
            for x in range(3):
                y,z=(x+1)%3,(x+2)%3
                small.append((9,False,len(t),t,[(x,y,x,z),(x,z,y,x)]))
    rows,_,_=batch(exe,small)
    for (_,_,length,t,words),r in zip(small,rows):
        assert gold(t,words,length,True)==r['absent']
    # Pool i contains all labels congruent to i and to i+1 mod k.
    plants=[]
    for lang in ('EN','FI'):
        letters='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if lang=='FI' else '')+' '
        phrase=('THE RIVER PASSES THE HOUSE' if lang=='EN' else 'AURINKO NOUSEE JÄRVEN YLLE')
        k=len(letters)
        pools=[sum(1<<j for j in range(83) if j%k in (i,(i+1)%k)) for i in range(k)]
        for pack in (False,True):
            tape=independent(82,pack,20000)
            words=[]
            for suffix in (phrase,phrase[:5]+phrase[::-1]):
                w=emit(tape,-1,pools,list(map(letters.index,suffix)))
                assert w
                words.append(w)
            assert words[0][0]==words[1][0]
            # Rotate so that the anchor actually consumed is the first
            # (only) tested root.
            i=tape.index(words[0][0])
            plants.append((82,pack,1,tape[i:i+5000],words))
    rows,_,_=batch(exe,plants)
    for (_,_,length,t,words),r in zip(plants,rows):
        assert gold(t,words,length,True)==r['absent']
        assert r['bound']<=30
    # Mixed short paths cross both compiled slab boundaries.
    jobs=[(9,False,269000,[],[(49,2,7,49),(49,31,2,82)])]
    seam,_,_=batch(exe,jobs)
    t=independent(9,False,300000)
    assert seam[0]['absent']==gold(t,jobs[0][4],269000,False)
    return dict(periodic=len(small),plants=len(plants),seam_roots=seam[0]['roots'],**tiny())


def main(name,mode):
    exe=build(name)
    if mode=='controls':
        record=controls(exe)
        save('overlap_check_'+name,record)
        print(record)
        return
    assert (OUT/('overlap_check_'+name+'.json')).exists()
    multiplicative_order()
    rows=panels() if name=='indexed' else scalar.rows()
    words=[w[3:] for w in rows[3:]]
    assert all(w[0]==49 for w in words)
    if mode=='short':
        jobs=[(n,b,65535+3*4096,[],words) for n,b in product(STOPS,(False,True))]
    elif mode=='pack':
        jobs=[(n,True,CYCLE,[],words) for n in STOPS]
    elif mode=='replace':
        jobs=[(n,False,CYCLE,[],words) for n in (9,82)]
    else:
        raise ValueError(mode)
    results,wall,cpu=batch(exe,jobs,True)
    for row in results:
        row['event_cliques']=row.pop('absent')
        print(row['stop'],row['pack'],row['roots'],row['event_cliques'])
    save('overlap_'+mode+'_'+name,dict(rows=results,wall=wall,cpu=cpu))


if __name__=='__main__':
    main(*sys.argv[1:])

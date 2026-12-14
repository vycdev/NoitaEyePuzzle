"""Generate the high-resolution replication. Run via python3 -B."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path
import io
import os
import struct
import subprocess
import time

from audit import check_text,independent
from generate import label
from model import CELLS, TMP, L, D, scores, stream, plan, save, receipt

REC = struct.Struct('<BHIHBBBBBII')
assert REC.size==22
BIN = TMP/'fast'


def inputs(m,lang,relax=False,custom=None):
    # For ciphertext classes, the first divergent letter prints at
    # distinct reader slots. Class representatives are precomputable.
    events = set()
    for (p,q),s in L.SPRE.items():
        for c in range(s+1,min(L.LENS[p],L.LENS[q])):
            if L.eligible(p,q,c):
                def rep(t):
                    return min([t]+[u for u in range(t) if L.SPRE[u,t]>=c])
                a,b=sorted((rep(p),rep(q)))
                assert a!=b
                events.add((a,b,c))
    book,alpha = L.TEXT[lang]
    (TMP/lang).write_bytes(bytes(book))
    path=custom[0] if custom else TMP/(('short_' if relax else '')+m+lang)
    with path.open('w') as f:
        def line(*z):
            print(*z,file=f)
        line(len(alpha),*(x-1 for x in L.LENS))
        line(*D)
        for (_,p,a,q,b,w),need in zip(L.ATLAS,L.EYE_RC):
            line(p,a,w,need,*([q,b] if relax else []))
        line(len(events))
        for ev in sorted(events):
            line(*ev)
        ks=list(product(range(1,5),range(1,5),[4] if m=='five' else range(1,5)))
        count=custom[1] if custom else 1
        line(len(ks)*count)
        for k,h in product(ks,range(count)):
            ids,ed,req,_=plan(m,k)
            extra={}
            if custom:
                ids,extra=custom[2](ids,h)
            line(*k)
            for p,row in enumerate(ids):
                links=[]
                for c,z in enumerate(row[1:],1):
                    q,t=divmod(z,1000)
                    if (q,t)!=(p,c):
                        assert (q,t)<(p,c)
                        if any(a<=c<a+w for a,w in ed.get(p,())):
                            assert q<p
                        links.append((q,c,t))
                for group in [links,[(q,c,c) for q,c in req.get(p,())]+extra.get(p,[]),ed.get(p,[])]:
                    line(len(group))
                    for link in group:
                        line(*link)
    return len(events)


def masks(rows):
    return tuple(sum((rows[p][c]!=rows[q][c])<<(c-i) for c in range(i,j+1))
                 for p,q,i,j in [(0,1,25,49),(6,8,21,42)])


def verify(pipe,m,lang,rec=REC,atlas=None,additional=None,count=100):
    n=len(L.TEXT[lang][1])
    for _ in range(count):
        k=tuple(pipe.read(3))
        s=list(pipe.read(83))
        a=list(pipe.read(n))
        b=list(pipe.read(n))
        assert sorted(s)==list(range(83)) and min(s[:n])>=n
        tx=[list(pipe.read(length-1)) for length in L.LENS]
        check_text(tx,m,k,atlas)
        record=rec.unpack(pipe.read(rec.size))
        # Replay using the original W767 gather, and compare W773 scores.
        from operator import itemgetter
        gathers=[]
        for x,(i,j) in enumerate(zip(a,b)):
            g=s[:]
            g[i],g[j]=g[j],g[i]
            assert x not in g[:n]
            gathers.append(itemgetter(*g))
        from model import encode
        rows=encode(tx,dict(slots=list(range(n)),U=gathers))
        if additional:
            additional(tx,k,rows,record)
        assert scores(rows)==independent(rows)==record[:7]
        assert masks(rows)==record[9:11]
        assert record[7]==k[-1] and record[8]==sum(rows[6][t]!=rows[8][t] for t in range(25,43))
        assert L.shared_prefix(rows)==L.SPRE
        if rec==REC:
            assert L.s5(rows)==1
        else:
            assert record[11]==sum(int(L.iso(rows[p][i:i+w],rows[q][j:j+w]))<<h
                                   for h,(_,p,i,q,j,w) in enumerate(L.ATLAS))


def run(arg):
    c,count,tag,*atlas=arg
    m,lang,a=c
    relax=tag=='short'
    rec=struct.Struct('<BHIHBBBBBIII') if relax else REC
    seed=stream(tag,*c).getrandbits(64)
    dest=TMP/(tag+'_'+label(c)+'.dat')
    t=time.monotonic()
    pipe=io.BytesIO(subprocess.check_output([(TMP/'short' if relax else BIN),TMP/(('short_' if relax else '')+m+lang),TMP/lang,str(seed),str(a),str(count),dest]))
    elapsed=time.monotonic()-t
    verify(pipe,m,lang,rec,*atlas)
    panel,packet,redraw=map(int,pipe.read().split())
    assert dest.stat().st_size==count*rec.size
    result=dict(n=count,seed=seed,seconds=round(elapsed,4),verified=100,panels=panel,packets=packet,
                swaps=redraw,file=dest.name,**receipt(dest))
    print(tag,label(c),round(elapsed,3),'s',flush=True)
    return label(c),result


if __name__=='__main__':
    begin=time.monotonic()
    env=dict(os.environ,TMPDIR=str(TMP),CLANG_MODULE_CACHE_PATH=str(TMP/'modules'))
    subprocess.run(['clang++','-std=c++17','-O3',Path(__file__).with_name('fast.cpp'),'-o',BIN],
                   env=env,check=True)
    events={inputs(m,l) for m,l in product(('P','one','five'),('EN','FI'))}
    assert len(events)==1
    with ThreadPoolExecutor(max_workers=2) as pool:
        pilots=dict(pool.map(run,[(c,20000,'bench') for c in [('P','EN',75),('five','FI',100)]]))
        t=max(r['seconds'] for r in pilots.values())
        size=next(n for n in (800000,400000,160000) if t*n*9/20000<=2400 or n==160000)
        # Exact regeneration on hosts with different timing.
        if os.environ.get('W780_REPLAY')=='1':
            size=800000
        print('projection',t*size*9/20000,'s, n=',size,flush=True)
        cells=dict(pool.map(run,[(c,size,'precision') for c in CELLS]))
    save('precision',dict(s2_pairs=events.pop(),pilot=pilots,nref=size*15//16,nown=size//16,
                          cells=cells,elapsed=round(time.monotonic()-begin,3)))

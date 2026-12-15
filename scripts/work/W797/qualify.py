"""Old join, exact finite controls and the 16 smaller null scans."""
from common import *
import math

def old():
    a,b,c=[json.loads((f.OUT/(name+'.json')).read_bytes())
           for name in ('rank','rankcheck','rank_controls')]
    assert a['count']==a['want']==b['count']==b['want']==L
    assert a['order']==b['order']==ORDER
    assert a['tags']==b['tags'] and a['tags'][-2:]==[['eyes',9],['eyes',82]]
    assert a['totals']==b['totals'] and len(a['totals'])==68
    for q in a['totals']:
        assert q[0]==L and q[15]==0 and len(q)==18
        assert all(i>=j for i,j in zip(q[:15],q[1:16]))
        for i,k in enumerate(q[1:3]):
            assert k*(k-1)//2<=q[i+16]<=sum_interval(L-k,L)
    assert c['delays']==1<<26 and c['seam']==204 and c['triples']==83*82**2
    assert len(c['cases'])==72 and c['delays']+83+31*81==L
    assert [(z[1],z[2],z[3]) for z in a['totals'][-4:]]==[
        (18921,26,0),(19023,15,0),(19220,26,0),(19150,19,0)]
    assert all([t[-1] for t in c['cases'][i:i+3]][::2]==[0,(1<<26)-1]
               for i in range(0,72,3))
    return dict(interval=[0,L],rows_compared=68,eyes=a['totals'][-4:],
                controls=len(c['cases']),seam=c['seam'])

def geometry():
    edges=f.TIES['trim_edges']
    paths=sorted((p,q,b-a,a+1,b+1) for (p,a),(q,b) in edges)
    runs=[]
    for p,q,k,a,b in paths:
        if runs and runs[-1][0]==p and runs[-1][2]==q and (
                runs[-1][1]+runs[-1][-1],runs[-1][3]+runs[-1][-1])==(a,b):
            runs[-1][-1]+=1
        else:
            runs.append([p,a,q,b,1])
    assert len(runs)==15 and list(map(tuple,runs))==f.SPANS
    assert [i+1 for i in sorted(range(15),key=lambda j:-runs[j][-1])]==ORDER
    used=set()
    for p,a,q,b,n in SEQ[:3]:
        support={(p,a+i) for i in range(n)} | {(q,b+i) for i in range(n)}
        assert not used.intersection(support)
        used.update(support)
    return runs

def math_checks():
    order=f.check_order()
    assert f.l.G==16807 and f.P==P and 1 not in order.values()
    for prime,residue in order.items():
        assert all(prime%i for i in range(2,math.isqrt(prime)+1))
        assert pow(residue,prime,P)==1
    assert state(N)==state(0)==234899046 and state(N-1)*16807%P==state(0)
    assert state(L-1)*16807%P==state(L)
    lists=[[x for x in range(83) if x!=g] for g in range(83)]
    ties=0
    for bar,r,s in it.product(range(83),range(82),range(82)):
        prev=lists[bar][r]
        x=lists[prev][s]
        possible={lists[r][s],lists[r+1][s]}
        if r==s:
            assert possible=={r,r+1} and x!=prev
            ties+=1
        else:
            assert possible=={s+(s>r)}=={x}
    return dict(order=order,ties=ties,triples=83*82**2,
                states={h:state(h) for h in (0,L-1,L,N-1,N)})

def slow_compare(scanners,yy,left,n):
    counts=[[0]*32 for _ in range(4)]
    words=[]
    for h in range(left,left+n):
        for cell,q in enumerate(counts):
            _,flags=local_maps(yy[cell//2],h%N,cell%2)
            for i in range(1+(flags+[False]).index(False)):
                q[i]+=1
                q[i+16]+=h%N
            if any(flags[:2]):
                words.append(flags_word(h%N,cell,flags))
    for scanner in scanners:
        scanner.load(yy)
        assert scanner.scan(left,left+n)==(counts,encode(words))
    return dict(interval=[left,left+n],counts=counts)

def practice(scanners,eyes):
    lengths=list(map(len,eyes))
    cases=[]
    seams=[]
    points=[L-1,L,N-1,0,N-81,L+1,N-2,1]
    samples=[]
    for i,(lang,stop,start,typ) in enumerate(it.product(('EN','FI'),f.STOPS,(1,3),(0,1))):
        for j in range(2):
            r=rng('practice',i,j)
            phase=r.randrange(L,N)
            # Successive blocks cover both sides of both joins in each direction.
            if j==0:
                phase=points[(i//2)%8]
            delay=(phase-stop-(32-start)*81)%N
            B=f.DECKS[stop]
            cell=2*(stop!=9)+typ
            assert (stop,start,delay) in list(aliases(cell,phase))
            text,draws=f.packet(lang,start,lengths,r)
            z,keys,_=f.internal(text,lang,B,start,r)
            m=list(f.mask_rows(stop,delay,82,typ,max(lengths)-start))
            wires=[p[:start]+body for p,body in zip(eyes,f.print_cards(B,start,z,82,m))]
            assert physical(B,start,wires,m)==z
            assert all(full_maps(z,start)) and not any(f.conflicts(z,start))
            yy=pair_ranks(wires,f.DECKS,0)
            assert yy==pair_ranks(wires,f.DECKS,1)
            slots,flags=local_maps(yy[cell//2],phase,typ)
            assert all(flags)
            assert all(B[x]==z[p][c-start] for p,row in enumerate(slots)
                       for c,x in enumerate(row) if x is not None)
            for scanner in scanners:
                scanner.load(yy)
                counts,words=scanner.scan(phase,phase+1)
                assert counts[cell]==[1]*16+[phase]*16
                assert flags_word(phase,cell,flags) in decode(words)
            bad=local_maps(yy[cell//2],(phase+1)%N,typ)[1]
            cases.append([lang,stop,start,typ,phase,delay,draws,keys,sum(bad),sum(map(len,z))])
            if j==0 and phase in (L-1,L,N-1,0) and i<8:
                seams.append(slow_compare(scanners,yy,(L if phase in (L-1,L) else N)-3,7))
            if j and i<2:
                samples.append(yy)
    # A row just across the raw period must return the same answer, including sums.
    for phases in ((L-1,L),(N-1,0)):
        for phase in phases:
            assert {z[3] for z in cases if z[4]==phase}=={0,1}
    timings=[]
    for scanner,yy in zip(scanners,samples):
        scanner.load(yy)
        t=time.monotonic()
        scanner.scan(L,L+2**21)
        timings.append((time.monotonic()-t)*(N-L)/2**21)
    assert max(timings)<3650
    return cases,seams,timings

def nulls(scanners,eyes):
    out=[]
    for tag,rows,decks in f.nulls(eyes):
        left=rng('null',tag).randrange(L,N-SMALL+1)
        yy=pair_ranks(rows,decks,0)
        assert yy==pair_ranks(rows,decks,1)
        results=[]
        for scanner in scanners:
            scanner.load(yy)
            results.append(scanner.scan(left,left+SMALL))
        assert results[0]==results[1]
        q,h=results[0]
        out.append(dict(tag=tag,left=left,size=SMALL,counts=q,sha256=signature(h)))
    assert len(out)==16
    return out

if __name__=='__main__':
    tic=time.monotonic()
    prior=old()
    g=geometry()
    checks=math_checks()
    scanners=[Scanner(i) for i in range(2)]
    eyes=f.inputs()
    cases,seams,timings=practice(scanners,eyes)
    print('Projected seconds',timings,flush=True)
    split=time.monotonic()
    controls=nulls(scanners,eyes)
    dump('controls',dict(old=prior,spans=g,order=ORDER,math=checks,practice=cases,
                         seams=seams,projection=timings,nulls=controls,
                         practice_seconds=split-tic,null_seconds=time.monotonic()-split))
    print('All checks passed',time.monotonic()-tic)

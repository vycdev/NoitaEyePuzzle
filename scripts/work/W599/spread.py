"""Finite edit census. See WORK_W599 for local compilation."""
import ctypes as ct
import json,time
from trial import OUT,BULK,A,LENGTHS,MENU,books,run,setup

Int = ct.c_int
Long = ct.c_int64
sweep = ct.CDLL(str(BULK/'delta.dylib')).sweep
sweep.argtypes = [Int,ct.POINTER(Int),Int,Int,Int,ct.POINTER(Long),
                  ct.POINTER(Long),ct.POINTER(Long),ct.POINTER(Int)]
sweep.restype = None


def trajectory(row,k,dec):
    h,s = setup(k)
    states = [h]
    out = []
    for v in row:
        a,b,c,d = states[-1]
        z = (v+(-s if dec else s)*(a+b*c))%83
        out.append(z)
        r = (z if dec else v) if k[2]=='x' else (v if dec else z)
        states.append((b,c,d,(a+d*d+r)%83))
    return states,tuple(out)


def replay(row,k,dec,i,delta):
    base,out = trajectory(row,k,dec)
    bad = row[:i]+((row[i]+delta)%83,)+row[i+1:]
    alt,other = trajectory(bad,k,dec)
    assert other[:i]==out[:i] and other[i]==(out[i]+delta)%83
    assert out[i+1:i+2]==other[i+1:i+2]
    first = next((j for j in range(i+1,len(base)) if base[j]==alt[j]),None)
    if first is not None:
        assert base[first:]==alt[first:] and out[first:]==other[first:]
    return (first-i-1 if first else None),sum(a!=b for a,b in zip(out[i+1:],other[i+1:]))


def collect(packets,k,dec,limit):
    counts,changed,merged = (Long*5)(),(Long*136)(),(Long*136)()
    events = (Int*(3*135*82+1))()
    records = []
    for r,rows in enumerate(packets):
        for p,x in enumerate(rows):
            y = run(x,k,False)[0]
            row = y if dec else x
            states,out = trajectory(row,k,dec)
            assert out==(x if dec else y)
            h = list(states[0])+[v[-1] for v in states[1:]]
            direction = setup(k)[1]*(-1 if dec else 1)
            reads_output = (k[2]=='x')==dec
            before = counts[2]
            sweep(len(row),(Int*len(h))(*h),direction,reads_output,limit,
                  counts,changed,merged,events)
            if limit==1 and p==0:
                assert counts[2]-before==sum(replay(row,k,dec,i,1)[1] for i in range(len(row)))
            j = 0
            while events[j]!=-1:
                i,t,lag = events[j:j+3]
                assert replay(row,k,dec,i,t)[0]==lag
                records.append([r+1,p,i,t,lag])
                j+=3
    assert counts[2]==sum(changed) and changed[1]==0 and len(records)==sum(merged)
    return dict(counts=counts[:],changed=changed[1:135],merges=records)


def forced():
    # Build a valid source path from the actual seed to B,C,D=7,0,1.
    # Singular maps use the same -mask rule in either direction.
    for k,dec in [('L+x',True),('R+x',True),('L-y',False),('R-y',False)]:
        row = ()
        for target in [7,0,1,0,3,4,5,6,7]:
            a,b,c,d = trajectory(row,k,dec)[0][-1]
            row += ((target+b*c-d*d)%83,)
        assert replay(row,k,dec,2,81)==(4,1)
        assert replay(row,k,dec,2,80)[0]!=4


def main():
    start = time.perf_counter()
    forced()
    result = {}
    trial = json.loads((OUT/'trial.json').read_text())
    for lang in ['EN','FI']:
        sections = books(lang)
        packets = []
        for s in sections:
            assert len(s)//9>=135
            packets.append([tuple(map(A.index,s[j*len(s)//9: j*len(s)//9+n-1]))
                            for j,n in enumerate(LENGTHS)])
        ref = [[tuple(map(A.index,s[:n-1])) for s,n in zip(sections,LENGTHS)]]
        for k in MENU:
            base = collect(ref,k,True,1)
            old = trial['dev'][lang][k]
            assert base['changed']==old['changes_by_lag']
            assert base['counts'][:3]==[old['counts'][a] for a in ('edits','later','changed')]
            for dec in [True,False]:
                name = lang+'_'+k+('_wire' if dec else '_source')
                r = result[name] = collect(packets,k,dec,82)
                print(name,r['counts'],len(r['merges']),flush=True)
    seconds = time.perf_counter()-start
    print(seconds)
    (OUT/'spread.json').write_text(json.dumps(dict(seconds=seconds,arms=result),
                                            separators=(',',':'))+'\n')


if __name__=='__main__':
    main()

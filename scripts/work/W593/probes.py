"""Nonlinear controls for every column count profile."""
from columns import ix,fast
from itertools import product,accumulate
from run import OUT,rng,ctypes,json,time
from subsets import witness
from checks import register

probe=ctypes.CDLL('generated/work_W593/probes.dylib')
lengths=[98,102,117,101,136,123,118,119,113]


def profiles(tail):
    ends=[1,7,10,14,15,16,20,21,24,25,26] if tail else [1,26]
    for v in product(*(range(hi-lo+1) for lo,hi in zip([0]+ends,ends))):
        if not sum(v):continue
        pos=dict(zip(ends,accumulate(v)))
        lens=[]
        for i in ix:
            blocks,residue=divmod(lengths[i]+1,26)
            lens.append(blocks*pos[26]-v[0]+(pos[residue] if tail else 0))
        assert min(lens)>=2 and lens==sorted(lens)
        yield lens


def plant(n,R):
    t=bytes(R.choices(range(83),k=n-2))
    # i^2=-1, multiply by i before adding each coefficient.
    a,b=3,1
    for v in t:a,b=v-b,a
    return t+bytes([(4+b)%83,(11+a)%83])


def main():
    start=time.perf_counter()
    out={}
    for tail in [0,1]:
        R=rng('extension',tail)
        tested=singular=full=other=0
        for lens in profiles(tail):
            t=[plant(n,R) for n in lens]
            assert probe.both(b''.join(t),(ctypes.c_int*9)(*lens))==3
            equal=len({n%4 for n in lens})==1
            singular+=equal
            tested+=1
            if equal or tested%128==1 or (tested-singular)%128==1:
                full+=1
                assert all(register(v,(1,0,1),(3,1),83)==(11,4) for v in t)
                assert fast(t,0)==fast(t,1)==3
                j=next(j for j in range(1,9) if any((lens[j]-n)%4==0 for n in lens[:j]))
                t[j]=t[j][:-1]+bytes([(t[j][-1]+1)%83])
                assert register(t[j],(1,0,1),(3,1),83)==(12,4)
                val=fast(t,0)
                assert val==fast(t,1)
                if val:
                    assert val==witness(t)[0]
                    other+=1
        assert (full-singular)*128>=tested-singular
        out[tail]=dict(profiles=tested,singular=singular,full=full,changed_other_hits=other)
        print(out[tail],flush=True)
    out.update(seconds=time.perf_counter()-start)
    (OUT/'probes.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':main()

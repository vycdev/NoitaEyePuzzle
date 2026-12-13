"""Independent regeneration and inspection of all alphabetic ambiguity witnesses."""
from draws import *
import tree
import certificate
from collections import Counter
import subprocess
import time

def make(i,j,n,z,d):
    assert len(z)==9 and list(map(len,z))==[m-1 for m in LENGTHS]
    # Position-only inverse. No call to either standard codec.
    out=[]
    original=[]
    for k in (i,j):
        a,b=running.PAIRS[k]
        jumps=bytes((a*x+b)%82 for x in range(82))
        rows=[bytes([0])+certificate.convert(r,(jumps,True)) for r in z]
        assert max(map(max,rows))<n
        out.append(rows)
        wire=[certificate.encode(r,(jumps,False)) for r in rows]
        assert list(map(certificate.unclock,wire))==list(map(bytes,z))
        packet_shape(list(map(list,wire)))
        original.append(wire)
    assert original[0]==original[1]
    assert sum(x!=y for p,q in zip(*out) for x,y in zip(p,q))==d>20
    # Retain exact unclocked labels for replay outside the randomized implementation.
    return b''.join(map(bytes,z))


def main():
    start=time.process_time()
    codes={}
    status=Counter()
    for name,file in [('ambiguity','ambiguity'),('loops','loops')]:
        rows=read(OUT/(file+'.json'))['rows']
        data=''.join(f"{i} {j} {n} {rng_for('W594',name,i,j,n).getrandbits(64)}\n" for i,j,n,*_ in rows)
        raw=subprocess.check_output([BULK/name],input=data,text=True)
        assert len(raw.splitlines())==len(rows)
        for row,line in zip(rows,raw.splitlines()):
            i,j,n,*_,d=row
            parts=list(map(int,line.split()))
            assert parts[:len(row)-1]==row[:-1]
            flat=parts[len(row)-1:]
            if not d:
                assert not flat
                continue
            z=[]
            for m in LENGTHS:
                z.append(bytes(running.mix(flat[:m-1],running.PAIRS[i])))
                del flat[:m-1]
            assert not flat
            codes[i,j,n]=make(i,j,n,z,d)
            status[name,n]+=1
        print(name,status,flush=True)
    for i,j,n,num,length,hit in read(OUT/'tree.json')['rows']:
        f,g=[{x:(s*x+t)%82 for x in range(n)} for s,t in (running.PAIRS[i],running.PAIRS[j])]
        store,nodes=tree.longest(f,g,82)
        assert nodes==num and sum(t[0] for t in store)==length
        rng=rng_for('W594','component-tree',i,j,n)
        for trial in range(hit[0]):
            rows=[]
            for m in LENGTHS:
                seq=b''
                for t in store:
                    seq=tree.weave(seq,tree.realize(t,rng),rng)
                rows.append(seq[:m-1])
        codes[i,j,n]=make(i,j,n,rows,hit[1])
    final=read(OUT/'align.json')
    codes[48,50,29]=make(48,50,29,final['rows'],final['dist'])
    rejected={(i,j,n) for i,j,n,a,b in read(OUT/'counts.json')['rows'] if max(a,b)<135}
    universe={(i,j,n) for i in range(64) for j in range(i+1,64) for n in (26,29)}
    assert codes.keys()==universe-rejected
    assert all(n==26 or (i,j,26) in rejected for i,j,n in rejected)
    blob=b''.join(codes[k] for k in sorted(codes))
    (BULK/'witnesses.bin').write_bytes(blob)
    write(OUT/'witnesses.json',dict(cpu=time.process_time()-start,size=len(blob),sha256=digest(blob),
          keys=sorted(codes),stride=1018))
    print(len(codes),len(rejected))

if __name__=='__main__':
    main()

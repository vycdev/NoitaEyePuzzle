"""Minimum edits to an alphabet-only rival, with and without requiring text identity."""
from draws import *
import subprocess, time, itertools, hashlib
start=time.process_time()
cases=generate(sources()[0],'development',False)
jobs=[]
for a in [0,7,28,63]:
    jobs.append([3,1,a,a+1,5,0,1,1,2,1])
for c in cases:
    job=[running.PALETTES[c['language']],9,0,64]
    for b in c['plain']:job.extend([len(b)-1,*b[1:]])
    jobs.append(job)
def run(args):
    lines=subprocess.check_output([str(BULK/'edits')]+args,input='\n'.join(' '.join(map(str,j)) for j in jobs),text=True).splitlines()
    native=float(lines.pop())
    print(native,flush=True)
    return iter(lines),native
left,t=run([])
right,u=run(['reverse'])
records=[]
sha=hashlib.sha256()
for i,job in enumerate(jobs):
    for a in range(job[2],job[3]):
        for same in [False,True]:
            scores=list(map(int,next(left).split()))
            assert scores==list(map(int,next(right).split())) and scores[a]==-1
            text=list(map(int,next(left).split()))
            k=running.PAIRS[a]
            if i<4:
                correct=[100]*64
                correct[a]=-1
                for x in itertools.product(range(3),repeat=5):
                    z=running.mix(x,k)
                    cost=hamming([x],[job[5:]])
                    for j,q in enumerate(running.PAIRS):
                        y=audit.scan(z,*q,True)
                        if max(y)<29 and (not same or list(x)==y):
                            correct[j]=min(correct[j],cost)
                assert scores==correct
                continue
            c=cases[i-4]
            h=c['key'][2]
            edited=[]
            assert len(text)==1018 and max(text)<job[0]
            sha.update(bytes(text))
            for n in LENGTHS:
                edited.append([h]+text[:n-1])
                text=text[n-1:]
            cost,b=min((v,j) for j,v in enumerate(scores) if j!=a)
            assert cost==hamming(edited,c['plain'])
            wire=emit(edited,(*k,h))
            rival=(*running.PAIRS[b],h)
            alt=audit.invert(wire,rival)
            assert max(map(max,alt))<29 and (not same or alt==edited)
            assert wire==audit.forward(edited,(*k,h))==emit(alt,rival)==audit.forward(alt,rival)
            records.append([i-4,a,int(same),cost,b,hamming(alt,edited),samples.full(wire),scores])
assert list(left)==list(right)==[]
for i in range(4):
    for mode in [0,1]:
        subset=[r for r in records if r[0]==i and r[2]==mode]
        print(i,mode,min(r[3] for r in subset),max(r[3] for r in subset),sum(r[6] for r in subset),min(r[5] for r in subset))
write(OUT/'edits.json',dict(records=records,tiny=504,sha256=sha.hexdigest(),cpu=[t,u,time.process_time()-start]))

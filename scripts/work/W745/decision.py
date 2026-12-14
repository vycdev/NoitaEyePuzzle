"""Run once in the repository root after prepare745.py and controls.

Advance bytes cross an anonymous pipe only. Neither this program nor
the native solver writes a witness, table or anonymous reader sequence.
"""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
import time
from prepare745 import G,O,payload,prior

def verify(wires,block,t0,advances=None,plant=None):
    """No prefix-tree or interval code. Read every physical event.

    First use a list of cards and direct swaps. Re-encode with a map of
    card to position, moving slot locations instead of permuting cards.
    """
    assert (plant is None)!=(advances is None)
    dr,step,lo,i=block
    f=1+2*(i//2)
    s=234899046
    p=2147483647
    d=list(range(83))
    moves=[]
    for a in range(82,0,-1):
        s=(16807*s)%p
        b=(a*s+(p-1)//2)//p
        d[a],d[b]=d[b],d[a]
        moves.append((a,b))
    moves=moves[::dr]
    allowed={1+(lo-1+n*step)%82 for n in range(37)}
    assert len(allowed)==37
    function={}
    hits=Counter()
    other=defaultdict(set)
    last_owner={}
    branches=defaultdict(set)
    prefixes=set()
    slots=[]
    zero=full=wraps=events=num=cross=0
    for m,line in enumerate(wires):
        assert d[74+m]==line[0]
        if f==3: assert line[1:3]==[66,5]
        pack=d[:]
        if i%2:
            j=pack.index(line[f-1])
            pack[0],pack[j]=pack[j],pack[0]
        def run(start,amount):
            for t in range(start,start+amount):
                a,b=moves[t%82]
                if b:
                    pack[a],pack[b]=pack[b],pack[a]
        run(0,t0)
        t=t0
        prev=0
        seq=[]
        for j in range(f,len(line)):
            r=pack.index(line[j])
            assert r in allowed
            pack[0],pack[r]=pack[r],pack[0]
            seq.append(r)
            events+=1
            if j+1==len(line):break
            key=(prev,r)
            k=advances[num] if plant is None else plant[83*prev+r]
            assert 0<=k<=82
            assert function.setdefault(key,k)==k
            hits[key]+=1
            if key in last_owner and last_owner[key]!=m:cross+=1
            last_owner[key]=m
            other[r].add(k)
            prefix=tuple(seq)
            prefixes.add(prefix)
            branches[key].add(prefix)
            zero+=k==0
            full+=k==82
            wraps+=t//prior.P!=(t+k)//prior.P
            run(t,k)
            t+=k
            prev=r
            num+=1
        slots.append(seq)
    assert advances is None or num==len(advances)
    # Position changes are applied in independent turn-sized products.
    def product(offset,length):
        image=list(range(83))
        for k in range(offset,offset+length):
            a,b=moves[k%82]
            if b:
                image=[b if x==a else a if x==b else x for x in image]
        return image
    turn=product(0,82)
    warm=list(range(83))
    for _ in range(t0//82): warm=[turn[x] for x in warm]
    tail=product(0,t0%82)
    warm=[tail[x] for x in warm]
    for m,seq in enumerate(slots):
        out=[d[74+m]]+([66,5] if f==3 else [])
        pos=[d.index(c) for c in range(83)]
        if i%2:
            a,b=out[-1],d[0]
            pos[a],pos[b]=pos[b],pos[a]
        pos=[warm[x] for x in pos]
        prev=0
        t=t0
        for j,r in enumerate(seq):
            c=pos.index(r)
            out.append(c)
            held=pos.index(0)
            pos[held],pos[c]=r,0
            if j+1<len(seq):
                k=function[prev,r]
                image=product(t%82,k)
                pos=[image[x] for x in pos]
                prev=r
                t+=k
        assert out==wires[m]
    return dict(phase=t0,events=events,advances=num,visits=len(prefixes),
                unique=len(function),distinct=len(other),
                changed=sum(len(s)>1 for s in other.values()),wraps=wraps,
                zero=zero,full=full,cross=cross,
                repeat_count=num-len(function),repeating_pairs=sum(v>1 for v in hits.values()),
                repeated_across_prefixes=sum(len(v)>1 for v in branches.values()),
                largest_multiplicity=max(hits.values()),frames=9*f)

def plant_check():
    from controls import samples
    total=0
    for row in samples():
        dr,i,step,lo,t,L=row[:6]
        plant=row[6:6+6889]
        n=1+2*(i//2)+L
        body=row[6+6889:]
        wires=[body[j:j+n] for j in range(0,len(body),n)]
        v=verify(wires,(dr,step,lo,i),t,plant=plant)
        assert v['changed'] and v['full'] and v['zero'] and v['wraps']==9
        total+=v['events']
    assert total==16704
    print('independent forward events',total,'cpu',round(time.process_time(),5))

def decide():
    data=payload()
    wires=[list(map(int,s.split()))[1:] for s in data.splitlines()]
    receipt=json.loads((O/'split.json').read_text())
    for name,digest in receipt['hashes'].items():
        assert hashlib.sha256((G/name).read_bytes()).hexdigest()==digest
    assert max(receipt['prior_cpu'].values())<300
    blocks=[list(map(int,row.split()[:4])) for row in (G/'phases').read_text().splitlines()[1:]]
    order=[tuple(map(int,row.split())) for row in (G/'order').read_text().splitlines()]
    assert order==sorted(order,key=lambda r:(r[2]-r[1],r[0],r[1]))
    assert len(order)==1062 and sum(h-l+1 for _,l,h in order)==43955
    read,write=os.pipe()
    # Fewer than 1,027 witness bytes. Pipe capacity exceeds one packet.
    with os.fdopen(read,'rb') as pipe:
        with subprocess.Popen([G/'decide',str(write)],stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE,pass_fds=(write,),text=True) as proc:
            os.close(write)
            proc.stdin.write(data)
            proc.stdin.close()
            rows=[]
            summary=None
            verification=None
            for line in proc.stdout:
                key,*fields=line.split()
                if key=='verified':
                    summary=list(map(int,fields))
                elif key=='range':
                    b,l,h=map(int,fields[:3])
                    assert (b,l,h)==order[len(rows)]
                    if fields[3]=='yes':
                        assert l<=summary[0]<=h
                        verification=verify(wires,blocks[b],summary[0],advances=pipe.read())
                        assert summary==list(verification.values())[:11]
                    rows.append(fields)
                    if len(rows)%10==0 or fields[3]=='yes':
                        print(len(rows),line.strip(),flush=True)
                else:
                    assert key=='end' and int(fields[0])==len(rows)
                    cpu=float(fields[1])
            assert proc.wait()==0
    assert cpu<1410
    starts=Counter()
    for b,l,h,status,*_ in rows:
        starts[status]+=int(h)-int(l)+1
    assert ('yes' in starts)==(verification is not None)
    info=dict(native_cpu=cpu,python_cpu=round(time.process_time(),6),
              intervals_visited=len(rows),intervals_remaining=len(order)-len(rows),
              initial_phases_rejected=51427,new_phases_rejected=starts['no'],
              unknown=43955-starts['no']-int(verification is not None),
              cuts=sum(int(r[4]) for r in rows),
              verified=verification)
    if verification:
        info['block']=blocks[int(rows[-1][0])]
    print(info)
    (O/'decision.json').write_text(json.dumps(info,indent=2)+'\n')
    with (O/'intervals.csv').open('w') as f:
        print('block,lo_tick,hi_tick,status,splits,restarts,discarded_splits,peak_depth,projections,count_updates,proof_leaves,physical_audits,cpu',file=f)
        for row in rows: print(*row,sep=',',file=f)
if __name__=='__main__':
    assert __debug__
    if sys.argv[1:]==['plants']:plant_check()
    elif sys.argv[1:]==['decision']:decide()
    else: raise SystemExit('specify plants or decision')

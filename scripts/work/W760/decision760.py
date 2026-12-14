"""W760 driver. Runs the native decision, keeps any witness in memory only.

The native program prints a verified witness's anonymous advances on one
stdout line; this driver feeds them to an independent replay (W745's
verify(), extended with the copy equalities) and never writes or logs them.
"""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import time
sys.path.insert(0,'scripts/work/W745')
from prepare745 import G,payload,prior
O=Path('results/work/W760')
RUNS={1:[(0,1,29,32),(0,1,37,49)],2:[(0,1,29,32),(0,1,37,49),(6,8,25,27),(6,8,29,31),(6,8,38,40)]}

def verify(wires,block,t0,advances=None,plant=None,copies=()):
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
    # W760: copied positions must read the same bank slot in both panels.
    for a,b,lo,hi in copies:
        for k in range(lo,hi+1):
            assert slots[a][k-f]==slots[b][k-f]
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


def decide():
    data=payload()
    wires=[list(map(int,s.split()))[1:] for s in data.splitlines()]
    receipt=json.loads(Path('results/work/W745_orig/split.json').read_text())
    for name,digest in receipt['hashes'].items():
        # Line endings normalised (files written on Windows in text mode).
        assert hashlib.sha256((G/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==digest
    blocks=[list(map(int,row.split()[:4])) for row in (G/'phases').read_text().splitlines()[1:]]
    order=[tuple(map(int,row.split())) for row in (G/'order').read_text().splitlines()]
    assert len(order)==1062 and sum(h-l+1 for _,l,h in order)==43955
    O.mkdir(parents=True,exist_ok=True)
    log=open(Path('generated')/'decide760.log','w')
    rows=[];verified={};summary={}
    t0=time.time()
    with subprocess.Popen([str(Path('generated')/'decide760.exe')]+sys.argv[2:],stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE,text=True) as proc:
        proc.stdin.write(data);proc.stdin.close()
        for line in proc.stdout:
            key,*fields=line.split()
            if key=='advances':
                tier=summary['tier']
                b=summary['block']
                v=verify(wires,blocks[b],summary['phase'],advances=list(map(int,fields)),copies=RUNS[tier])
                assert summary['values']==list(v.values())[:11]
                verified[tier]=dict(v,block=blocks[b])
                print('independent replay passed tier',tier,flush=True)
                log.write('independent replay passed tier %d\n'%tier)
                continue
            log.write(line);log.flush()
            if key=='verified':
                summary=dict(tier=int(fields[0]),block=int(fields[1]),phase=int(fields[2]),values=list(map(int,fields[2:])))
            elif key=='range':
                rows.append(fields)
                if len(rows)%25==0 or fields[4] in ('yes','cap','time'):
                    print(len(rows),line.strip(),flush=True)
            elif key in ('end','refusal','start'):
                print(line.strip(),flush=True)
        assert proc.wait()==0
    return rows,verified

def plants():
    """Copy replay on the eight C2 plants; wrongly declared copies must fail."""
    sys.path.insert(0,'scripts/work/W760')
    from controls760 import samples
    total=caught=0
    for row in samples():
        dr,i,step,lo,t,L,delayed=row[:7]
        plant=row[7:7+6889]
        f=1+2*(i//2);n=f+L
        body=row[7+6889:]
        wires=[body[j:j+n] for j in range(0,len(body),n)]
        total+=verify(wires,(dr,step,lo,i),t,plant=plant,copies=RUNS[2])['events']
        try: verify(wires,(dr,step,lo,i),t,plant=plant,copies=[(0,1,51,60)])
        except AssertionError: caught+=1
    print('python copy replay events',total,'shifted declarations refused',caught,'of 8')

if __name__=='__main__' and sys.argv[1:2]==['plants']:
    plants()
elif __name__=='__main__':
    assert __debug__
    rows,verified=decide()
    Path('generated/decide760_rows.json').write_text(json.dumps(dict(rows=rows,verified=verified)))

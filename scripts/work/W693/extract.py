"""Supply W693 stable extraction return constraints to two slot-domain checks."""
import csv
from collections import Counter
import itertools as it
import random
import subprocess
import time
import trial as t
import scatter

BIN=t.ROOT/'generated/work_W693/extract'


def banks(k):
    d,rows=t.materials(k.stop)
    pos,dest=scatter.materials(k.stop)
    num=k.order=='number'
    gather=[t.orient(rows[g if num else d.index(g)], k.direction) for g in t.I]
    send=[dest[g if num else pos[g]] for g in t.I]
    return gather,send


def payload(k,wire,other,gather,send,witness=None):
    n=len(gather)
    assert wire==other and all(x!=y for x,y in zip(wire,wire[1:]))
    visits=Counter()
    gather=gather.copy()
    forward=[]
    reverse=[]
    for g,h in zip(wire,other):
        p=scatter.powered(send[h],visits[h],k.direction=='inverse')
        q=gather[g]
        forward.extend(p)
        reverse.extend(q)
        if k.evolve=='square':
            visits[h]+=1
            gather[g]=bytes(q[x] for x in q)
    return ' '.join(map(str,[n,len(wire),*wire,*forward,*reverse,
                              int(witness is not None),*(witness or [])]))


def solve(proc,data,limit):
    proc.stdin.write(f'{len(data)} {limit}\n'+'\n'.join(data)+'\n')
    proc.stdin.flush()
    flags,packing,singles,passes,attempts=proc.stdout.readline().split()
    assert len(flags)==len(data)
    return flags,int(packing),int(singles),int(passes),int(attempts)


def keys():
    return [k for k in t.programs() if k.move=='extract' and k.selector=='label'
            and k.init=='reserved']


def controls(proc,rng):
    # All four-card resets and every length-four word, including full width.
    n=4
    stats=Counter()
    for evo in ('square','static'):
        k=keys()[0]._replace(evolve=evo,order='number',direction='direct')
        rows=[bytes([0]+rng.sample(range(1,n),n-1)) for _ in range(n)]
        dest=list(map(scatter.inverse,rows))
        jobs={a:[] for a in range(1,n)}
        for perm in it.permutations(range(n)):
            for ranks in it.product(range(1,n),repeat=4):
                wire=t.physical(k,b'',ranks,True,(bytes(perm),rows))[0]
                jobs[max(ranks)].append(payload(k,wire,wire,rows,dest,ranks))
        for lim,group in jobs.items():
            f,p,*_=solve(proc,group,lim)
            assert '0' not in f and p<=lim
            stats['tiny']+=len(group)
    # Construct an ABA return forcing slot 3, incompatible with 1..2.
    forced=[bytes([0,2,3,1])]*n
    data=[payload(k,[1,2,1],[1,2,1],forced,list(map(scatter.inverse,forced)))]
    assert solve(proc,data,2)[0]=='0' and solve(proc,data,3)[0]=='1'
    stats['boundary']+=1
    src=dict(t.texts())
    for k in keys():
        gather,send=banks(k)
        for kind in ('EN','FI','all','holes'):
            jobs=[]
            sites=rng.sample(range(1,83),37)
            for _ in range(3):
                if kind in src:
                    book=t.BOOKS[kind+'last']
                    a=rng.randrange(len(src[kind])-128)
                    ranks=bytes(book.index(c)+1 for c in src[kind][a:a+128])
                    lim=len(book)
                else:
                    ranks=bytes(sites+rng.choices(sites,k=91) if kind=='holes'
                                else list(range(1,83))+rng.choices(range(1,83),k=46))
                    lim=82
                custom=(bytes(rng.sample(range(83),83)),gather)
                mode=k._replace(order='number',direction='direct')
                wire=t.physical(mode,b'',ranks,True,custom)[0]
                jobs.append(payload(k,wire,wire,gather,send,ranks))
            f,p,*_=solve(proc,jobs,lim)
            assert '0' not in f and p<=(37 if kind=='holes' else lim)
            stats[kind]+=len(jobs)
    return stats


def audit(proc):
    before=time.monotonic()
    checks=controls(proc,random.Random(693))
    print(checks,flush=True)
    mid=time.monotonic()
    packet,other,_=t.packet()
    rows=[]
    counts=Counter()
    for k in keys():
        gather,send=banks(k)
        data=[payload(k,a[k.start:],b[k.start:],gather,send)
              for a,b in zip(packet,other)]
        for lim in (27,30,82):
            outcome=solve(proc,data,lim)
            flags,p,s,passes,tries=outcome
            rows.append([k.tag(),lim,*outcome])
            counts[str(lim)+'_panel_reject']+=flags.count('0')
            counts[str(lim)+'_packet_reject']+=('0' in flags)
            counts['returns_checked']+=tries
            if lim==82:
                assert '0' not in flags
                counts['packing_gt37']+=p>37
    with (t.OUT/'extract.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['program','limit','compatible_panels','disjoint','singletons',
                         'sweeps','return_tests'])
        writer.writerows(rows)
    answer=dict(checks=checks,counts=counts,seconds=dict(checks=mid-before,eyes=time.monotonic()-mid))
    t.save('extract.json',answer)
    print(answer)


if __name__=='__main__':
    with subprocess.Popen([str(BIN)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        try:
            audit(proc)
        finally:
            proc.stdin.close()
    assert proc.returncode==0

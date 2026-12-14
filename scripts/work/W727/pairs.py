"""Cross all stops and laws at panel boundaries. Also bound uninterrupted carry."""
import itertools
import math
import random
import signal
from independent import (LOCAL, packet, replay_groups, coalesce, indexed_rows, DEPTH, DELAY,
                         partitions, legal, forward, subprocess)
from model import *

HORIZON=200000
SPAN=HORIZON+140*LIMIT
NAMES='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()


def build(replay):
    flags=['-DREPLAY'] if replay else []
    exe=TMP/('pairs2' if replay else 'pairs1')
    subprocess.run(['clang++','-std=c++17','-O3','-Wall','-Wextra',*flags,
                    str(LOCAL/'pairs.cpp'),'-o',str(exe)],check=True)
    return exe


def check(exe):
    rng=random.Random(727)
    cases=[]
    for n in range(3,8):
        for k in range(1,n+1):
            keys=[a for a in partitions(n) if max(a)==k-1]
            for _ in range(8):
                graphs=[]
                for p in (1,2):
                    g=[0]*n
                    for a,b in itertools.combinations(range(n),2):
                        if rng.randrange(3)>0:
                            g[a]|=1<<b
                            g[b]|=1<<a
                    graphs.append([(g,1)])
                merged=[a|b for a,b in zip(graphs[0][0][0],graphs[1][0][0])]
                cases.append((packet(n,k,graphs),any(legal(merged,key) for key in keys)))
    tiny=len(cases)
    for k in (27,30):
        phrase=('THE WATER MOVES PAST THE TREES AND THE STONES' if k==27
                else 'TÄÄLLÄ JÄRVEN RANNALLA TUULI PUHALTAA JA VESI LIIKKUU')
        letters='ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'[:k-1]+' '
        for n in STOPS:
            key=[i%k for i in range(83)]
            rng.shuffle(key)
            groups=[]
            for j,pack in enumerate((True,False)):
                stop=n if pack else (9 if n!=9 else 82)
                tape=independent(stop,pack,20000)
                word,ends=forward(tape,100+j*17,-1,[letters.index(x) for x in phrase[j:]],key)
                g=graph(Indexed(tape).event,ends[0],word[0],[word[1:]])
                assert legal(g,key)
                groups.append([(g,1)])
            cases.append((packet(83,k,groups),True))
    data=''.join('100 '+s for s,_ in cases)
    lines=subprocess.run([exe],input=data,text=True,capture_output=True,check=True).stdout.splitlines()
    assert len(lines)==len(cases)
    cuts=0
    for (_,possible),line in zip(cases,lines):
        bins=list(map(int,line.split()[2:-1]))
        assert sum(bins)==1
        if not bins[0]:
            assert not possible
            cuts+=1
    return dict(tiny=tiny,plants=len(cases)-tiny,rejections=cuts)


def reach(rows,idx,tape,replay):
    # Maximum cursor after a completed subset determines the latest possible
    # hit of any subsequent label, since next occurrences are nondecreasing.
    m=len(rows)
    ends=[-1]*(1<<m)
    ends[0]=DELAY
    last=[0]*m
    def advance(i,p,frame):
        peak=0
        if replay:
            prev=-1 if frame==1 else 5
            for t in range(frame,len(rows[p])):
                x=rows[p][t]
                assert x!=prev
                j=tape.index(x,i)+1
                assert j-i<=LIMIT
                i,prev=j,x
                if t==3:
                    peak=i
        else:
            for t,x in enumerate(rows[p][frame:],frame):
                v=idx.hits[x]
                j=v[bisect.bisect_right(v,i)]
                assert j-i<=LIMIT
                i=j
                if t==3:
                    peak=i
        assert peak
        last[p]=max(last[p],peak)
        return i
    if replay:
        for mask in range(1<<m):
            for p in range(m):
                if not mask>>p&1:
                    n=mask|1<<p
                    ends[n]=max(ends[n],advance(ends[mask],p,1),advance(ends[mask],p,3))
    else:
        for mask in range(1,1<<m):
            ends[mask]=max(advance(ends[mask^(1<<p)],p,f)
                           for p in vertices(mask) for f in (1,3))
    return dict(states=len(ends),latest_hits=last,end=ends[-1],
                digest=hashlib.sha256(str(ends).encode()).hexdigest())


def carry_control():
    rng=random.Random(727)
    rows=[]
    for _ in range(5):
        row=[0,66,5]
        for j in range(14):
            row.append((row[-1]+1+rng.randrange(82))%83)
        rows.append(row)
    for pack in (False,True):
        tape=proposals(82,pack,100000)
        idx=Indexed(tape)
        latest=[0]*len(rows)
        final=0
        for perm in itertools.permutations(range(5)):
            for frames in itertools.product((1,3),repeat=5):
                i=DELAY
                for p,f in zip(perm,frames):
                    for t in range(f,len(rows[p])):
                        i=tape.index(rows[p][t],i)+1
                        if t==3:
                            latest[p]=max(latest[p],i)
                final=max(final,i)
        for replay in (False,True):
            result=reach(rows,idx,tape,replay)
            assert result['latest_hits']==latest and result['end']==final
    return 2*120*32


def prepare(replay):
    rows=scalar.rows() if replay else panels()
    groups=[[] for row in rows]
    cases=[]
    for n,pack in itertools.product(STOPS,(False,True)):
        tape=(independent if replay else proposals)(n,pack,SPAN)
        idx=Indexed(tape)
        # Verify the full gap bound, including starting and terminal segments.
        assert len(idx.hits)==83
        gap=max(max(b-a for a,b in zip([0]+L,L+[len(tape)+1])) for L in idx.hits.values())
        assert gap<=LIMIT
        carried=reach(rows,idx,tape,replay)
        print(n,pack,carried['end'],max(carried['latest_hits']),time.process_time(),flush=True)
        record=dict(stop=n,pack=pack,gap=gap,carry=carried)
        if n==83 and not pack:
            assert tape[:-1]==replacement[1:]
        else:
            if n==82 and not pack:
                replacement=tape
            cap=HORIZON+(n==82 and not pack)
            sizes=[]
            for group,row in zip(groups,rows):
                word=row[3:]
                if replay:
                    variants=replay_groups(tape,word,cap,DEPTH)
                else:
                    variants=coalesce(indexed_rows(idx,word,cap,DEPTH))
                assert sum(w for _,w in variants)==tape[:cap].count(word[0])
                sizes.append(len(variants))
                group.extend(variants)
            record.update(sizes=sizes)
        cases.append(record)
    return groups,cases


def main(name):
    replay=name=='second'
    exe=build(replay)
    start=time.perf_counter()
    before=time.process_time()
    signal.setitimer(signal.ITIMER_PROF,1190)
    controls=check(exe)
    controls['carry']=carry_control()
    print(controls,flush=True)
    groups,cases=prepare(replay)
    data=packet(83,37,groups)
    sizes=list(map(len,groups))
    roots=[sum(w for g,w in panel) for panel in groups]
    print(sizes,roots,time.process_time()-before,flush=True)
    allowed=1190-(time.process_time()-before)
    assert allowed>0
    child=subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    child.stdin.write(str(allowed)+' '+data)
    child.stdin.close()
    pairs=[]
    for p,r in itertools.combinations(range(9),2):
        line=child.stdout.readline().split()
        assert list(map(int,line[:2]))==[p,r],line
        bins=list(map(int,line[2:-1]))
        assert len(bins)==5 and sum(bins)==sizes[p]*sizes[r]
        cpp=float(line[-1])
        pairs.append(dict(pair=[NAMES[p],NAMES[r]],bins=bins))
        print(p,r,bins,cpp,flush=True)
    assert child.wait()==0
    cpu=time.process_time()-before
    assert cpp+cpu<1200
    save('pairs_'+name,dict(controls=controls,cases=cases,pairs=pairs,sizes=sizes,roots=roots,
         digest=hashlib.sha256(data.encode()).hexdigest(),python_cpu=cpu,cpp_cpu=cpp,
         wall=time.perf_counter()-start))


if __name__=='__main__':
    main(*sys.argv[1:])

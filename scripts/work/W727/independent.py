"""W727 C. Cross all independent-start groups. No selection, coloring or plaintext."""
from collections import Counter, defaultdict
from itertools import product, combinations
import math
import os
import random
import resource
import subprocess
from model import *
from controls import forward, legal, partitions
from orbit import LOCAL

DELAY=65535
ANCHORS=DELAY+3*LIMIT
DEPTH=24
MASK=(1<<64)-1


def build(replay):
    flags=['-DREPLAY'] if replay else []
    exe=TMP/('join2' if replay else 'join1')
    subprocess.run(['clang++','-std=c++17','-O3','-Wall','-Wextra',*flags,
                    str(LOCAL/'join.cpp'),'-o',str(exe)],check=True)
    return exe


def packet(n,k,groups):
    lines=[f'{n} {k} {len(groups)}']
    for panel in groups:
        lines.append(str(len(panel)))
        for g,weight in panel:
            lines.append(str(weight)+' '+' '.join(f'{v&MASK} {v>>64}' for v in g))
    return '\n'.join(lines)+'\n'


def parse(groups,line):
    values=line.split()
    m=len(groups)
    total=math.prod(sum(w for _,w in panel) for panel in groups)
    assert total==int(values[0])
    cuts=list(map(int,values[1:m+2]))
    assert sum(cuts)==total
    return dict(total=total,cuts=cuts[:-1],open=cuts[-1],nodes=list(map(int,values[m+2:-1])),
                cumulative_cpp_cpu=float(values[-1]))


def coalesce(events,n=83):
    # First-hit positions are monotone in delay. The groups need not be
    # contiguous for correctness: use the actual endpoint as the key.
    bundle={}
    for end,g in events:
        if end in bundle:
            old,count=bundle[end]
            bundle[end]=(tuple(x&y for x,y in zip(old,g)),count+1)
        else:
            assert len(g)==n
            bundle[end]=(g,1)
    return [bundle[t] for t in sorted(bundle)]


def indexed_rows(idx,word,limit,h):
    for root in idx.hits[word[0]]:
        if root>limit:
            break
        directed=[0]*83
        end=root
        for t,(x,j,m) in enumerate(trace(idx.event,root,word[0],word[1:]),1):
            if t==h:
                end=j
            directed[x]|=m
        yield end,undirected(directed)


def replay_groups(tape,word,limit,h):
    # Scan backwards over possible first hits, forward inside the panel.
    # Cache nothing from another root. Accumulate missing pairs by union.
    blocks=defaultdict(Counter)
    count=Counter()
    for i in range(limit-1,-1,-1):
        if tape[i]!=word[0]:
            continue
        j=i+1
        end=j
        g=[0]*83
        for t in range(1,len(word)):
            prev,x=word[t-1:t+1]
            assert x!=prev
            start=j
            while tape[j]!=x:
                z=tape[j]
                if z!=prev:
                    g[x]|=1<<z
                    g[z]|=1<<x
                j+=1
            j+=1
            assert j-start<=LIMIT
            if t==h:
                end=j
        count[end]+=1
        for v in range(83):
            blocks[end][v]|=~g[v]
    return [(tuple(~non[v] for v in range(83)),count[end]) for end,non in sorted(blocks.items())]


def small_oracle(n,k,groups,replay):
    keys=[key for key in partitions(n) if max(key)==k-1]
    result=[0]*(len(groups)+1)
    q,r=divmod(n,k)
    for choices in product(*groups):
        combined=[0]*n
        weight=math.prod(w for g,w in choices)
        for t,(g,w) in enumerate(choices):
            combined=[a|b for a,b in zip(combined,g)]
            pairs=[(i,j) for i,j in combinations(range(n),2) if not combined[i]>>j&1]
            if replay:
                chosen=[]
                for x in range(n):
                    if all((y,x) not in pairs for y in chosen):
                        chosen.append(x)
            else:
                chosen=set(range(n))-{x for x,y in pairs}
            if len(chosen)>k or len(pairs)<k*q*(q-1)//2+r*q:
                assert not any(legal(combined,key) for key in keys)
                result[t]+=weight
                break
        else:
            result[-1]+=weight
    return result


def controls(exe,replay):
    rng=random.Random(727)
    cases=[]
    for n in range(3,8):
        for k in range(1,n+1):
            for _ in range(6):
                tape=list(range(n))*3
                rng.shuffle(tape)
                idx=Indexed(tape*8)
                groups=[]
                for p in range(3):
                    word=[rng.randrange(n)]
                    for t in range(4):
                        word.append((word[-1]+1+rng.randrange(n-1))%n)
                    events=indexed_rows(idx,word,len(tape),2)
                    groups.append(coalesce(((end,g[:n]) for end,g in events),n))
                cases.append((n,k,groups))
    answers=subprocess.run([exe],input=''.join('1190 '+packet(*c) for c in cases),
                           text=True,capture_output=True,check=True).stdout.splitlines()
    assert len(answers)==len(cases)
    tally=Counter()
    for case,line in zip(cases,answers):
        stats=parse(case[-1],line)
        assert stats['cuts']+[stats['open']]==small_oracle(*case,replay)
        tally['tiny']+=1
        tally['tuples']+=stats['total']
        tally['open']+=stats['open']
    # Preserve the grouped path containing each actual known start and
    # require the Cartesian solver to leave that combination open.
    for n,pack,lang in product(STOPS,(False,True),('EN','FI')):
        alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if lang=='FI' else '')+' '
        text=('TÄNÄ AAMUNA LINNUT LAULAVAT JA AURINKO NOUSEE' if lang=='FI'
              else 'THE CHILDREN WALK ALONG THE RIVER AND LISTEN TO THE BIRDS')
        k=len(alphabet)
        key=[i%k for i in range(83)]
        rng.shuffle(key)
        tape=independent(n,pack,12000) if replay else proposals(n,pack,12000)
        idx=Indexed(tape)
        groups=[]
        for i in range(4):
            start=100*i+rng.randrange(50)
            plain=[alphabet.index(x) for x in text[i:]]
            word,ends=forward(tape,start,-1,plain,key)
            assert ends[0]<=2000
            panel=coalesce(indexed_rows(idx,word,2000,DEPTH))
            assert panel==replay_groups(tape,word,2000,DEPTH)
            pos=sorted({t for t,g in indexed_rows(idx,word,2000,DEPTH)}).index(ends[DEPTH])
            g,w=panel[pos]
            assert legal(g,key)
            groups.append([(g,w)])
        result=subprocess.run([exe],input='1190 '+packet(83,k,groups),text=True,capture_output=True,check=True)
        s=parse(groups,result.stdout)
        assert s['open']==s['total']
        tally['plants']+=1
    return tally


def datasets(n,pack,replay):
    length=ANCHORS+140*LIMIT
    tape=independent(n,pack,length) if replay else proposals(n,pack,length)
    rows=scalar.rows() if replay else panels()
    # Stronger global coverage check than just the first three calls.
    if replay:
        seen=[0]*83
        maximum=0
        for i,x in enumerate(tape,1):
            maximum=max(maximum,i-seen[x])
            seen[x]=i
        maximum=max(maximum,len(tape)+1-min(seen))
    else:
        idx=Indexed(tape)
        maximum=max(max(b-a for a,b in zip([0]+L,L+[len(tape)+1])) for L in idx.hits.values())
    assert maximum<=LIMIT
    permutations=sorted(range(9),key=lambda p:-len(rows[p]))
    groups=[]
    for p in permutations:
        word=rows[p][3:]
        if replay:
            panel=replay_groups(tape,word,ANCHORS,DEPTH)
        else:
            panel=coalesce(indexed_rows(idx,word,ANCHORS,DEPTH))
        assert sum(w for _,w in panel)==tape[:ANCHORS].count(word[0])
        groups.append(panel)
    data=packet(83,37,groups)
    return data,groups,dict(stop=n,pack=pack,maximum=maximum,order=permutations,
                            sizes=[len(g) for g in groups],
                            roots=[sum(w for _,w in g) for g in groups],
                            sha256=hashlib.sha256(data.encode()).hexdigest())


def main(algorithm):
    replay=algorithm=='second'
    exe=build(replay)
    init=time.process_time()
    start=time.perf_counter()
    checks=controls(exe,replay)
    print(checks,flush=True)
    proc=subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    rows=[]
    for n,pack in product(STOPS,(False,True)):
        import signal
        remaining=1198-(time.process_time()-init)-(rows[-1]['cumulative_cpp_cpu'] if rows else 0)
        assert remaining>0
        signal.setitimer(signal.ITIMER_PROF,remaining)
        data,groups,attrs=datasets(n,pack,replay)
        signal.setitimer(signal.ITIMER_PROF,0)
        allowance=1198-(time.process_time()-init)
        print(n,pack,attrs['sizes'],round(time.process_time()-init,2),flush=True)
        proc.stdin.write(f'{allowance} '+data)
        proc.stdin.flush()
        result=parse(groups,proc.stdout.readline())
        print(result['nodes'],result['open'],result['cumulative_cpp_cpu'],flush=True)
        rows.append(dict(**attrs,**result))
        assert time.process_time()-init+result['cumulative_cpp_cpu']<1200
    proc.stdin.close()
    assert proc.wait()==0
    ru=resource.getrusage(resource.RUSAGE_CHILDREN)
    save('product_'+algorithm,dict(controls=checks,rows=rows,wall=time.perf_counter()-start,
                                 python_cpu=time.process_time()-init,child_cpu=ru.ru_utime+ru.ru_stime))


if __name__=='__main__':
    main(*sys.argv[1:])

"""Refine independent c3-hit products with verified joint decisions."""
import itertools
from random import Random
from pairs import LOCAL, HORIZON, NAMES, SPAN, subprocess, partitions, forward
from model import *


def build(second):
    exe=TMP/('mixed2' if second else 'mixed1')
    subprocess.run(['clang++','-std=c++17','-O3','-Wall','-Wextra',*(['-DRETURN'] if second else []),
                    str(LOCAL/'mixed.cpp'),'-o',str(exe)],check=True)
    return exe


def packet(n,k,h,words,tapes):
    lines=[f'{n} {k} {h} {len(words)} {len(tapes)}']
    for w in words:
        lines.append(' '.join(map(str,[len(w),*w])))
    for t,limit in tapes:
        lines.extend([f'{len(t)} {limit}',' '.join(map(str,t))])
    return '\n'.join(lines)+'\n'


def parse(line):
    parts=line.split()
    assert len(parts)==14
    labels='p q left right total expanded leaves feasible open covers caps nodes peak'.split()
    answer=dict(zip(labels,map(int,parts[:-1])))
    answer['cpp_cpu']=float(parts[-1])
    return answer


def control(exe):
    rng=Random(727)
    cases=[]
    for n in range(3,7):
        for k in range(1,n+1):
            keys=[key for key in partitions(n) if max(key)==k-1]
            for _ in range(4):
                tapes=[]
                for repeat in range(2):
                    t=list(range(n))*2
                    rng.shuffle(t)
                    tapes.append((t*8,len(t)))
                words=[]
                for j in range(2):
                    w=[rng.randrange(n)]
                    for step in range(6):
                        w.append((w[-1]+1+rng.randrange(n-1))%n)
                    words.append(w)
                accepted=[]
                for w in words:
                    domain=[]
                    for tape,cap in tapes:
                        for i,x in enumerate(tape[:cap]):
                            if x==w[0]:
                                valid={a for a in keys if (forward(tape,i+1,x,[a[y] for y in w[1:]],a)
                                                         or ((),))[0]==tuple(w[1:])}
                                domain.append(valid)
                    accepted.append(domain)
                gold=sum(bool(a&b) for a,b in itertools.product(*accepted))
                cases.append((packet(n,k,2,words,tapes),gold))
    tiny=len(cases)
    # Force each word to start at a distinct sole anchor. A separate test of different
    # pools below supplies a 2-pool negative.
    for k in (27,30):
        alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'[:k-1]+' '
        text=('THE WAVES RETURN TO THE SHORE AT SUNSET' if k==27
              else 'TÄÄLLÄ ON TUULISTA JA AALLOT LYÖVÄT RANTAAN')
        key=[i%k for i in range(83)]
        rng.shuffle(key)
        tapes=[]
        words=[]
        for i,pack in enumerate((False,True)):
            tape=independent(9 if pack else 83,pack,20000)
            word,ends=forward(tape,0,-1,[alphabet.index(x) for x in text[i:]],key)
            words.append(word)
            tapes.append((tape[ends[0]-1:],1))
        assert words[0][0]!=words[1][0]
        cases.append((packet(83,k,24,words,tapes),1))
    # Legal separately with two color classes, jointly a triangle.
    # Root 3 on tape one, 4 on tape two. First enforces 0!=1,2.
    # Second enforces 1!=2. Both hit their next output immediately after.
    cases.append((packet(5,2,1,[[3,0,1],[4,1,0]],
                         [([3,1,2,0,1],1),([4,2,1,0],1)]),0))
    lines=subprocess.run([exe],input=''.join(v for v,g in cases),text=True,
                         capture_output=True,check=True).stdout.splitlines()
    assert len(lines)==len(cases)
    for (_,gold),line in zip(cases,lines):
        r=parse(line)
        assert not r['open'] and r['feasible']==gold
    return dict(tiny=tiny,anchor_pairs=tiny*16,same_key=2,private_only=1)


def main(name):
    start=time.perf_counter()
    second=name=='second'
    exe=build(second)
    controls=control(exe)
    print(controls,flush=True)
    words=[w[3:] for w in (scalar.rows() if second else panels())]
    tapes=[]
    for n,pack in itertools.product(STOPS,(False,True)):
        if n==83 and not pack:
            continue
        tape=(independent if second else proposals)(n,pack,SPAN)
        tapes.append((tape,HORIZON+(n==82 and not pack)))
    child=subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    data=packet(83,37,24,words,tapes)
    child.stdin.write(data)
    child.stdin.close()
    pairs=[]
    ref=json.loads((OUT/('pairs_'+name+'.json')).read_bytes())
    for i,j in itertools.combinations(range(9),2):
        r=parse(child.stdout.readline())
        assert (r['p'],r['q'])==(i,j)
        assert r['left']==ref['sizes'][i] and r['right']==ref['sizes'][j]
        assert r['total']==ref['roots'][i]*ref['roots'][j]
        pairs.append(r)
        print(i,j,r['expanded'],r['leaves'],r['feasible'],r['open'],r['cpp_cpu'],flush=True)
    assert child.wait()==0
    save('mixed_'+name,dict(controls=controls,digest=hashlib.sha256(data.encode()).hexdigest(),
                            pairs=pairs,wall=time.perf_counter()-start,python_cpu=time.process_time()))


if __name__=='__main__':
    main(*sys.argv[1:])

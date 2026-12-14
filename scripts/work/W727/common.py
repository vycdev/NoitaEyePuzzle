"""Full-prefix pairs conditional on all panels being separately feasible."""
from itertools import combinations
from random import Random
from separate import packet, forward, partitions, LOCAL, subprocess
from model import *


def controls(exe):
    rng=Random(727)
    cases=[]
    for n in range(3,7):
        for k in range(1,n+1):
            keys=[key for key in partitions(n) if max(key)==k-1]
            for _ in range(8):
                t=list(range(n))*3
                rng.shuffle(t)
                tape=t*8
                tests=[]
                for p in range(4):
                    prev=bar=rng.randrange(-1,n)
                    w=[]
                    for step in range(4):
                        w.append(rng.choice([x for x in range(n) if x!=prev]))
                        prev=w[-1]
                    tests.append((bar,w))
                gold=[0]*7
                for d in range(len(t)):
                    good=[{a for a in keys if (forward(tape,d,b,[a[x] for x in w],a)
                                                  or ((),))[0]==tuple(w)} for b,w in tests]
                    if all(good):
                        gold[0]+=1
                        for i,(l,r) in enumerate(combinations(good,2),1):
                            gold[i]+=int(bool(l&r))
                cases.append((packet(n,tape,[k],tests,len(t)),gold))
    lines=subprocess.run([exe],input=''.join(v for v,g in cases),text=True,capture_output=True,check=True)
    records=lines.stdout.splitlines()
    assert len(records)==len(cases)
    for (_,gold),line in zip(cases,records):
        assert gold==list(map(int,line.split()[:7]))
    return len(cases)


def main(name):
    exe=TMP/('common_'+name)
    second=name=='second'
    subprocess.run(['clang++','-std=c++17','-O3','-Wall','-Wextra',*(['-DRETURN'] if second else []),
                    str(LOCAL/'common.cpp'),'-o',str(exe)],check=True)
    start=time.perf_counter()
    checked=controls(exe)
    print(checked,flush=True)
    rows=scalar.rows() if second else panels()
    base=json.loads((OUT/('reverse.json' if second else 'separate.json')).read_bytes())
    proc=subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    answers=[]
    for entry in base['rows']:
        n,pack,startat=[entry[k] for k in ('stop','pack','start')]
        tape=(independent if second else proposals)(n,pack,100000)
        inputs=[(-1 if startat==1 else 5,w[startat:]) for w in rows]
        proc.stdin.write(packet(83,tape,[37],inputs,65536))
        proc.stdin.flush()
        line=proc.stdout.readline().split()
        assert len(line)==41
        joint,*pairs=map(int,line[:-4])
        assert entry['joint']['37']==['no',joint,65535-joint,0]
        print(n,pack,startat,joint,sum(pairs),line[-1],flush=True)
        answers.append(dict(stop=n,pack=pack,start=startat,joint=joint,pairs=pairs,cover=int(line[-4]),
                            witness=int(line[-3]),peak=int(line[-2]),cpp_cpu=float(line[-1])))
    proc.stdin.close()
    assert proc.wait()==0
    save('common_'+name,dict(tiny=checked,rows=answers,wall=time.perf_counter()-start))


if __name__=='__main__':
    main(*sys.argv[1:])

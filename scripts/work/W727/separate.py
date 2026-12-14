"""Panel-private pool decisions at every primary delay. No selected outputs."""
from itertools import product
import random
from controls import forward, partitions, legal
from orbit import LOCAL, subprocess
from model import *


def build(name):
    exe=TMP/name
    subprocess.run(['clang++','-std=c++17','-O3','-Wall','-Wextra',
                    str(LOCAL/(name+'.cpp')),'-o',str(exe)],check=True)
    return exe


def packet(n,tape,widths,panels,delays):
    parts=[f'{n} {len(tape)} {len(panels)} {delays} {len(widths)}',
           ' '.join(map(str,tape)),' '.join(map(str,widths))]
    for bar,word in panels:
        parts.append(' '.join(map(str,[bar,len(word),*word])))
    return '\n'.join(parts)+'\n'


def parse(line,m,widths,delays):
    tokens=line.split()
    assert len(tokens)==(m+1)*len(widths)*4+10
    it=iter(map(int,tokens[:-1]))
    rows=[]
    for p in range(m+1):
        stat={}
        for k in widths:
            e,a,b,c=[next(it) for i in range(4)]
            assert a+b+c==delays-1
            stat[k]=[('unset','yes','no','unknown')[e],a,b,c]
        rows.append(stat)
    metrics=dict(zip(('clique','cover','witness','caps','reuse','branches','peak','intervals','nesting'),it))
    assert metrics['nesting']==m*delays and metrics['peak']<=2000000
    return dict(panels=rows[:-1],joint=rows[-1],stats=metrics,cpp_cpu=float(tokens[-1]))


def tiny(exe):
    rng=random.Random(727)
    cases=[]
    for n in range(3,7):
        keys=list(partitions(n))
        for _ in range(35):
            t=list(range(n))*3
            rng.shuffle(t)
            v=t*10
            panels=[]
            for j in range(3):
                bar=rng.randrange(-1,n)
                prev=bar
                word=[]
                for u in range(5):
                    prev=rng.choice([x for x in range(n) if x!=prev])
                    word.append(prev)
                panels.append((bar,word))
            expect={}
            for k in range(1,n+1):
                kk=[key for key in keys if max(key)==k-1]
                decisions=[]
                for bar,word in panels:
                    yes=[]
                    for d in range(len(t)):
                        yes.append(any((forward(v,d,bar,[key[x] for x in word],key) or ((),))[0]==tuple(word)
                                       for key in kk))
                    decisions.append(yes)
                decisions.append([all(z) for z in zip(*decisions)])
                expect[k]=[['yes' if v[0] else 'no',sum(v[1:]),len(t)-1-sum(v[1:]),0]
                           for v in decisions]
            cases.append((packet(n,v,expect,panels,len(t)),expect,len(t)))
    result=subprocess.run([exe],input=''.join(row[0] for row in cases),text=True,capture_output=True,check=True)
    lines=result.stdout.splitlines()
    assert len(lines)==len(cases)
    comparisons=0
    for (_,expect,d),line in zip(cases,lines):
        r=parse(line,3,expect,d)
        for k,expected in expect.items():
            assert [v[k] for v in r['panels']+[r['joint']]]==expected
            comparisons+=4*d
    return dict(tiny_packets=len(cases),decision_counts=comparisons,proof_faults=3)


def plants(exe):
    rng=random.Random(727)
    total=0
    for pack,k in product((False,True),(27,30)):
        text=('THE WAVES COME IN AND THE WAVES GO OUT' if k==27
              else 'TÄÄLLÄ PUIDEN ALLA ON HYVÄ OLLA')
        alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'[:k-1]+' '
        panels=[]
        t=independent(82,pack,15000)
        for j in range(9):
            key=[i%k for i in range(83)]
            rng.shuffle(key)
            prev=5 if j%2 else -1
            w,_=forward(t,0,prev,[alpha.index(x) for x in text[j:]],key)
            panels.append((prev,w))
        data=packet(83,t,[k],panels,85)
        s=subprocess.run([exe],input=data,text=True,capture_output=True,check=True)
        assert parse(s.stdout,9,[k],85)['joint'][k][0]=='yes'
        total+=1
    return total


def main(name):
    before=time.perf_counter()
    exe=build(name)
    checks=tiny(exe)
    if name=='reverse':
        del checks['proof_faults']
    checks['plants']=plants(exe)
    print(checks,flush=True)
    inputs=panels()
    proc=subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    records=[]
    for n,pack in product(STOPS,(False,True)):
        tape=proposals(n,pack,100000)
        assert tape==independent(n,pack,len(tape))
        for start in (1,3):
            words=[(-1 if start==1 else 5,w[start:]) for w in inputs]
            proc.stdin.write(packet(83,tape,WIDTH,words,65536))
            proc.stdin.flush()
            line=proc.stdout.readline()
            if not line:
                print('incomplete',n,pack,start,flush=True)
                break
            result=parse(line,9,WIDTH,65536)
            records.append(dict(stop=n,pack=pack,start=start,**result))
            print(n,pack,start,result['joint'],result['stats'],result['cpp_cpu'],flush=True)
        else:
            continue
        break
    proc.stdin.close()
    code=proc.wait()
    assert code in (0,3)
    save(name,dict(controls=checks,rows=records,wall=time.perf_counter()-before,
                         process_exit=code,python_cpu=time.process_time()))


if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else 'separate')

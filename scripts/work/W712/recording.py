"""Can the linked recorder generate the imposed PM state? No Eye inputs."""
import json
import math
import random
import subprocess
import time
from history import G,R,save

P,A,S=2147483647,16807,234899046
WORD=1<<32


def schrage(s):
    # C++ signed quotient truncated toward zero.
    hi=abs(s)//127773 * (-1 if s<0 else 1)
    v=(s-hi*127773)*16807-hi*2836
    return v+P if v<=0 else v


def lift(x,delta,bits):
    roots=[0]
    for k in range(bits):
        roots=[j for a in roots for j in (a,a+(1<<k))
               if (j*(j+delta)-x)%(2<<k)==0]
    return sorted(roots)


def halves(x,delta,bits):
    # For B^2 modulus and t=b+B*a solve (2b+d)a=(x-b(b+d))/B mod B.
    assert bits%2==0
    base=1<<(bits//2)
    roots=[]
    for b in range(base):
        q,rem=divmod(x-b*(b+delta),base)
        if rem:
            continue
        v=2*b+delta
        g=math.gcd(v,base)
        if q%g==0:
            period=base//g
            first=pow(v//g,-1,period)*(q//g)%period
            roots.extend(b+a*base for a in range(first,base,period))
    return sorted(roots)


def args(steps):
    # Check every representative of the required residue in signed int.
    v=S*pow(A,-steps,P)%P
    ans=[]
    for s in [v+i*P for i in range(-2,2)]:
        if -(1<<31)<=s<(1<<31):
            u=s
            trace=[]
            for _ in range(steps+10):
                u=schrage(u)
                trace.append(u)
            assert trace[steps:]==[S*pow(A,i,P)%P for i in range(1,11)]
            if steps:
                assert trace[steps-1]==S
            ans.append(s)
    return sorted(ans,reverse=True)


def epoch(s):
    # macOS date and GNU date take different input syntax.
    opts=(['-j','-f','%Y-%m-%dT%H:%M:%SZ',s] if
           __import__('sys').platform=='darwin' else ['-d',s])
    return int(subprocess.check_output(['date','-u']+opts+['+%s']))


def main():
    commits=json.loads((G/'CardCreator.json').read_text())
    first=next(c['commit']['committer']['date'] for c in commits if c['sha'].startswith('3152437'))
    lo,hi=epoch(first),epoch('2020-11-01T00:00:00Z')
    rng=random.Random(712)
    tiny=plants=0
    for d in (0,1):
        for bits in (2,4,6,8,10,12):
            table=[[] for _ in range(1<<bits)]
            for t in range(1<<bits):
                table[(t*t+t*d)%(1<<bits)].append(t)
            for x,want in enumerate(table):
                assert want==lift(x,d,bits)==halves(x,d,bits)
                tiny+=1
        for t in [0,1,(1<<31)-1,(1<<31),WORD-1,lo,hi-1]+[rng.randrange(lo,hi) for _ in range(16)]:
            x=(t*(t+d))%WORD
            roots=lift(x,d,32)
            assert t in roots and halves(x,d,32)==roots
            plants+=1
    result=[]
    for n in (0,2):
        for s in args(n):
            for d in (0,1):
                roots=lift(s,d,32)
                assert halves(s,d,32)==roots
                assert all(t*(t+d)%WORD==s%WORD for t in roots)
                result.append(dict(setup=n,argument=s,word=s%WORD,delta=d,
                               roots=roots,in_window=[t for t in roots if lo<=t and t+d<hi]))
    data=dict(window=[lo,hi],small=tiny,plants=plants,rows=result)
    save(R/'recording.json',data)
    print(data)


if __name__=='__main__':
    start=time.monotonic()
    main()
    print('elapsed',time.monotonic()-start)

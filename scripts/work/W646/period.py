"""Fixed-text key aliases on constant and period-two sources, including framing."""
import math
import time
from collections import Counter
from draws import *

def census():
    start=time.process_time()
    counts=Counter()
    examples={}
    groups=[]
    for x in range(82):
        for y in range(82):
            kind='constant' if x==y else 'alternating'
            row=([x,y]*68)[:135]
            for a in range(1,9):
                # even tick has preceding x, odd tick has preceding y
                de,do=1+(x+a)%13,1+(y+a)%13
                u=x if de%2 else y
                v=y if do%2 else x
                modulus=82//math.gcd(82,u,v)
                seen={}
                for b in range(1,9):
                    key=(a,b)
                    z=running.mix(row,key)
                    assert z==audit.scan(row,a,b,False)
                    assert z[0]==(x+a)%82 and z[13:]==z[13:15]*61
                    assert z[13:15]==[(y+a+b*u)%82,(x+a+b*v)%82]
                    wire=[66]
                    for t,w in enumerate(z,1):
                        wire.append(audit.CHART[wire[-1]][(w+17*t)%82])
                    seen.setdefault(bytes(wire),[]).append(b)
                for w,bs in seen.items():
                    assert bs==[i for i in range(1,9) if (i-bs[0])%modulus==0]
                    if len(bs)>1:
                        groups.append([x,y,a,bs,int(len(set(w))==83)])
                    for scope in (['all','supported'] if len(set(w))==83 else ['all']):
                        tag=f'{kind}_{scope}_class{len(bs)}'
                        counts[tag]+=1
                        examples.setdefault(tag,[x,y,a,bs])
    print(counts)
    write(OUT/'period.json',dict(cpu=time.process_time()-start,classes=counts,examples=examples,
                                 nonsingletons=groups))

if __name__=='__main__':
    census()

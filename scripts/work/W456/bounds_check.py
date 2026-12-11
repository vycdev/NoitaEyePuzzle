"""Replay the least affinity on distinct histories, with physical seam coordinates."""
from math import sqrt, fsum
import json
import screen as sc
import replay


def main():
    receipt=json.loads((sc.OUT/'oracle.json').read_text())
    _,lines=replay.physical()
    for rec in receipt['bounds']:
        r,m=rec['r'],rec['m']
        A=c=1.
        steps=0
        for line in lines:
            for i in range(25,len(line)):
                # Every recent position has a different label. Position i-1 is always excluded.
                start=max(24,i-m)
                if line[start]==line[i] or i-start<2:
                    continue
                reset=[1.]*82
                stream=[1.]*82
                different=False
                for j in range(start,i-1):
                    stream[i-j]=r
                    if line[j]==line[i]:
                        reset[i-j]=r
                    else:
                        different=True
                if different:
                    steps+=1
                A*=fsum(sqrt(a*b) for a,b in zip(reset,stream))/sqrt(fsum(reset)*fsum(stream))
                c*=fsum(stream)/fsum(reset)
        assert steps==rec['steps']
        assert abs(A-rec['affinity_lower'])<1e-11
        if r==0:
            assert abs(1-.95*c-rec['exact'])<1e-11
        # Find upper power numerically from the two-outcome affinity constraint.
        lo,hi=.05,1.
        for _ in range(64):
            mid=(lo+hi)/2
            if sqrt(.05*mid)+sqrt(.95*(1-mid))<A:
                hi=mid
            else:
                lo=mid
        assert abs(rec['ceiling']-lo)<1e-10
    print('35 physical affinity and power checks passed')


if __name__=='__main__':
    main()


def dual():
    # Physical row equalities determine the largest possible number of released labels.
    # Directly propagate probability, first moment and support by high-factor count.
    _,lines=replay.physical()
    data=json.loads((sc.OUT/'envelope.json').read_text())
    for b in data['bounds']:
        r,m=b['r'],b['m']
        states={0:(1.,1.,1.,1.)}
        for L in lines:
            for i in range(25,len(L)):
                previous=L[max(24,i-m):i-1]
                freed=sum(t!=L[i] for t in previous)
                if not freed:
                    continue
                z=82-(len(previous)-freed)*(1-r)
                low=(z-(1-r)*freed)/z
                high=1/r
                a=(1-low)/(high-low)
                nxt={}
                for k,(s,t,x,y) in states.items():
                    for extra,p,mult in [(0,1-a,low),(1,a,high)]:
                        j=k+extra
                        u,v,mn,mx=nxt.get(j,(0.,0.,float('inf'),0.))
                        nxt[j]=(u+s*p,v+t*p*mult,min(mn,x*mult),max(mx,y*mult))
                states=nxt
        # For a fixed cost t, interpolating the positive part bounds E[(LR-t)+].
        def cost(t):
            val=.05*t
            for s,p,x,y in states.values():
                if x>=t:
                    val+=max(0.,p-s*t)
                elif y>t:
                    val+=(y-t)*(p-s*x)/(y-x)
            return val
        candidates={z for _,_,x,y in states.values() for z in [x,y]}
        best=min(map(cost,candidates))
        assert abs(b['ceiling']-best)<1e-10,(b,best)
    print('28 dual bounds agree')


if __name__=='__main__':
    dual()

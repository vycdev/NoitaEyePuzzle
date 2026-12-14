"""Follow-ups 4 and 5. Verify the symmetric-parameter intervals and their starts."""
from collections import defaultdict
from fractions import Fraction as F
import subprocess
from model import P, M, S, Budget, base, save, MENU, pm
from census import BIN

N=32768


def parameters(n=N):
    events={F(0),F(1)}
    for d in range(n):
        x=S*pow(M,-d,P)%P
        t=F(P-2*(82*x%P),2*x-P)
        if 0<t<1:
            events.add(t)
    v=sorted(events)
    probes=[]
    for a,b in zip(v,v[1:]):
        probes.extend([a,F(a.numerator+b.numerator,a.denominator+b.denominator)])
    return probes+[F(1)]


def decode(i):
    if i>=240:
        idx,kind=divmod(i-240,4)
        a=[27,30,37][idx//2]
        return a,a+idx%2,'free',1,1,a if kind<2 else 82,kind%2
    ai,v=divmod(i,40)
    h,z=divmod(v,8)
    return MENU[80*ai+16*h+z]


def check(probes,suffix=""):
    data=''.join(f'{a.numerator} {a.denominator}\n' for a in probes)
    stats=[]
    bounds=defaultdict(dict)
    runs=defaultdict(list)
    summary={}
    for name in ('segment','chronology'):
        proc=subprocess.run([BIN/(name+suffix),str(N)],input=data,text=True,stdout=subprocess.PIPE,check=True)
        other=defaultdict(dict)
        for line in proc.stdout.splitlines():
            key,*args=line.split()
            if key=='stats':
                assert int(args[0])==len(probes)
                stats.append(args)
                continue
            i,*v=map(int,args)
            if key=='run':
                runs[i].append(v)
                if i>=240:
                    for tick in range(v[0],v[1]+1):
                        bounds[i][tick]=[]
            elif key=='summary':
                summary[i]=v
            else:
                assert key in ('w','free')
                (bounds if name=='segment' else other)[i][v[0]]=v[1:]
        if name=='chronology':
            if bounds!=other:
                for i in sorted(set(bounds)|set(other)):
                    if bounds[i]!=other[i]:
                        t=next(t for t in sorted(set(bounds[i])|set(other[i])) if bounds[i].get(t)!=other[i].get(t))
                        print(i,t,probes[t],bounds[i].get(t),other[i].get(t),flush=True)
                raise AssertionError('maps differ')
        print(name,stats[-1],len(bounds),flush=True)
    for i,spans in runs.items():
        assert sorted(bounds[i])==[j for l,h in spans for j in range(l,h+1)]
        assert summary[i][1]==len(bounds[i])
    return stats,runs,bounds,summary


def simplest(lo,hi,open_lo,open_hi):
    for d in range(1,65537):
        i=(lo.numerator*d+lo.denominator-1)//lo.denominator
        if open_lo and F(i,d)==lo:
            i+=1
        a=F(i,d)
        if a<hi or a==hi and not open_hi:
            return a
    return (lo+hi)/2


def shared_test():
    low,high=F(0),F(1)
    incl_low=incl_high=True
    states,indices,d9,d=base.deal(S)
    for k,x,j in zip(range(82,73,-1),states,indices):
        # The published rounded index at a=0 only switches if F differs.
        if (k+1)*x//P!=j:
            t=F(P-2*(k*x%P),2*x-P)
            assert 0<t<=1
            if t<high:
                high,incl_high=t,2*x<P
            elif t==high:
                incl_high &= 2*x<P
    for a in (F(0),high/2,high,(high+1)/2,F(1)):
        pool=list(range(83))
        x=S
        for k in range(82,73,-1):
            x=pm(x)
            j=int((k+a)*x/P+(1-a)/2)
            pool[k],pool[j]=pool[j],pool[k]
        assert (pool==d9)==(a<high or a==high and incl_high)
    return high,incl_high


def run():
    b=Budget()
    probes=parameters()
    stats,runs,bounds,summary=check(probes)
    high,incl=shared_test()
    fixed={}
    total=set()
    for i in sorted(runs):
        starts=set()
        found=[]
        for l,h in runs[i]:
            low,top=probes[l-l%2],probes[h+h%2]
            simple=simplest(low,top,l%2,h%2)
            entry=dict(lo=str(low),hi=str(top),open=[l%2,h%2],simplest=str(simple),
                       shared=(low<high or low==high and incl and l%2==0))
            if i<240:
                inside=set()
                for t in range(l,h+1):
                    inside.update(range(*bounds[i][t]))
                starts.update(inside)
                entry['distances']=base.ranges(inside)
            found.append(entry)
        print(i,decode(i),[(v['lo'],v['hi'],v['open'],v['simplest'],v['shared']) for v in found],len(starts),flush=True)
        fixed[i]=dict(cell=decode(i),components=found,distances=base.ranges(starts))
        total.update(starts)
    print('shared<=',high,incl,'starts',len(total),base.ranges(total),b.report())
    save('regions',dict(steps=stats,high=str(high),includes=incl,results=fixed,all_starts=base.ranges(total),
         total=len(total),maximum={i:v[0] for i,v in summary.items() if i>=240 or i%40>=8},time=b.report()))


if __name__=='__main__':
    run()

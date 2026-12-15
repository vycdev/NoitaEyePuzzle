"""Both directions of a larger-period necessary screen."""
from domain import C,W,L,rng,old,packets,tape,trace,save,GEN,OUT
from decide import valid,normalized
from practice809 import cases
from collections import Counter
import itertools,subprocess,sys,time,json

class Reader:
    def __init__(self,route,exe='long'):
        self.p=subprocess.Popen([GEN/exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.rev=route
        self.cpu=Counter()
    def close(self):
        self.p.stdin.close()
        assert self.p.wait()==0
    def trial(self,ev,dr,s,l,groups=(27,37),n=82,w=None,cap=1,tag='control',extra='',eps=None):
        lines=[f'{n} {l} {groups[0]} {groups[1]} {self.rev} {int(w is not None)} {int(s=="R") if eps is None else eps} {len(ev)} {cap}'+extra]
        lines.extend(f'{x} {y} {dr[t]}' for x,y,t in ev)
        if w is not None:lines.append(' '.join(map(str,w)))
        self.p.stdin.write('\n'.join(lines)+'\n')
        self.p.stdin.flush()
        out=self.p.stdout.readline().split()
        assert len(out)>=8 and len(out)%4==0
        cpu=float(out[-1]);self.cpu[tag]+=cpu
        levels=[list(map(int,out[j:j+4])) for j in range(3,len(out)-1,4)]
        assert len(set(q[0] for q in levels))==len(levels)<=l
        assert all(0<=q[0]<l for q in levels)
        if out[0]=='NO':
            factor=1 if w else n
            assert levels[0][1]==1 and levels[-1][2]==0
            assert all(v[1]==u[2]*factor for u,v in zip(levels,levels[1:]))
            assert sum((u[1]-u[2])*factor**(l-i-1) for i,u in enumerate(levels))==factor**(l-1)
            assert all((u[3]>252*groups[1])==(u[2]==0) for u in levels)
        return dict(status=out[0],nodes=int(out[1]),digest=int(out[2]),levels=levels,cpu=cpu)

def checks(p):
    r=rng('fast')
    stats=Counter()
    for j in range(72):
        n=4+j%3
        dr=tape(j%3);s='RF'[j%2]
        ev=[(r.randrange(n+1),r.randrange(n),r.randrange(7)) for _ in range(r.randint(2,20))]
        l=2+(j//3)%2
        books=list(old.partitions(n))
        A=r.randint(1,n)
        possible=False
        for w in itertools.product(range(n),repeat=l):
            for b in books:
                if len(set(b))==A:
                    possible |= valid(ev,dr,s,w,b)
                    stats['products']+=1
        z=p.trial(ev,dr,s,l,(A,A),n=n)
        if possible:assert z['status']=='OPEN'
        stats[str(possible)+'/'+z['status']]+=1
    for arm,lang in itertools.product(('literal','free'),range(2)):
        for ev,i,f,s,w,book in cases(arm,lang):
            a,b=normalized(w,book)
            A=len(set(book))
            assert p.trial(ev,tape(i),s,len(a),(A,A),w=a)['status']=='OPEN'
            stats['supplied']+=1
    return stats

def allcells():
    for name,ws,D in packets():
        events={}
        for i,f,s in C.SETTINGS:
            B=D[L.NAMED[i][0]]
            events[i,f,s]=trace(ws,B,f)
        yield name,events

def main(route):
    p=Reader(route)
    start=time.monotonic()
    stats=checks(p)
    print(route,stats,p.cpu,flush=True)
    for name,events in allcells():
        tag='eye' if name=='eye' else 'control'
        rows=[];hist=Counter()
        for l in range(14,28):
            cap=(0.45 if tag=='eye' else 0.045)
            for (i,f,s),ev in events.items():
                z=dict(status='deleted') if ev is None else p.trial(ev,tape(i),s,l,cap=cap,tag=tag)
                hist[z['status']]+=1
                rows.append([l,i,f,s,z])
            if name=='eye':print(l,hist,p.cpu,flush=True)
        print(name,hist,p.cpu,flush=True)
        save(f'extend{route}_{name}',dict(packet=name,rows=rows,practice=stats,elapsed=time.monotonic()-start,cumulative=p.cpu))
    p.close()

if __name__=='__main__':main(int(sys.argv[1]))

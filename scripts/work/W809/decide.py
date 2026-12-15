"""Anonymous partition decisions and small exhaustive checks."""
from domain import C, L, W, GEN, OUT, old, prior, tape, packets, trace, rng, save
from practice809 import practice
from collections import Counter
import itertools
import subprocess
import sys
import time

def normalized(word,book):
    h=word[0]
    return [(v-h)%len(book) for v in word],prior.form(book[h:]+book[:h])

def valid(ev,dr,s,word,book,index=None):
    # Explicit ordered list of ranks for the requested entry's group.
    n=len(book)
    for x,y,t in ev:
        a=(x+word[x%len(word) if index is None else index[x]])%n
        rotated=book[a:]+book[:a]
        ranks=[j for j,c in enumerate(rotated) if c==rotated[y]]
        if ranks[L.ORD[s](len(ranks),dr[t])]!=y:return False
    return True

class Route:
    def __init__(self,reverse,exe="word"):
        self.p=subprocess.Popen([GEN/exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.rev=reverse
        self.cpu=Counter()
    def close(self):
        self.p.stdin.close()
        assert self.p.wait()==0
    def run(self,ev,dr,s,l,A,n=82,given=None,group='control',limit=2,index=None):
        a,b=(A,A) if isinstance(A,int) else A
        assert self.cpu[group]+limit<=(1500 if group=='eye' else 600)
        mode=0 if not given else len(given)
        lines=[f'{n} {l if index is None else -l} {a} {b} {self.rev} {mode} {int(s=="R")} {len(ev)} {limit}']
        lines.extend(f'{x} {y} {dr[t]}'+('' if index is None else f' {index[x]}') for x,y,t in ev)
        if given:
            for v in given:lines.append(' '.join(map(str,v)))
        self.p.stdin.write('\n'.join(lines)+'\n')
        self.p.stdin.flush()
        out=self.p.stdout.readline().split()
        assert len(out)>=6+l*4
        status=out[0]
        nodes,leaves,covers,check=map(int,out[1:5])
        cpu=float(out[-1]);self.cpu[group]+=cpu
        levels=[]
        for d in range(l):
            r,tested,kept,low=out[5+4*d:9+4*d]
            levels.append([int(r),int(tested),int(kept),float(low)])
        assert sorted(v[0] for v in levels)==list(range(l)) and levels[0][0]==0
        assert nodes-sum(v[1] for v in levels) in ((0,1) if status=="CAP" else (0,))
        if status in ('NO','OPEN'):
            assert levels[0][1]==1 and leaves==levels[-1][2]
            for u,v in zip(levels,levels[1:]):
                assert v[1]==u[2]*(1 if given else n)
            assert sum((u[1]-u[2])*(1 if given else n**(l-1-i)) for i,u in enumerate(levels))+leaves==(1 if given else n**(l-1))
        if status=='YES':
            witness=list(map(int,out[5+4*l:-1]))
            w,book=witness[:l],witness[l:]
            assert w[0]==0 and len(book)==n and len(set(book))==a==b
            assert all(0<=x<n for x in w)
            assert valid(ev,dr,s,w,book,index)
            if given:assert w==list(given[0])
            if mode==2:assert prior.form(book)==tuple(given[1])
        return dict(status=status,nodes=nodes,leaves=leaves,covers=covers,proof=check,
                    levels=levels,cpu=cpu)

class Pair:
    def __init__(self):
        self.solvers=[Route(i) for i in range(2)]
    def close(self):
        for x in self.solvers:x.close()
    def trial(self,*args,**kwargs):
        a,b=[x.run(*args,**kwargs) for x in self.solvers]
        if 'CAP' in (a['status'],b['status']):return dict(status='CAP',routes=[a,b])
        assert all(a[k]==b[k] for k in ('status','nodes','levels','proof','leaves')),(a,b)
        return dict(a,cpu=[a['cpu'],b['cpu']],covers=[a['covers'],b['covers']])
    def test(self,ev,dr,s,w,book):
        l=len(w); a=len(set(book))
        w,book=normalized(w,book)
        z=self.trial(ev,dr,s,l,a,given=(w,book))
        assert z['status']=='YES'
        return dict(cost=z['cpu'],cover=z['covers'])
    def tiny(self):
        r=rng('tiny')
        cnt=Counter()
        example=None
        for j in range(144):
            n=3+j%4
            l=2+(j//4)%2
            s='RF'[j//8%2]
            dr=tape(j%3)
            ev=sorted(set((r.randrange(n+1),r.randrange(n),r.randrange(7)) for _ in range(r.randint(2,20))))
            # All n^L unnormalized words, all Bell(n) partitions, all counts.
            books=list(old.partitions(n))
            feasible=set()
            for word in itertools.product(range(n),repeat=l):
                cnt['words']+=1
                for book in books:
                    cnt['products']+=1
                    if valid(ev,dr,s,word,book):
                        feasible.add(len(set(book)))
                        cnt['valid']+=1
            for A in range(1,n+1):
                z=self.trial(ev,dr,s,l,A,n=n)
                assert z['status']==('YES' if A in feasible else 'NO')
                cnt[z['status']]+=1
                if z['status']=='NO' and z['leaves']:
                    cnt['needs_cover']+=1
                    # Locate a word where every site belongs to some viable
                    # nonsingleton group, yet these choices cannot tile the book.
                    if example is None and 1<A<n and n>=2*A:
                        for tail in itertools.product(range(n),repeat=l-1):
                            w=(0,)+tail
                            groups=[]
                            for m in range(2,n+2-A):
                                for G in itertools.combinations(range(n),m):
                                    arcs=[e for e in ev if (e[0]+w[e[0]%l]+e[1])%n in G]
                                    if valid(arcs,dr,s,w,[0 if x in G else 1 for x in range(n)]):
                                        groups.append(G)
                            if set(itertools.chain(*groups))==set(range(n)):
                                example=dict(n=n,A=A,sampler=s,stop=j%3,events=ev,w=w,groups=groups)
                                break
            cnt['sets']+=1
        return dict(counts=cnt,conflict=example)
    def totals(self):
        return [dict(x.cpu) for x in self.solvers]

def controls():
    t=time.monotonic()
    p=Pair()
    tiny=p.tiny()
    print(tiny,flush=True)
    rows=practice(p.test)
    p.close()
    print(len(rows),p.totals(),flush=True)
    save('controls',dict(tiny=tiny,practice=rows,cpu=p.totals(),elapsed=time.monotonic()-t))

def decisions():
    t=time.monotonic()
    p=Pair()
    tally=Counter()
    for name,ws,D in packets():
        tag='eye' if name=='eye' else 'control'
        rows=[]
        for i,f,s in C.SETTINGS:
            B=D[L.NAMED[i][0]]
            ev=trace(ws,B,f)
            for l in range(2,9):
                if ev is None:
                    z=dict(status='deleted')
                else:
                    z=p.trial(ev,tape(i),s,l,(27,37),group=tag)
                    if z['status']=='OPEN':
                        z['exact']=[p.trial(ev,tape(i),s,l,a,group=tag) for a in C.A_LIST]
                rows.append(dict(stop=i,frame=f,s=s,length=l,**z))
                tally[z['status']]+=1
        print(name,tally,p.totals(),flush=True)
        save('decision_'+name,dict(packet=name,rows=rows,elapsed=time.monotonic()-t,cumulative=p.totals()))
    p.close()

if __name__=='__main__':
    {'controls':controls,'decisions':decisions}[sys.argv[1]]()

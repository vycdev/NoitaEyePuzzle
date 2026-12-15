"""A separate digit per (clock, copy count). Each anonymous solution checked on both frames."""
from model import *
from monotone import menu,requests
from itertools import product
from collections import defaultdict
import time

def direct(ev,b,a):
    digits={}
    for t,m,o in requests(ev,b,a):
        if digits.setdefault((t,m),o)!=o:return False
    return True

def check(ev,b,a):
    assert direct(ev,b,a)
    pools=L.make_pools(b)
    picks={}
    for g,y,t in ev:
        x=(a[g]+y)%len(b)
        group=pools[b[x]]
        o=sum(0<(x-h)%len(b)<=y for h in group)
        q=picks.setdefault((t,len(group)),o)
        assert sorted((h-a[g])%len(b) for h in group)[q]==y

class Digits:
    def __init__(self):
        self.p=[subprocess.Popen([GEN/'digits',mode],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
                for mode in ('pairs','explicit')]
        self.cpu=[0.,0.]
    def close(self):
        for p in self.p:
            p.stdin.close()
            assert p.wait()==0
    def trial(self,ev,b,k=83,truth=None,full=None,seconds=.18,which=(0,1)):
        T=1+max(t for g,y,t in ev)
        base=f'{len(b)} {k} {T} {len(ev)} {int(truth is not None)} {seconds}\n'+' '.join(map(str,form(b)))+'\n'
        end='' if truth is None else ' '.join(map(str,truth))+'\n'
        for i in which:
            f=self.p[i].stdin
            f.write(base+''.join('%d %d %d\n'%e for e in (ev if not i else reversed(ev)))+end);f.flush()
        out=[]
        for i in which:
            fields=self.p[i].stdout.readline().split()
            assert fields and fields[0] in ('yes','no','cap')
            cpu=float(fields[4]);self.cpu[i]+=cpu
            if fields[0]=='yes':
                a=list(map(int,fields[5:]))
                assert len(a)==k and all(0<=v<len(b) for v in a)
                check(ev,b,a)
                if full is not None:check(full,b,a)
            out.append([fields[0],*map(int,fields[1:4]),cpu])
        assert len({v[0] for v in out if v[0]!='cap'})<2
        return out

def trials():
    r=rng('arbitrary_digit')
    from practice import material
    for lang in range(2):
        for j in range(24):
            idx,B,f,s,b,a,dr=material('free',lang,j,r)
            sizes=set(Counter(b).values())
            digits=[{m:r.randrange(m) for m in sorted(sizes)} for t in range(150)]
            ws=[]
            for h,n in enumerate(old.P.LENS):
                z=r.randrange(len(old.P.kal(lang))-200)
                g=L.prev0(B,f)
                w=[W.C0[h],66,5][:f]
                for t,c in enumerate(old.P.kal(lang)[z:z+n-f]):
                    seq=b[a[g]:]+b[:a[g]]
                    ys=[y for y,x in enumerate(seq) if c==x]
                    y=ys[digits[t][len(ys)]]
                    g=[x for x in B if x!=g][y]
                    w.append(g)
                ws.append(w)
            ev,full=ranks(ws,B,f)
            yield ev,b,a

def controls(S):
    r=rng('digits_tiny')
    stats=Counter()
    for n in range(2,6):
        for b in old.partitions(n):
            for _ in range(3):
                ev=[(r.randrange(3),r.randrange(n),r.randrange(4)) for i in range(r.randrange(4,21))]
                yes=sum(direct(ev,b,a) for a in product(range(n),repeat=3))
                q=S.trial(ev,b,k=3)
                assert all(row[0]==('yes' if yes else 'no') for row in q)
                stats['tiny_'+str(bool(yes))]+=1
                stats['tables']+=n**3
    plants=[]
    for ev,b,a in trials():
        assert all(row[0]=='yes' for row in S.trial(ev,b,truth=a))
        stats['supplied']+=1
        q=S.trial(ev,b)
        assert all(row[0]!='no' for row in q)
        plants.append(q)
    return stats,plants

def alltraces():
    for name,w,D in packets():
        for d in D:
            ev,full=ranks(w,D[d],3)
            v,other=ranks(w,D[d],1)
            assert ev and v and len(v)==len(ev)+2 and [(g,y,t-2) for g,y,t in v if t>=2]==ev
            yield name,d,ev,v

def main():
    before=time.monotonic()
    S=Digits()
    stats,plants=controls(S)
    print(stats,Counter((x[0],y[0]) for x,y in plants),S.cpu,flush=True)
    records=[]
    for name,d,ev,full in alltraces():
        hist=Counter()
        for label in menu():
            x,y=S.trial(ev,books()[label],full=full)
            hist[(x[0],y[0])]+=1
            records.append([name,d,label,x,y])
        print(name,d,hist,S.cpu,flush=True)
        save('digits.json',dict(controls=stats,plants=plants,fields='packet deck book pairs explicit',route='status nodes probes depth cpu',
                 rows=records,cpu=S.cpu,elapsed=time.monotonic()-before))
    S.close()
if __name__=='__main__':main()

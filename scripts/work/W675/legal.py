"""Generate no-repeat keys without consulting ciphertext (Follow-up 2)."""
import time
from collections import Counter
import screen as s
import replay as r
from timing import generate

class Draws:
    def __init__(self,sched,state):
        self.state=state # None on first generation; jump-ahead function on replay
        self.sched=sched
        self.row=self.used=self.rej=0
        self.value=s.H
    def begin(self,cost):
        if self.state is None:
            v=s.seed(self.sched,self.row,self.value)
        else:
            v=self.state(self.row,self.used)
        assert 0<v<s.P
        self.row+=1
        self.used+=cost
        return v
    def pick(self,bound):
        a=self.begin(1)
        if self.state is None:
            self.value=a*s.G%s.P
            return (bound*self.value+s.P//2)//s.P
        return round(bound*(a*r.J(1)%r.M)/r.M)
    def shuffle(self,items=s.I):
        items=bytes(items)
        v=self.begin(len(items)-1)
        if self.state is not None:
            return bytes(r.shuffled(v,items))
        q,self.value=s.fy(v,items)
        return q

def held(draw,n,law):
    acts=[]
    if law=='complement':
        for p in draw.shuffle(s.I[1:])[:n]:
            acts.append(bytes([p])+draw.shuffle(i for i in s.I if i!=p))
        return acts
    seen={0}
    for _ in range(n):
        for attempt in range(10000):
            q=draw.shuffle()
            if law.endswith('Inverse'):
                q=s.inverse(q) if draw.state is None else bytes(q.index(i) for i in s.I)
            if q[0] not in seen:
                break
            if law.startswith('repair'):
                j=next(j for j,v in enumerate(q) if v not in seen)
                q=s.swap(q,0,j) if draw.state is None else bytes(r.fix(q,q[j]))
                break
            draw.rej+=1
        else:
            raise TimeoutError(law)
        seen.add(q[0])
        acts.append(q)
    return acts

def shared(draw,n,C,randomized):
    read=draw.shuffle()[:n]
    classes=bytes(a%C for a in range(n))
    if randomized:
        classes=draw.shuffle(classes)
    bank=[]
    for cl in range(C):
        forbidden={x for x,c in zip(read,classes) if c==cl}
        images=draw.shuffle(i for i in s.I if i not in forbidden)[:n]
        rest=draw.shuffle(i for i in s.I if i not in images)
        if draw.state is None:
            action=dict(zip(read,images))
            action.update(zip((x for x in s.I if x not in read),rest))
            bank.append(bytes(action[i] for i in s.I))
        else:
            it=iter(rest)
            bank.append(bytes(images[read.index(x)] if x in read else next(it) for x in s.I))
    return read,[bank[c] for c in classes]

def hybrid(draw,read,base,law,half):
    acts=[]
    for p in read:
        chosen=draw.pick(1)==0
        if not chosen and half:
            acts.append(base)
            continue
        for attempt in range(10000):
            if law=='cut':
                k=1+draw.pick(81)
                action=base[k:]+base[:k]
            else:
                size=int(law[-1])
                pts=draw.shuffle()[:size*(2 if law.startswith('swap') else 1)]
                if draw.state is None:
                    action=bytearray(base)
                    for j,x in enumerate(pts):
                        action[x]=base[pts[j^1] if law.startswith('swap') else pts[(j+1)%size]]
                    action=bytes(action)
                else:
                    # Compose the perturbation independently in materialized slots.
                    u=list(s.I)
                    if law.startswith('swap'):
                        for x,y in zip(pts[::2],pts[1::2]):
                            u[x],u[y]=u[y],u[x]
                    else:
                        for x,y in zip(pts,pts[1:]+pts[:1]):
                            u[x]=y
                    action=bytes(base[i] for i in u)
            if action.index(p) not in read:
                break
            draw.rej+=1
        else:
            raise TimeoutError(law)
        acts.append(action)
    return acts

def legal(audit):
    stats=Counter()
    unique=set()
    def check(desc,read,qs,draw):
        n=len(read)
        assert len(set(read))==n==len(qs)
        assert all(bytes(sorted(q))==s.I for q in qs)
        assert all(p!=q[t] for p,q in zip(read,qs) for t in read)
        stats['ordered_pairs']+=n*n
        stats['redraws']+=draw.rej
        stats['max_draws']=max(stats['max_draws'],draw.used)
        stats['banks']+=1
        unique.add(read+b''.join(qs))
        return desc,0,qs,[read]
    stream=r.schedules() if audit else ((name,None) for name in s.SCHEDULES)
    for name,state in stream:
        for n in (27,30):
            label=f'{name}_{n}_'
            for law in ('complement','reject','repair','rejectInverse','repairInverse'):
                draw=Draws(name,state)
                qs=held(draw,n,law)
                yield check(label+law,bytes(q[0] for q in qs),qs,draw)
            for shuffled in (False,True):
                mode='mix' if shuffled else 'plain'
                for c in (1,2,3,5,n):
                    draw=Draws(name,state)
                    read,qs=shared(draw,n,c,shuffled)
                    yield check(label+mode+'_'+('full' if c==n else f'class{c}'),read,qs,draw)
                for law in ('swap1','swap2','swap3','cycle3','cycle4','cut'):
                    for half in (False,True):
                        draw=Draws(name,state)
                        read,qs=shared(draw,n,1,shuffled)
                        acts=hybrid(draw,read,qs[0],law,half)
                        yield check(label+mode+'_'+law+('half' if half else 'all'),read,acts,draw)
    stats['distinct']=len(unique)
    print(stats)
    if audit:
        s.save('legal_checks',stats)

if __name__=='__main__':
    t=time.perf_counter()
    generate('legal',legal)
    print('seconds',time.perf_counter()-t)

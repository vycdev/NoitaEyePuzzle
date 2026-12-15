"""Supplied locations of spaces alone. Ignore every other read."""
from base import *
import math,sys
from space import filter_only
from practice import draw
lib=C.CDLL(str(TMP/'only.dylib'))
lib.spaces_b.argtypes=[ptr,ptr,ptr,ip,ip,ip,ip,ptr,vp,ip,ptr,ip,ip,ptr,ptr,vp,C.c_double]
lib.spaces_b.restype=ip

def check(m,a,t,w,mode,end,offsets=None,t2=None,w2=None):
    if offsets is None: offsets=(ip*1)(0)
    out=C.create_string_buffer(len(offsets) if mode in (0,3) else len(m.b))
    if lib.spaces_b(m.b,m.s,m.q,len(m.b),a,*m.steps,t,offsets,len(offsets),w,len(w),mode,t2,w2,
                    out,end-time.process_time()):
        raise TimeoutError
    return {i for i,f in enumerate(out.raw) if f}

def possible(rows):
    # Number of second choices in each word, with multiplicity.
    def dfs(unused,done):
        if not unused: return done
        freq=Counter()
        for terms,need in unused:
            if need<0 or need>sum(terms.values()):
                return None
            freq.update(terms)
        if not freq: return done
        x=max(freq,key=freq.get)
        for k in (0,1):
            smaller=[({y:h for y,h in terms.items() if y!=x},need-k*terms.get(x,0))
                     for terms,need in unused]
            w=dfs(smaller,{**done,x:k})
            if w is not None: return w
        return None
    return dfs(rows,{})

def witness(m,a,t,w,steps,r):
    pos=inv(m.b)
    moves=list(map(inv,m.moves()))
    for i,x in enumerate(t):
        if x==a-1: assert pos[w[i]]==r
        p=moves[2 if x==a-1 else steps.get(x,0)]
        pos=bytes(p[v] for v in pos)

def paths(m,a,t,w):
    out=defaultdict(list)
    free=set()
    stops=[i for i,x in enumerate(t) if x==a-1]
    d,e=m.steps
    def visit(j,i,pos,r,rows):
        if j==len(stops):
            rr=range(len(m.b)) if r is None else [r]
            free.update(rr)
            steps=possible(rows)
            if steps is not None:
                for slot in rr:
                    witness(m,a,t,w,steps,slot)
                    out[slot].append(rows)
            return
        k=stops[j]
        terms=Counter(t[i:k])
        for h in range(k-i+1):
            exponent=d*(k-i)+(e-d)*h
            p=old.power(inv(m.s) if exponent>0 else m.s,abs(exponent))
            slot=p[pos[w[k]]]
            if r is not None and r!=slot: continue
            q=inv(m.q)
            visit(j+1,k+1,bytes(q[p[v]] for v in pos),slot,rows+[(terms,h)])
    visit(0,0,inv(m.b),None,[])
    return free,dict(out)

def pair(m,a,t,u,w,z,l,r):
    for slot in l.keys()&r.keys():
        for x,y in itertools.product(l[slot],r[slot]):
            steps=possible(x+y)
            if steps is not None:
                witness(m,a,t,w,steps,slot)
                witness(m,a,u,z,steps,slot)
                return True
    return False

def exercise():
    tic=time.process_time()
    counts=Counter()
    rand=rng('space projections')
    for i in range(500):
        n=rand.randint(3,8)
        a=rand.randint(2,min(n,6))
        m=Model('',*[bytes(rand.sample(range(n),n)) for _ in range(3)],rand.choice([(1,2),(-1,1)]))
        L=rand.randint(3,9)
        t,u=[bytes(rand.choices(range(a),k=L)) for _ in (0,1)]
        if i%20==0: t=u=bytes(L)
        w,z=[bytes(rand.choices(range(n),k=L)) for _ in (0,1)]
        l,r=[paths(m,a,row,obs) for row,obs in ((t,w),(u,z))]
        for row,obs,h in [(t,w,l),(u,z,r)]:
            assert h[0]==check(m,a,row,obs,1,tic+120)
            assert set(h[1])==check(m,a,row,obs,2,tic+120)
        joint=pair(m,a,t,u,w,z,l[1],r[1])
        assert joint==bool(check(m,a,t,w,3,tic+120,t2=u,w2=z))
        # Direct literal replay of all permanent assignments.
        ok=False
        for choices in itertools.product([0,1],repeat=a-1):
            seen=set()
            for row,obs in ((t,w),(u,z)):
                deck=m.b
                g=m.moves()
                for x,c in zip(row,obs):
                    if x==a-1: seen.add(deck.index(c))
                    deck=bytes(deck[j] for j in g[2 if x==a-1 else choices[x]])
            if len(seen)<=1:
                ok=True
                break
        assert ok==joint
        counts['tiny']+=1
        counts['accepted']+=joint
    for a,(book,starts,_) in books().items():
        for m in menu()[0]*2:
            key=draw(m,a,rand)
            t,u=[book[o:o+64] for o in rand.sample(starts,2)]
            w,z=[bytes(y if x==a-1 else rand.randrange(83) for x,y in zip(row,encode(m,row,key)))
                 for row in (t,u)]
            l,r=[paths(m,a,row,obs) for row,obs in ((t,w),(u,z))]
            assert (key[-1]-1)//2 in l[1].keys()&r[1].keys()
            assert pair(m,a,t,u,w,z,l[1],r[1])
            assert check(m,a,t,w,3,tic+120,t2=u,w2=z)
            counts['plants']+=1
    return dict(cpu=time.process_time()-tic,counts=counts)

def run(loose=False):
    data=dict(practice=exercise(),packets={})
    print(data['practice'],flush=True)
    if loose:
        front=json.loads((OUT/'frontier.json').read_text())['packets']
    rows,_=old.common.messages()
    rem=[85.,95.]
    for tag,rr,head in packets(rows):
        clock=int(tag in ('matched','full'))
        tic=time.process_time()
        end=tic+rem[clock]
        totals=Counter()
        cells={}
        for a,(book,starts,_) in books().items():
            allowed=range(len(book)-63) if loose else starts
            subset=allowed if tag=='full' else allowed[:1000]
            offsets=(ip*len(subset))(*subset)
            for m in menu()[0]:
                if head is not None:
                    m=m._replace(b=bytes(m.b[j] for j in head)+m.b[74:])
                for f in (1,3):
                    name=f'{a}/{m.name}/c{f}'
                    if loose and not front[tag+'/any']['cells'][name][2][-1]: continue
                    ws=[rr[i][f:f+64] for i in (0,6)]
                    local=[]
                    for w in ws:
                        candidates,_=filter_only(book,offsets,a,w,m,end)
                        assert set(candidates)==check(m,a,book,w,0,end,offsets)
                        hits=[]
                        for i in candidates:
                            t=book[subset[i]:subset[i]+64]
                            free,perm=paths(m,a,t,w)
                            assert free==check(m,a,t,w,1,end)
                            assert set(perm)==check(m,a,t,w,2,end)
                            hits.append((t,free,perm,subset[i]))
                        local.append(hits)
                    counts=Counter()
                    for side,hits in enumerate(local):
                        counts['free'+str(side)]=len(hits)
                        counts['bound'+str(side)]=sum(bool(x[2]) for x in hits)
                    assert math.prod(map(len,local))<=2_000_000
                    for (t,fx,x,i),(u,fy,y,j) in itertools.product(*local):
                        if loose and fx&fy:
                            l=i==0 or book[i-1]==a-1
                            r=j==0 or book[j-1]==a-1
                            counts['original'+str(int(l))+str(int(r))]+=1
                            assert not (l and r)
                        counts['tested']+=1
                        counts['any']+=bool(fx&fy)
                        counts['separate']+=bool(x.keys()&y.keys())
                        yes=pair(m,a,t,u,*ws,x,y)
                        assert yes==bool(check(m,a,t,ws[0],3,end,t2=u,w2=ws[1]))
                        counts['joint']+=yes
                    totals.update(counts)
                    cells[name]=counts
                    if time.process_time()>=end: raise TimeoutError
        dt=time.process_time()-tic
        rem[clock]-=dt
        print(tag,totals,dt,flush=True)
        data['packets'][tag]=dict(cpu=dt,totals=totals,cells=cells)
        save('any_only' if loose else 'only',data)
if __name__=='__main__':
    run('any' in sys.argv)

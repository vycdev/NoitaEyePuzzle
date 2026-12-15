"""Supplied synthetic controls before any target search. W817 tiny/full/forks adapted for spaces."""
from base import *
from statistics import median

def draw(m,a,rand,legal=False):
    if not legal:
        return bytes(1+2*r+(rand.randrange(2) if i<a-1 else 0)
                     for i,r in enumerate(rand.sample(range(len(m.b)),a)))
    moves=m.moves()
    for _ in range(1000):
        bank=set()
        dest=set()
        result=[]
        for i in reversed(range(a)):
            options=[]
            for k in ([2] if i==a-1 else [0,1]):
                for h,r in enumerate(moves[k]):
                    if h!=r and h not in bank and r not in dest and r not in bank:
                        options.append((k,h,r))
            if not options:
                break
            k,h,r=rand.choice(options)
            dest.add(h)
            bank.add(r)
            result.append(1+2*r+(k==1))
        if len(result)==a:
            key=bytes(reversed(result))
            assert all(safe(m,key,j) for j in (0,1))
            return key
    raise AssertionError('no practice bank')

def indices(ts,a,repeat=1):
    return [[Index(t*repeat,[j*len(t) for j in range(repeat)],a,i,len(t)) for t in ts]
            for i in (0,1)]

def tiny():
    rand=rng('tiny')
    stats=Counter()
    for n,a in [(2,2),(3,2),(3,3),(4,3),(5,3)]:
        for steps in [(1,2),(-1,1)]:
            b,s,q=[bytes(rand.sample(range(n),n)) for _ in range(3)]
            m=Model('tiny',b,s,q,steps)
            ts=(bytes([0,a-1,0]),bytes([a-2,a-1]))
            ix=indices(ts,a)
            oracle=defaultdict(list)
            for readers in itertools.permutations(range(n),a):
                for bits in itertools.product((0,1),repeat=a-1):
                    ws=[]
                    ok=True
                    for t in ts:
                        deck=list(b)
                        w=[]
                        for x in t:
                            w.append(deck[readers[x]])
                            y=readers[x]
                            d=steps[bits[x]] if x<a-1 else 1
                            move=q if x==a-1 else s if d>0 else inv(s)
                            for _ in range(abs(d)):
                                deck=[deck[j] for j in move]
                                y=move.index(y)
                            ok &= y not in readers
                        ws.append(bytes(w))
                    key=bytes(1+2*r+k for r,k in zip(readers,bits+(0,)))
                    oracle[b''.join(ws)].append((0,0,key,ok))
                    stats['keys']+=1
                    stats['safe_keys']+=ok
            for w in itertools.product(range(n),repeat=5):
                row=bytes(w)
                ws=(row[:3],row[3:])
                (_,_,ans,_),_=paired(m,ix,ws,[10.,10.],[(3,2)])
                assert ans[0][-1]==sorted(oracle[row])
                stats['pairs']+=1
                stats['admitted']+=bool(oracle[row])
                stats['safe_pairs']+=any(h[-1] for h in oracle[row])
    assert 0<stats['safe_pairs']<stats['admitted']
    return stats

def special():
    m=Model('W817',bytes(range(3)),bytes([1,2,0]),bytes([0,2,1]),(1,2))
    t=bytes([0,0,1,0,0])
    w=bytes([0,1,0,2,1])
    key=bytes([1,3])
    assert encode(m,t,key)==w and safe(m,key,0)
    assert old.equations(old.Rings(m.b,m.s),2,[t],[w])[0]!='ok'
    ix=indices([t,t],2,2)
    (_,_,ans,n),_=paired(m,ix,[w,w],[10.,10.],[(5,5)])
    assert ans[0][1]==n==4
    try:
        paired(m,ix,[w,w],[10.,10.],[(5,5)],3)
        raise AssertionError
    except old.Cap:
        pass
    # A final first appearance must retain both step choices. Only the
    # second choice is possible in the longer second excerpt.
    ts=[bytes([0]),bytes([0,0])]
    (_,_,ans,_),_=paired(m,indices(ts,2),[bytes([0]),bytes([0,2])],[10.,10.],[(1,2)])
    assert ans[0][2]==2 and ans[0][-1]==[(0,0,bytes([2,0]),True)]
    return dict(example=True,duplicates=n,cap=True,last_step=True)

def full():
    models,_=menu()
    data=[]
    for a,(book,starts,_) in books().items():
        rand=rng(('full',a))
        for i in range(24):
            m=models[i%12]
            offs=rand.sample(starts[1000:],2)
            ts=tuple(book[o:o+64] for o in offs)
            key=draw(m,a,rand,i<12)
            ws=tuple(encode(m,t,key) for t in ts)
            assert ws==tuple(scatter(m,t,key) for t in ts)
            # Insert true starts amid decoys. Both lists use both inserted starts.
            mixed=starts[:128]+offs
            ix=[[Index(book,mixed,a,r)]*2 for r in (0,1)]
            (_,_,ans,_),_=paired(m,ix,ws,[10.,10.])
            for lengths,hits in zip(TIERS,ans):
                used=set().union(*(set(t[:k]) for t,k in zip(ts,lengths)))
                trimmed=bytes(h if x in used else 0 for x,h in enumerate(key))
                assert (128,129,trimmed,safe(m,trimmed,1)) in hits[-1]
            status=old.equations(old.Rings(m.b,m.s),a,ts,ws)[0]
            # One step changed on the right, no reader changes.
            for x in sorted((set(ts[0][:-1])&set(ts[1][:-1]))-{a-1}):
                other=bytearray(key)
                other[x]=1+((key[x]-1)^1)
                bad=ws[0],encode(m,ts[1],bytes(other))
                (l,r,j,_),_=paired(m,indices(ts,a),bad,[10.,10.])
                assert l[0]==r[0]==bytes([64])
                if not j[-1][-1]:
                    break
            else:
                raise AssertionError
            data.append([a,m.name,status,safe(m,trimmed,1),len(ans[-1][-1]),x])
    assert sum(r[2]!='ok' for r in data)>=24
    return data

def forks():
    models,_=menu()
    rows=[]
    for a,(book,_,_) in books().items():
        for k in range(1,5):
            rand=rng(('edit',a,k))
            dist=Counter()
            stats=Counter()
            by=defaultdict(Counter)
            for i in range(2000):
                m=models[i%12]
                t,u=old.edits.make_pair(rand,book,k)
                key=draw(m,a,rand)
                y,z=(encode(m,x,key) for x in (t,u))
                assert y[:20]==z[:20] and y[20]!=z[20]
                h=next((v for v in range(1,41) if y[v+20:v+24]==z[v+20:v+24]),41)
                assert h==(old.edits.xq([g!=f for g,f in zip(y[20:],z[20:])],4) or 41)
                if i<24:
                    assert y==scatter(m,t,key) and z==scatter(m,u,key)
                def word(v):
                    seq=[0]
                    for x in v[20:20+k]:
                        if x==a-1:
                            seq.append(0)
                        else:
                            seq[-1]+=m.steps[(key[x]-1)%2]
                    return seq
                equal=word(t)==word(u)
                if equal:
                    assert y[20+k:]==z[20+k:] and h<=k
                mask=lambda v: [x==a-1 for x in v[20:20+k]]
                tag='equal' if equal else 'moved' if mask(t)!=mask(u) else 'other'
                stats[tag]+=1
                stats[tag+'_by4']+=h<=4
                by[m.name][h]+=1
                dist[h]+=1
            rows.append(dict(a=a,k=k,median41=median(dist.elements()),by4=sum(dist[j] for j in range(1,5)),
                             hist=dist,classes=stats,by_setting=by))
    return rows

if __name__=='__main__':
    data={}
    for fn in (tiny,special,full,forks):
        start=time.process_time()
        out=fn()
        data[fn.__name__]=dict(cpu=time.process_time()-start,value=out)
        print(fn.__name__,data[fn.__name__]['cpu'],out if fn in (tiny,special) else len(out),flush=True)
    save('practice',data)

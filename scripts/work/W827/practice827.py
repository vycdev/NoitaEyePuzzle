"""Supplied and unbound tests for permanent arbitrary partners."""
from common827 import W,old,tiny,check,solve,save,time,rng,it
from collections import Counter

def small(n,T,limit,ks):
    count=good=0
    capped=False
    start=time.process_time()
    stats=Counter()
    for b,s,q,obs,k,limit,want in tiny(n,T,limit,ks):
        z=solve(b,s,q,obs,k,limit,horizon=1)
        assert z['code']==want,(b,s,q,obs,k,limit,want,z)
        if n>3:
            assert check(b,s,q,obs,k,limit)[0]==want==old.solve(b,s,q,obs,0,k,limit)[0]
        if z['splits'] and not capped:
            assert solve(b,s,q,obs,k,limit,cap=0,horizon=1)['code']==-1
            capped=True
        stats.update(z)
        count+=1
        good+=want
    assert capped
    return dict(n=n,length=T,limit=limit,k=list(ks),cases=count,pass_count=good,
                sums=stats,cpu=time.process_time()-start)

def little():
    a=small(3,3,2,range(3))
    print(a,flush=True)
    b=small(4,2,3,range(4))
    print(b,flush=True)
    save('tiny',dict(exhaust=[a,b]))

def plants(six=False):
    for lang in range(2):
        a=len(W.K.ALPHA[lang])
        book=W.A.books()[a][0]
        for i in range(24):
            rand=rng(f'practice/{lang}/{i}' if not six else f'six/{lang}/{i}')
            m=i%6
            b,s,q=W.deals()[m]
            f=1 if (i//6)%2==0 else 3
            k=5 if i>=12 else 3+(i+lang)%2
            if six:k=6
            start=rand.randrange(len(book)-24)
            plain=[]
            for L in W.C.LENS:
                j=rand.randrange(len(book)-L)
                plain.append(book[start:start+7]+book[j:j+L+1-f-7])
            counts=Counter(b''.join(plain))
            for _ in range(500):
                bank=W.A.banks(s,a).draw(rand)
                active=rand.sample([r for c,r in enumerate(bank) if counts[c]>=2],k)
                y=list(q)
                y[active[0]]=y[active[1]]=q[active[2]]
                for r in active[2:]:
                    y[r]=rand.choice([j for j in range(83) if j!=q[r]])
                for r in bank:
                    d=list(s)
                    d[q[r]],d[y[r]]=d[y[r]],d[q[r]]
                    if d.index(r) in bank:break
                else:break
            else: raise AssertionError('no bank')
            paths=[bytes(bank[t] for t in w) for w in plain]
            body=[]
            for path in paths:
                deck=b
                row=bytearray()
                for r in path:
                    row.append(deck[r])
                    deck=[deck[j] for j in s]
                    deck[q[r]],deck[y[r]]=deck[y[r]],deck[q[r]]
                    assert deck.index(row[-1]) not in bank
                body.append(bytes(row))
            # Independent moving-card replay and decoder with the supplied bank.
            step=[s.index(i) for i in range(83)]
            for path,row,w in zip(paths,body,plain):
                pos=list(map(b.index,range(83)))
                read=bytearray()
                for t,g in enumerate(row):
                    r=pos[g]
                    assert r==path[t]
                    read.append(bank.index(r))
                    pos=[step[x] for x in pos]
                    if q[r]!=y[r]:
                        a0,a1=pos.index(q[r]),pos.index(y[r])
                        pos[a0],pos[a1]=pos[a1],pos[a0]
                    assert pos[g] not in bank
                assert read==w
            frame=[bytes((W.K.C0[h],66,5))[:f] for h in range(9)]
            wires=[u+w for u,w in zip(frame,body)]
            assert [w[f:] for w in wires]==body
            use=Counter(b''.join(paths))
            assert min(use[r] for r in active)>=2
            assert len(active)==sum(j!=l for j,l in zip(y,q))
            yield dict(lang=lang,i=i,m=m,f=f,k=k,length=sum(map(len,body)),
                       min_use=min(use[r] for r in active)),(b,s,q),wires,body,bytes(y)

def earlier(b,s,q):
    # r's default landing L is a future reader of another panel. Moving
    # r's landing directly would put it at Q[r], forced by a third panel.
    for r,u in it.permutations(range(83),2):
        L=s.index(r)
        z=q[r]
        bank={r,u,z,q[u]}
        if len(bank)<4 or L in bank:continue
        if any(s.index(x) in bank for x in bank):continue
        if s.index(u)==q[u]:continue
        obs=[bytes([b[r]]),bytes([b[u],b[s[L]]]),bytes([b[z]])]
        assert s[L]==r and L!=z
        # The only earlier read available to change is u. It must use L.
        assert solve(b,s,q,obs,0)['code']==0
        test=solve(b,s,q,obs,1)
        assert test['code']==1 and test['indirect'] and test['width']==1
        assert check(b,s,q,obs,1)[0]==1
        options=[]
        for x in {r,u,z}:
            for j in range(83):
                if j==q[x]:continue
                used,land=set(),set()
                for row in obs:
                    d=b
                    for g in row:
                        v=d.index(g)
                        used.add(v)
                        d=[d[i] for i in s]
                        if v==x:d[q[v]],d[j]=d[j],d[q[v]]
                        land.add(d.index(g))
                if not used&land:options.append((x,j))
        assert options==[(u,L)]
        return dict(r=r,u=u,L=L,z=z,new=q[u],unique=options)
    raise AssertionError('no early repair')

def practice():
    start=time.process_time()
    earlier_only=[earlier(*model) for model in W.deals()]
    print(earlier_only,flush=True)
    records=[]
    for info,laws,wires,body,y in plants():
        k=info['k']
        assert old.solve(*laws,wires,info['f'],k,guide=y)[0]==1
        full=solve(*laws,body,k,guide=y)
        brief=solve(*laws,[r[:12] for r in body],k,seconds=4)
        assert full['code']==brief['code']==1
        records.append(dict(**info,full=full,short=brief))
    print(len(records),time.process_time()-start,flush=True)
    save('practice',dict(cases=records,earlier=earlier_only,cpu=time.process_time()-start))

if __name__=='__main__':
    little()
    practice()

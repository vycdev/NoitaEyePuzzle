from check import *
import sys


def line(B,k,packet):
    return ' '.join(map(str,[len(B),k,len(packet)]+B+[x for p in packet for x in [len(p)]+list(p)]))


def enumerate_tiny(B,L):
    n=len(B)
    yes={}
    for length in range(1,n//2+1):
        for bank in combinations(range(n),length):
            safe=[d for d in range(1,n) if all((t+d)%n not in bank for t in bank)]
            for ds in product(safe,repeat=L-1):
                at=[i for i in range(1,L-1) if ds[i-1]!=ds[i]]
                if any(b==a+1 for a,b in zip(at,at[1:])):continue
                live=B;rows=[]
                for d in ds+(1,):
                    rows.append([live[t] for t in bank])
                    live=live[d:]+live[:d]
                for word in product(range(length),repeat=L):
                    k=len({word[t] for t in at})
                    c=tuple(row[x] for row,x in zip(rows,word))
                    yes[c]=min(k,yes.get(c,99))
    return yes


def cases(B,k,book,alphabet,rng):
    # Reserve k separator readers at distinct slots, use ±1 and ±3 speeds.
    slots=[2*x for x in range(len(alphabet)-1+k)]
    rng.shuffle(slots)
    reads=dict(zip(alphabet,slots))
    ms=[]
    for n in plants.LENS['c1']:
        p=excerpt(book,n,rng)
        live=B[:];c=[]
        j=0;d=1
        for char in p:
            if char==' ':
                r=slots[-1-j%k]
                j+=1
                d=[1,3,-3,-1][j%4]
            else:r=reads[char]
            c.append(live[r])
            live=live[d:]+live[:d]
        assert j>=k
        ms.append(c)
    return ms


def checks():
    rng=random.Random(741)
    sm=[]
    for n,L in [(3,6),(5,6),(7,4)]:
        deck=list(range(n));rng.shuffle(deck)
        yes=enumerate_tiny(deck,L)
        ms=list(product(range(n),repeat=L))
        trials,t=run('switch',[line(deck,k,ms) for k in (0,1,2,3)])
        for k,r in enumerate(trials):
            for p,row in zip(ms,r):
                assert row[0]==row[1]==int(yes.get(p,99)<=k),(deck,k,p,row,yes.get(p,99))
        sm.append([n,L,len(ms),[sum(x==i for x in yes.values()) for i in range(4)],t])
    return sm,rng


def go():
    sm,rng=checks()
    print(sm,flush=True)
    data=None
    all_runs=[]
    for k in range(2,6):
        lines=[]
        for alpha,book in zip(ALPH,texts()):
            for deck in DECKS.values():
                ms=cases(deck,k,book,alpha,rng)
                lines.append(line(deck,k,ms))
        plants1,t1=run('switch',lines)
        print(k,'plants',t1,[x[-1] for x in plants1],flush=True)
        if any(r[0]!=1 or r[1]!=1 for rows in plants1 for r in rows[:-1]):
            (OUT/'switch_stop.json').write_text(json.dumps(dict(k=k,plant_time=t1,plants=plants1))+'\n')
            break
        if len(sys.argv)>1:continue
        if not data:data=eyes()
        tags=[];lines=[]
        for (name,B),f in product(DECKS.items(),(1,3)):
            tags.append([name,f])
            lines.append(line(B,k,[p[f:] for p in data]))
        rows,t=run('switch',lines)
        print(k,rows,t,flush=True)
        all_runs.append(dict(k=k,plant_time=t1,plants=plants1,tags=tags,rows=rows,times=t))
        (OUT/'switch.json').write_text(json.dumps(dict(tiny=sm,runs=all_runs))+'\n')
        if any(not any(r[:2]==[0,0] for r in z[:-1]) for z in rows):break


if __name__=='__main__':go()

"""Finite enumeration and forward spelling on practice text."""
from decision import *
from collections import Counter
import statistics


@lru_cache(None)
def all_orders(n,a):
    # W732 ordered partitions give the full first-class order up to group names.
    # Enumerate every within-group permutation independently in the second.
    out=[]
    for first in old.ordered_books(n,a):
        for other in it.product(*(it.permutations(g) for g in first)):
            out.append([{r:(len(g),j) for g in order for j,r in enumerate(g)} for order in (first,other)])
    return out


def exhaustive():
    stats=Counter()
    g=rng('tiny')
    cases=[]
    visits=list(it.product(range(3),range(2),(2,9)))
    for subset in range(1<<len(visits)):
        ev=[visits[i] for i in members(subset)]
        cases.extend((3,11,mode,2,3,ev) for mode in range(2))
    for n in (4,5):
        for i in range(100):
            ev=[(g.randrange(n),g.randrange(2),g.randrange(1,11)) for _ in range(i%15)]
            cases.append((n,11,i%2,2,n,ev))
    for mode in (0,1):
        star=[(0,0,9),(1,0,2),(2,0,2),(3,0,2)]
        cases.append((4,11,mode,2,4,star))
    for case,(local,graph) in zip(cases,graphs(cases)):
        n,p,mode,q,L,ev=case
        # Directly emit with each possible ordered book in two classes.
        ok=[[[set() for h in range(2)] for y in range(n)] for _ in range(n+1)]
        for y,h,s in ev:
            for m in range(1,n+1):
                ok[m][y][h].add(int((m-mode)*s/p+0.5*mode))
        for a in range(1,n+1):
            trials=all_orders(n,a)
            direct=sum(all(ok[m][y][h]<={j} for h,o in enumerate(t) for y,(m,j) in o.items()) for t in trials)
            witness=solve(n,a,graph)
            bound=bounds(n,n-a+1,local,graph)
            assert bool(direct)==bool(witness)==second(n,a,graph)
            if ev==star and a==2:
                assert bound[:2]==[0,0] and not direct and len(graph[2])==4
                stats['star']+=1
            if direct:
                assert bound[2]<=a
                verify(case,witness)
                stats['pass']+=1
            elif bound[2]<=a:
                stats['needs_search']+=1
            stats['decisions']+=1
            stats['ordered_books']+=len(trials)
    assert stats['star']==2
    return stats


def free(g,lang,q):
    # Vary multiplicities. Keep space singleton and A multiple.
    n=len(b.ALPHA[lang])
    sizes=[2]+[1]*(n-1)
    for _ in range(N-n-1):
        sizes[g.randrange(n-1)]+=1
    deck=g.sample(range(N),N)
    groups=[[deck.pop() for _ in range(m)] for m in sizes]
    return [[g.sample(row,len(row)) for row in groups] for h in range(q)]


def plants():
    d=decks()
    stats=Counter()
    texts=list(old.books())
    assert len(BOOKS)==48 and b.check_books()
    for arm in ('literal','free'):
        g=rng('practice/'+arm)
        for lang,(alpha,text) in enumerate(texts):
            assert alpha==b.ALPHA[lang]
            path=(w.KAL_EN,w.KAL_FI)[lang]
            assert text==b.normalize_text(Path(path).read_text(),alpha)
            for k,setting in enumerate(MENU):
                i,rule,mode=setting
                base,stop=PAIRS[i]
                B,st=d[base],w.start_of(*rule)
                spec=(lang,b.CHARTS[(k//8)%3],b.KEYWORDS[k%8])
                q=8 if arm=='literal' else QS[(k//2+i)%4]
                orders=named(spec) if arm=='literal' else free(g,lang,q)
                masks=[sum(1<<r for r in group) for group in orders[0]]
                msgs,ys,letters=[],[],[]
                for panel,length in enumerate(c.LENS):
                    length+=1-st
                    off=g.randrange(len(text)-length+1)
                    plain=[alpha.index(x) for x in text[off:off+length]]
                    head=[B[74+panel],66,5][:st]
                    msg,row=emit(B,rule,mode,stop,head,plain,orders)
                    msgs.append(msg)
                    ys.append(row)
                    letters.append(plain)
                tr,ev=visits(B,rule,msgs,stop)
                assert ys==[[r for r,x in row] for row in tr]
                if arm=='literal':
                    assert literal(B,setting,msgs,tr,spec,orders,False)==list(map(len,ys))
                cases=[(N,P,mode,z,56,ev) for z in QS if z%q==0]
                used=set()
                for y,x,s in ev:
                    j=next(j for j,mask in enumerate(masks) if mask>>y&1)
                    group=orders[x%q][j]
                    o=c.ordinal(s,len(group),mode)
                    assert group[o]==y
                    if len(group)==1:
                        stats['singleton_calls']+=1
                    else:
                        used.add((j,o,x%q,y))
                # Same ordinal, same letter, distinct ranks on different classes.
                assert len(set((j,o) for j,o,h,y in used))<len(set((j,o,y) for j,o,h,y in used))
                stats['unused_class_slots']+=sum(q*pop(mask) for mask in masks if pop(mask)>1)-len(used)
                stats['packets_with_unseen']+=len(set(it.chain(*ys)))<82
                for case,(local,graph) in zip(cases,graphs(cases)):
                    z=case[3]
                    refined=[orders[h%q] for h in range(z)]
                    assert bounds(N,83-len(alpha),local,graph)[2]<=len(alpha)
                    for mask in masks:
                        m=pop(mask)
                        if m>1:
                            assert all((mask^(1<<r))&~graph[m][r]==0 for r in members(mask))
                    completed,where=verify(case,masks)
                    for msg,row,plain in zip(msgs,ys,letters):
                        assert plain==[where[y] for y in row]
                        for test in (refined,completed):
                            assert emit(B,rule,mode,stop,msg[:st],plain,test)==(msg,row)
                    stats[f'q{q}_to_{z}']+=1
                stats[arm+'/'+b.LANGS[lang]]+=1
                stats['letters']+=len(ev)
    return stats


def forks():
    out={}
    d=decks()
    for arm in ('literal','free'):
        for lang,(alpha,text) in enumerate(old.books()):
            for j,reader in enumerate(('SD','U0','U1')):
                relevant=[v for v in MENU if (v[1][0]=='SD' if j==0 else v[1][1].endswith(reader))]
                assert len(relevant)==12
                configs=[]
                for setting in relevant:
                    i,rule,mode=setting
                    base,stop=PAIRS[i]
                    B,st=d[base],w.start_of(*rule)
                    for z in range(24 if arm=='literal' else 4):
                        order=named((lang,b.CHARTS[z//8],b.KEYWORDS[z%8])) if arm=='literal' else QS[z]
                        configs.append((B,rule,mode,stop,[B[74],66,5][:st],order))
                for k in range(1,5):
                    key=f'{arm}/{b.LANGS[lang]}/{reader}/{k}'
                    g=rng('fork/'+key)
                    hist=[0]*42
                    g.shuffle(configs)
                    for trial in range(2000):
                        B,rule,mode,stop,head,tab=configs[trial%len(configs)]
                        orders=tab if arm=='literal' else free(g,lang,tab)
                        off=g.randrange(len(text)-64+1)
                        x=[alpha.index(z) for z in text[off:off+64]]
                        y=x[:]
                        for t in range(20,20+k):
                            y[t]=(x[t]+g.randrange(1,len(alpha)))%len(alpha)
                        a,bv=[emit(B,rule,mode,stop,head,r,orders)[0][len(head):] for r in (x,y)]
                        assert a[:20]==bv[:20] and a[20]!=bv[20]
                        last=next((t for t in range(1,41) if a[20+t:24+t]==bv[20+t:24+t]),41)
                        hist[last]+=1
                    out[key]=[statistics.median(i for i,v in enumerate(hist) for _ in range(v)),sum(hist[:5]),hist]
                    print(key,out[key][:2],flush=True)
    return out


if __name__=='__main__':
    times={}
    result={}
    for task in (exhaustive,plants,forks):
        start=cpu()
        res=task()
        key=task.__name__
        times[key]=cpu()-start
        result[key]=res
        if key!='forks':
            print(key,res,times[key],flush=True)
    save('controls',dict(cpu=times,**result))

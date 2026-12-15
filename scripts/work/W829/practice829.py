"""Exact small examples, shared-factor controls, practice packets and forks."""
from base import *
import statistics

def direct(ev,a,book):
    # No factorization. Try every integer modulo the full book period.
    mod=math.lcm(*Counter(book).values())
    tests=defaultdict(list)
    for g,y,t in ev:
        rot=book[a[g]:]+book[:a[g]]
        tests[t].append((y,[j for j,c in enumerate(rot) if c==rot[y]]))
    return all(any(all(v[i%len(v)]==y for y,v in visits) for i in range(mod))
               for visits in tests.values())

def tiny(routes):
    r=rng('tiny');stats=Counter()
    def check(book,ev,k,pin=None,expect=None):
        digits=itertools.product(range(len(book)),repeat=k) if pin is None else [pin]
        good=total=0
        for a in digits:
            total+=1
            good+=direct(ev,a,book)
        ok=bool(good)
        if expect is not None:assert ok==expect
        for route in routes:
            row=route.trial(ev,book,k,turn=pin)
            assert row[0]==('yes' if ok else 'no'),(book,ev,pin,good,row)
        stats['tables']+=total;stats['good_tables']+=good
        stats['yes' if ok else 'no']+=1
    for n in range(2,7):
        for book in M.old.partitions(n):
            ev=sorted(set((r.randrange(3),r.randrange(n),r.randrange(4)) for i in range(r.randrange(4,21))))
            check(book,ev,3)
    # Every pair of ordinals, including turns wrapping the end of the book.
    for m,n in [(2,3),(3,3),(2,4),(2,8),(3,9),(4,6),(6,10),(4,8),(6,9),(5,10)]:
        book='a'*m+'b'*n
        for i,j in itertools.product(range(m),range(n)):
            pin=[len(book)-1,m-1]
            y=[h for h,z in enumerate(book[-1:]+book[:-1]) if z=='a'][i]
            z=[h for h,c in enumerate(book[m-1:]+book[:m-1]) if c=='b'][j]
            ev=[(0,y,0),(1,z,0)]
            check(book,ev,2,pin,i%math.gcd(m,n)==j%math.gcd(m,n))
            check(book,[(0,i,0),(0,m+j,0)],1,[0],i%math.gcd(m,n)==j%math.gcd(m,n))
            if m!=n and (i-j)%math.gcd(m,n):stats['factor_only']+=2
        for trial in range(6):
            ev=[(r.randrange(2),r.randrange(m+n),r.randrange(3)) for _ in range(12)]
            check(book,ev,2)
    # All local turn pairs admit support. A three-row odd parity loop does not.
    ev=[(g,1,g) for g in range(3)]+[((g+1)%3,2,g) for g in range(3)]
    check('aabb',ev,3,expect=False)
    for t in range(3):check('aabb',[e for e in ev if e[2]!=t],3,expect=True)
    return stats

def full(routes,arms=('literal','free'),count=12):
    rows=[]
    for arm,lang in itertools.product(arms,range(2)):
        r=rng('practice/'+arm+'/'+str(lang))
        txt=M.old.P.kal(lang)
        for i in range(count):
            idx,B,f,kind,label,a,N=sample(arm,lang,i,r)
            book=books()[label]
            ws=[];roots={};wraps=singles=0
            for j,length in enumerate(M.old.P.LENS):
                z=r.randrange(len(txt)-200)
                letters=txt[z:z+length-f]
                if j//3!=1:
                    share=(24 if j<3 else 20)-f+1
                    letters=roots.setdefault(j//3,letters[:share])+letters[share:]
                xs=encode(B,f,book,a,N,letters)
                w=[W.C0[j],66,5][:f]+xs;ws.append(w)
                fail,decoded=verify(B,f,book,a,N,w)
                assert fail is None and decoded==letters
                g=B[0] if f==1 else 5
                for x,c in zip(xs,letters):
                    wraps+=int(a[g]+[h for h in B if h!=g].index(x)>=82)
                    singles+=int(book.count(c)==1)
                    g=x
            assert wraps
            ev,msg=M.ranks(ws,B,f)
            visits=[e for seq in msg for e in seq]
            replay(visits,a,book,N)
            outcomes=[]
            for R,events in zip(routes,(ev,visits)):
                pin=R.trial(events,book,turn=a)
                assert pin[0]=='yes'
                attempts=[]
                for mode,limit in [(1,.25),(2,.4),(0,1.0),(1,4.0)]:
                    row=R.trial(events,book,mode=mode,limit=limit)
                    attempts.append(row)
                    if row[0]!='cap':break
                assert row[0]!='no'
                outcomes.append([pin,attempts])
            print(arm,lang,i,label,[v[-1][-1][:3] for v in outcomes],flush=True)
            rows.append([arm,lang,i,idx,f,kind,label,len(ev),wraps,singles,outcomes])
    return rows

def forks():
    out=[]
    for arm,lang,k in itertools.product(('literal','free','keyword'),range(2),range(1,5)):
        r=rng(f'forks/{arm}/{lang}/{k}')
        txt=M.old.P.kal(lang);alpha=W.ALPHA[lang];hist=Counter()
        for i in range(2000):
            idx,B,f,kind,label,a,N=sample(arm,lang,i,r,64)
            book=books()[label]
            j=r.randrange(len(txt)-64)
            plain=txt[j:j+64]
            edit=list(plain)
            for h in range(20,20+k):edit[h]=r.choice(alpha.replace(plain[h],''))
            x=encode(B,f,book,a,N,plain)
            y=encode(B,f,book,a,N,edit)
            assert x[:20]==y[:20] and x[20]!=y[20]
            u=next((h for h in range(1,41) if x[20+h:24+h]==y[20+h:24+h]),41)
            assert u==next((h for h in range(1,41) if x[20+h:]==y[20+h:]),41)
            hist[u]+=1
        row=[arm,lang,k,statistics.median(hist.elements()),sum(hist[h] for h in range(1,5)),hist[41],dict(hist)]
        out.append(row)
        print(row[:6],flush=True)
    return out

if __name__=='__main__':
    t=time.monotonic()
    if sys.argv[1]=='forks':
        rows=forks()
        save('forks',dict(fields='arm lang k median le4 censored hist',rows=rows,elapsed=time.monotonic()-t))
    else:
        routes=[Route('pairs'),Route('powers')]
        stats=tiny(routes)
        print(stats,flush=True)
        rows=full(routes)
        for R in routes:R.close()
        save('controls',dict(tiny=stats,fields='arm lang i stop frame stream label events wraps singles routes',
            routes='pairs powers [pin,attempts]',entry=Route.fields,rows=rows,
            cpu=[R.cpu for R in routes],elapsed=time.monotonic()-t))

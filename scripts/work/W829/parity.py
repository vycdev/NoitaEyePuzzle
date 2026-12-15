"""A weaker necessary condition. Equal digits within sizes, common bit across even sizes."""
from base import *

def conventions(book):
    even=sorted({m for m in Counter(book).values() if m%2==0})
    for code in range(1<<max(0,len(even)-1)):
        mask=[-1]*11
        for i,m in enumerate(even):
            mask[m]=sum(1<<j for j in range(m) if (j+(2*code>>i))%2)
        yield mask

def oracle(ev,book,mask,turn):
    need=defaultdict(list)
    for g,y,t in ev:
        b=book[turn[g]:]+book[:turn[g]]
        need[t].append((b.count(b[y]),b[:y].count(b[y])))
    # Direct Cartesian product of the allowed digits for the used sizes.
    for req in need.values():
        sizes=sorted(set(m for m,j in req))
        def agrees(bit):
            choices=[[j for j in range(m) if mask[m]<0 or (mask[m]>>j)&1==bit] for m in sizes]
            return any(all(v[sizes.index(m)]==j for m,j in req) for v in itertools.product(*choices))
        if not (agrees(0) or agrees(1)):return False
    return True

def controls(fast):
    t=time.monotonic()
    routes=[Route(name,True) for name in ('pairs','powers')]
    r=rng('parity/tiny')
    stats=Counter()
    for book in ['00','0011','001111','010111','00011122','1111222233','112222333333']:
        for mask in conventions(book):
            for i in range(12):
                ev=[(r.randrange(2),r.randrange(len(book)),r.randrange(4)) for _ in range(10)]
                ok=sum(oracle(ev,book,mask,a) for a in itertools.product(range(len(book)),repeat=2))
                status='yes' if ok else 'no'
                for R in routes:
                    for mode in ((0,3) if fast else (0,)):assert R.trial(ev,book,2,masks=mask,mode=mode)[0]==status
                stats['tables']+=len(book)**2
                stats[status]+=1
    print(stats,flush=True)
    rows=[]
    for lang in (0,1):
        r=rng('parity/full/'+str(lang));txt=M.old.P.kal(lang)
        for i in range(24):
            idx,B,f,_,label,a,N=sample('free',lang,i,r)
            book=books()[label]
            masks=list(conventions(book));code=r.randrange(len(masks));mask=masks[code]
            sizes=sorted(set(Counter(book).values()))
            picks=[]
            for j in N:
                picks.append({m:r.choice([q for q in range(m) if mask[m]<0 or (mask[m]>>q)&1==j%2])
                              for m in sizes})
            roots={};ws=[]
            for j,length in enumerate(M.old.P.LENS):
                z=r.randrange(len(txt)-200)
                letters=txt[z:z+length-f]
                if j//3!=1:
                    share=(24 if j<3 else 20)-f+1
                    letters=roots.setdefault(j//3,letters[:share])+letters[share:]
                seq=[W.C0[j],66,5][:f]
                g=B[0] if f==1 else 5
                for h,c in enumerate(letters):
                    v=forward(book)[a[g]][c]
                    g=lists(B)[g][v[picks[h][len(v)]]]
                    seq.append(g)
                ws.append(seq)
            ev,full=M.ranks(ws,B,f)
            parity_replay(ev,a,book,mask)
            attempts=[]
            for R in routes:
                pin=R.trial(ev,book,turn=a,masks=mask,mode=3 if fast else 0)
                assert pin[0]=='yes'
                tested=[]
                for mode in (1,2,0):
                    row=R.trial(ev,book,mode=mode,limit=.4,masks=mask)
                    tested.append(row)
                    if row[0]!='cap':break
                assert row[0]=='yes',(label,code,tested)
                attempts.append([pin,tested])
            rows.append([lang,i,label,code,attempts])
    for R in routes:R.close()
    print(len(rows))
    save('parity_fast_controls' if fast else 'parity_controls',dict(tiny=stats,fields='lang i label flip_code attempts',rows=rows,
         cpu=[R.cpu for R in routes],elapsed=time.monotonic()-t))

def screen(route,part,limit,prior=None):
    start=time.monotonic()
    R=Route(route,True)
    cpu=time.process_time()
    rows=[]
    previous={};budget=1100 if part=='eyes' else 265
    if prior:
        if part=='null':budget=310
        for path in prior.split(','):
            data=json.loads((OUT/(path+'.json')).read_text())
            assert data['route']==route
            previous.update({tuple(row[:4]):row[4][0] for row in data['rows']})
            budget-=data['cpu']
    for name,ws,D in packets():
        if (part=='eyes')!=(name=='eye'):continue
        for deck,B in D.items():
            also,ev,raw=traces(ws,B)
            counts=Counter()
            for label in patterns():
                book=books()[label]
                for code,mask in enumerate(conventions(book)):
                    if prior and part=='null' and (name,deck,label,code) in previous:continue
                    if previous.get((name,deck,label,code),'cap')!='cap':continue
                    if R.cpu+limit>budget:break
                    row=R.trial(ev if route=='pairs' else raw,book,limit=limit,also=also,masks=mask,mode=3 if prior or part!="eyes" else 0)
                    rows.append([name,deck,label,code,row])
                    counts[row[0]]+=1
                if name=='eye':print(deck,label,counts,R.cpu,flush=True)
            print(name,deck,counts,R.cpu,flush=True)
    R.close()
    file='parity_'+route+'_'+part+('_'+str(limit) if prior else '')
    save(file,dict(route=route,part=part,limit=limit,prior=prior,
        fields='packet deck label flip_code decision',decision=R.fields,rows=rows,cpu=R.cpu,
        parent=time.process_time()-cpu,elapsed=time.monotonic()-start))

if __name__=='__main__':
    if sys.argv[1] in ('controls','fast_controls'):controls(sys.argv[1]=='fast_controls')
    else:screen(sys.argv[1],sys.argv[2],float(sys.argv[3]),*sys.argv[4:])

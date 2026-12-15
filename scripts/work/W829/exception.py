"""Follow-up 2. Arbitrary four-way order for EN, one detached digit for FI."""
from base import *
from parity import conventions,oracle

def options(book):
    base=next(conventions(book))
    if len(set(book))==27:
        for i,j in itertools.combinations(range(4),2):
            mask=base.copy()
            mask[4]=(1<<i)+(1<<j)
            if mask[4] not in (5,10):yield mask[4],mask
    else:
        assert len(set(book))==30
        for size in (4,6,10):
            mask=base.copy()
            mask[0]=size;mask[size]=-1
            yield size,mask

def reference(ev,book,mask,turn):
    if mask[0]<0:return oracle(ev,book,mask,turn)
    period=math.lcm(*Counter(book).values())
    req=defaultdict(list)
    for g,y,t in ev:
        b=book[turn[g]:]+book[:turn[g]]
        req[t].append((b.count(b[y]),b[:y].count(b[y])))
    ex=mask[0]
    for v in req.values():
        if len({j for m,j in v if m==ex})>1:return False
        if not any(all(i%m==j for m,j in v if m!=ex) for i in range(period)):return False
    return True

def controls():
    t=time.monotonic()
    routes=[Route(name,True) for name in ('pairs','powers')]
    r=rng('exception/tiny')
    stats=Counter()
    for word in ('aabbbb','ababbb','aabbbbcccccc','aaabbbbbbcc','aaaaabbbbbbbbbbcc'):
        masks=[]
        if len(word)==6:
            for i,j in itertools.combinations(range(4),2):
                mask=next(conventions(word));mask[4]=(1<<i)+(1<<j)
                masks.append(mask)
        for size in (4,6,10):
            mask=next(conventions(word));mask[0]=size;mask[size]=-1
            masks.append(mask)
        for mask in masks:
            for i in range(8):
                ev=[(r.randrange(2),r.randrange(len(word)),r.randrange(4)) for _ in range(9)]
                ok=sum(reference(ev,word,mask,a) for a in itertools.product(range(len(word)),repeat=2))
                status='yes' if ok else 'no'
                for R in routes:
                    for mode in (0,3):assert R.trial(ev,word,2,masks=mask,mode=mode)[0]==status
                stats['tables']+=len(word)**2
                stats[status]+=1
    print(stats,flush=True)
    rows=[]
    for lang in (0,1):
        r=rng('exception/full/'+str(lang));txt=M.old.P.kal(lang)
        for i in range(24):
            idx,B,f,_,_,a,N=sample('free',lang,i,r)
            label=W.LANGS[lang]+'/'+W.CHARTS[(i//3+i)%2]+'/'+str(r.randrange(9))
            book=books()[label]
            menu=list(options(book));code,mask=menu[i%len(menu)]
            ex=mask[0] if lang else 4
            if not lang:
                even=[j for j in range(4) if not (code>>j)&1]
                odd=[j for j in range(4) if (code>>j)&1]
                r.shuffle(even);r.shuffle(odd)
                perm=[even[0],odd[0],even[1],odd[1]]
                digits=[perm[n%4] for n in N]
            else:digits=[r.randrange(ex) for n in N]
            ws=[];roots={}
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
                    q=digits[h] if len(v)==ex else N[h]%len(v)
                    g=lists(B)[g][v[q]]
                    seq.append(g)
                ws.append(seq)
            ev,full=M.ranks(ws,B,f)
            parity_replay(ev,a,book,mask)
            attempts=[]
            for R in routes:
                pin=R.trial(ev,book,turn=a,masks=mask,mode=3)
                assert pin[0]=='yes'
                tested=[]
                for mode in (1,2,3):
                    row=R.trial(ev,book,mode=mode,limit=.4,masks=mask)
                    tested.append(row)
                    if row[0]!='cap':break
                assert row[0]=='yes',(label,code,tested)
                attempts.append([pin,tested])
            rows.append([lang,i,label,code,attempts])
    for R in routes:R.close()
    print(len(rows))
    save('exception_controls',dict(tiny=stats,fields='lang i label code attempts',rows=rows,
         cpu=[R.cpu for R in routes],elapsed=time.monotonic()-t))

def screen(route,part,limit,prior=None):
    start=time.monotonic()
    R=Route(route,True)
    cpu=time.process_time()
    rows=[]
    previous={};budget=1000 if part=='eyes' else 100
    if prior:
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
                if '/cycle/' in label:continue
                book=books()[label]
                for code,mask in options(book):
                    if previous.get((name,deck,label,code),'cap')!='cap':continue
                    if R.cpu+limit>budget:break
                    row=R.trial(ev if route=='pairs' else raw,book,limit=limit,also=also,masks=mask,mode=3)
                    rows.append([name,deck,label,code,row])
                    counts[row[0]]+=1
                if name=='eye':print(deck,label,counts,R.cpu,flush=True)
            print(name,deck,counts,R.cpu,flush=True)
    R.close()
    file='exception_'+route+'_'+part+('_'+str(limit) if prior else '')
    save(file,dict(route=route,part=part,limit=limit,prior=prior,
        fields='packet deck label mask_or_size decision',decision=R.fields,rows=rows,cpu=R.cpu,
        parent=time.process_time()-cpu,elapsed=time.monotonic()-start))

if __name__=='__main__':
    if sys.argv[1]=='controls':controls()
    else:screen(sys.argv[1],sys.argv[2],float(sys.argv[3]),*sys.argv[4:])

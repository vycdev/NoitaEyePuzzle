"""A: binary-column matrices and chronological right-composed decks."""
import itertools

WORDS=((),(0,),(1,),(0,1),(1,0),(0,)*7,(1,)*76)
S=(2,4,3)
ST=(2,6,3)

def mv(m,x):
    z=0
    for j in range(3):
        if x>>j&1:z^=m[j]
    return z

def mul(a,b):return tuple(mv(a,x) for x in b)

def rank(m):
    basis=[0]*3
    for v in m:
        for i in (2,1,0):
            if v>>i&1:
                if basis[i]:v^=basis[i]
                else:basis[i]=v;break
    return sum(x!=0 for x in basis)

def matrices():
    return [tuple((c>>(3*j))&7 for j in range(3)) for c in range(512)
            if rank(tuple((c>>(3*j))&7 for j in range(3)))==3]

def dual(m):
    inv=tuple(next(x for x in range(1,8) if mv(m,x)==1<<j) for j in range(3))
    return tuple(sum(((inv[i]>>j)&1)<<i for i in range(3)) for j in range(3))

def name(n):return list(range(83)) if n==0 else [(q**3+7)%83 for q in range(83)]
def readers(a):return [0]+[7+2*j for j in range(a-1)]

def action(m,rep,mode):
    k=dual(m) if rep==1 and mode!='M1' else m
    step=2 if mode=='M2' else 1
    return [mv(k,q+1)-1 for q in range(7)]+[7+(j+step)%76 for j in range(76)]

def physical(mode):
    rows=[]
    for m in matrices():
        for rep in range(2):
            for n in range(2):
                d=name(n);u=action(m,rep,mode)
                rows.append(dict(k='M',m=list(m),rep=rep,name=n,
                    image=[d[u[q]] for q in range(83)],
                    fixed=[q for q in range(83) if u[q]==q]))
    for a in (27,30):
        for rep in range(2):
            for n in range(2):
                for w in WORDS:
                    d=name(n);reset=d[:];out=[];pos=[];r=readers(a)
                    for x in w:
                        y=d[r[x]];out.append(y);pos.append(reset.index(y))
                        u=action(ST if x==1 else S,rep,mode)
                        d=[d[u[q]] for q in range(83)]
                    rows.append(dict(k='P',A=a,rep=rep,name=n,w=list(w),
                                     out=out,positions=pos,end=d))
    return rows

def inverse(rows):
    ans=[]
    for row in rows:
        n=row['name'];d=name(n);rep=row['rep']
        if row['k']=='M':
            u=action(tuple(row['m']),rep,'LAW');im=[d[q] for q in u]
            lookup={y:q for q,y in enumerate(im)};back=[lookup[y] for y in row['image']]
            ans.append(dict(back=back,bad=[q for q in range(83) if back[q]!=q],replay=im))
        else:
            r=readers(row['A']);dec=[];stopped=False
            for y in row['out']:
                bank=[d[q] for q in r]
                if stopped or y not in bank:dec.append(-1);stopped=True;continue
                x=bank.index(y);dec.append(x)
                u=action(ST if x==1 else S,rep,'LAW');d=[d[q] for q in u]
            d=name(n);replay=[]
            for x in row['w']:
                replay.append(d[r[x]])
                u=action(ST if x==1 else S,rep,'LAW');d=[d[q] for q in u]
            ans.append(dict(decoded=dec,replay=replay,
                bad=[i for i,(x,y) in enumerate(zip(replay,row['out'])) if x!=y]))
    return ans

def observe(rows,inv):
    obs=[]
    for row,v in zip(rows,inv):
        if row['k']=='M':
            d=name(row['name']);lookup={y:q for q,y in enumerate(d)};actual=[lookup[x] for x in row['image']]
            fixed=[q for q,x in enumerate(actual) if q==x]
            rr=rank(tuple(row['m'][j]^(1<<j) for j in range(3)))
            obs.append(dict(fixed=fixed,character=len(fixed),expected=2**(3-rr)-1,
                            inverse_ok=not v['bad']))
        else:
            product=(1,2,4)
            for x in row['w']:product=mul(product,ST if x==1 else S)
            wf=sum(mv(product,x)==x for x in range(1,8))+(76 if len(row['w'])%76==0 else 0)
            obs.append(dict(coverage=sorted(set(row['positions'])),
                doubles=[i for i in range(1,len(row['out'])) if row['out'][i]==row['out'][i-1]],
                inverse_ok=v['decoded']==row['w'],replay_ok=not v['bad'],
                word_character=sum(x==y for x,y in zip(row['end'],name(row['name']))),word_expected=wf))
    return obs

def graph(mode):
    ms=matrices();words={(1,2,4):[]};queue=[(1,2,4)]
    for m in queue:
        for j,g in enumerate((S,ST)):
            z=mul(m,g)
            if z not in words:words[z]=words[m]+[j];queue.append(z)
    gens=[[action(g,r,mode) for g in (S,ST)] for r in range(2)]
    orbits=[]
    for gg in gens:
        unseen=set(range(83));oo=[]
        while unseen:
            seed=min(unseen);o={seed};qq=[seed]
            for x in qq:
                for g in gg:
                    y=g[x]
                    if y not in o:o.add(y);qq.append(y)
            oo.append(sorted(o));unseen-=o
        orbits.append(oo)
    inter=[];hist={}
    for h in itertools.permutations(range(7)):
        failure=None
        for j in range(2):
            for x in range(7):
                if h[gens[0][j][x]]!=gens[1][j][h[x]]:
                    failure=f'{j}:{x}';break
            if failure:break
        if failure:hist[failure]=hist.get(failure,0)+1
        else:inter.append(list(h))
    no_double=[]
    for a in (27,30):
        r=readers(a)
        for rep in range(2):
            bad=[]
            for x in range(a):
                u=action(ST if x==1 else S,rep,mode)
                for y in range(a):
                    if u[r[y]]==r[x]:bad.append([x,y])
            no_double.append(dict(A=a,rep=rep,bad=bad))
    products=[]
    for m in ms:
        for j,h in enumerate((S,ST)):
            z=mul(m,h);ok=[]
            for rep in range(2):
                p=action(m,rep,mode);q=action(h,rep,mode);t=action(z,rep,mode)
                ok.append(all(p[q[x]]==t[x] for x in range(7)))
            products.append(dict(m=list(m),generator=j,target=list(z),seven_ok=ok))
    stabilizer=[m for m in ms if mv(m,1)==1]
    invariant=[x for x in range(7) if all(action(m,1,mode)[x]==x for m in stabilizer)]
    return dict(group=[dict(m=list(m),word=words[m]) for m in ms],products=products,
        stabilizer=[list(m) for m in stabilizer],stabilizer_dual_fixed=invariant,
        generators=gens,orbits=orbits,intertwiners=inter,rejection_hist=hist,
        group_size=len(words),no_double=no_double)

def decision(rows,inv,obs,g):
    paths=[(r,v,o) for r,v,o in zip(rows,inv,obs) if r['k']=='P']
    cover=[]
    for a in (27,30):
        for rep in range(2):
            for n in range(2):
                chosen=[r for r,v,o in paths if (r['A'],r['rep'],r['name'])==(a,rep,n) and len(r['w']) in (7,76)]
                cover.append(dict(A=a,rep=rep,name=n,sites=sorted(set().union(*(set(r['positions']) for r in chosen)))))
    headers=[]
    for i,(r,v,o) in enumerate(paths):
        for s,_,_ in paths[i+1:]:
            if (r['A'],r['rep'],r['name'])!=(s['A'],s['rep'],s['name']):continue
            k=0
            while k<min(len(r['w']),len(s['w'])) and r['w'][k]==s['w'][k]:k+=1
            headers.append(r['out'][:k]==s['out'][:k])
    naming=[];rho=name(1)
    for i in range(0,len(rows),2):
        if rows[i]['k']!='M':break
        naming.append([rho[x] for x in rows[i]['image']]==rows[i+1]['image'])
    for r,_,_ in paths:
        if r['name']:continue
        s=next(t for t,_,_ in paths if (t['A'],t['rep'],t['name'],t['w'])==(r['A'],r['rep'],1,r['w']))
        naming.append([rho[x] for x in r['out']]==s['out'] and [rho[x] for x in r['end']]==s['end'])
    char=all(obs[i]['character']==obs[i+2]['character'] for i in range(0,672,4))
    badmat=sum(bool(v['bad']) for r,v in zip(rows,inv) if r['k']=='M')
    badpath=sum(not(o['inverse_ok'] and o['replay_ok']) for r,o in zip(rows,obs) if r['k']=='P')
    nd=sum(len(t['bad']) for t in g['no_double'])
    nonconj=not g['intertwiners'] and all(sum(len(x)==7 for x in z)==1 for z in g['orbits'])
    return dict(rows=len(rows),matrix_rows=672,path_rows=len(paths),epsilon=sum(not r['w'] for r,_,_ in paths),
        events=sum(len(r['w']) for r,_,_ in paths),matrix_bad_rows=badmat,path_bad_rows=badpath,
        bad_events=sum(len(v['bad']) for r,v in zip(rows,inv) if r['k']=='P'),
        double_events=sum(len(o['doubles']) for r,v,o in paths),no_double_violations=nd,
        coverage=cover,headers_checked=len(headers),headers_ok=all(headers),
        naming_checked=len(naming),naming_ok=all(naming),character_pair_equal=char,
        nonconjugate=nonconj,clock_order=max(len(x) for x in g['orbits'][0]),
        model_ok=not(badmat or badpath or nd) and nonconj and char and all(len(t['sites'])==83 for t in cover))

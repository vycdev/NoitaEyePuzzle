"""C: independent row-bit Gaussian elimination, explicit set functions.
No A/B imports; reconstructs all rows and summaries before full recursive compare.
Shared literal domain and JSON schema, one author; no organizational independence.
"""
import itertools
import json

def rows_of(cols):return [sum(((cols[j]>>i)&1)<<j for j in range(3)) for i in range(3)]
def apply(rows,x):return sum(((row&x).bit_count()%2)<<i for i,row in enumerate(rows))
def inv(rows):
    a=[rows[i]|(1<<(i+3)) for i in range(3)]
    for j in range(3):
        pivot=next((i for i in range(j,3) if a[i]>>j&1),None)
        if pivot is None:return None
        a[j],a[pivot]=a[pivot],a[j]
        for i in range(3):
            if i!=j and a[i]>>j&1:a[i]^=a[j]
    return [v>>3 for v in a]
def allcols():
    return [[(code>>(3*i))&7 for i in range(3)] for code in range(512)
            if inv(rows_of([(code>>(3*i))&7 for i in range(3)])) is not None]
def labels(n):return [q if n==0 else (q**3+7)%83 for q in range(83)]
def readers(a):return [0]+[7+2*(i-1) for i in range(1,a)]
def u(cols,rep,mode):
    rr=rows_of(cols)
    if rep==1 and mode!='M1':
        ii=inv(rr);rr=[sum(((ii[j]>>i)&1)<<j for j in range(3)) for i in range(3)]
    return [apply(rr,x)-1 for x in range(1,8)]+[7+(i+(2 if mode=='M2' else 1))%76 for i in range(76)]
def fixtures():return [[],[0],[1],[0,1],[1,0],[0]*7,[1]*76]
def source(cols):return [2,6,3] if cols==1 else [2,4,3]
def path(word,a,rep,n,mode):
    mapping=list(range(83));d=labels(n);out=[];positions=[]
    for letter in word:
        site=mapping[readers(a)[letter]];positions.append(site);out.append(d[site])
        step=u(source(letter),rep,mode)
        mapping=[mapping[step[i]] for i in range(83)]
    return out,positions,[d[v] for v in mapping]
def certificate(mode):
    columns=allcols();identity=(1,2,4);paths={identity:[]};front=[identity]
    for cur in front:
        rr=rows_of(cur)
        for j,g in enumerate(([2,4,3],[2,6,3])):
            target=tuple(apply(rr,v) for v in g)
            if target not in paths:paths[target]=paths[cur]+[j];front.append(target)
    generators=[[u(g,rep,mode) for g in ([2,4,3],[2,6,3])] for rep in range(2)]
    all_orbits=[]
    for gg in generators:
        equivalence=[{i} for i in range(83)]
        # Orbit traversal, at most83 vertices and166 directed edges.
        used=set();orbits=[]
        for i in range(83):
            if i in used:continue
            active=[i];seen={i}
            for p in active:
                for g in gg:
                    if g[p] not in seen:seen.add(g[p]);active.append(g[p])
            used|=seen;orbits.append(sorted(seen))
        all_orbits.append(orbits)
    good=[];hist={}
    for p in itertools.permutations(range(7)):
        first=None
        for i in range(2):
            for q in range(7):
                if p[generators[0][i][q]]!=generators[1][i][p[q]] and first is None:first=(i,q)
        if first is None:good.append(list(p))
        else:
            key='%d:%d'%first;hist[key]=hist.get(key,0)+1
    nd=[]
    for a in (27,30):
        for rep in range(2):
            rr=readers(a);bad=[]
            for x in range(a):
                uu=u(source(x),rep,mode)
                for y in range(a):
                    if uu[rr[y]]==rr[x]:bad.append([x,y])
            nd.append({'A':a,'rep':rep,'bad':bad})
    products=[]
    for m in columns:
        for j,h in enumerate(([2,4,3],[2,6,3])):
            z=[apply(rows_of(m),v) for v in h];ok=[]
            for rep in range(2):
                p=u(m,rep,mode);q=u(h,rep,mode);r=u(z,rep,mode)
                ok.append(all(p[q[x]]==r[x] for x in range(7)))
            products.append({'m':m,'generator':j,'target':z,'seven_ok':ok})
    stab=[m for m in columns if apply(rows_of(m),1)==1]
    fixed=[x for x in range(7) if all(u(m,1,mode)[x]==x for m in stab)]
    return {'group':[{'m':m,'word':paths[tuple(m)]} for m in columns],'products':products,
            'stabilizer':stab,'stabilizer_dual_fixed':fixed,
            'generators':generators,'orbits':all_orbits,'intertwiners':good,'rejection_hist':hist,
            'group_size':len(paths),'no_double':nd}

def expected(mode):
    physical=[];inverse=[];observer=[]
    for m in allcols():
        for rep in range(2):
            for n in range(2):
                names=labels(n);actual=u(m,rep,mode);law=u(m,rep,'LAW')
                images=[names[v] for v in actual];fixed=[q for q,v in enumerate(actual) if q==v]
                physical.append({'k':'M','m':m,'rep':rep,'name':n,'image':images,'fixed':fixed})
                undo={v:i for i,v in enumerate(law)};back=[undo[v] for v in actual];bad=[i for i in range(83) if back[i]!=i]
                inverse.append({'back':back,'bad':bad,'replay':[names[v] for v in law]})
                observer.append({'fixed':fixed,'character':len(fixed),
                    'expected':sum(apply(rows_of(m),x)==x for x in range(1,8)), 'inverse_ok':len(bad)==0})
    for a in (27,30):
        for rep in range(2):
            for n in range(2):
                for w in fixtures():
                    out,pos,end=path(w,a,rep,n,mode)
                    physical.append({'k':'P','A':a,'rep':rep,'name':n,'w':w,'out':out,'positions':pos,'end':end})
                    original=labels(n);decoded=[];failed=False;rr=readers(a)
                    for y in out:
                        candidates={original[rr[x]]:x for x in range(a)}
                        if failed or y not in candidates:failed=True;decoded.append(-1)
                        else:
                            x=candidates[y];decoded.append(x);uu=u(source(x),rep,'LAW')
                            original=[original[uu[q]] for q in range(83)]
                    replay=path(w,a,rep,n,'LAW')[0]
                    bad=[j for j in range(len(out)) if out[j]!=replay[j]]
                    inverse.append({'decoded':decoded,'replay':replay,'bad':bad})
                    product=[1,2,4]
                    for x in w:product=[apply(rows_of(product),v) for v in source(x)]
                    wc=sum(apply(rows_of(product),x)==x for x in range(1,8))+(76 if len(w)%76==0 else 0);initial=labels(n)
                    observer.append({'coverage':sorted(set(pos)),
                        'doubles':[j for j in range(1,len(out)) if out[j-1]==out[j]],
                        'inverse_ok':decoded==w,'replay_ok':bad==[],
                        'word_character':sum(end[q]==initial[q] for q in range(83)), 'word_expected':wc})
    cert=certificate(mode)
    pp=physical[672:];oo=observer[672:];vv=inverse[672:];coverage=[]
    for a in (27,30):
        for rep in range(2):
            for n in range(2):
                sites=set()
                for r in pp:
                    if (r['A'],r['rep'],r['name'])==(a,rep,n) and len(r['w']) in (7,76):sites.update(r['positions'])
                coverage.append({'A':a,'rep':rep,'name':n,'sites':sorted(sites)})
    headers=[]
    for i,l in enumerate(pp):
        for r in pp[i+1:]:
            if (l['A'],l['rep'],l['name'])!=(r['A'],r['rep'],r['name']):continue
            equal=True
            for j in range(min(len(l['w']),len(r['w']))):
                if l['w'][j]!=r['w'][j]:break
                equal=equal and l['out'][j]==r['out'][j]
            headers.append(equal)
    naming=[];rho=labels(1)
    for i in range(0,672,2):naming.append([rho[x] for x in physical[i]['image']]==physical[i+1]['image'])
    for i in range(672,728):
        r=physical[i]
        if r['name']!=0:continue
        s=physical[i+7]
        naming.append(all([rho[x] for x in r[f]]==s[f] for f in ('out','end')))
    bm=sum(bool(v['bad']) for v in inverse[:672]);bp=sum(not(o['inverse_ok'] and o['replay_ok']) for o in oo)
    nonconj=not cert['intertwiners'] and all(sum(len(o)==7 for o in z)==1 for z in cert['orbits'])
    char=all(observer[j]['character']==observer[j+2]['character'] for j in range(0,672,4))
    nd=sum(len(x['bad']) for x in cert['no_double'])
    dec={'rows':728,'matrix_rows':672,'path_rows':56,'epsilon':8,'events':712,
        'matrix_bad_rows':bm,'path_bad_rows':bp,'bad_events':sum(len(v['bad']) for v in vv),
        'double_events':sum(len(o['doubles']) for o in oo),'no_double_violations':nd,
        'coverage':coverage,'headers_checked':len(headers),'headers_ok':all(headers),
        'naming_checked':len(naming),'naming_ok':all(naming),'character_pair_equal':char,
        'nonconjugate':nonconj,'clock_order':max(map(len,cert['orbits'][0])),
        'model_ok':bm==bp==nd==0 and nonconj and char and all(len(x['sites'])==83 for x in coverage)}
    return {'schema':861,'mode':mode,'complete':True,'physical':physical,'inverse':inverse,
            'observer':observer,'certificate':cert,'decision':dec}

def compare(actual,wanted):
    mismatches=[];visits=0
    def walk(a,b,p):
        nonlocal visits
        visits+=1
        if type(a)!=type(b):mismatches.append(p+':type');return
        if isinstance(b,dict):
            if set(a)!=set(b):mismatches.append(p+':keys')
            for k in b:
                if k in a:walk(a[k],b[k],p+'/'+k)
                else:mismatches.append(p+'/'+k+':missing')
        elif isinstance(b,list):
            if len(a)!=len(b):mismatches.append(p+':length')
            for j in range(len(b)):
                if j<len(a):walk(a[j],b[j],p+'/'+str(j))
                else:mismatches.append(p+'/'+str(j)+':missing')
        elif a!=b:mismatches.append(p+':value')
    walk(actual,wanted,'')
    return {'ok':not mismatches,'visits':visits,'mismatch_count':len(mismatches),'first':mismatches[:12]}

def check_bytes(data,mode):
    obj=json.loads(data)
    return compare(obj,expected(mode))

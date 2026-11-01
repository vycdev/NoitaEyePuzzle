"""B: functional permutations; normals from transported plane incidence sets.
No A imports. State ownership runs card->site, rather than A's site->card.
"""
from itertools import permutations

def dot(x,y):return (x&y).bit_count()%2
def img(cols,x):
    bits=[(x//(2**i))%2 for i in range(3)]
    return (cols[0] if bits[0] else 0)^(cols[1] if bits[1] else 0)^(cols[2] if bits[2] else 0)
def all_m():
    result=[]
    for c in range(512):
        v=[(c//(8**i))%8 for i in range(3)]
        if len({img(v,x) for x in range(8)})==8:result.append(v)
    return result
def deck(n):return [q if n==0 else (q*q*q+7)%83 for q in range(83)]
def bank(a):return [0]+[2*x+5 for x in range(1,a)]
def perm(m,rep,mode):
    point=[img(m,x) for x in range(1,8)]
    if rep and mode!='M1':
        p=[]
        for y in range(1,8):
            plane={point[x-1] for x in range(1,8) if dot(x,y)==0}
            p.append(next(z for z in range(1,8) if {x for x in range(1,8) if dot(x,z)==0}==plane))
    else:p=point
    return [v-1 for v in p]+[7+((j+(2 if mode=='M2' else 1))%76) for j in range(76)]
def words():return [[],[0],[1],[0,1],[1,0],[0 for _ in range(7)],[1 for _ in range(76)]]
def trace(w,a,rep,n,mode):
    initial=deck(n);location=[0]*83
    for site,label in enumerate(initial):location[label]=site
    out=[];positions=[];read=bank(a)
    for letter in w:
        label=location.index(read[letter]);out.append(label);positions.append(initial.index(label))
        u=perm([2,6,3] if letter==1 else [2,4,3],rep,mode)
        undo=[0]*83
        for q,dest in enumerate(u):undo[dest]=q
        location=[undo[q] for q in location]
    final=[0]*83
    for label,site in enumerate(location):final[site]=label
    return out,positions,final
def physical(mode):
    rr=[]
    for m in all_m():
        for rep in (0,1):
            for n in (0,1):
                u=perm(m,rep,mode);d=deck(n)
                rr.append({'k':'M','m':m,'rep':rep,'name':n,'image':list(map(d.__getitem__,u)),
                           'fixed':[x for x in range(83) if u[x]==x]})
    for a in (27,30):
        for rep in (0,1):
            for n in (0,1):
                for w in words():
                    out,pos,end=trace(w,a,rep,n,mode)
                    rr.append({'k':'P','A':a,'rep':rep,'name':n,'w':w,'out':out,'positions':pos,'end':end})
    return rr
def inverse(rows):
    vv=[]
    for row in rows:
        rep=row['rep'];n=row['name'];d=deck(n)
        if row['k']=='M':
            law=perm(row['m'],rep,'LAW');expected=[d[x] for x in law]
            lookup={label:q for q,label in enumerate(expected)}
            back=[lookup[label] for label in row['image']]
            vv.append({'back':back,'bad':[q for q in range(83) if q!=back[q]],'replay':expected})
        else:
            loc={label:q for q,label in enumerate(d)};r=bank(row['A']);decoded=[];halt=False
            for label in row['out']:
                site=loc[label]
                if halt or site not in r:decoded.append(-1);halt=True;continue
                letter=r.index(site);decoded.append(letter)
                u=perm([2,6,3] if letter==1 else [2,4,3],rep,'LAW')
                invu={site:q for q,site in enumerate(u)}
                loc={label:invu[site] for label,site in loc.items()}
            replay=trace(row['w'],row['A'],rep,n,'LAW')[0]
            vv.append({'decoded':decoded,'replay':replay,
                       'bad':[i for i in range(len(replay)) if replay[i]!=row['out'][i]]})
    return vv
def observe(rows,vs):
    zz=[]
    for row,v in zip(rows,vs):
        if row['k']=='M':
            d=deck(row['name']);f=[q for q,y in enumerate(row['image']) if d[q]==y]
            expected=sum(img(row['m'],x)==x for x in range(1,8))
            zz.append({'fixed':f,'character':len(f),'expected':expected,'inverse_ok':len(v['bad'])==0})
        else:
            used={x for x in row['positions']}
            p=[1,2,4]
            for letter in row['w']:p=[img(p,x) for x in ([2,6,3] if letter==1 else [2,4,3])]
            wc=sum(img(p,x)==x for x in range(1,8))+(76 if len(row['w'])%76==0 else 0);initial=deck(row['name'])
            zz.append({'coverage':sorted(used),'doubles':[j for j in range(1,len(row['out'])) if row['out'][j-1]==row['out'][j]],
                       'inverse_ok':all(x==y for x,y in zip(v['decoded'],row['w'])) and len(v['decoded'])==len(row['w']),
                       'replay_ok':v['bad']==[],'word_character':sum(row['end'][q]==initial[q] for q in range(83)),
                       'word_expected':wc})
    return zz
def graph(mode):
    ms=all_m();idn=(1,2,4);found={idn:[]};todo=[idn]
    for cols in todo:
        for bit,right in enumerate(([2,4,3],[2,6,3])):
            z=tuple(img(cols,x) for x in right)
            if z not in found:todo.append(z);found[z]=found[cols]+[bit]
    gg=[[perm(m,r,mode) for m in ([2,4,3],[2,6,3])] for r in (0,1)]
    oo=[]
    for generators in gg:
        assigned=set();components=[]
        for root in range(83):
            if root in assigned:continue
            visited={root};front=[root]
            for v in front:
                for g in generators:
                    if g[v] not in visited:visited.add(g[v]);front.append(g[v])
            assigned.update(visited);components.append(sorted(visited))
        oo.append(components)
    good=[];hh={}
    for h in permutations(range(7)):
        errors=[(j,x) for j in range(2) for x in range(7) if h[gg[0][j][x]]!=gg[1][j][h[x]]]
        if errors:
            j,x=errors[0];key=str(j)+':'+str(x);hh[key]=hh.get(key,0)+1
        else:good.append(list(h))
    nd=[]
    for a in (27,30):
        r=bank(a)
        for rep in (0,1):
            bad=[]
            for letter in range(a):
                p=perm([2,6,3] if letter==1 else [2,4,3],rep,mode)
                bad.extend([letter,b] for b in range(a) if p[r[b]]==r[letter])
            nd.append({'A':a,'rep':rep,'bad':bad})
    products=[]
    for m in ms:
        for j,h in enumerate(([2,4,3],[2,6,3])):
            z=[img(m,x) for x in h];ok=[]
            for rep in (0,1):
                left=perm(m,rep,mode);right=perm(h,rep,mode);target=perm(z,rep,mode)
                ok.append([left[right[x]] for x in range(7)]==target[:7])
            products.append({'m':m,'generator':j,'target':z,'seven_ok':ok})
    stab=[m for m in ms if img(m,1)==1]
    fixed=[x for x in range(7) if all(perm(m,1,mode)[x]==x for m in stab)]
    return {'group':[{'m':m,'word':found[tuple(m)]} for m in ms],'products':products,
            'stabilizer':stab,'stabilizer_dual_fixed':fixed,
            'generators':gg,'orbits':oo,'intertwiners':good,'rejection_hist':hh,
            'group_size':len(found),'no_double':nd}

def decision(rows,inverses,observations,certificate):
    pp=[r for r in rows if r['k']=='P'];cov=[]
    for a in (27,30):
        for rep in (0,1):
            for n in (0,1):
                seen=set()
                for r in pp:
                    if r['A']==a and r['rep']==rep and r['name']==n and len(r['w']) in [7,76]:seen.update(r['positions'])
                cov.append({'A':a,'rep':rep,'name':n,'sites':sorted(seen)})
    header_count=0;header_ok=True
    for i in range(len(pp)):
        for j in range(i+1,len(pp)):
            l,r=pp[i],pp[j]
            if [l[x] for x in ('A','rep','name')]!=[r[x] for x in ('A','rep','name')]:continue
            header_count+=1
            for t in range(min(len(l['w']),len(r['w']))):
                if l['w'][t]!=r['w'][t]:break
                header_ok=header_ok and l['out'][t]==r['out'][t]
    nn=0;name_ok=True;matrix_targets={(tuple(r['m']),r['rep']):r for r in rows if r['k']=='M' and r['name']==1}
    for r in rows:
        if r['name']!=0:continue
        if r['k']=='M':
            target=matrix_targets[(tuple(r['m']),r['rep'])]
            fields=['image']
        else:
            target=next(s for s in pp if s['name']==1 and [s[x] for x in ('A','rep','w')]==[r[x] for x in ('A','rep','w')]);fields=['out','end']
        nn+=1
        name_ok=name_ok and all([(x*x*x+7)%83 for x in r[f]]==target[f] for f in fields)
    bm=0;bp=0;be=0;dbl=0
    for r,v,o in zip(rows,inverses,observations):
        if r['k']=='M':bm+=bool(v['bad'])
        else:bp+=not(o['inverse_ok'] and o['replay_ok']);be+=len(v['bad']);dbl+=len(o['doubles'])
    char=all(observations[i]['character']==observations[i+2]['character'] for i in range(0,672,4))
    nonconj=len(certificate['intertwiners'])==0 and all(sum(len(o)==7 for o in oo)==1 for oo in certificate['orbits'])
    nd=sum(len(r['bad']) for r in certificate['no_double'])
    return {'rows':len(rows),'matrix_rows':672,'path_rows':len(pp),'epsilon':sum(len(r['w'])==0 for r in pp),
        'events':sum(map(lambda r:len(r['w']),pp)),'matrix_bad_rows':bm,'path_bad_rows':bp,'bad_events':be,
        'double_events':dbl,'no_double_violations':nd,'coverage':cov,'headers_checked':header_count,'headers_ok':header_ok,
        'naming_checked':nn,'naming_ok':name_ok,'character_pair_equal':char,'nonconjugate':nonconj,
        'clock_order':max(map(len,certificate['orbits'][0])),
        'model_ok':bm==bp==nd==0 and nonconj and char and all(len(r['sites'])==83 for r in cov)}

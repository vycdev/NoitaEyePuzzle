"""C: independent matrix-free path/orbit verifier. No A/B imports."""
import math
from common865 import recipes

class SemanticError(ValueError): pass

def require(condition,message):
    if not condition: raise SemanticError(message)

def same(got,want,path='root'):
    require(type(got) is type(want),path+': type')
    if isinstance(want,dict):
        require(got.keys()==want.keys(),path+': keys')
        for k,v in want.items(): same(got[k],v,path+'/'+str(k))
    elif isinstance(want,list):
        require(len(got)==len(want),path+': length')
        for i,v in enumerate(want): same(got[i],v,path+'/'+str(i))
    else: require(got==want,path+': value')

def permutation_rank(n,rank):
    pool=list(range(n)); result=[]
    for left in range(n,0,-1):
        q,rank=divmod(rank,math.factorial(left-1)); result.append(pool.pop(q))
    return result

def independent_key(mid,recipe):
    name=int(mid[-1]); base=mid[:-3]
    if base.startswith('tiny-'):
        _,i,j=base.split('-'); N,A=4,2; R=[0,2]
        U=[permutation_rank(4,int(i)),permutation_rank(4,int(j))]; D=[3,2,1,0]; family='tiny'
    elif base.startswith('native-'):
        _,aa,ee=base.split('-'); N,A=83,int(aa); e=int(ee)
        R=list(range(0,2*A,2)); U=[list(range(e,83))+list(range(e)) for _ in range(A)]; D=list(range(N)); family='native'
    elif base=='unobserved':
        N,A=5,2; R=[0,2]; U=[[1,0,3,4,2],[1,0,3,4,2]]; D=list(range(N)); family='fixture'
    else:
        N,A=4,2; R=[0,2]; family='control'; U=[[1,0,3,2],[0,2,3,1]]
        if base.startswith('zero-'): U=[[1,0,3,2],[1,0,3,2]]
        D=[2,3,0,1] if base.endswith('p1') else [3,2,1,0]
    if name:
        oldR,oldU,oldD=R,U,D
        R=[(oldR[(a-1)%A]+1)%N for a in range(A)]
        U=[[(oldU[(a-1)%A][(x-1)%N]+1)%N for x in range(N)] for a in range(A)]
        D=[(oldD[(x-1)%N]+1)%N for x in range(N)]
    key=dict(N=N,A=A,R=R,U=U,D=D,family=family,base=base,name=name)
    same(recipe,key,'shared-recipe/independent-key')
    return key

def key_legal(key):
    N,A=key['N'],key['A']
    require(len(set(key['R']))==A,'distinct readers')
    require(sorted(key['D'])==list(range(N)),'reset bijection')
    for u in key['U']: require(sorted(u)==list(range(N)),'action permutation')
    forbidden=False
    for a in range(A):
        for b in range(A):
            forbidden |= key['U'][a][key['R'][b]]==key['R'][a]
    return not forbidden

def factors(n):
    return [q for q in range(2,n+1) if n%q==0 and not any(q%d==0 for d in range(2,math.isqrt(q)+1))]

def word_period(yy):
    p=len(yy)
    for q in factors(p):
        while p%q==0:
            d=p//q
            if any(yy[t]!=yy[(t+d)%len(yy)] for t in range(len(yy))): break
            p=d
    return p

def reconstruct(key,w,rule):
    N=key['N']; k=len(w)
    def path(x,letters):
        for a in reversed(letters): x=key['U'][a][x]
        return x
    P=[path(x,w) for x in range(N)]
    v=[path(key['R'][w[j]],w[:j]) for j in range(k)]
    cc=[]; loc={}
    for start in range(N):
        if start in loc: continue
        c=[]; x=start
        while x not in loc:
            loc[x]=(len(cc),len(c)); c.append(x); x=path(x,w)
        require(x==start,'P not permutation cycle'); cc.append(c)
    def pp(x,n):
        c,i=loc[x]; return cc[c][(i+n)%len(cc[c])]
    L=math.lcm(*[len(cc[loc[x][0]]) for x in v]); order=math.lcm(*[len(c) for c in cc]); E=k*L
    phase=[]
    for d in range(1,E+1):
        quot,rem=divmod(d,k); witness=None
        for j in range(k):
            index=j+rem
            rhs=pp(v[index%k],quot+index//k)
            if v[j]!=rhs:
                witness=[d,False,j,v[j],rhs]; break
        phase.append(witness if witness else [d,True,-1,-1,-1])
    p=next(z[0] for z in phase if z[1])
    cert=dict(period=p,equalities=[[j,v[j],pp(v[(j+p)%k],(j+p)//k)] for j in range(k)],
        prime_failures=[[q,p//q,*phase[p//q-1][2:]] for q in factors(p)])
    ob=dict(P=P,cycles=cc,v=v,L=L,order=order,E=E,phase=phase,least=p,certificate=cert)
    def state(t,which,emission=False):
        n,j=divmod(t,k)
        if which=='M2': n=0
        prefix=w[:j+1] if emission and which=='M1' else w[:j]
        return [key['D'][pp(path(x,prefix),n)] for x in range(N)]
    original=[]; actual=[]; bad=[]; count=2*E
    vplus=[path(key['R'][w[j]],w[:j+1]) for j in range(k)]
    for t in range(count):
        n,j=divmod(t,k); expected=key['D'][pp(v[j],n)]
        x=pp(vplus[j],n) if rule=='M1' else (v[j] if rule=='M2' else pp(v[j],n))
        actual.append(key['D'][x]); original.append(expected)
        if actual[-1]!=expected: bad.append(t)
        # Independently enforce the paper's failure equations for both names.
        predicted=(key['U'][w[j]][key['R'][w[j]]]!=key['R'][w[j]]) if rule=='M1' else (pp(v[j],n)!=v[j] if rule=='M2' else False)
        require((actual[-1]!=expected)==predicted,'false-rule failure equation')
    first=None
    if bad:
        t=bad[0]; first=[t,w[t%k],actual[t],original[t],state(t,rule,True),state(t,'ORIGINAL')]
    # Actual full ORIGINAL inverse, using card positions, absorbing at first impossible label.
    positions={label:x for x,label in enumerate(key['D'])}
    read_at={x:a for a,x in enumerate(key['R'])}; back=[]
    for u in key['U']:
        b={y:x for x,y in enumerate(u)}; back.append(b)
    decoded=[]; valid=True
    for y in actual:
        a=read_at.get(positions[y],-1) if valid else -1
        decoded.append(a)
        if a<0: valid=False
        else: positions={label:back[a][x] for label,x in positions.items()}
    supplied=[w[t%k] for t in range(count)]; source_equal=decoded==supplied
    replay=[]
    if valid:
        if source_equal: replay=original[:]
        else:
            cards={x:label for x,label in enumerate(key['D'])}
            for a in decoded:
                replay.append(cards[key['R'][a]])
                cards={x:cards[key['U'][a][x]] for x in range(N)}
        require(replay==actual,'valid inverse must replay')
    least=word_period(actual)
    actual_sites=vplus if rule=='M1' else v
    actual_L=1 if rule=='M2' else math.lcm(*[len(cc[loc[x][0]]) for x in actual_sites])
    actual_E=k*actual_L; actual_least=p if rule=='ORIGINAL' else None
    candidates=[] if rule=='ORIGINAL' else [d for d in range(1,actual_E+1) if actual_E%d==0]
    for shift in candidates:
        if all(actual_sites[j]==(actual_sites[(j+shift)%k] if rule=='M2' else pp(actual_sites[(j+shift)%k],(j+shift)//k)) for j in range(k)):
            if actual_least is None: actual_least=shift
    require(actual_least is not None,'actual infinite period')
    actual_period=dict(least=actual_least,E=actual_E,L=actual_L,v=actual_sites,candidate_checks=len(candidates))
    return dict(orbit=ob,physical=dict(rule=rule,wire=actual,original=original,final=state(count,rule),first_failure=first,
        actual_period=actual_period,failures=len(bad),doubles=sum(actual[t]==actual[t-1] for t in range(1,count))),
        inverse=dict(letters=decoded,valid=valid,source_equal=source_equal,replay=replay),
        observer=dict(least=least,envelope_return=actual[:E]==actual[E:],word_length=count),
        decision=dict(original_valid=not bad and valid and source_equal,period_agrees=least==p),
        copy=dict(wire=actual[:],final=state(count,rule)),
        reset=dict(initial=key['D'][:],wire=actual[:k],final=state(k,rule)))

def independent_summary(menus,eps,rows,status,expected):
    dist={}
    for r in rows:
        z=str(r['observer']['least']); dist[z]=dist.get(z,0)+1
    return dict(status=status,expected_menus=expected[0],expected_physical=expected[1],menus=len(menus),legal=len([m for m in menus if m['legal']]),
        rejected=len([m for m in menus if not m['legal']]),epsilon=len(eps),physical=len(rows),events=sum(r['observer']['word_length'] for r in rows),
        original_failure_cases=len([r for r in rows if r['physical']['failures']]),original_failure_events=sum(r['physical']['failures'] for r in rows),
        inverse_failure_cases=len([r for r in rows if not(r['inverse']['valid'] and r['inverse']['source_equal'])]),
        double_cases=len([r for r in rows if r['physical']['doubles']]),period_agreements=len([r for r in rows if r['decision']['period_agrees']]),
        nonaligned=len([r for r in rows if r['orbit']['least']%len(r['source'])]),
        unobserved_order=len([r for r in rows if r['orbit']['L']<r['orbit']['order']]),least_distribution=dist)

def verify(report):
    require(type(report) is dict,'report object')
    require(report.get('domain') in ('full','alias','zero','phase','empty','cap0'),'domain')
    domain=report['domain']; rule=report.get('rule')
    require(rule in ('ORIGINAL','M1','M2'),'rule')
    specs=recipes(domain); keys=[]; expected_rows=0
    for mid,recipe,ww in specs:
        key=independent_key(mid,recipe); legal=key_legal(key)
        if key['family']=='tiny':
            expected_words=[]
            for length in (1,2,3):
                for bits in range(1<<length):
                    ww2=tuple((bits>>(length-1-j))&1 for j in range(length))
                    if all(any(ww2[j]!=ww2[j%q] for j in range(length)) for q in range(1,length) if length%q==0): expected_words.append(ww2)
            require(ww==expected_words,'independent primitive block generation')
        elif key['family']=='native': require(ww==[(0,),(0,1),(0,0,1)],'native block menu')
        elif key['family']=='fixture': require(ww==[(0,)],'unobserved block')
        keys.append((mid,key,ww,legal))
        expected_rows+=len(ww) if legal else 0
    expected=(len(keys),expected_rows)
    if domain in ('full','cap0'):
        require(expected==(1162,2906),'complete independent domain counts')
        for name in (0,1):
            require(sum(ok for _,key,_,ok in keys if key['family']=='tiny' and key['name']==name)==144,'12*12 legality count')
    status='INCOMPLETE' if domain=='cap0' else 'COMPLETE'
    menus=[]; eps=[]; rows=[]
    if domain!='cap0':
        for mid,key,ww,ok in keys:
            menus.append(dict(id=mid,key=key,legal=ok,tag='LEGAL' if ok else 'REJECT_UNIVERSAL_DOUBLES'))
            eps.append(dict(id=mid+'/epsilon',tag='NO_INFINITE_SOURCE',least=None))
            if not ok: continue
            for w in ww:
                src=[(a+key['name'])%key['A'] for a in w]
                row=dict(id=mid+'/'+''.join(map(str,w)),menu=mid,source=src,**reconstruct(key,src,rule))
                rows.append(row)
    want=dict(schema='period865-v1',domain=domain,rule=rule,status=status,menus=menus,epsilon=eps,rows=rows,
        summary=independent_summary(menus,eps,rows,status,expected))
    same(report,want)
    # Name covariance compares physical streams and inverse source names, not just menus.
    index={r['id']:r for r in rows}; menu_index={m['id']:m for m in menus}; name_pairs=0
    for r in rows:
        if '-n0/' not in r['id']: continue
        other=index[r['id'].replace('-n0/','-n1/')]
        menu=menu_index[r['menu']]; N=menu['key']['N']
        require(other['physical']['wire']==[(x+1)%N for x in r['physical']['wire']],'physical naming')
        require(other['orbit']['least']==r['orbit']['least'],'period naming')
        name_pairs+=1
    phase_pairs=0
    if domain=='phase':
        for name in (0,1):
            left=index[f'phase-p0-n{name}/01']['physical']['wire']
            right=index[f'phase-p1-n{name}/10']['physical']['wire']
            require(right==left[1:]+left[:1],'phase/reset physical covariance'); phase_pairs+=1
    return dict(status=status,verified_menus=len(menus),verified_epsilon=len(eps),verified_rows=len(rows),
        phases=sum(len(r['orbit']['phase']) for r in rows),prime_witnesses=sum(len(r['orbit']['certificate']['prime_failures']) for r in rows),
        name_pairs=name_pairs,phase_pairs=phase_pairs,branch='cap0' if domain=='cap0' else ('empty' if domain=='empty' else 'nonempty'))

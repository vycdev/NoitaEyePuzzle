"""Fraction interval implementation A; owns production summarize/decide/render."""
from fractions import Fraction as F
import common823 as C
def code(a,w):
    q=a+1; lo=F(0); hi=F(1)
    for s in (*w,a):
        width=(hi-lo)/q; lo,hi=lo+s*width,lo+(s+1)*width
    power=1; m=0
    while True:
        k=-((-lo.numerator*power)//lo.denominator)
        if F(k+1,power)<=hi: break
        power*=82; m+=1
        if power.bit_length()>4096: raise RuntimeError('ARITHMETIC_GUARD_UNKNOWN')
    ds=[0]*m; value=k
    for i in range(m-1,-1,-1): ds[i]=value%82; value//=82
    return ds
def labels(ds,p=82):
    out=[]
    for d in ds:
        c=d if d<p else d+1;out.append(c);p=c
    return out,p
def row(a,w,name='identity'):
    C.tick(); ds=code(a,w); ls,p=labels(ds); twice,p2=labels(ds+ds)
    ls=[C.perm(c,name) for c in ls]; twice=[C.perm(c,name) for c in twice]
    return {'a':a,'word':list(w),'mass':str(F(1,(a+1)**(len(w)+1))),
            'digits':ds,'labels':ls,'counts':[ls.count(j) for j in range(83)],
            'previous':C.perm(82,name),'final':C.perm(p,name),
            'carry2':twice,'carry_final':C.perm(p2,name),'name':name,'complete':True}
def catalogue(name='identity'):
    return [row(a,w,name) for a,n in ((2,8),(3,5)) for w in C.words(a,n)]
def summarize(rows,wide=False):
    out=[]
    for a,n in ((2,8),(3,5)):
        rr=[r for r in rows if r['a']==a]; R,T=C.tail(a,n)
        mass=F(0); S=F(0); c=[F(0)]*83; h=[F(0)]*83; f=[F(0)]*83; fd=[F(0)]*82; dc=[F(0)]*82
        for r in rr:
            p=F(r['mass']);m=len(r['digits']); mass+=p;S+=p*m
            f[r['labels'][0]]+=p;fd[r['digits'][0]]+=p
            for j,v in enumerate(r['counts']): c[j]+=p*v;h[j]+=p*F(v,m)
            for d in r['digits']:dc[d]+=p
        out.append({'a':a,'depth':n,'rows':len(rr),'mass':str(mass),'omitted_mass':str(R),'omitted_length_bound':str(T),
                    'length_partial':str(S),'length_interval':C.interval(S+R,S+T),
                    'counts':list(map(str,c)),'body_share_partial':list(map(str,h)),
                    'first_partial':list(map(str,f)),'first_digit_partial':list(map(str,fd)),
                    'digit_counts':list(map(str,dc)),
                    'rho_intervals':[C.interval(0,1) if wide else C.interval(x/(S+T),(x+T)/(S+T)) for x in c],
                    'first_intervals':[C.interval(x,x+R) for x in f],
                    'body_share_intervals':[C.interval(x,x+R) for x in h]})
    return out
def decide(summary):
    result=[]
    for s in summary:
        bad=[j for j,(lo,hi) in enumerate(s['rho_intervals']) if not F(lo)<=F(1,83)<=F(hi)]
        result.append({'a':s['a'],'reset_aggregate':'NONUNIFORM' if bad else 'UNKNOWN','separating_labels':bad})
    return {'status':'SCOPED_NONUNIFORMITY/AGGREGATE_UNKNOWN','finite':'COMPLETE_UNNORMALIZED','micro':result,'native_aggregate':'NOT_RUN','carried_histogram':'UNKNOWN'}
def render(summary,decision):
    lines=['STOPPED-LAW-823',C.dump(decision).strip()]
    for s in summary:
        lines.append('DOMAIN '+str(s['a'])+' '+str(s['rows'])+' '+s['mass']+' '+s['omitted_mass']+' '+s['omitted_length_bound'])
        for j,(lo,hi) in enumerate(s['rho_intervals']): lines.append('LABEL '+str(s['a'])+' '+str(j)+' '+s['counts'][j]+' '+lo+' '+hi)
    return '\n'.join(lines)+'\n'
def finish(rows,wide=False):
    summary=summarize(rows,wide);decision=decide(summary)
    return {'rows':rows,'ancillary':row(81,()),'summary':summary,'decision':decision},render(summary,decision)
def native(a,K=5):
    """Aggregate continuing-prefix intervals wholly within one first-digit cell."""
    q=a+1; active=[(F(0),F(1),F(1))]; assigned=[F(0)]*82; visited=1;C.tick()
    for depth in range(1,K+1):
        nxt=[]
        for lo,hi,mass in active:
            width=(hi-lo)/q
            for s in range(q):
                C.tick();visited+=1; l=lo+s*width;u=l+width;p=mass/q
                if s==a:
                    power=82
                    while True:
                        k=-((-l.numerator*power)//l.denominator)
                        if F(k+1,power)<=u:break
                        power*=82
                    d=k//(power//82);assigned[d]+=p
                else:
                    first=(82*l.numerator)//l.denominator
                    last=-((-82*u.numerator)//u.denominator)-1
                    if first==last:assigned[first]+=p
                    else:nxt.append((l,u,p))
        active=nxt
    U=sum((x[2] for x in active),F(0))
    assert sum(assigned)+U==1 and U<=F(81,q**K)
    return {'a':a,'depth':K,'assigned':list(map(str,assigned)),'unassigned':str(U),'universal_bound':str(F(81,q**K)),
            'surviving_prefixes':len(active),'expanded':visited,'tolerance':'1/100000','certificate':'CERTIFIED' if U<=F(1,100000) else 'UNKNOWN',
            'intervals':[C.interval(x,x+U) for x in assigned]}

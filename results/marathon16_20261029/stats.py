"""Written-contract return statistics; only supplied synthetic arrays."""
from common import *
from collections import Counter
import re
EDGES=[(0,4),(4,8),(8,16),(16,32),(32,64)]
def pairs(S,drop=False):
    out=[]
    for i in range(len(S)):
        for j in range(i+1,len(S)):
            if drop and (i,j)==(0,1):continue
            a,b=S[i],S[j];end=min(len(a),len(b));d=next((p for p in range(end) if a[p]!=b[p]),end)
            hit=[0]*64;opp=[0]*64
            if 0<d<end:
                for k in range(1,65):
                    if d+k<end:opp[k-1]=1;hit[k-1]=int(a[d+k]==b[d+k])
            out.append(dict(i=i,j=j,d=d,hits=hit,opp=opp))
    return out
def runstats(pr):
    lengths=[];total=0
    for p in pr:
        cur=0
        for h,o in zip(p['hits']+[0],p['opp']+[0]):
            total+=h
            if h and o:cur+=1
            elif cur:lengths.append(cur);cur=0
    return dict(Lmax=max(lengths,default=0),N4=sum(x>=4 for x in lengths),N8=sum(x>=8 for x in lengths),RF=sum(x for x in lengths if x>=2)/total if total else None,run13=any(x>=13 for x in lengths),returns64=total)
def marginals(c,o):
    total=sum(c[:4])
    if not total or not all(o[:4]):return dict.fromkeys(MARGINAL_NAMES)
    xs=[2.5,6.5,12.5,24.5];ys=[math.log((x+.5)/n) for x,n in zip(c[:4],o[:4])]
    xm=sum(x*n for x,n in zip(xs,o))/sum(o[:4]);ym=sum(y*n for y,n in zip(ys,o))/sum(o[:4])
    slope=sum(n*(x-xm)*(y-ym) for n,x,y in zip(o,xs,ys))/sum(n*(x-xm)**2 for n,x in zip(o,xs))
    plateau=sum(c[1:4])/sum(o[1:4]);near=sum(c[1:3])/sum(o[1:3])
    early=c[0]/o[0]/plateau if plateau else None;flat=c[3]/o[3]/near if near else None
    ratio=early/flat if early is not None and flat else (math.inf if early and flat==0 else None)
    return dict(zip(MARGINAL_NAMES,[c[0]/total,c[3]/total,slope,ratio]))
def recount(S,drop=False):
    pr=pairs(S,drop);lag=[sum(p['hits'][k] for p in pr) for k in range(64)];opp=[sum(p['opp'][k] for p in pr) for k in range(64)]
    c=[sum(lag[l:h]) for l,h in EDGES];o=[sum(opp[l:h]) for l,h in EDGES];s2=sum(c[:4]);rs=runstats(pr)
    w=[o[0]*14/31,*o[1:4]];D66=max(0,132*sum(x/s2*math.log((x/s2)/(v/sum(w))) for x,v in zip(c,w) if x)) if s2 else 1e6
    return dict(S2=s2,E8=sum(c[:2])/s2 if s2 else None,lag_counts=lag,opportunities=opp,bins=c,bin_opportunities=o,D66=D66,**marginals(c,o),**rs)
def predicates(s):
    corner=s['b']>=110.904 and s['S2']<=66;triple=corner and s['C6']>=32.5091324
    return dict(corner=corner,triple=triple,onset_corner=triple and s['E8'] is not None and s['E8']<=.227,onset_exact=triple and s['E8'] is not None and s['E8']<=15/66)
def score(q):
    s=card().score(q)[0];s.update({k:q[k] for k in ['id','trial','control','stage','language','book']});s.update(recount(q['S']));s['dropped']=recount(q['S'],True);s['C6']=q['values']['C6'];s.update(predicates(s));return s
def cell(a):
    n=len(a);assert n
    C=card().summarize(a);s2=dist([s['S2'] for s in a],66);e8=dist([s['E8'] for s in a],.227);e8exact=dist([s['E8'] for s in a],15/66)
    mm={k:dist([s[k] for s in a],v) for k,v in zip(MARGINAL_NAMES,MARGINAL_EYE)}
    structure=all(x['pass'] is True for x in C['structure'].values()) and C['doubles']==0
    J=C['pass'] and s2['inside'];v3=J and e8exact['inside'];primary=J and e8['inside']
    counts={k:sum(s[k] for s in a) for k in ['corner','triple','onset_corner','onset_exact']}
    bins=[sum(s['bins'][k] for s in a) for k in range(5)];opps=[sum(s['bin_opportunities'][k] for s in a) for k in range(5)]
    runs={reading:dict(statistics={k:dist([(s if reading=='full' else s['dropped'])[k] for s in a],v) for k,v in zip(['Lmax','N4','N8','RF'],[13,2,1,26/83] if reading=='full' else [3,0,0,9/64])},run13=sum((s if reading=='full' else s['dropped'])['run13'] for s in a)) for reading in ['full','without_E1_W1']}
    return dict(n=n,maximum_run=max(s['Lmax'] for s in a),counts=counts,card=C,S2=s2,E8=e8,E8_exact=e8exact,C6=dist([s['C6'] for s in a],32.5091324),marginals155=mm,structure_pass=structure,JOINT=J,card_v3=v3,current_card_primary=primary,provisional_cohort_v5=primary and all(z['inside'] for z in mm.values()),pooled_counts=bins,pooled_opportunities=opps,pooled_rates=[c/o for c,o in zip(bins,opps)],runs64=runs,D66=dist([s['D66'] for s in a],.568639415451),onset_D66=sum(s['onset_corner'] and s['D66']<=7.814727903251179 for s in a))
def strata(a):
    z=cell(a);z['per_language']={l:cell([s for s in a if s['language']==l]) for l in ['en','fi'] if any(s['language']==l for s in a)};return z
def exact_signflip(d):
    # Integer mean statistic; enumeration by subset-sum multiplicity, not MC.
    assert all(isinstance(x,int) for x in d)
    nonzero=[abs(x) for x in d if x];counts=Counter({0:1})
    for x in nonzero:
        nxt=Counter()
        for total,n in counts.items():nxt[total+x]+=n;nxt[total-x]+=n
        counts=nxt
    observed=sum(d);ge=sum(n for total,n in counts.items() if total>=observed)
    return dict(n=len(d),nonzero=len(nonzero),mean_difference=observed/len(d) if d else None,observed_sum=observed,numerator=ge,denominator=2**len(nonzero),p=ge/2**len(nonzero),test='one-sided exact paired sign-flip mean Lmax; inclusive ties; zero differences removed without changing distribution')
def holm(ps):
    order=sorted(range(len(ps)),key=lambda i:(ps[i],i));out=[0.]*len(ps);running=0.
    for j,i in enumerate(order):running=max(running,min(1.,(len(ps)-j)*ps[i]));out[i]=running
    return out
def paired(ss,arms=ARMS,control=False):
    by={(s['id'],s['trial']):s for s in ss if s['control']==control};tests={}
    for a in arms:
        tt=sorted(t for ident,t in by if ident==a)
        dd=[(by['TB3',t]['E8']-by[a,t]['E8']) if by['TB3',t]['E8'] is not None and by[a,t]['E8'] is not None else None for t in tt]
        tests[a]=dict(paired_shift(dd),differences_toward_eye=dd)
    for a,p in zip(arms,holm([tests[a]['p'] for a in arms])):tests[a]['Holm_p']=p
    return tests

def paired_shift(d):
    # Exact sign test for paired E8 decrease. Inclusive binomial tail. Mean
    # decrease is a separate binding direction check, not an extra endpoint.
    a=[x for x in d if x is not None];positive=sum(x>1e-12 for x in a);negative=sum(x< -1e-12 for x in a);m=positive+negative
    numerator=sum(math.comb(m,j) for j in range(positive,m+1));den=2**m
    return dict(n=len(d),complete=len(a),missing=len(d)-len(a),positive=positive,negative=negative,ties=len(a)-m,mean_difference=sum(a)/len(a) if a else None,median_difference=statistics.median(a) if a else None,p=numerator/den,numerator=numerator,denominator=den,attainable_raw_floor=1/den,attainable_Holm3_floor=min(1,3/den),test='one-sided exact paired sign test, TB3 E8 minus arm E8; ties removed at fixed1e-12 tolerance; binomial(positive+negative,.5) inclusive upper tail')

def pilot_decision(cells,tests,power):
    return [a for a in ARMS if a in cells and power[a]['pass'] and cells[a]['structure_pass'] and cells[a]['card']['doubles']==0 and tests[a]['Holm_p']<.01 and tests[a]['mean_difference']>0]

def reading(z):
    return 'CANDIDATE' if z['card_v3'] and z['provisional_cohort_v5'] and z['structure_pass'] and z['counts']['onset_corner']>=5 else 'NONE'

def independent_runs(S,drop=False):
    lengths=[];s2=0;total=0
    for i in range(len(S)):
        for j in range(i+1,len(S)):
            if drop and (i,j)==(0,1):continue
            end=min(len(S[i]),len(S[j]));d=0
            while d<end and S[i][d]==S[j][d]:d+=1
            if not 0<d<end:continue
            word=''.join('1' if S[i][p]==S[j][p] else '0' for p in range(d+1,min(end,d+65)))
            lengths += [len(m.group()) for m in re.finditer('1+',word)];s2+=word[:32].count('1');total+=word.count('1')
    return dict(Lmax=max(lengths,default=0),N4=sum(n>=4 for n in lengths),N8=sum(n>=8 for n in lengths),RF=sum(n for n in lengths if n>=2)/total if total else None,run13=any(n>=13 for n in lengths),returns64=total,S2=s2)

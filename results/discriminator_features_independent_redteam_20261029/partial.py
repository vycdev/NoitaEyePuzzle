"""Independent P/T/S measurement draft. Deliberately not a production extractor."""
from collections import Counter,defaultdict
from itertools import combinations,groupby
from fractions import Fraction as F
from math import sqrt,log
OPEN=(24,24,24,5,9,5,20,20,20)

def ratio(a,b): return F(a,b) if b else F(0)
def bin_index(x,edges):return next((i for i,e in enumerate(edges) if x<=e),len(edges))
def responses(a,b):
    n=min(len(a),len(b)); d=next((i for i in range(n) if a[i]!=b[i]),n)
    return [int(a[i]==b[i]) for i in range(d+1,n)]
def runs(x): return [sum(1 for _ in g) for v,g in groupby(x) if v]
def gaps(x):
    hits=[i for i,v in enumerate(x) if v]
    return [b-a for a,b in zip(hits,hits[1:])]
def histogram(v,edges):
    z=[0]*(len(edges)+1)
    for x in v:z[bin_index(x,edges)]+=1
    return z

def extract_pts(S,drop=-1):
    selected=[i for i in range(9) if i!=drop]; out={}; stats={}
    pair=[(i,j,responses(S[i],S[j])) for i,j in combinations(selected,2)]
    hits=[0]*15; opp=[0]*15; auto=[[0]*4 for _ in range(16)]; run=[]; gap=[]; half=[[0,0],[0,0]]; ew=[[0,0],[0,0]]
    for i,j,s in pair:
        for k,v in enumerate(s,1):
            b=bin_index(k,[1,2,3,4,5,6,7,8,16,24,32,48,64,96]); hits[b]+=v;opp[b]+=1
        for lag in range(1,17):
            for a,b in zip(s,s[lag:]):auto[lag-1][2*a+b]+=1
        run.extend(runs(s));gap.extend(gaps(s))
        cut=(len(s)+1)//2
        for k,x in enumerate((s[:cut],s[cut:])):half[k][0]+=sum(x);half[k][1]+=len(x)
        side=0 if i%2!=j%2 else 1;ew[side][0]+=sum(s);ew[side][1]+=len(s)
    for i in range(15):out[f'P.lagbin_{i:02}']=ratio(hits[i],opp[i])
    for i,(a,b,c,d) in enumerate(auto,1):out[f'P.autocorr_{i:02}']=F(2*d+1,2*(c+d+1))-F(2*b+1,2*(a+b+1))
    for typ,v,edges in [('run',run,[1,2,3,4,5,6,7,8,12]),('gap',gap,[1,2,3,4,8,16,32])]:
        h=histogram(v,edges)
        for i,n in enumerate(h):out[f'P.{typ}_{i:02}']=ratio(n,len(v))
    for k in range(2):out[f'P.half_{k}']=ratio(*half[k]);out[f'P.ew_{k}']=ratio(*ew[k])
    out['P.max_run']=max(run,default=0);stats['P']={'lag_hits':hits,'lag_opportunities':opp,'autocorr':auto,'runs':run,'gaps':gap,'halves':half,'sides':ew}
    triples=[]
    for t,idx in enumerate(((0,1,2),(6,7,8))):
        seq=[]
        if drop not in idx:
            a,b,c=(S[i] for i in idx);n=min(map(len,(a,b,c)));d=next((k for k in range(n) if not a[k]==b[k]==c[k]),n)
            for k in range(d+1,n):
                x,y,z=a[k],b[k],c[k];seq.append(4 if x==y==z else 1 if x==y else 2 if x==z else 3 if y==z else 0)
        triples.append(seq);cnt=Counter(seq)
        for k in range(5):out[f'T.triple{t}_cat{k}']=ratio(cnt[k],len(seq))
    combined=sum(triples,[]);cnt=Counter(combined)
    for k in range(5):out[f'T.pooled_cat{k}']=ratio(cnt[k],len(combined))
    tr=Counter((a,b) for seq in triples for a,b in zip(seq,seq[1:]))
    for a in range(5):
        den=sum(tr[a,b] for b in range(5))
        for b in range(5):out[f'T.transition{a}{b}']=ratio(tr[a,b],den)
    for lag in range(1,9):
        pairs=[(a,b) for s in triples for a,b in zip(s,s[lag:])];out[f'T.samecat_lag{lag}']=ratio(sum(a==b for a,b in pairs),len(pairs))
    for h in range(2):
        xs=[]
        for s in triples:
            cut=(len(s)+1)//2;xs+=s[:cut] if h==0 else s[cut:]
        c=Counter(xs)
        for k in range(5):out[f'T.half{h}_cat{k}']=ratio(c[k],len(xs))
    stats['T']={'triples':triples,'transitions':[[tr[a,b] for b in range(5)] for a in range(5)]}
    suffix=[S[i][OPEN[i]:] for i in selected]; rec=[]; laghit=[0]*16; lagopp=[0]*16; distinct={k:[] for k in (4,8,16,32)}; ngram={2:[0,0,0],3:[0,0,0]}; context=[0,0]; occ=[0]*8; entropy=[]; collision=[]
    for s in suffix:
        last={}
        for i,x in enumerate(s):
            if x in last:rec.append(i-last[x])
            last[x]=i
        for k in range(1,17):
            laghit[k-1]+=sum(a==b for a,b in zip(s,s[k:]));lagopp[k-1]+=max(0,len(s)-k)
        for k in distinct:
            distinct[k]+=[F(len(set(s[i:i+k])),k) for i in range(max(0,len(s)-k+1))]
        for k in ngram:
            c=Counter(tuple(s[i:i+k]) for i in range(max(0,len(s)-k+1))); ngram[k][0]+=sum(c.values())-len(c);ngram[k][1]+=sum(v*(v-1)//2 for v in c.values());ngram[k][2]+=sum(c.values())
        c=defaultdict(Counter)
        for i in range(max(0,len(s)-3)):c[tuple(s[i:i+3])][s[i+3]]+=1
        for following in c.values():
            n=sum(following.values());context[0]+=n*(n-1)//2;context[1]+=sum(v*(v-1)//2 for v in following.values())
        counts=Counter(s)
        for label in range(83):occ[min(counts[label],7)]+=1
        if s:
            entropy.append(-sum((v/len(s))*log(v/len(s)) for v in counts.values()));collision.append(F(sum(v*v for v in counts.values()),len(s)**2))
    h=histogram(rec,[1,2,3,4,8,16,32])
    for i,v in enumerate(h):out[f'S.recurrence_bin{i}']=ratio(v,len(rec))
    for i in range(16):out[f'S.lag{i+1}']=ratio(laghit[i],lagopp[i])
    for k,x in distinct.items():
        mu=sum(x,F(0))/len(x) if x else F(0);out[f'S.distinct{k}_mean']=mu;out[f'S.distinct{k}_std']=sqrt(float(sum((v-mu)**2 for v in x)/len(x))) if x else 0.
    for k,(ex,pairs,n) in ngram.items():out[f'S.ngram{k}_excess']=ratio(ex,n);out[f'S.ngram{k}_paircount']=pairs
    out['S.context3_opportunities'],out['S.context3_consistent_pairs']=context;out['S.context3_consistency']=ratio(context[1],context[0]);out['S.context3_has_opportunity']=int(context[0]>0)
    for i,v in enumerate(occ):out[f'S.label_count_bin{i}']=ratio(v,83*len(selected))
    out['S.entropy']=sum(entropy)/len(entropy) if entropy else 0.;out['S.collision']=sum(collision,F(0))/len(collision) if collision else F(0)
    stats['S']={'recurrence':rec,'lag_hits':laghit,'lag_opportunities':lagopp,'ngrams':ngram,'context':context,'occupancy':occ}
    return out,stats

def extract_card(S,drop=-1,detected=None):
    from math import fsum
    from detector import detect
    cuts,H=detect(S) if detected is None else detected; selected=[i for i in range(9) if i!=drop]
    masks=[set(range(OPEN[i])) for i in range(9)]; both=[x.copy() for x in masks]
    for i,j,a,b,c,d in H:
        both[i].update(range(a,b));both[j].update(range(c,d))
    def flat(values,bins):
        c=Counter(values);n=sum(c.values());return F(bins*sum(v*v for v in c.values())-n*n,n) if n else F(0)
    def labels(mask):return (v for i in selected for t,v in enumerate(S[i]) if t not in mask[i])
    def pairs(mask):return ((s[t],s[t+1]) for i in selected for s in [S[i]] for t in range(len(s)-1) if t not in mask[i] and t+1 not in mask[i] and s[t]!=s[t+1])
    def ranks(values):
        c=Counter(values); ranks={}; n=0
        for x in sorted(c):ranks[x]=F(2*n+c[x]-1,2);n+=c[x]
        return [ranks[x] for x in values]
    east=Counter(v for i in selected if i%2==0 for v in S[i][OPEN[i]:]);west=Counter(v for i in selected if i%2 for v in S[i][OPEN[i]:]); er=ranks([east[i] for i in range(83)]);wr=ranks([west[i] for i in range(83)]);em=sum(er)/83;wm=sum(wr)/83;cross=sum((x-em)*(y-wm) for x,y in zip(er,wr));a=sum((x-em)**2 for x in er);b=sum((x-wm)**2 for x in wr);rho=float(cross)/sqrt(float(a*b)) if a and b else 0.
    out={'C.flatness':flat((x for i in selected for x in S[i]),83),'C.b':flat(labels(masks),83),'C.bc':flat(labels(both),83),'C.T_b':flat(pairs(masks),6806),'C.T_bc':flat(pairs(both),6806),'C.EW_b':rho}
    hits=[0]*32;opp=[0]*32;allruns=[]; auto=[[0]*4 for _ in range(6)]; gap=[];haz=[[0,0],[0,0]];ew=[[0,0],[0,0]];pattern=[0]*4;short=[]
    for i,j in combinations(selected,2):
        left,right=S[i],S[j];n=min(len(left),len(right));d=next((k for k in range(n) if left[k]!=right[k]),n);seq=responses(left,right)
        # Historical card lag counts require a nonempty common prefix and a mismatch.
        if 0<d<n:
            for k,v in enumerate(seq[:32]):hits[k]+=v;opp[k]+=1
            allruns+=runs(seq[:32])
        for lag in range(1,7):
            for x,y in zip(seq,seq[lag:]):auto[lag-1][2*x+y]+=1
        short+=runs(seq);gap+=gaps(seq)
        for k,z in enumerate((1,3)):
            for t in range(len(seq)-z-1):
                if seq[t:t+z+1]==[1]+[0]*z:haz[k][0]+=1;haz[k][1]+=seq[t+z+1]
        side=0 if i%2!=j%2 else 1;ew[side][0]+=len(seq);ew[side][1]+=sum(seq)
        def pat(s):return (s[0]==s[1],s[0]==s[2],s[1]==s[2])
        for t in range(d+4,n):
            x=int(pat(left[t-3:t])==pat(right[t-3:t]));y=int(left[t]==right[t]);pattern[2*x+y]+=1
    total=sum(hits);out['C.S2']=total;out['C.E8']=ratio(sum(hits[:8]),total)
    edges=[0,4,8,16,32];c=[sum(hits[edges[i]:edges[i+1]]) for i in range(4)];o=[sum(opp[edges[i]:edges[i+1]]) for i in range(4)]
    out['C.F_early']=ratio(c[0],total);out['C.F_late']=ratio(c[3],total);out['C.log_rate_slope']=0.;out['C.R_early_over_R_flat']=F(0);out['C.R_ratio_defined']=0
    if total and all(o):
        x=(2.5,6.5,12.5,24.5);w=o;y=[log((n+.5)/den) for n,den in zip(c,o)];mx=fsum(a*b for a,b in zip(w,x))/sum(w);my=fsum(a*b for a,b in zip(w,y))/sum(w);den=fsum(wi*(xi-mx)**2 for wi,xi in zip(w,x));out['C.log_rate_slope']=fsum(wi*(xi-mx)*(yi-my) for wi,xi,yi in zip(w,x,y))/den if den else 0.
        if sum(c[1:]) and sum(c[1:3]) and c[3]:
            out['C.R_early_over_R_flat']=F(c[0]*sum(o[1:])*o[3]*sum(c[1:3]),o[0]*sum(c[1:])*c[3]*sum(o[1:3]));out['C.R_ratio_defined']=1
    h=histogram(allruns,[1,2,3,4,8])
    for i,v in enumerate(h):out[f'C.run32_{i}']=ratio(v,len(allruns))
    out['C.max_run32']=max(allruns,default=0)
    def risk(tab):
        a,b,c,d=tab;return F(2*d+1,2*(c+d+1))-F(2*b+1,2*(a+b+1))
    ac=list(map(risk,auto));out['C.legacy_AC6']=sum(ac)/6
    # The legacy run histogram counts only lengths 1..12.
    bounded=[r for r in short if r<=12];out['C.legacy_SHORT_RUN']=ratio(sum(v>=2 for v in bounded),len(bounded))
    out['C.legacy_GAP_CV2']=F(len(gap)*sum(v*v for v in gap),sum(gap)**2)-1 if gap else F(0)
    out['C.legacy_HAZARD_3_MINUS_1']=F(2*haz[1][1]+1,2*(haz[1][0]+1))-F(2*haz[0][1]+1,2*(haz[0][0]+1))
    out['C.legacy_EW_CONTRAST']=F(2*ew[0][1]+1,2*(ew[0][0]+1))-F(2*ew[1][1]+1,2*(ew[1][0]+1))
    out['C.legacy_AC4_EXCESS']=ac[3]-(ac[1]+ac[2]+ac[4]+ac[5])/4;out['C.legacy_PATTERN3']=risk(pattern)
    return out,{'cuts':cuts,'windows':H,'lag_hits':hits,'lag_opportunities':opp,'run32':allruns,'legacy_auto':auto,'legacy_gaps':gap,'legacy_hazard':haz,'legacy_ew':ew,'legacy_pattern':pattern}

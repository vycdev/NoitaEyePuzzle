"""Step173 cohort analysis; pure functions shared by saved rehearsal and frozen stages."""
import sys,math,statistics,random,json
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import marathon8b_card_20261029 as card
import onset,shape,marginals,independent
EDGES=[(0,4),(4,8),(8,16),(16,32),(32,64)]
EYE=marginals.stats([4,11,17,34,17],[144,144,288,576,1152]);OPEN=[24,24,24,5,9,5,20,20,20]
def old(c,o):
 total=sum(c[:4]);rate=total/sum(o[:4]);x=[0,1,2,3];w=o[:4];y=[math.log((a+.5)/b) for a,b in zip(c,w)];xm=sum(a*b for a,b in zip(x,w))/sum(w);ym=sum(a*b for a,b in zip(y,w))/sum(w);s=sum(z*(a-xm)*(b-ym) for z,a,b in zip(w,x,y))/sum(z*(a-xm)**2 for z,a in zip(w,x));h=shape.calculate(c,o)
 return [c[0]/o[0]/rate if rate else None,c[3]/o[3]/rate if rate else None,s,h['R_early']/h['R_flat'] if h['R_early'] is not None and h['R_flat'] else None]
def score(q):
 s=card.score(q)[0];o=onset.recount(q['S']);lag,opp=independent.independent_lags(q['S']);assert lag==o['lag_counts'] and opp==o['opportunities'];c=o['bins'];n=[sum(opp[a:b]) for a,b in EDGES]; sh=shape.calculate(c,n)
 s.update({k:q[k] for k in ('id','trial','control','language','book')});s.update({k:o[k] for k in ['S2','E8','P8','lag_counts','opportunities','bins']});s.update(C6=q['values']['C6'],guards=sum(x['guards'] for x in q['trace']),D66=sh['shape'],marginals=marginals.stats(c,n),diagnostic156=old(c,n),runs=marginals.runs(q['S']))
 return s
def safe(x):return x if math.isfinite(x) else "+inf"
def dist(xs,eye=None):
 finite=sorted(x for x in xs if x is not None);missing=sum(x is None for x in xs);infinite=sum(x is not None and not math.isfinite(x) for x in xs);n=len(finite)
 if not n:return dict(n=0,missing=missing,infinite=infinite,inside=False)
 lo=math.ceil(.025*n);hi=math.ceil(.975*n);result={'n':n,'missing':missing,'infinite':infinite,'median':safe(statistics.median(finite)),'central95':[safe(finite[lo-1]),safe(finite[hi-1])],'ranks':[lo,hi]}
 if eye is not None:result.update(eye=eye,inside=finite[lo-1]<=eye<=finite[hi-1],lower_add_one_rank=(1+sum(v<=eye for v in finite))/(n+1))
 return result
def flags(s):
 corner=s['b']>=110.904 and s['S2']<=66;triple=corner and s['C6']>=32.5091324;onset=triple and s['E8'] is not None and s['E8']<=.227;return [corner,triple,onset,onset and s['S2']>0 and s['D66']<=7.814727903251179]
def cell(a):
 c=card.summarize(a);f=[flags(s) for s in a];bins=[sum(s['bins'][k] for s in a) for k in range(5)];o=[sum(sum(s['opportunities'][lo:hi]) for s in a) for lo,hi in EDGES];st=[dist([s['marginals'][i] for s in a],EYE[i]) for i in range(4)];s2=dist([s['S2'] for s in a],66);e8=dist([s['E8'] for s in a],15/66);v3=c['pass'] and s2['inside'];return {'n':len(a),'card':c,'S2':s2,'E8':e8,'P8':dist([s['P8'] for s in a]),'C6':dist([s['C6'] for s in a]),'D66':dist([s['D66'] for s in a]),'counts':{k:sum(x[i] for x in f) for i,k in enumerate(['corner','triple','onset','onset_D66'])},'bins':bins,'opportunities':o,'rates':[x/y for x,y in zip(bins,o)],'marginals155':st,'marginals156_diagnostics':[dist([s['diagnostic156'][i] for s in a]) for i in range(4)],'runs164':{k:dist([s['runs'][k] for s in a],v) for k,v in {'Lmax':13,'N4':2,'N8':1,'RF':26/83}.items()},'guards':sum(s['guards'] for s in a),'v4_original_joint':v3,'current_full_v3_v4':v3 and e8['inside'],'provisional_v5':v3 and e8['inside'] and all(x['inside'] for x in st),'v4_reachability':v3 and sum(x[3] for x in f)>=5}
def paired(a,b,seed=173900001):
 assert [x['trial'] for x in a]==[x['trial'] for x in b]; r=random.Random(seed);ds=[[int(x)-int(y) for x,y in zip(flags(i),flags(j))] for i,j in zip(a,b)];out={}
 for k,name in enumerate(['corner','triple','onset','onset_D66']):
  d=[v[k] for v in ds];samples=sorted(sum(d[r.randrange(len(d))] for _ in d) for _ in range(10000));out[name]={'difference':sum(d),'bootstrap95_count':[samples[249],samples[9749]],'replicates':10000,'unit':'paired trial','seed':seed}
 return out

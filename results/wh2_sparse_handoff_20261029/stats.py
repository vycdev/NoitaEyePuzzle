"""Frozen stage gates, exact paired inference, and separate descriptive summaries."""
from common import *
import counter155 as L,shape,onset,numeric
NAMES155=['count_fraction_early','count_fraction_late','midpoint_log_rate_slope','early_over_flat_ratio']
TARGET155=dict(zip(NAMES155,L.stats(L.fixtures()['eye_counts'],L.fixtures()['eye_opportunities'])))
def discordance(a,b):
 # Alternative is WH8 pass/full-WH2 fail. Conditional exact binomial under
 # exchangeable directions for discordant pairs; concordant pairs retained.
 table=[[0,0],[0,0]]
 for x,y in zip(a,b):table[int(bool(y))][int(bool(x))]+=1
 gain=table[0][1];loss=table[1][0];d=gain+loss
 numerator=sum(math.comb(d,k) for k in range(gain,d+1));denominator=2**d
 return dict(n=len(a),table_rows='full_WH2 fail,pass',table_columns='WH8 fail,pass',table=table,gain=gain,reverse=loss,discordant=d,p=numerator/denominator,p_exact_numerator=numerator,p_exact_denominator=denominator,mean_indicator_difference=(gain-loss)/len(a),pass_test=numerator/denominator<=.05,gain_fraction_exact95=uncertainty(gain,len(a)),reverse_fraction_exact95=uncertainty(loss,len(a)),conditional_gain_among_discordants_exact95=uncertainty(gain,d) if d else None,paired_difference_conservative_exact95=[uncertainty(gain,len(a),.025)[0]-uncertainty(loss,len(a),.025)[1],uncertainty(gain,len(a),.025)[1]-uncertainty(loss,len(a),.025)[0]])
def planning():
 # At zero reverse discordances, d>=5 is the exact n32 rejection event.
 power=math.fsum(math.comb(32,k)*.3**k*.7**(32-k) for k in range(5,33))
 x=[True]*10+[False]*22;y=[False]*32;test=discordance(x,y)
 assert discordance([True]*4+[False]*28,y)['p']==1/16
 assert discordance([True]*5+[False]*27,y)['p']==1/32
 assert power>=.8 and test['pass_test']
 return dict(status='PASS',test='one-sided exact paired discordance binomial, alpha .05, WH8-full-WH2 triangle indicator',n=32,smallest_p=2**-32,minimum_one_direction_discordance=5,material_alternative=dict(full_fail_WH8_pass=.3,full_pass_WH8_fail=0),power=power,power_formula='Pr[Binomial(32,.30)>=5]',deterministic_indicator_fixture=test,fixture_qualification='Binary inference fixture only; physical attainability separately rehearsed on authenticated saved sources. Not fresh empirical power.')
def index_simple(c,o):
 rates=[a/b for a,b in zip(c,o)];overall=sum(c[:4])/sum(o[:4]);x=[0,1,2,3];w=o[:4];y=[math.log((a+.5)/b) for a,b in zip(c[:4],w)];xm=sum(a*b for a,b in zip(w,x))/sum(w);ym=sum(a*b for a,b in zip(w,y))/sum(w)
 slope=sum(a*(b-xm)*(z-ym) for a,b,z in zip(w,x,y))/sum(a*(b-xm)**2 for a,b in zip(w,x));d=shape.calculate(c,o)
 return dict(rate_ratio_early=rates[0]/overall if overall else None,rate_ratio_late=rates[3]/overall if overall else None,index_log_rate_slope=slope,early_over_flat_ratio=d['R_early']/d['R_flat'] if d['R_early'] is not None and d['R_flat'] else None)
def runs(S):
 lengths=[];whole=[]
 for i,a in enumerate(S):
  for b in S[:i]:
   d=numeric.lcp(a,b)
   if not 0<d<min(len(a),len(b)):continue
   one=[];cur=0
   for t in range(d+1,min(d+65,len(a),len(b))):
    if a[t]==b[t]:cur+=1
    elif cur:one.append(cur);cur=0
   if cur:one.append(cur)
   lengths.extend(one);best=cur=0
   for t in range(d+1,min(len(a),len(b))):cur=cur+1 if a[t]==b[t] else 0;best=max(best,cur)
   whole.append(best)
 total=sum(lengths)
 return dict(Lmax=max(lengths,default=0),N4=sum(x>=4 for x in lengths),N8=sum(x>=8 for x in lengths),RF=sum(x for x in lengths if x>=2)/total if total else None,whole_overlap_longest=max(whole,default=0),whole_overlap_pairs_ge8=sum(x>=8 for x in whole))
def corner(s):return s['b']>=110.904 and s['S2']<=66
def triple(s):return corner(s) and s['C6']>=32.5091324
def onsetcorner(s):return triple(s) and s['E8'] is not None and s['E8']<=.227

def score(q,C):
 s=C.score(q)[0];o=onset.recount(q['S']);co,op=L.pool(L.count_packet(q['S']));assert co==o['bins'];assert op==[sum(o['opportunities'][a:b]) for a,b in EDGES];assert o['S2']==q['values']['S2']
 s.update({k:q[k] for k in ['id','trial','book','language']});s.update({k:o[k] for k in ['S2','E8','P8','median_onset','pairs_with_returns','lag_counts','opportunities','bins']});s['bin_opportunities']=op;s['C6']=q['values']['C6'];s['D66']=L.deviance(co,op);s['marginals155']=dict(zip(NAMES155,L.stats(co,op)));s['diagnostics171']=index_simple(co,op);s['runs164']=runs(q['S']);s['guards']=sum(t['guards'] for t in q['trace']);s['handoffs']=sum(t['handoffs'] for t in q['trace']);s['restoration_swaps']=sum(t['restoration_swaps'] for t in q['trace']);s['corner']=corner(s);s['triple']=triple(s);s['onset_corner']=onsetcorner(s)
 return s

def uncertainty(k,n,alpha=.05):
 from scipy.stats import beta
 return [float(beta.ppf(alpha/2,k,n-k+1)) if k else 0.,float(beta.ppf(1-alpha/2,k+1,n-k)) if k<n else 1.]
def cell(a,C):
 ca=C.summarize(a)
 for v in ca['structure'].values():v['exact_binomial95_hits_lower']=uncertainty(v['hits'][0],len(a));v['unknown']=v['hits'][1]-v['hits'][0]
 co=[sum(s['bins'][k] for s in a) for k in range(5)];op=[sum(s['bin_opportunities'][k] for s in a) for k in range(5)]
 z=dict(n=len(a),languages={l:sum(s['language']==l for s in a) for l in ['en','fi']},card=ca,S2=dist([s['S2'] for s in a],66),E8=dist([s['E8'] for s in a],15/66),C6=dist([s['C6'] for s in a],32.5091324),D66=dist([s['D66'] for s in a],shape.EYE['shape']),counts=co,opportunities=op,rates=[c/o for c,o in zip(co,op)],marginals155={k:dist([s['marginals155'][k] for s in a],v) for k,v in TARGET155.items()},pooled_marginals155=dict(zip(NAMES155,L.stats(co,op))),descriptive171={k:dist([s['diagnostics171'][k] for s in a]) for k in index_simple(co,op)},pooled_descriptive171=index_simple(co,op),runs164={k:dist([s['runs164'][k] for s in a]) for k in runs_dummy()},guards=sum(s['guards'] for s in a),handoffs=sum(s['handoffs'] for s in a),restoration_swaps=sum(s['restoration_swaps'] for s in a))
 for k in ['corner','triple','onset_corner']:
  hit=sum(s[k] for s in a);z[k]=dict(hits=hit,n=len(a),fraction=hit/len(a),exact_binomial95=uncertainty(hit,len(a)))
 z['all_binding_cohort_gates']=ca['pass'] and z['S2']['inside'] and z['E8']['inside'] and all(x['inside'] for x in z['marginals155'].values())
 z['binding_failed']=ca['failed']+([] if z['S2']['inside'] else ['S2'])+([] if z['E8']['inside'] else ['E8'])+[k for k,v in z['marginals155'].items() if not v['inside']]
 return z
def runs_dummy():return ['Lmax','N4','N8','RF','whole_overlap_longest','whole_overlap_pairs_ge8']
def summary(ss):
 C=card();cells={a:cell([s for s in ss if s['id']==a],C) for a in ARMS};by={(s['id'],s['trial']):s for s in ss};trials=sorted(t for a,t in by if a=='WH8');test=discordance([by['WH8',t]['hits']['triangle_agreements'] for t in trials],[by['WH2',t]['hits']['triangle_agreements'] for t in trials])
 return dict(cells=cells,paired_triangle=test,per_language={l:{a:cell([s for s in ss if s['id']==a and s['language']==l],C) for a in ARMS} for l in ['en','fi']})

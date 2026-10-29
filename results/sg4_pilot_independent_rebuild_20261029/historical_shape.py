"""Independent cohort reconstruction in the historical output schema."""
import math,statistics
from aggregate import SC,MR,TH
from row_projection import project

def distribution(v,ref):
 a=sorted(x for x in v if x is not None and not math.isnan(x));n=len(a)
 if not n:return dict(n=0,missing=len(v),inside=False)
 lo,hi=math.ceil(.025*n),math.ceil(.975*n);return dict(n=n,missing=len(v)-n,infinite=sum(math.isinf(x) for x in a),median=statistics.median(a),central95=[a[lo-1],a[hi-1]],ranks=[lo,hi],eye=ref,inside=a[lo-1]<=ref<=a[hi-1])
def card(rows):
 n=len(rows);need=math.ceil(.1*n);sc={}
 def quant(a,p):return a[math.ceil(p*n)-1]
 for k,ref in SC.items():
  a=sorted(r[k] for r in rows);lo=quant(a,.025);hi=quant(a,.975)
  sc[k]=dict(central95=[lo,hi],central50=[quant(a,.25),quant(a,.75)],median=quant(a,.5),eye=ref,**{'pass':lo<=ref<=hi},le=sum(x<=ref for x in a),ge=sum(x>=ref for x in a))
 st={}
 for k in TH:
  low=sum(r['hits'][k] is True for r in rows);high=sum(r['hits'][k] is not False for r in rows)
  st[k]=dict(hits=[low,high],required=need,**{'pass':True if low>=need else False if high<need else None})
 d=sum(r['doubles'] for r in rows);failed=[k for k,v in sc.items() if not v['pass']]+[k for k,v in st.items() if v['pass'] is False]+(['doubles'] if d else [])
 return dict(n=n,scalars=sc,structure=st,joint=[sum(r['joint'] is True for r in rows),sum(r['joint'] is not False for r in rows)],doubles=d,failed=failed,**{'pass':not failed and all(v['pass'] is True for v in st.values())})
def cell(a):
 n=len(a);c=card(a);s2=distribution([x['S2'] for x in a],66);e=distribution([x['E8'] for x in a],.227);old=distribution([x['E8'] for x in a],15/66);m={k:distribution([x[k] for x in a],v) for k,v in MR.items()};sp=all(x['pass'] is True for x in c['structure'].values()) and c['doubles']==0;j=c['pass'] and s2['inside'];primary=j and e['inside'];counts={k:sum(x[k] for x in a) for k in ('corner','triple','onset_corner','onset_exact')};bins=[sum(x['bins'][i] for x in a) for i in range(5)];op=[sum(x['bin_opportunities'][i] for x in a) for i in range(5)]
 runs={}
 for name,sub,refs in [('full',False,[13,2,1,26/83]),('without_E1_W1',True,[3,0,0,9/64])]:
  q=[x['dropped'] if sub else x for x in a];runs[name]=dict(statistics={k:distribution([x[k] for x in q],ref) for k,ref in zip(('Lmax','N4','N8','RF'),refs)},run13=sum(x['run13'] for x in q))
 return dict(n=n,maximum_run=max(x['Lmax'] for x in a),counts=counts,card=c,S2=s2,E8=e,E8_exact=old,C6=distribution([x['C6'] for x in a],32.5091324),marginals155=m,structure_pass=sp,JOINT=j,card_v3=j and old['inside'],current_card_primary=primary,provisional_cohort_v5=primary and all(x['inside'] for x in m.values()),pooled_counts=bins,pooled_opportunities=op,pooled_rates=[x/y for x,y in zip(bins,op)],runs64=runs,D66=distribution([x['D66'] for x in a],.568639415451),onset_D66=sum(x['onset_corner'] and x['D66']<=7.814727903251179 for x in a))
def stage(rows):
 rr=[project(x) for x in rows];by={(x['id'],x['trial']):x for x in rr};tt=sorted(t for ident,t in by if ident=='SG4');cells={}
 for arm in ['SG4','TB3']:
  a=[by[arm,t] for t in tt];c=cell(a);c['per_language']={l:cell([x for x in a if x['language']==l]) for l in ['en','fi']};cells[arm]=c
 ds=[by['TB3',t]['E8']-by['SG4',t]['E8'] if by['TB3',t]['E8'] is not None and by['SG4',t]['E8'] is not None else None for t in tt];a=[x for x in ds if x is not None];p=sum(x>1e-12 for x in a);m=sum(x< -1e-12 for x in a);d=2**(p+m);numer=sum(math.comb(p+m,j) for j in range(p,p+m+1));paired=dict(n=len(ds),complete=len(a),missing=len(ds)-len(a),positive=p,negative=m,ties=len(a)-p-m,mean_difference=sum(a)/len(a) if a else None,median_difference=statistics.median(a) if a else None,p=numer/d,numerator=numer,denominator=d,attainable_raw_floor=1/d,test='one-sided exact paired sign test, TB3 E8 minus arm E8; ties removed at fixed1e-12 tolerance; binomial(positive+negative,.5) inclusive upper tail',differences_toward_eye=ds)
 c=cells['SG4'];criteria={**{'floor '+k:v['pass'] is True for k,v in c['card']['structure'].items()},'zero adjacent doubles':c['card']['doubles']==0,'S2 interval contains66':c['S2']['inside'],'median b>=110.904':c['card']['scalars']['b']['median']>=110.904,'mean E8 decrease>0':paired['mean_difference'] is not None and paired['mean_difference']>0,'sign p<.01':paired['p']<.01};passed=all(criteria.values());diff={k:[by['SG4',t][k]-by['TB3',t][k] for t in tt] for k in ('E8','S2')}
 return dict(status='COMPLETE',n=len(tt),cells=cells,paired_test=paired,binding=dict(pass_binding=passed,criteria=criteria,reasons=[k for k,v in criteria.items() if not v]),pass_binding=passed,paired_variance=dict(orientation='SG4 minus TB3',sample_variance={k:statistics.variance(v) for k,v in diff.items()}),paired_differences=diff)

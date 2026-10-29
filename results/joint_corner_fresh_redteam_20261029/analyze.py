"""Scalar and pinned-card cohort report for task-owned synthetic packets."""
import json,sys,math,statistics,importlib.util,collections
from scalars import score
from independent_score import recount,lag_counts,cross6
from scipy.stats import beta
PATH='/Users/vycdev/code/NoitaEyePuzzle/scripts/marathon8b_card_20261029.py'
sp=importlib.util.spec_from_file_location('card8b',PATH);card=importlib.util.module_from_spec(sp);sp.loader.exec_module(card)
MARG=['F_early','F_late','log_rate_slope','R_early_over_R_flat']
TARGET=[.06060606060606061,.5151515151515151,.010473108393564188,.4958886780518659]
def features(s):
 z=score(s);lag=z['lag'];opp=z['opp'];c=[sum(lag[a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]];o=[sum(opp[a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]];tot=sum(c[:4])
 m=[None]*4
 if tot and all(o[:4]):
  xs=[2.5,6.5,12.5,24.5];ys=[math.log((x+.5)/n) for x,n in zip(c[:4],o[:4])]
  xm=sum(x*n for x,n in zip(xs,o))/sum(o[:4]);ym=sum(y*n for y,n in zip(ys,o))/sum(o[:4])
  slope=sum(n*(x-xm)*(y-ym) for n,x,y in zip(o,xs,ys))/sum(n*(x-xm)**2 for n,x in zip(o,xs))
  plateau=sum(c[1:4])/sum(o[1:4]);near=sum(c[1:3])/sum(o[1:3]);early=c[0]/o[0]/plateau if plateau else None;flat=c[3]/o[3]/near if near else None
  ratio=early/flat if early is not None and flat else (math.inf if early and flat==0 else None)
  m=[c[0]/tot,c[3]/tot,slope,ratio]
 return z,dict(zip(MARG,m))
def dist(xs,target=None,lower=False):
 a=sorted(x for x in xs if x is not None and not math.isnan(x));n=len(a)
 if not n:return {'n':0,'missing':len(xs),'inside':False}
 lo=math.ceil(.025*n)-1;hi=math.ceil(.975*n)-1
 med=a[(n-1)//2] if lower else statistics.median(a)
 return {'n':n,'missing':len(xs)-n,'median':med,'central95':[a[lo],a[hi]],'inside':None if target is None else a[lo]<=target<=a[hi]}
def cell(rows):
 c=card.summarize(rows);s2=dist([x['S2'] for x in rows],66);e8=dist([x['E8'] for x in rows],.227);ex=dist([x['E8'] for x in rows],15/66);m={k:dist([x[k] for x in rows],v) for k,v in zip(MARG,TARGET)}
 count=sum(x['onset'] for x in rows);n=len(rows);ci=[float(beta.ppf(.025,count,n-count+1)) if count else 0.,float(beta.ppf(.975,count+1,n-count)) if count<n else 1.]
 return {'n':n,'onset':count,'onset_interval':ci,'S2':s2,'E8':e8,'b':dist([x['b'] for x in rows],110.904,True),'C6':dist([x['C6'] for x in rows],32.5091324),'copy_fraction':dist([x['copy_fraction'] for x in rows]),'events':dist([x['events_count'] for x in rows]),'optional_events':dist([x['optional_events'] for x in rows]),'card':c,'marginals':m,'card_v3':c['pass'] and s2['inside'] and ex['inside'],'card_v5':c['pass'] and s2['inside'] and e8['inside'] and all(x['inside'] for x in m.values())}
def clean(x):
 if isinstance(x,float) and not math.isfinite(x):return 'inf' if x>0 else '-inf'
 if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
 if isinstance(x,list):return [clean(v) for v in x]
 return x
def main():
 src,det,dst=sys.argv[1:];rows=[]
 with open(src) as a,open(det) as b:
  for raw,dr in zip(a,b):
   p=json.loads(raw);h=json.loads(dr);assert (p['trial'],p['id'],p['control'])==(h['trial'],h['id'],h['control'])
   z,m=features(p['S']);v,_=card.score({'S':p['S'],'H':h['H']});ind=recount(p['S'],h['H']);assert all(abs(v[k]-ind[k])<1e-8 for k in ind);assert lag_counts(p['S'])==(z['lag'],z['opp']);assert abs(cross6(p['S'])-float(z['C6']))<1e-8;assert abs(v['b']-float(z['b']))<1e-9
   rows.append({**v,**m,'S2':z['S2'],'E8':float(z['E8']) if z['E8'] is not None else None,'C6':float(z['C6']),'lag':z['lag'],'opportunities':z['opp'],'onset':z['onset'],'trial':p['trial'],'id':p['id'],'control':p['control'],'language':p['language'],'copy_fraction':p['copy_tokens']/1027,'events_count':len(p['events']),'optional_events':sum(x['body'] not in (1,2) for x in p['events'])})
 result={}
 for control in (False,True):
  for level in ('S0','S1'):
   for arm in ('TB3','DP2','GX'):
    name=arm+'-'+level;q=[x for x in rows if x['id']==name and x['control']==control]
    if q:result[name+('-control' if control else '')]=cell(q);result[name+('-control' if control else '')]['strata']={lang:cell([x for x in q if x['language']==lang]) if any(x['language']==lang for x in q) else {'n':0,'missing':len(q)} for lang in ('en','fi')}
 with open(dst,'x') as f:json.dump(clean({'cells':result,'rows':rows}),f,indent=2,allow_nan=False)
if __name__=='__main__':main()

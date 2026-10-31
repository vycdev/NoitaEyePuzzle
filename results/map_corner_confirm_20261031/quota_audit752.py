"""Late descriptive named group/bin feasibility losses; no label changes."""
from core752 import *

def build(base=P):
 jobs=load(G/'placement/jobs.json');cells=collections.defaultdict(list)
 for q in jobs:
  plan=q.get('plan')or S.getplan(q['w'],q['placement']);real=list(map(tuple,plan['sites']));wanted=real+[tuple(x['site'])for x in plan['lost']];assert len(wanted)==len(set(wanted))==plan['wanted'];assert len(real)==plan['realized']
  count=lambda ss:collections.Counter((('E1W1'if(i,j)==(0,1)else'E4E5'if(i,j)==(6,8)else'rest'),next(k for k,(a,b)in enumerate(Geo.BINS+[(65,1027)])if a<=t-fork(i,j)<=b))for i,j,t in ss)
  req=count(wanted);got=count(real);rc={};gc={}
  for group in('all','E1W1','E4E5','rest'):
   for b in range(6):
    key=group+'/'+str(b);rc[key]=sum(n for(g,k),n in req.items()if k==b and(group=='all'or g==group));gc[key]=sum(n for(g,k),n in got.items()if k==b and(group=='all'or g==group))
  cells[q['plan_record']['family']+'/w'+str(q['w'])].append(dict(requested=rc,realized=gc,total_wanted=len(wanted),total_realized=len(real)))
 out={}
 for cell,v in cells.items():
  quotas={}
  for key in v[0]['requested']:
   losses=[1-r['realized'][key]/r['requested'][key]if r['requested'][key]else 0. for r in v]
   quotas[key]=dict(requested=qs([r['requested'][key]for r in v]),realized=qs([r['realized'][key]for r in v]),blocks_loss_above5percent=sum(x>.05 for x in losses),max_loss_fraction=max(losses))
  out[cell]=dict(n=len(v),total_loss_above5percent=sum(1-r['total_realized']/r['total_wanted']>.05 for r in v),any_named_group_bin_above5percent=sum(any(r['requested'][k]and 1-r['realized'][k]/r['requested'][k]>.05 for k in r['requested'])for r in v),quotas=quotas)
 save('PLACEMENT_QUOTA_AUDIT.json',dict(status='LATE_DESCRIPTIVE',groups=out,lag_bins=['1-4','5-8','9-16','17-32','33-64','65+'],definition='Loss relative to each realization own requested sites before deterministic feasibility rejection; SHIFT deliberately changes requested lag allocation relative toSITES. Both total and named group/bin shortfalls are printed. No blocks excluded and no label altered.',new_draws=0),base);return load(base/'PLACEMENT_QUOTA_AUDIT.json')
if __name__=='__main__':build()

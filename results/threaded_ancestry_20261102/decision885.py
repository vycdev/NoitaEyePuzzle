from runtime885 import *
from scipy.stats import binomtest
from functools import lru_cache
@lru_cache(None)
def exact(w,l):return float(binomtest(w,w+l,.5,alternative='greater').pvalue)if w+l else 1.
def rate(a,e):return sum(bool(r.get(e))for r in a)/len(a)if a else 0.
def paired(a,b,event='LATE5'):
 x={r['index']:r for r in a};y={r['index']:r for r in b};ids=sorted(x.keys()&y.keys());w=sum(x[i][event]and not y[i][event]for i in ids);l=sum(y[i][event]and not x[i][event]for i in ids)
 return dict(n=len(ids),wins=w,losses=l,p=exact(w,l))
def fisher(a,b,e='MAPW'):
 k=sum(bool(r.get(e))for r in a);j=sum(bool(r.get(e))for r in b);return float(fisher_exact([[k,len(a)-k],[j,len(b)-j]],alternative='greater').pvalue)if a and b else 1.
def half_compare(a,b):
 assert a is not b,'HALF_SHARED_REFERENCE'
 n=min(len(a),len(b))
 if not n:return dict(n=0)
 x={r['index']:r for r in a};y={r['index']:r for r in b};ids=sorted(x.keys()&y.keys())
 d=[float(x[i]['LATE5'])-.5*float(y[i]['LATE5'])for i in ids]
 mean=statistics.mean(d);se=statistics.stdev(d)/math.sqrt(len(d))if len(d)>1 else 0.
 return dict(n=len(d),difference=mean,paired_two_sample_SE=se,normal95=[mean-1.96*se,mean+1.96*se],report_only=True)
def select(rows,proposals):
 out={}
 for frame in ['C1','G3L']:
  for layout in ['SCATTER','TEMPLATE']:
   ids=sorted({r['setting']for r in rows if r['frame']==frame and r['layout']==layout and r['half']=='selection'and r['kind']=='LAW'})
   def chi(i):
    v=[r for r in rows if r['setting']==i and r['half']=='selection'and r['kind']=='LAW'];return sum((statistics.mean(r['tie_bins'][b]for r in v)-t)**2/t for b,t in enumerate([28.9,46.7,66.1,172.2,86.4]))
   elig=[i for i in ids if rate([r for r in rows if r['setting']==i and r['half']=='selection'and r['kind']=='LAW'],'MAPW')>=.05 and proposals[i]['rejected']/proposals[i]['proposals']<=.5]
   out[frame+'_'+layout]=dict(selected=min(elig,key=lambda i:(chi(i),i))if elig else None,closest=min(ids,key=lambda i:(chi(i),i)),chi={i:chi(i)for i in ids})
 return out

def parts(rows,maps,selected):
 out={}
 for law in selected:
  for m in ['I_ARC','K_N1']:
   a=[r for r in rows if r['cell']==law+'__'+m];rr=[r for r in rows if r['cell']=='REAL__'+m];n=[r for r in rows if r['cell']==law+'__'+m+'_NULL'];u=[r for r in rows if r['cell']==law+'__'+m+'_UNALIGN']
   if not a or not rr or not n or not u:continue
   pn=paired(a,n);pu=paired(a,u);ar=rate(a,'LATE5');br=rate(rr,'LATE5');mr=rate(a,'MAPW');jr=rate(a,'joint_map_late')
   machine=ar>=.5*br and pn['p']<.002 and pu['p']<.002;joint=jr>=.02 and jr>=.5*mr*br
   out[law+'__'+m]=dict(map=maps[law]['map_part'],machine=machine,joint=joint,law_rate=ar,REAL_rate=br,ratio=ar/br if br else None,MAPW=mr,joint_share=jr,joint_floor=max(.02,.5*mr*br),vs_null=pn,vs_unalign=pu,half_comparison=half_compare(a,rr),null_rate=rate(n,'LATE5'),unalign_rate=rate(u,'LATE5'))
 return out

def decide(state,p):
 if state.get('fault'):return 'FAILED_CONTROL'
 if not state.get('complete',True):return 'INCOMPLETE'
 if not state.get('powered',True):return 'UNPOWERED'
 if not state.get('selected',[]):return 'CANNOT_FIT'
 if not state.get('reachable',True):return 'CANNOT_REACH'
 if any(x['map']and x['machine']and x['joint']for x in p.values()):return 'THREAD_JOINS'
 if any(x['machine']and(not x['map']or not x['joint'])for x in p.values()):return 'TIES_WITHOUT_MAP'
 for law in state['selected']:
  v=[x for c,x in p.items()if c.startswith(law+'__')]
  if v and all(x['map']and not x['machine']for x in v)and len(v)==2:return 'MAP_WITHOUT_LATE'
 return 'THREAD_MIXED'

def finalize(records,sources,state,parts_override=None):
 error=None
 try:
  from law885 import validate
  for s in sources:validate(s)
  for p in records:
   if 'pt'in p:assert p['row']['source_hash']==digest(p['pt']),'JOINT_DIFFERENT_PACKETS'
   recount(p)
  for n in state.get('null_sources',[]):assert n['alignment_changed']>0,'NULL_KEEPS_ALIGNMENT'
  for pair in state.get('null_pairs',[]):
   s,n=pair['source'],pair['null']
   assert all(d>0 for d in n['clock_shifts']),'NULL_KEEPS_ALIGNMENT'
   assert CS.literal_windows(s['pt'])==CS.literal_windows(n['pt']),'NULL_CHANGED_REPEAT_MAP'
  if state.get('half_a')is not None:half_compare(state['half_a'],state['half_b'])
  assert state.get('selected')or not records,'GRADED_AFTER_CANNOT_FIT'
 except(AssertionError,KeyError,ValueError)as e:error=str(e)
 flags=dict(state,fault=error or state.get('fault'))
 return dict(label=decide(flags,parts_override or{}),error=error)

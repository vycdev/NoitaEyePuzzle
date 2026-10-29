"""Aggregate closed per-pair records; paired units are groups, never pairs."""
import collections,itertools,json,pathlib,sys
from scipy.stats import beta

def ci(k,n):
 return [0. if k==0 else float(beta.ppf(.025,k,n-k+1)),1. if k==n else float(beta.ppf(.975,k+1,n-k))]
def build(path):
 group={}; hist=collections.Counter();paircache=collections.defaultdict(list)
 with open(path) as f:
  for line in f:
   r=json.loads(line);paircache[(r['cell'],r['arm'],'all')].append(r);paircache[(r['cell'],r['arm'],r['language'])].append(r);key=(r['trial'],r['cell'],r['arm']);g=group.setdefault(key,{'trial':r['trial'],'cell':r['cell'],'arm':r['arm'],'language':r['language'],'book':r['book'],'pair_count':0,'eligible':0,'mask_eligible':0,'d24':0,'d24_mask':0,'d24_group':False,'mask':False,'any13':False,'opportunities':0,'equal':0,'repeated_equal':0,'n4':0,'n8':0,'max':0,'censored_body':0,'censored_window':0})
   g['pair_count']+=1
   for name in ('eligible','mask_eligible','d24','opportunities','equal','repeated_equal','n4','n8'):g[name]+=r[name]
   g['d24_mask']+=r['d24'] and r['mask'];g['d24_group']|=r['d24'] and r['mask'];g['mask']|=r['mask'];g['any13']|=r['any13']
   for start,size,censored,reason in r['runs']:
    g['max']=max(g['max'],size);g['censored_body']+=reason=='body';g['censored_window']+=reason=='window';hist[(r['cell'],r['arm'],str(size),str(reason))]+=1
 assert all(g['pair_count']==36 for g in group.values())
 groups=list(group.values());rows=[]
 for cell,arm in sorted({(g['cell'],g['arm']) for g in groups}):
  selected=[g for g in groups if g['cell']==cell and g['arm']==arm]
  for lang in ('all','en','fi'):
   gs=[g for g in selected if lang=='all' or g['language']==lang];n=len(gs)
   if not n: continue
   v={'cell':cell,'arm':arm,'language':lang,'n':n,'eligible_packets':sum(g['eligible']>0 for g in gs),'mask_eligible_packets':sum(g['mask_eligible']>0 for g in gs)}
   for k in ('eligible','mask_eligible','d24','d24_mask','opportunities','equal','repeated_equal','n4','n8','censored_body','censored_window'):v[k]=sum(g[k] for g in gs)
   v['lag_opportunities']=[sum(r[k] for r in [] ) for k in []] if False else [0]*64
   v['lag_matches']=[0]*64
   for r in paircache[(cell,arm,lang)]:
    for k in range(64):
     v['lag_opportunities'][k]+=r['lag_opportunities'][k];v['lag_matches'][k]+=r['lag_matches'][k]
   for k in ('mask','any13','d24_group'):
    v[k]=sum(g[k] for g in gs);v[k+'_ci95']=ci(v[k],n)
   v['RF']=v['repeated_equal']/v['equal'] if v['equal'] else None;v['max']=max(g['max'] for g in gs);rows.append(v)
 bybook=[]
 for cell,arm,book in sorted({(g['cell'],g['arm'],g['book']) for g in groups}):
  z=[g for g in groups if (g['cell'],g['arm'],g['book'])==(cell,arm,book)];bybook.append({'cell':cell,'arm':arm,'book':book,'n':len(z),'mask':sum(g['mask'] for g in z),'any13':sum(g['any13'] for g in z)})
 paired=[]
 for a,b in itertools.combinations(sorted({(g['cell'],g['arm']) for g in groups}),2):
  # All fixed arm and cell comparisons share trial IDs; retain language strata.
  for lang in ('all','en','fi'):
   ga={g['trial']:g for g in groups if (g['cell'],g['arm'])==a and (lang=='all' or g['language']==lang)};gb={g['trial']:g for g in groups if (g['cell'],g['arm'])==b and (lang=='all' or g['language']==lang)}
   common=ga.keys()&gb.keys()
   if not common:continue
   paired.append({'a':a,'b':b,'language':lang,'n':len(common),**{field:{'both':sum(ga[t][field] and gb[t][field] for t in common),'a_only':sum(ga[t][field] and not gb[t][field] for t in common),'b_only':sum(not ga[t][field] and gb[t][field] for t in common),'neither':sum(not ga[t][field] and not gb[t][field] for t in common)} for field in ('mask','any13')}})
 return {'rows':rows,'books':bybook,'paired':paired,'histogram':[{'cell':c,'arm':a,'length':int(n),'censor':reason,'count':v} for (c,a,n,reason),v in sorted(hist.items())],'groups':sorted(groups,key=lambda g:(g['trial'],g['cell'],g['arm']))}
if __name__=='__main__':
 obj=build(sys.argv[1]);pathlib.Path(sys.argv[2]).write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n')

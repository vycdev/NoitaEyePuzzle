"""Independent cell/arm/language reducer from the sealed pair stream."""
import json,pathlib,sys,itertools,collections
from scipy.stats import beta

def calculate(pairs):
 allpairs=[json.loads(l) for l in open(pairs)]; out=[]
 for cell in sorted({p['cell'] for p in allpairs}):
  for arm in sorted({p['arm'] for p in allpairs}):
   for lang in ['all','en','fi']:
    ps=[p for p in allpairs if p['cell']==cell and p['arm']==arm and (lang=='all' or p['language']==lang)]
    if not ps:continue
    ids=sorted({p['trial'] for p in ps}); per=[[p for p in ps if p['trial']==trial] for trial in ids]; assert all(len(g)==36 for g in per)
    r={'cell':cell,'arm':arm,'language':lang,'n':len(ids),'eligible_packets':sum(any(p['eligible'] for p in g) for g in per),'mask_eligible_packets':sum(any(p['mask_eligible'] for p in g) for g in per)}
    for k in ['eligible','mask_eligible','d24','opportunities','equal','repeated_equal','n4','n8']:r[k]=sum(p[k] for p in ps)
    r['d24_mask']=sum(p['d24'] and p['mask'] for p in ps)
    r['censored_body']=sum(run[3]=='body' for p in ps for run in p['runs']);r['censored_window']=sum(run[3]=='window' for p in ps for run in p['runs'])
    r['max']=max((run[1] for p in ps for run in p['runs']),default=0);r['RF']=r['repeated_equal']/r['equal'] if r['equal'] else None
    r['lag_opportunities']=[sum(p['lag_opportunities'][i] for p in ps) for i in range(64)];r['lag_matches']=[sum(p['lag_matches'][i] for p in ps) for i in range(64)]
    for key in ('mask','any13','d24_group'):
     k=sum(any((p['d24'] and p['mask']) if key=='d24_group' else p[key] for p in g) for g in per);n=len(per);r[key]=k;r[key+'_ci95']=[0. if k==0 else float(beta.ppf(.025,k,n-k+1)),1. if k==n else float(beta.ppf(.975,k+1,n-k))]
    out.append(r)
 return out
if __name__=='__main__':
 rows=calculate(sys.argv[1]); full=json.loads(pathlib.Path(sys.argv[2]).read_text());assert rows==full['rows'],'independent aggregate discrepancy'
 pairs=[json.loads(x) for x in open(sys.argv[1])]; buckets=collections.defaultdict(list)
 for p in pairs:buckets[(p['trial'],p['cell'],p['arm'])].append(p)
 groups=[];hist=collections.Counter()
 for key,pp in sorted(buckets.items()):
  p=pp[0];g={'trial':key[0],'cell':key[1],'arm':key[2],'language':p['language'],'book':p['book'],'pair_count':len(pp)}
  for f in ('eligible','mask_eligible','d24','opportunities','equal','repeated_equal','n4','n8'):g[f]=sum(p[f] for p in pp)
  g['d24_mask']=sum(p['d24'] and p['mask'] for p in pp);g['d24_group']=any(p['d24'] and p['mask'] for p in pp)
  for f in ('mask','any13'):g[f]=any(p[f] for p in pp)
  runs=[r for p in pp for r in p['runs']];g['max']=max((r[1] for r in runs),default=0);g['censored_body']=sum(r[3]=='body' for r in runs);g['censored_window']=sum(r[3]=='window' for r in runs)
  for r in runs:hist[(key[1],key[2],str(r[1]),str(r[3]))]+=1
  groups.append(g)
 assert groups==full['groups'],'group mismatch'
 histogram=[{'cell':c,'arm':a,'length':int(n),'censor':reason,'count':v} for (c,a,n,reason),v in sorted(hist.items())];assert histogram==full['histogram'],'histogram mismatch'
 books=[]
 for c,a,b in sorted({(g['cell'],g['arm'],g['book']) for g in groups}):
  z=[g for g in groups if (g['cell'],g['arm'],g['book'])==(c,a,b)];books.append({'cell':c,'arm':a,'book':b,'n':len(z),'mask':sum(g['mask'] for g in z),'any13':sum(g['any13'] for g in z)})
 assert books==full['books'],'book mismatch'
 paired=[]
 for a,b in itertools.combinations(sorted({(g['cell'],g['arm']) for g in groups}),2):
  for lang in ('all','en','fi'):
   aa={g['trial']:g for g in groups if (g['cell'],g['arm'])==a and (lang=='all' or g['language']==lang)};bb={g['trial']:g for g in groups if (g['cell'],g['arm'])==b and (lang=='all' or g['language']==lang)};common=aa.keys()&bb.keys()
   if not common:continue
   rec={'a':list(a),'b':list(b),'language':lang,'n':len(common)}
   for f in ('mask','any13'):
    counts=collections.Counter((bool(aa[t][f]),bool(bb[t][f])) for t in common);rec[f]={'both':counts[(True,True)],'a_only':counts[(True,False)],'b_only':counts[(False,True)],'neither':counts[(False,False)]}
   paired.append(rec)
 assert paired==full['paired'],'paired mismatch';print(json.dumps({'rows':len(rows),'groups':len(groups),'paired':len(paired),'books':len(books),'exact_match':True}))

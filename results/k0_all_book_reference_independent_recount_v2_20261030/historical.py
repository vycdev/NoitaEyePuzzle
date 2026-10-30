"""Historical schema adapter, frozen independently of producer numerical output."""
import json, math
from pathlib import Path
import recount as r

def distribution(d):
 return {'nearest_rank':d['bands'], 'missing':d['missing'], 'n':d['n'], 'ecdf':[{'value':v,'count':c,'cum':cum,'n':d['n']} for v,c,cum,_ in d['ecdf']]}

def historical_view(x):
 out={'tables':{},'language':{},'books':{}}
 for g in x['cohorts']:
  n=len(g['items']); tab={'cohorts':g['items'],'bands':{},'windows':{}}
  for k in ('S2','E8'):
   tab['bands'][k]=distribution({'bands':g['bands'][k],'missing':sum(z[k] is None for z in g['items']),'n':sum(z[k] is not None for z in g['items']),'ecdf':g['ecdf'][k]})
  for old,new in [('S2','S2_50_85'),('S2_reference','S2_45_95_reference'),('E8','E8_033_060'),('E8_calibrated','E8_calibrated')]:
   v=g['misses'][old];tab['windows'][new]={'misses':v['misses'],'n':v['denominator'],'missing':v['undefined'],'exact95':v['interval']}
  out['tables'][str(g['size'])]=tab
 for key,outkey in [('language','language'),('book','books')]:
  for name,d in x[key].items():
   out[outkey][name]={}
   for k in ('S2','E8'):
    e=d['ecdf'][k];nn=sum(z[1] for z in e)
    out[outkey][name][k]=distribution({'bands':d['bands'][k],'missing':d['n']-nn,'n':nn,'ecdf':e})
 return out

def compare(view,summary,supplement,scores,rows):
 errors=[]
 def eq(path,a,b,tol=0):
  if isinstance(a,(int,float)) and isinstance(b,(int,float)) and not isinstance(a,bool) and not isinstance(b,bool):
   ok=math.isclose(a,b,rel_tol=0,abs_tol=tol)
  else:ok=a==b
  if not ok:errors.append({'path':path,'own':a,'producer':b})
 for i,(a,b) in enumerate(zip(rows,scores)):
  for k in ('trial','cohort','book','language','S2','E8'):eq(f'scores/{i}/{k}',a[k],b[k])
  eq(f'scores/{i}/lag_counts',a['hits'],b['lag_counts']);eq(f'scores/{i}/opportunities',a['opportunities'],b['opportunities'])
 eq('scores/length',len(rows),len(scores))
 for size,tab in view['tables'].items():
  orig=summary['tables'][size]
  eq('cohorts/length/'+size,len(tab['cohorts']),len(orig['cohorts']))
  for i,(a,b) in enumerate(zip(tab['cohorts'],orig['cohorts'])):
   for k in ('S2','E8'):eq(f'tables/{size}/cohorts/{i}/{k}',a[k],b[k])
   eq(f'tables/{size}/cohorts/{i}/E8_missing',int(a['E8'] is None),b['E8_missing']) if size==8 and a['E8'] is None else None
  for k,v in tab['bands'].items():eq(f'tables/{size}/bands/{k}',v,orig['bands'][k])
  if all(z['E8'] is not None for z in tab['cohorts']):eq(f'tables/{size}/bands/E8_conditional',tab['bands']['E8'],orig['bands']['E8_conditional'])
  for k,v in tab['windows'].items():
   for f,val in v.items():
    if f=='exact95':
     other=orig['windows'][k][f]
     for j,(x,y) in enumerate(zip(val,other)):eq(f'tables/{size}/windows/{k}/{f}/{j}',x,y,1e-10)
    else:eq(f'tables/{size}/windows/{k}/{f}',val,orig['windows'][k][f])
 for key,target in [('language',summary['language']),('books',supplement['books'])]:
  for name,d in view[key].items():
   for k,v in d.items():eq(f'{key}/{name}/{k}',v,target[name][k])
 return errors

def shared_floors(scores,summary,supplement):
 """Authenticate supplied graph rows and their summaries; graph discovery remains shared."""
 errors=[]; names=['passages','max_offsets','extras','closures','noncommuting','triangle_agreements'];floors=[18,13,4,69,119,25]
 def chk(path,a,b):
  if a!=b:errors.append({'path':path,'own':a,'producer':b})
 parsed=[]
 for i,s in enumerate(scores):
  g=s['graph']; hits={k:(g[k]>=v and not (k=='closures' and g['closure_status']=='UNKNOWN') and not (k=='triangle_agreements' and g['triangle_failures']!=0)) for k,v in zip(names,floors)}
  chk(f'floor/{i}/hits',hits,s['hits']);joint=all(hits.values());chk(f'floor/{i}/joint',joint,s['joint']);parsed.append((s,hits,joint,g['closure_status']=='UNKNOWN'))
 for size in (8,16):
  tab=summary['tables'][str(size)]; cohorts=tab['cohorts'];
  for i in range(len(cohorts)):
   part=parsed[i*size:(i+1)*size]; chk(f'floor/{size}/{i}/joint',sum(z[2] for z in part),cohorts[i]['joint']);chk(f'floor/{size}/{i}/unknown',sum(z[3] for z in part),cohorts[i]['unknown'])
 for i,pair in enumerate(summary['paired']):
  a=summary['tables']['8']['cohorts'][2*i]; b=summary['tables']['8']['cohorts'][2*i+1]; u=summary['tables']['16']['cohorts'][i]
  chk(f'paired/{i}/S2_union',u['S2'],pair['S2_union']);chk(f'paired/{i}/E8_union',u['E8'],pair['E8_union']);chk(f'paired/{i}/S2_difference',abs(a['S2']-b['S2']),pair['S2_difference']);chk(f'paired/{i}/E8_difference',abs(a['E8']-b['E8']) if a['E8'] is not None and b['E8'] is not None else None,pair['E8_difference'])
 for label,target,selector in [('language',summary['language'],lambda s:s['language']),('books',supplement['books'],lambda s:str(s['book']['id']))]:
  for category,orig in target.items():
   part=[z for z in parsed if selector(z[0])==category];chk(f'{label}/{category}/n',len(part),orig['n']);chk(f'{label}/{category}/joint',sum(z[2] for z in part),orig['joint']);chk(f'{label}/{category}/unknown',sum(z[3] for z in part),orig['unknown']);chk(f'{label}/{category}/floor_pass',{k:sum(z[1][k] for z in part) for k in names},orig['floor_pass'])
 return errors

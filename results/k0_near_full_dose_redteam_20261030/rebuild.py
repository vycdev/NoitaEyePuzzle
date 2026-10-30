"""Second, independently expressed table/bootstrap and Markdown rebuild from saved rows."""
import os
for v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[v]='1'
import json,random,collections,pathlib,numpy as np
P=pathlib.Path(__file__).resolve().parent;rows=json.loads((P/'ROWS.json').read_text());reference=json.loads((P/'TABLES.json').read_text());ids=sorted({r['trial'] for r in rows});lookup={(r['trial'],r['dose']):r for r in rows};assert len(lookup)==256 and len(ids)==64
binary=['passages','extras','closures','noncommuting','triangle_agreements','max_offsets','J5','J6','C5','C6'];numeric=['S2','E8','selected_fraction','agreement_nat','agreement_indep','coverage16','coverage24','coverage32']+['bin'+str(i) for i in range(1,6)]
def get(r,k):
 if k in binary[:6]:return r['hits'][k]
 if k[:8]=='coverage':return r['coverage'][k[8:]]['rate']
 if k[:3]=='bin':return r['bins'][int(k[3:])-1]['rate']
 return r[k]
def agg(rs):
 a={'n':len(rs)}
 for k in binary:
  v=[get(r,k) for r in rs];a[k]={'pass':v.count(True),'fail':v.count(False),'unknown':sum(x is None for x in v)}
 for k in numeric:
  vals=[get(r,k) for r in rs];v=[x for x in vals if x is not None];a[k]={'mean':sum(v)/len(v) if v else None,'undefined':len(vals)-len(v)}
 bins=[]
 for i in range(5):
  b=[r['bins'][i] for r in rs];h=sum(x['count'] for x in b);n=sum(x['opportunities'] for x in b);bins.append({'count':h,'opportunities':n,'rate':h/n if n else None,'undefined':sum(x['rate'] is None for x in b)})
 a['occupancy']=bins;a['triangle_conflicts']=[r['trial'] for r in rs if r['graph']['triangle_failures']];a['closure_status']=dict(collections.Counter(r['graph']['closure_status'] for r in rs));return a
out={'verdict':'COMPLETE_DESCRIPTIVE','n':64,'expected':64,'doses':[90,95,98,100],'curves':{},'contrasts':{},'gaining_J5':{},'reversals':{},'bootstrap':reference['bootstrap'],'books':{}}
for i in range(9):out['books'][str(i)]={str(q):agg([r for r in rows if r['trial']%9==i and r['dose']==q]) for q in (90,95,98,100)}
for group in ('all','en','fi'):
 subjects=[i for i in ids if group=='all' or lookup[i,90]['language']==group];out['curves'][group]={str(q):agg([r for r in rows if r['dose']==q and r['trial'] in subjects]) for q in (90,95,98,100)};out['contrasts'][group]={}
 strata={}
 for i in subjects:strata.setdefault((lookup[i,90]['language'],i%9),[]).append(i)
 rng=random.Random(653100001);indexes=[]
 for _ in range(2000):indexes.append([rng.choice(xs) for xs in strata.values() for _ in xs])
 # Recreate multiplicities, preserving the original subject order for floating-point summation.
 weights=np.array([[ix.count(i) for i in subjects] for ix in indexes],dtype=float)
 for a,b in ((90,95),(95,98),(98,100),(90,100)):
  output={}
  for k in binary+numeric:
   known=[i for i in subjects if get(lookup[i,a],k) is not None and get(lookup[i,b],k) is not None];unknown=[i for i in subjects if i not in known];diff=[float(get(lookup[i,b],k))-float(get(lookup[i,a],k)) for i in known];interval=None
   if known:
    w=weights[:,[subjects.index(i) for i in known]];n=w.sum(axis=1);s=(w*np.array(diff)[None,:]).sum(axis=1);interval=[float(x) for x in np.quantile(s[n>0]/n[n>0],[.025,.975],method='linear')]
   d={'n':len(known),'unknown_ids':unknown,'mean_change':sum(diff)/len(diff) if diff else None,'ci95':interval}
   if k in binary:
    for name,x,y in [('gained_ids',False,True),('lost_ids',True,False),('stable_pass_ids',True,True),('stable_fail_ids',False,False)]:d[name]=[i for i in known if get(lookup[i,a],k) is x and get(lookup[i,b],k) is y]
   output[k]=d
  out['contrasts'][group][f'{a}-{b}']=output
threshold=dict(passages=18,extras=13,closures=69,noncommuting=119,triangle_agreements=25,max_offsets=4)
for a,b in ((90,95),(95,98),(98,100),(90,100)):
 key=f'{a}-{b}';out['reversals'][key]={k:out['contrasts']['all'][key][k]['lost_ids'] for k in binary};out['gaining_J5'][key]=[]
 for i in out['contrasts']['all'][key]['J5']['gained_ids']:
  x,y=lookup[i,a],lookup[i,b]
  def margin(r):return {k:r['graph'][k]-v for k,v in threshold.items()}|{'triangle_conflicts':r['graph']['triangle_failures'],'closure_status':r['graph']['closure_status']}
  out['gaining_J5'][key].append({'trial':i,'language':x['language'],'book_index':i%9,'all_changing_floor_predicates':{k:[x['hits'][k],y['hits'][k]] for k in threshold if x['hits'][k]!=y['hits'][k]},'before_margins':margin(x),'after_margins':margin(y)})
assert out==reference
# Reconstruct same compact report without invoking the original writer.
lines=['# Independent step 675 paired census',f"Status: {out['verdict']}",'','| group | dose | n | J5 | J6 | C5 | C6 |','|---|---:|---:|---:|---:|---:|---:|']
for group in ('all','en','fi'):
 for q in ('90','95','98','100'):
  v=out['curves'][group][q];lines.append('| '+group+' | '+q+' | '+str(v['n'])+' | '+' | '.join(str(v[k]['pass']) for k in ('J5','J6','C5','C6'))+' |')
lines+=['','| contrast | J5 gain / loss / unknown | paired change and 95% interval |','|---|---|---|']
for k in ('90-95','95-98','98-100','90-100'):
 x=out['contrasts']['all'][k]['J5'];lines.append(f"| {k} | {len(x['gained_ids'])} / {len(x['lost_ids'])} / {len(x['unknown_ids'])} | {x['mean_change']} {x['ci95']} |")
assert '\n'.join(lines)+'\n'==(P/'REPORT.md').read_text()
(P/'REBUILD.json').write_text(json.dumps({'status':'PASS','rows':len(rows),'bootstrap_draws_per_group':2000,'all_scientific_fields_and_ids':True,'fixed_book_denominators':True,'separate_markdown_equal':True},indent=2)+'\n')

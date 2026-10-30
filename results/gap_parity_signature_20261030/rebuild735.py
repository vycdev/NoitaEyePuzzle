"""Independent saved-row table and2000 resample consumer; no source or Eye loader."""
from common735 import P,G,ORDER,load,save,stream,clock
import collections,statistics,math,pathlib,json
import numpy as np

def same(a,b,path=''):
 if isinstance(a,dict):
  assert set(a)==set(b),(path,set(a)^set(b))
  for k in a:same(a[k],b[k],path+'/'+str(k))
 elif isinstance(a,list):
  assert len(a)==len(b),path
  for j,(x,y) in enumerate(zip(a,b)):same(x,y,path+'/'+str(j))
 elif isinstance(a,float):assert math.isclose(a,b,rel_tol=2e-11,abs_tol=2e-13),(path,a,b)
 else:assert a==b,(path,a,b)

def normalize(r):
 z=r.copy();c=r['lag'];o=r['opportunities'];s=sum(c[:32]);x=r['component_sizes'];z.update(S2=s,E8=sum(c[:8])/s if s else None,R=sum(x),J=len(x),M=sum(x)-len(x))
 z['occupancy']=[sum(c[a:b])/sum(o[a:b]) if sum(o[a:b]) else None for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
 z['joint']=r['passages']>=18 and r['extras']>=13 and r['closures']>=69 and r['closure_status']!='UNKNOWN' and r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['triangle_failures']==0
 z['C5']=z['joint'] and r['doubles']==0 and 45<=s<=95 and sum(c[:4])*144<=6*sum(o[:4]) and sum(c[4:8])*144>=8*sum(o[4:8]);z['Q']=z['R']>=363 and z['J']>=111 and z['M']>=252;z['E']=z['C5'] and z['Q']
 v=r['raw'];O=sum(v[1:11:2]);V=sum(v[:11:2]);z.update(O=O,V=V,total=O+V,Omega=O/(O+V) if O+V else None);return z

def independent_band(v):
 from fractions import Fraction
 v0=[Fraction(r['O'],r['total']) for r in v if r['total']];N=len(v0);t=Fraction(5,11);lo=sum(x<=t for x in v0);hi=sum(x>=t for x in v0);p=min(1.,2*(1+min(lo,hi))/(N+1))
 return {'n':N,'undefined':len(v)-N,'lower_inclusive':lo,'upper_inclusive':hi,'two_sided':p,'OUT':N>=1024 and p<=.002,'rule':'2*min(inclusive lower, inclusive upper), add one / (n+1), capped at 1; integer cross-products'}

def summary(rows):
 z={}
 for arm in ORDER:
  for lang in ('all','en','fi'):
   v=[r for r in rows if r['id']==arm and (lang=='all' or r['language']==lang)]
   if not v:continue
   d={'n':len(v),'Omega_band':independent_band(v),'mean_O':sum(r['O'] for r in v)/len(v),'mean_V':sum(r['V'] for r in v)/len(v),'ratio_of_means':sum(r['O'] for r in v)/sum(r['total'] for r in v) if sum(r['total'] for r in v) else None}
   for f in ('Omega','total','S2','E8','J'):
    a=sorted(r[f] for r in v if r[f] is not None);d[f]={'median':statistics.median(a) if a else None,'q025':a[max(0,math.ceil(.025*len(a))-1)] if a else None,'q975':a[max(0,math.ceil(.975*len(a))-1)] if a else None,'undefined':len(v)-len(a)}
   for f in ('joint','C5','Q','E'):d[f]=sum(bool(r[f]) for r in v)
   z[arm+'/'+lang]=d
 return z

def bootstrap(rows,base):
 # Independent matrix construction and sampling by integer offsets into sorted book strata.
 blocks={}
 for r in rows:blocks.setdefault(r['trial'],{})[r['id']]=r
 ts=sorted(blocks);loc={t:i for i,t in enumerate(ts)};strata=collections.defaultdict(list)
 for t,v in blocks.items():k=v['K0'];strata[(k['language'],k['book'],'K0_NULL' in v)].append(t)
 fields=('Omega','S2','E8','J','joint','C5','Q','E');keys=[a+'/'+f for a in ORDER for f in fields];matrix=np.array([[float(blocks[t][a][f]) if a in blocks[t] and blocks[t][a][f] is not None else np.nan for a in ORDER for f in fields] for t in ts]);rng=np.random.default_rng(735090000);plan=[];res=[]
 for _ in range(2000):
  chosen=[]
  for key,values in sorted(strata.items()):
   ix=rng.integers(0,len(values),size=len(values));chosen.extend(loc[values[j]] for j in ix)
  plan.append(chosen);x=matrix[chosen];out=[]
  for j,k in enumerate(keys):
   a=x[:,j];a=a[~np.isnan(a)];out.append(float(np.median(a)) if k.split('/')[1] in ('Omega','S2','E8','J') and len(a) else float(a.sum()/len(a)) if len(a) else np.nan)
  res.append(out)
 arr=np.array(res);np.save(base/'resamples.npy',arr);np.save(base/'plan.npy',np.array(plan,dtype=np.int32));result={'seed':735090000,'replicates':2000,'strata':{str(k):len(v) for k,v in sorted(strata.items())},'columns':{k:{'lower95':float(np.quantile(arr[~np.isnan(arr[:,j]),j],.025)) if (~np.isnan(arr[:,j])).any() else None,'upper95':float(np.quantile(arr[~np.isnan(arr[:,j]),j],.975)) if (~np.isnan(arr[:,j])).any() else None,'undefined_draws':int(np.isnan(arr[:,j]).sum())} for j,k in enumerate(keys)}};save('BOOTSTRAP.json',result,base);return result

def pair(v,w):
 a={r['trial']:r['C5'] for r in v};b={r['trial']:r['C5'] for r in w};ts=sorted(a.keys()&b.keys());ct=[sum(a[t]==bool(i//2) and b[t]==bool(i%2) for t in ts) for i in range(4)];plus,minus=ct[2],ct[1];n=plus+minus;p=sum(math.comb(n,j) for j in range(plus,n+1))/2**n if n else 1.
 return {'n':len(ts),'counts_00_01_10_11':ct,'p':p,'excess':(plus-minus)/len(ts) if ts else None}

def run():
 clock('independent_rebuild_before');base=G/'independent_empty_rebuild';base.mkdir(exist_ok=False);rows=[normalize(r) for r in stream(G/'main/rows.jsonl')];prod=load(P/'STAGE4.json');summ=summary(rows);same(summ,prod['groups']);save('GROUPS.json',summ,base)
 by={a:[r for r in rows if r['id']==a] for a in ORDER};det={}
 for a in ('IRREG_R6_3',):
  t=pair(by[a],by['K0']);p=pair(by['R_6_3'],by['K0']);nt=pair(by[a],by[a+'_NULL']);d={'band':summ[a+'/all']['Omega_band'],'corner_vs_K0':t,'parent_vs_K0':p,'own_null':nt,'excess_below_half':t['excess']<p['excess']/2,'median_J_difference':summ[a+'/all']['J']['median']-summ['R_6_3/all']['J']['median']};det[a]=d
 same(det,prod['paired']);d=det['IRREG_R6_3'];v='ARM_STILL_LOCKED' if d['band']['OUT'] else 'LOCK_CARRIES_EDGE' if d['corner_vs_K0']['p']>=.01 or d['excess_below_half'] else 'EDGE_SURVIVES' if d['own_null']['p']<.05 and abs(d['median_J_difference'])<=10 else 'VERDICT_UNSPECIFIED';numerical_v=v;v='FAILED_CONTROL' if not prod['state']['controls_pass'] else v;assert prod['verdict']==v
 save('PAIRED_AND_VERDICT.json',{'paired':det,'verdict':v},base);b=bootstrap(rows,base);same(b,load(P/'BOOTSTRAP.json'));assert np.array_equal(np.load(base/'plan.npy'),np.load(G/'resample_plan.npy'));assert np.allclose(np.load(base/'resamples.npy'),np.load(G/'resamples.npy'),equal_nan=True,rtol=2e-12,atol=2e-13)
 # Independently reaggregate every saved census table using scalar counts from the serialized task rows.
 cr=list(stream(G/'census_rows.jsonl'));saved=load(P/'CENSUS_TABLES.json');groups=collections.defaultdict(list);reconstructed={}
 for r in cr:
  for lang in ('all',r['language']):
   groups[r['cohort']+'/'+r['role']+'/'+lang+'/all'].append(r)
   if r['corner']:groups[r['cohort']+'/'+r['role']+'/'+lang+'/own_C5'].append(r)
 assert set(groups)==set(saved)
 for k,rr in groups.items():
  assert len(rr)==saved[k]['n'];z={'n':len(rr),'undefined':sum(r['Omega'] is None for r in rr)}
  for mode in ('raw','removed','dedup'):
   vals=[]
   for r in rr:
    q=r[mode][:11];O=sum(q[1::2]);V=sum(q[::2]);vals.append({'O':O,'V':V,'total':O+V})
   rates=[x['O']/x['total'] for x in vals if x['total']];tot=[x['total'] for x in vals];N=len(rr)
   z[mode]={'band':independent_band(vals),'median_Omega':statistics.median(rates) if rates else None,'mean_O':sum(x['O'] for x in vals)/N,'mean_V':sum(x['V'] for x in vals)/N,'ratio_of_means':sum(x['O'] for x in vals)/sum(tot) if sum(tot) else None,'mean_total':sum(tot)/N,'gap_means':[sum(r[mode][j] for r in rr)/N for j in range(11)],'total_placement':{'n':N,'lower':(1+sum(x<=132 for x in tot))/(N+1),'upper':(1+sum(x>=132 for x in tot))/(N+1)},'placement_note':'Adjusted reference placed against raw Eye only as instrument, not adjusted Eye placement; actual adjusted placement is Stage5.'}
  z['S2_J_corner_note']='Saved cross-body metrics and own C5 flags used only to stratify; within-body gap counts are recomputed. Cohorts stay separate.';same(z,saved[k]);reconstructed[k]=z
 save('CENSUS_TABLES.json',reconstructed,base)
 # A separately written table renderer must reproduce the production Markdown bytes.
 lines=[v,'','| Arm | n | Omega median | Band p | S2 | E8 | J | Joints | C5 | Q | E |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
 for arm in ORDER:
  z=summ.get(arm+'/all')
  if z:lines.append('| '+' | '.join(str(x) for x in (arm,z['n'],z['Omega']['median'],z['Omega_band']['two_sided'],z['S2']['median'],z['E8']['median'],z['J']['median'],z['joint'],z['C5'],z['Q'],z['E']))+' |')
 md='\n'.join(lines)+'\n';(base/'STAGE4.md').write_text(md);assert md==(P/'STAGE4.md').read_text()
 save('INDEPENDENT_REBUILD.json',{'status':'PASS','rows':len(rows),'census_rows':len(cr),'census_tables':len(saved),'separate_reducers':True,'all_group_fields_and_paired_tests':True,'verdict':v,'resamples':2000,'draw_plan_exact':True,'all_draws_close_tolerance':'rtol2e-12,atol2e-13; counts/flags/ranks exact','empty_directory':str(base)});clock('independent_rebuild_checkpoint')
if __name__=='__main__':run()

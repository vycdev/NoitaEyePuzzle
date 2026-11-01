print('786_REDUCE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base786 import *
from scipy.stats import beta,binom,fisher_exact
import numpy as np

def ev(k,n):return dict(k=int(k),n=n,share=k/n if n else None,exact95=[float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.] if n else None)
def desc(v):
 v=sorted(x for x in v if x is not None);n=len(v)
 if not n:return dict(n=0,median=None,exact_median95=None)
 k=int(binom.ppf(.025,n,.5));return dict(n=n,median=statistics.median(v),exact_median95=[v[k-1],v[n-k]] if k else [None,None],quantiles={str(q):float(np.quantile(v,q)) for q in [.01,.025,.05,.25,.5,.75,.95,.975,.99]},mean=sum(v)/n)
def pair(a,b,field):
 aa={r['trial']:r for r in a};bb={r['trial']:r for r in b};ts=sorted(aa.keys()&bb.keys());cs=[0]*4
 for t in ts:
  x,y=aa[t],bb[t];assert all(x[k]==y[k] for k in ['trial','index','stage','book','language']),'cross trial/book pairing'
  if y['control']:assert x['packet_hash']==y['parent_hash'] and y['id']==x['id']+'_NULL','wrong null machine'
  cs[2*bool(x[field])+bool(y[field])]+=1
 w,l=cs[2],cs[1];return dict(n=len(ts),cells_00_01_10_11=cs,wins=w,losses=l,p=float(binom.sf(w-1,w+l,.5)) if w+l else 1.,reverse_p=float(binom.sf(l-1,w+l,.5)) if w+l else 1.)
def omega(v):
 v=[r for r in v if r['O']+r['V']];n=len(v);lo=sum(11*r['O']<=5*(r['O']+r['V']) for r in v);hi=sum(11*r['O']>=5*(r['O']+r['V']) for r in v)
 return dict(n=n,lower_inclusive=lo,upper_inclusive=hi,two_sided=min(1.,2*(1+min(lo,hi))/(n+1)) if n else None)
def rank(v,k,target):
 v=[r[k] for r in v if r.get(k) is not None];n=len(v);lo=sum(x<target for x in v);eq=sum(x==target for x in v);hi=sum(x>target for x in v)
 return dict(target=target,n=n,below=lo,equal=eq,above=hi,midrank=(lo+.5*eq)/n if n else None,two_sided=min(1.,2*(1+min(lo+eq,hi+eq))/(n+1)) if n else None)
def augment(r,H=None):
 if H is not None:
  r['M']=len(merged(H));r['merged_windows']=r['M'];r['closures_m']=cycles(merged(H))
 import cipher786 as C;C.init();P=C.P759
 r.update(P.gates(r));ss=r['component_sizes'];r['largest']=max(ss,default=1);r['n5']=ss.count(5)
 r['merged_gates']=dict(merged_windows=r['M']>=12,merged_closures=r['closures_m']>=7,noncommuting=r['hits']['noncommuting'],triangle_agreements=r['hits']['triangle_agreements'])
 r['MF']=all(r['merged_gates'].values());nf={k:v for k,v in r['gates'].items() if k not in P.FLOORS};r['CMm']=r['MF'] and all(nf.values());r['CM5']=r['CM'] and r['largest']<=5;r['CMm5']=r['CMm'] and r['largest']<=5;r['RUN5']=r['largest']<=5 and r['n5']>=12;r['CM5F']=r['CM5'] and r['RUN5'];r['CMm5F']=r['CMm5'] and r['RUN5'];r['FS5']=r['RUN5'] and r['joint'] and nf['S2_band'];r['LATE4']=r['bins'][3]>=28 and r['bins'][2]<=24;r['LATE5']=45<=r['S2']<=95 and r['bins'][0]<=6 and r['bins'][1]>=8 and r['bins'][2]<=24 and r['bins'][3]>=28 and r['bins'][4]<=24;r['first_failed_merged']=next((k for k,v in {**r['merged_gates'],**nf}.items() if not v),'PASS')
 return r

def measured(q):
 import cipher786 as C
 r,H=C.score(q);augment(r,H);counts=collections.Counter(sum(q['S'],[]));r['b_all']=(83*sum(v*v for v in counts.values())-1027**2)/1027;r['label_min']=min(counts.get(k,0) for k in range(83));r['label_max']=max(counts.values());r['Vocab']=q.get('V');r['A']=len(q['key']['read']) if 'key' in q else q.get('V');r['report_only']=q['id'] in REPORT or q['id']=='H83';r['source_law']=q.get('law');r['parent_id']=q.get('parent_id');r['raw_short']=r['raw'][:11]
 return r,H

def guard(rs,stage,expected=None,admitted=None):
 if expected is not None:assert dict(collections.Counter(r['id'] for r in rs))==expected,'row counts before reduction'
 assert len({(r['trial'],r['id']) for r in rs})==len(rs)
 for r in rs:
  assert r['stage']==stage,'pooled stage';assert r['trial']>=786000000 or stage=='fixture','old rows pooled'
  if admitted is not None:assert r['trial'] in admitted,'dropped trial retained'
  assert r['role_seal']==digest([r['trial'],r['id'],stage,r['packet_hash']])
  assert not r['id'].startswith('H82'),'NOT_BUILT read as zero'
  if not r['control'] and r['id'] in BUILT:assert r['Vocab']==r['A']==41,'V differs from A'
  ss=r['component_sizes'];assert (r['R'],r['J'],r['graph_M'])==(sum(ss),len(ss),sum(ss)-len(ss));assert r['M']==r['merged_windows'],'legacy graph rank';assert r['n5']==ss.count(5),'n5 not exact five';assert r['class_histogram']=={str(k):v for k,v in collections.Counter(ss).items()}
  assert r['bins']==[sum(r['lag'][a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]];assert r['S2']==sum(r['lag'][:32]);assert r['E8']==(sum(r['lag'][:8])/r['S2'] if r['S2'] else None)
  f=augment(copy.deepcopy(r))
  for k in ['CM','MF','CMm','CM5','CM5F','CMm5','CMm5F','RUN5','FS5','LATE4','LATE5','hits','gates','merged_gates','first_failed','first_failed_merged']:assert canon(r[k])==canon(f[k]),('gate',k)
 by={(r['trial'],r['id']):r for r in rs}
 for r in rs:
  if r['control']:
   p=by[r['trial'],r['id'][:-5]];assert p['packet_hash']==r['parent_hash'] and r['parent_id']==p['id'],'null parent/machine'
   assert all(p[k]==r[k] for k in ['trial','index','stage','book','language'])
 return True

def summary(v):
 corners=[r for r in v if r['CMm5']];targets=dict(S2=66,E8=.227,R=363,J=111,M=12,largest=5,n5=18,b_all=155.447,Omega=60/132)
 scalar={k:desc([r.get(k) for r in v]) for k in ['S2','E8','R','J','M','X','largest','n5','histogram_distance','passages','extras','closures','closures_m','noncommuting','triangle_agreements','Omega','b','b_all','total','total64','label_min','label_max']}
 events={k:ev(sum(bool(r.get(k)) for r in v),len(v)) for k in ['CM','MF','CMm','CM5','CM5F','CMm5','CMm5F','RUN5','FS5','joint','LATE4','LATE5']}
 chain={};remaining=v
 for name,fn in [('largest5',lambda r:r['largest']<=5),('MF',lambda r:r['MF']),('S2',lambda r:r['gates']['S2_band']),('bin1',lambda r:r['gates']['bin1']),('bin2',lambda r:r['gates']['bin2']),('R',lambda r:r['gates']['R_band']),('J',lambda r:r['gates']['J_band'])]:
  n=len(remaining);remaining=[r for r in remaining if fn(r)];chain[name]=dict(before=n,after=len(remaining),conditional=ev(len(remaining),n))
 return dict(n=len(v),scalar=scalar,events=events,bins={f:[desc([r[f][i] for r in v]) for i in range(5)] for f in ['bins','event_bins','rank_bins']},lag_mean=[sum(r['lag'][i] for r in v)/len(v) for i in range(64)],gap_mean=[sum(r['raw'][i] for r in v)/len(v) for i in range(63)],gaps_2_12={str(i+2):dict(desc=desc([r['raw'][i] for r in v]),eye_midrank=rank([dict(x=r['raw'][i]) for r in v],'x',[5,9,26,11,12,12,11,18,11,10,7][i])) for i in range(11)},histogram={str(k):desc([r['component_sizes'].count(k) for r in v]) for k in sorted({k for r in v for k in r['component_sizes']})},n5_at={str(k):ev(sum(r['n5']>=k for r in v),len(v)) for k in [8,12,16]},old_floors={k:ev(sum(r['hits'][k] for r in v),len(v)) for k in v[0]['hits']},merged_floors={k:ev(sum(r['merged_gates'][k] for r in v),len(v)) for k in v[0]['merged_gates']},gates={k:ev(sum(r['gates'][k] for r in v),len(v)) for k in v[0]['gates']},first_failure_old=dict(collections.Counter(r['first_failed'] for r in v)),first_failure_merged=dict(collections.Counter(r['first_failed_merged'] for r in v)),chain=chain,Omega=omega(v),eye_midrank={k:rank(v,k,t) for k,t in targets.items()},within_corner=dict(n=len(corners),scalar={k:desc([r[k] for r in corners]) for k in targets},Omega=omega(corners),eye_midrank={k:rank(corners,k,t) for k,t in targets.items()},LATE4=ev(sum(r['LATE4'] for r in corners),len(corners))),corners=[{k:r.get(k) for k in ['trial','language','book','S2','E8','bins','event_bins','rank_bins','class_histogram','R','J','M','largest','n5','Omega','O','V','raw_short']} for r in corners])

def tables(rs,stage,expected=None):
 guard(rs,stage,expected);groups={};comp={}
 for a in sorted({r['id'] for r in rs}):
  for lang in ['all','en','fi']:
   v=[r for r in rs if r['id']==a and (lang=='all' or r['language']==lang)]
   if v:groups[a+'/'+lang]=summary(v)
 for a in BUILT:
  for b in [REFERENCE[a],a+'_NULL']:
   for lang in ['all','en','fi']:
    v=[r for r in rs if lang=='all' or r['language']==lang];x=[r for r in v if r['id']==a];y=[r for r in v if r['id']==b]
    if x and y:comp[a+':'+b+'/'+lang]={k:pair(x,y,k) for k in EVENTS}
 for source in ['WP','WF']:
  for a,b in [('I41_'+source,'K41_'+source)]:
   x=[r for r in rs if r['id']==a];y=[r for r in rs if r['id']==b]
   if x and y:comp[a+':'+b+'/all']={k:pair(x,y,k) for k in EVENTS}
 common={}
 for a in BUILT:
  x={r['trial']:r for r in rs if r['id']==a};y={r['trial']:r for r in rs if r['id']==a+'_NULL'}
  common[a]={}
  for p,q in itertools.product([False,True],repeat=2):
   tt=[t for t in x.keys()&y.keys() if x[t]['gates']['S2_band']==p and y[t]['gates']['S2_band']==q];common[a][str(int(p))+str(int(q))]=dict(n=len(tt),CMm5=pair([x[t] for t in tt],[y[t] for t in tt],'CMm5'))
 return dict(stage=stage,row_counts=dict(collections.Counter(r['id'] for r in rs)),groups=groups,comparisons=comp,original_null_common_S2_band=common)

def primitive(z):
 out={}
 for a in BUILT:
  if a+'/all' not in z['groups']:continue
  g=z['groups'][a+'/all'];c=g['within_corner'];p=z['comparisons'].get(a+':'+REFERENCE[a]+'/all',{}).get('CMm5');n=z['comparisons'].get(a+':'+a+'_NULL/all',{}).get('CMm5');ncor=c['n']
  def inside(k,t):v=c['scalar'][k]['quantiles'] if ncor else {};return bool(v and v['0.025']<=t<=v['0.975'])
  shape=dict(LATE4=ncor>0 and c['LATE4']['share']>=.25,J=inside('J',111),M=inside('M',12),E8=ncor>0 and c['scalar']['E8']['median'] is not None and abs(c['scalar']['E8']['median']-.227)<=.10,Omega=g['Omega']['two_sided'] is not None and g['Omega']['two_sided']>.02,corner_Omega=ncor<16 or(c['Omega']['two_sided'] is not None and c['Omega']['two_sided']>.02))
  out[a]=dict(n=g['n'],reference_p=p['p'] if p else None,null_p=n['p'] if n else None,shape=shape,corners=ncor)
 return dict(stage=z['stage'],cells=out)

def finalize(p,folder=D):
 s=state(folder);rep=s['repairs']
 if not s['controls_done'] or s['failed_control'] or rep['logic']>2 or rep['no_value']>4 or rep['format']>3:return 'FAILED_CONTROL'
 if not s['complete'] or any(v>.01 for v in s.get('no_value_rates',{}).values()):return 'INCOMPLETE'
 if not s['instrument']:return 'INSTRUMENT_WEAK'
 if all(v in ['NOT_BUILT','KILLED'] for v in s['machines'].values()):return 'NO_WORD_MACHINE'
 if not s['powered']:return 'UNPOWERED'
 cs=[c for a,c in p['cells'].items() if a in PRIMARY and s['machines'].get(a.split('_')[0])=='BUILT']
 above=lambda c:c['reference_p'] is not None and c['reference_p']<.002
 both=lambda c:above(c) and c['null_p'] is not None and c['null_p']<.002
 if any(both(c) and all(c['shape'].values()) for c in cs):return 'WORD_CANDIDATE'
 if any(both(c) for c in cs):return 'WORD_PARTIAL'
 if any(above(c) and c['null_p'] is not None and c['null_p']>=.002 for c in cs):return 'NULL_REACHES'
 if not any(above(c) for c in cs):return 'WORD_NONE'
 return 'WORD_MIXED'

def renderer(z,label):
 p=primitive(z);assert label in read(D/'PROTOCOL.json')['labels'];lines=['Verdict: '+label,'','|Cell|n|S2|raw bins|E8|Omega|J|M|largest|LATE5|CMm [exact95]|CMm5 [exact95]|','|---|---:|---|---|---|---|---|---|---|---|---|---|']
 for a in BUILT+REFS+REPORT:
  if a+'/all' not in z['groups']:continue
  g=z['groups'][a+'/all'];s=g['scalar'];e=g['events'];lines.append('|'+a+'|'+str(g['n'])+'|'+'|'.join([str(s['S2']['median']),','.join(str(b['median']) for b in g['bins']['bins']),str(s['E8']['median']),str(s['Omega']['median']),str(s['J']['median']),str(s['M']['median']),str(s['largest']['median']),str(e['LATE5']['k']),str(e['CMm']['k'])+' '+str(e['CMm']['exact95']),str(e['CMm5']['k'])+' '+str(e['CMm5']['exact95'])])+'|')
 return '\n'.join(lines)+'\n'

def export_tables(z,name,folder=D):
 # Exact disjoint JSON partitions keep each committed receipt below1MiB.
 parts=[]
 for k,g in sorted(z['groups'].items()):
  file=name+'_'+k.replace('/','_')+'.json';save(file,g,folder);assert (folder/file).stat().st_size<1048576;parts.append(dict(group=k,file=file,sha256=sha(folder/file)))
 core={k:v for k,v in z.items() if k!='groups'};save(name+'_CORE.json',core,folder);save(name+'.json',dict(kind='word786_tables',core=name+'_CORE.json',parts=parts,row_counts=z['row_counts']),folder)
 return dict(parts=len(parts),rows=sum(z['row_counts'].values()))
def load_tables(name,folder=D):
 index=read(folder/(name+'.json'))
 if index.get('kind')!='word786_tables':return index
 z=read(folder/index['core']);z['groups']={}
 for p in index['parts']:assert sha(folder/p['file'])==p['sha256'];z['groups'][p['group']]=read(folder/p['file'])
 return z

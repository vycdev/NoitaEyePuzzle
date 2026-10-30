"""Task-owned clock, exact gap/opening counters, reducers and production finalizer."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import pathlib,json,datetime,time,hashlib,collections,statistics,math
from fractions import Fraction
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1];G=P/'generated'
START=datetime.datetime.fromisoformat('2026-10-30T14:36:41+00:00')
GAPS=tuple(range(2,65));SHORT=tuple(range(2,13));EYE=[5,9,26,11,12,12,11,18,11,10,7]
ORDER=('K0','R_6_3','IRREG_R6_3','K0_NULL','R_6_3_NULL','IRREG_R6_3_NULL')
FLOORS={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
WEIGHTS={'NO_LEGAL_ARM':{'Context':-2,'Letter-dependent':2},'ARM_STILL_LOCKED':{'Context':-2,'Letter-dependent':2},'LOCK_CARRIES_EDGE':{'Context':-4,'Letter-dependent':3,'Unknown':1},'EDGE_SHRINKS':{'Context':-2,'Letter-dependent':2},'EDGE_SURVIVES':{'Context':1,'Heavy':-1}}
def save(name,x,base=P):
 p=base/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p):
 p=pathlib.Path(p);x=json.loads(p.read_text())
 if isinstance(x,dict) and x.get('_kind')=='cohort_table_index':
  out={}
  for name in x['_parts']:
   part=json.loads((p.parent/name).read_text());assert not(set(out)&set(part));out.update(part)
  assert len(out)==x['tables'];return out
 return x
def stream(p):
 with pathlib.Path(p).open() as f:
  for l in f:
   if l.strip():yield json.loads(l)
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def pin(p):p=pathlib.Path(p);return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def save_partitioned(name,tables,base=P):
 prefix=name.removesuffix('_TABLES.json') if name.endswith('_TABLES.json') else name.removesuffix('.json');parts=[]
 for cohort in sorted({k.split('/')[0] for k in tables}):
  obj={k:v for k,v in tables.items() if k.split('/')[0]==cohort};groups=[(cohort,obj)]
  if len(json.dumps(obj,separators=(',',':')))>950000:
   groups=[(cohort+'_'+lang,{k:v for k,v in obj.items() if k.split('/')[2]==lang}) for lang in sorted({k.split('/')[2] for k in obj})]
  for tag,obj in groups:
   fn=prefix+'_'+tag+'.json';(base/fn).write_text(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n');assert (base/fn).stat().st_size<1048576;parts.append(fn)
 save(name,{'_kind':'cohort_table_index','_parts':parts,'tables':len(tables),'note':'Disjoint cohort tables, numerical fields unchanged.'},base)

def clock(stage,delivery=False):
 now=datetime.datetime.now(datetime.timezone.utc);e=(now-START).total_seconds();r={'stage':stage,'utc':now.isoformat(),'awake_seconds':e,'remaining_seconds':14400-e}
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
 print(json.dumps(r),flush=True)
 if e>14400-(0 if delivery else 1500):raise TimeoutError('time reserve')
 return 14400-e-(0 if delivery else 1500)
def literal(S,gaps=GAPS):return [sum(s[i]==s[i+g] for s in S for i in range(max(0,len(s)-g))) for g in gaps]
def positions(S,gaps=GAPS):
 ix={g:i for i,g in enumerate(gaps)};out=[0]*len(gaps);top=max(gaps)
 for s in S:
  ps=collections.defaultdict(list)
  for i,x in enumerate(s):ps[x].append(i)
  for pp in ps.values():
   for j,a in enumerate(pp):
    for b in pp[j+1:]:
     d=b-a
     if d>top:break
     if d in ix:out[ix[d]]+=1
 return out
def opening(S,gaps=GAPS):
 ids={};nodes=[];mult=collections.Counter()
 for s in S:
  parent=0;ns=[]
  for x in s:
   k=(parent,x)
   if k not in ids:ids[k]=len(ids)+1
   parent=ids[k];ns.append(parent);mult[parent]+=1
  nodes.append(ns)
 removed=[];dedup=[];ro=[];do=[];within=[]
 for g in gaps:
  rem=0;r_opp=0;eq=set();allp=set();w=0
  for s,ns in zip(S,nodes):
   for i in range(max(0,len(s)-g)):
    hit=s[i]==s[i+g];shared=mult[ns[i+g]]>1
    if shared:w+=hit
    else:rem+=hit;r_opp+=1
    pair=(ns[i],ns[i+g]);allp.add(pair)
    if hit:eq.add(pair)
  removed.append(rem);dedup.append(len(eq));ro.append(r_opp);do.append(len(allp));within.append(w)
 return {'removed':removed,'dedup':dedup,'removed_opp':ro,'dedup_opp':do,'within_opening':within}
def ov(counts,gaps=SHORT):
 O=sum(v for g,v in zip(gaps,counts) if g%2);V=sum(v for g,v in zip(gaps,counts) if not g%2)
 return {'O':O,'V':V,'total':O+V,'Omega':O/(O+V) if O+V else None}
def cmpov(a,b):return (a[0]*(b[0]+b[1])>b[0]*(a[0]+a[1]))-(a[0]*(b[0]+b[1])<b[0]*(a[0]+a[1]))
def band(v,target=(60,72)):
 defined=[x for x in v if x[0]+x[1]];n=len(defined);low=sum(cmpov(x,target)<=0 for x in defined);high=sum(cmpov(x,target)>=0 for x in defined)
 p=min(1.,2*(1+min(low,high))/(n+1));return {'n':n,'undefined':len(v)-n,'lower_inclusive':low,'upper_inclusive':high,'two_sided':p,'OUT':n>=1024 and p<=.002,'rule':'2*min(inclusive lower, inclusive upper), add one / (n+1), capped at 1; integer cross-products'}
def scalar_rank(v,t):return {'n':len(v),'lower':(1+sum(x<=t for x in v))/(len(v)+1),'upper':(1+sum(x>=t for x in v))/(len(v)+1)}
def derive(r):
 r=r.copy();lag=r['lag'];opp=r['opportunities'];r['S2']=sum(lag[:32]);r['E8']=sum(lag[:8])/r['S2'] if r['S2'] else None
 r['occupancy']=[sum(lag[a:b])/sum(opp[a:b]) if sum(opp[a:b]) else None for a,b in ((0,4),(4,8),(8,16),(16,32),(32,64))]
 r['joint']=all(r[f]>=v and not(f=='closures' and r['closure_status']=='UNKNOWN') and not(f=='triangle_agreements' and r['triangle_failures']) for f,v in FLOORS.items())
 r['C5']=r['joint'] and r['doubles']==0 and 45<=r['S2']<=95 and r['occupancy'][0] is not None and r['occupancy'][0]<=6/144 and r['occupancy'][1]>=8/144
 sizes=r['component_sizes'];r['R']=sum(sizes);r['J']=len(sizes);r['M']=r['R']-r['J'];r['Q']=r['R']>=363 and r['J']>=111 and r['M']>=252;r['E']=r['C5'] and r['Q']
 r.update(ov(r['raw'][:11]));return r
def exact_p(plus,minus):
 from scipy.stats import binom
 return float(binom.sf(plus-1,plus+minus,.5)) if plus+minus else 1.
def paired(a,b,field='C5'):
 aa={r['trial']:r for r in a};bb={r['trial']:r for r in b};ts=sorted(aa.keys()&bb.keys());ct=[0]*4
 for t in ts:ct[2*bool(aa[t][field])+bool(bb[t][field])]+=1
 return {'n':len(ts),'counts_00_01_10_11':ct,'p':exact_p(ct[2],ct[1]),'excess':(ct[2]-ct[1])/len(ts) if ts else None}
def summarize_rows(rows):
 out={}
 for arm in ORDER:
  for lang in ('all','en','fi'):
   rr=[r for r in rows if r['id']==arm and (lang=='all' or r['language']==lang)]
   if not rr:continue
   d={'n':len(rr),'Omega_band':band([(r['O'],r['V']) for r in rr]),'mean_O':statistics.mean(r['O'] for r in rr),'mean_V':statistics.mean(r['V'] for r in rr),'ratio_of_means':sum(r['O'] for r in rr)/sum(r['total'] for r in rr) if sum(r['total'] for r in rr) else None}
   for f in ('Omega','total','S2','E8','J'):
    a=sorted(r[f] for r in rr if r[f] is not None);d[f]={'median':statistics.median(a) if a else None,'q025':a[max(0,math.ceil(.025*len(a))-1)] if a else None,'q975':a[max(0,math.ceil(.975*len(a))-1)] if a else None,'undefined':len(rr)-len(a)}
   for f in ('joint','C5','Q','E'):d[f]=sum(r[f] for r in rr)
   out[arm+'/'+lang]=d
 return out
def finalize(rows,state):
 # Production, fixtures and power all call this reducer and decision in this order.
 rr=[derive(r) for r in rows];by={a:[r for r in rr if r['id']==a] for a in ORDER};s=summarize_rows(rr)
 for a,v in by.items():assert len({r['trial'] for r in v})==len(v),a
 parent=s.get('R_6_3/all',{}).get('Omega_band',{'OUT':False});arms=[a for a in ORDER if a not in ('K0','R_6_3') and not a.endswith('_NULL') and by[a]]
 details={}
 for a in arms:
  test=paired(by[a],by['K0']);pt=paired(by['R_6_3'],by['K0']);nt=paired(by[a],by[a+'_NULL']);jm=s[a+'/all']['J']['median'];jp=s['R_6_3/all']['J']['median']
  details[a]={'band':s[a+'/all']['Omega_band'],'corner_vs_K0':test,'parent_vs_K0':pt,'own_null':nt,'excess_below_half':test['excess']<pt['excess']/2,'median_J_difference':jm-jp}
 if not state['controls_pass']:v='FAILED_CONTROL'
 elif not state['pilot_separates']:v='OBSERVATION_FAILS'
 elif not parent['OUT']:v='PARENT_INSIDE'
 elif not state['powered']:v='UNPOWERED'
 elif state.get('no_arm_proof'):v='NO_LEGAL_ARM'
 elif not arms:raise ValueError('constructor failure without proof')
 elif all(details[a]['band']['OUT'] for a in arms):v='ARM_STILL_LOCKED'
 elif any(not d['band']['OUT'] and (d['corner_vs_K0']['p']>=.01 or d['excess_below_half']) for d in details.values()):v='LOCK_CARRIES_EDGE'
 elif any(not d['band']['OUT'] and d['corner_vs_K0']['p']<.01 and d['excess_below_half'] for d in details.values()):v='EDGE_SHRINKS'
 elif any(not d['band']['OUT'] and d['corner_vs_K0']['p']<.01 and not d['excess_below_half'] and d['own_null']['p']<.05 and abs(d['median_J_difference'])<=10 for d in details.values()):v='EDGE_SURVIVES'
 else:v='VERDICT_UNSPECIFIED'
 return {'verdict':v,'weights':WEIGHTS.get(v,{}),'state':state,'groups':s,'paired':details,'row_order':list(ORDER),'specification_note':'EDGE_SHRINKS is shadowed by LOCK_CARRIES_EDGE under literal first-match order; residual unlisted conditions give VERDICT_UNSPECIFIED and no weights.'}
def markdown(r):
 lines=[r['verdict'],'','| Arm | n | Omega median | Band p | S2 | E8 | J | Joints | C5 | Q | E |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
 for a in ORDER:
  s=r['groups'].get(a+'/all')
  if s:lines.append('| '+' | '.join(map(str,[a,s['n'],s['Omega']['median'],s['Omega_band']['two_sided'],s['S2']['median'],s['E8']['median'],s['J']['median'],s['joint'],s['C5'],s['Q'],s['E']]))+' |')
 return '\n'.join(lines)+'\n'
def write_final(rows,state,name='STAGE4',base=P):
 out=finalize(rows,state);save(name+'.json',out,base);(base/(name+'.md')).write_text(markdown(out));return out

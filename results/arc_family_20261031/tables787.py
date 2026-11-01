print('787_TABLES_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter787 import *
from decision787 import *
import decimal
PAIRS=[('Q4',b)for b in ['I_SB3L','K0_F1L','K0_FSL','R63_SB3L','Q4_WIDE','I_ARC','Q4_NULL']]+[('I_ARC',b)for b in ['I_SB3L','Q4_WIDE','K0_F1L','K0_FSL','I_ARC_NULL']]+[('Q4_WIDE',b)for b in ['K0_F1L','Q4_WIDE_NULL']]+[('Q4_WIDE','Q4')]
def readrows(stage):return [json.loads(l)for slot in [0,1]for l in(G/stage/f'part{slot}'/'rows.jsonl').open()]
def expected(stage):
 if stage=='rehearsal':n=8;nn=8
 elif stage=='pilot':n=256;nn=64
 elif stage=='report':return {'Q4_D0':read(D/'MAIN_ALLOCATION.json')['reportn']}
 else:
  z=read(D/'MAIN_ALLOCATION.json');n=z['n'];nn=z['nulln']
 out={a:n for a in PRIMARY+(['K0_W1','R63_W2']if stage=='pilot'else[])+REPORT*int(stage=='rehearsal')};out.update({a+'_NULL':nn for a in NULL_PARENTS})
 if stage=='main':out['R63_SB3L']=read(D/'MAIN_ALLOCATION.json')['r63n']
 return out
def exact_tail(w,l):
 d=w+l
 if not d:return '1'
 num=sum(math.comb(d,k)for k in range(w,d+1))
 with decimal.localcontext()as c:c.prec=35;return str(decimal.Decimal(num)/(decimal.Decimal(2)**d))
def build(stage,writeout=True):
 rs=readrows(stage);ex=expected(stage);validate(rs,ex,stage,read(D/'PLAN_EXPECTATIONS.json'),balanced=not(stage=='main'and ex['R63_SB3L']!=ex['Q4']))
 z=dict(stage=stage,input_counts=ex,groups={},comparisons={},common_block_band={},primitives=primitive(rs))
 for a in sorted(ex):
  for lang in ['all','en','fi']:
   rr=[r for r in rs if r['id']==a and(lang=='all'or r['language']==lang)]
   if not rr:continue
   g=RED.summary(rr);mat=np.asarray([r['gap_counts']for r in rr]);mean=mat.mean(axis=0);chi=((mat-mean)**2/np.maximum(mean,.5)).sum(axis=1);eye=np.asarray([5,9,26,11,12,12,11,18,11,10,7]);ec=float(((eye-mean)**2/np.maximum(mean,.5)).sum())
   # Four-receipt input boundary: the inherited110.904 is a historical code
   # benchmark, not a new permitted Eye target. Preserve the frozen descriptive
   # benchmark counts but do not present them as an authenticated Eye placement.
   g['flat_b_scope']=dict(Eye_target_status='NOT_AVAILABLE_INPUT_ALLOWLIST',reason='Four allowed receipts have no masked symbol-frequency flatness target; no raw Eye read is permitted.',synthetic_b='83-bin Pearson chi-square after ordered opening cuts',historical_benchmark=110.904,benchmark_not_Eye_evidence=True)
   g['B15_historical_benchmark']=g.pop('B15');g['Eye_midrank_historical_benchmark_b']=g['Eye_midrank'].pop('b',None)
   g['within_CMm5_historical_benchmark_b']=g['within_CMm5'].pop('b',None)
   g['GAPCHI']=dict(Eye_value=ec,one_sided_upper=float(np.mean(chi>=ec)),midrank=mid(list(chi),ec),mean_gap_counts=mean.tolist(),distribution=T.desc(list(map(float,chi))))
   g['gap_eye_midrank']=[mid(list(mat[:,j]),int(eye[j]))for j in range(11)]
   cc=[r for r in rr if r['CMm5']];g['CMm5_corner_full']=[{k:r[k]for k in ['trial','language','bins','S2','E8','J','M','R','largest','n5','gap_counts','Omega','class_histogram','LATE4','LATE5','passages','closures','closures_m']}for r in cc]
   g['corner_gap_eye_midrank']=[mid([r['gap_counts'][j]for r in cc],int(eye[j]))for j in range(11)]
   g['corner_Omega_two_sided']=place([r['Omega']for r in cc],60/132)if cc else None
   rem=rr;chain={}
   for k,fn in [('largest<=5_and_MF',lambda r:r['largest']<=5 and r['MF']),('S2',lambda r:r['gates']['S2_band']),('bin1',lambda r:r['gates']['bin1']),('bin2',lambda r:r['gates']['bin2']),('R',lambda r:r['gates']['R_band']),('J',lambda r:r['gates']['J_band'])]:
    n=len(rem);rem=[r for r in rem if fn(r)];chain[k]=dict(before=n,after=len(rem),exact95=interval(len(rem),n))
   g['chain_largest_MF']=chain;z['groups'][a+'/'+lang]=g
 for a,b in PAIRS:
  if a not in ex or b not in ex:continue
  for lang in ['all','en','fi']:
   zz={}
   for ep in EPS:
    p=paired(rs,a,b,ep,lang);p['p_exact_decimal']=exact_tail(p['wins'],p['losses']);zz[ep]=p
   z['comparisons'][a+':'+b+'/'+lang]=zz
 for a in NULL_PARENTS:
  if a not in ex or a+'_NULL'not in ex:continue
  aa={r['trial']:r for r in rs if r['id']==a};bb={r['trial']:r for r in rs if r['id']==a+'_NULL'};o={}
  for x in [False,True]:
   for y in [False,True]:
    sub=[r for t in aa.keys()&bb.keys()if aa[t]['gates']['S2_band']==x and bb[t]['gates']['S2_band']==y for r in [aa[t],bb[t]]];o[str(int(x))+str(int(y))]=dict(n=len(sub)//2,CMm5=paired(sub,a,a+'_NULL','CMm5'))
  z['common_block_band'][a]=o
 if writeout:
  p=G/'tables'/(stage+'_tables.json');write(p,z);write(D/(stage.upper()+'_TABLES.json'),dict(path=str(p.relative_to(ROOT)),sha256=filehash(p),bytes=p.stat().st_size,input_counts=ex))
  compact=dict(input_counts=ex,groups={a:dict(n=g['n'],medians={f:g['scalar'][f]['median']for f in ['S2','E8','Omega','R','J','M','largest','b']},raw_bins=[s['median']for s in g['raw_bins']],events={f:g['events'][f]for f in ['CMm','CMm5','CM5F','LATE4','LATE5']},Omega_place=g['Omega_two_sided_placement'],GAPCHI_upper=g['GAPCHI']['one_sided_upper'])for a,g in z['groups'].items()if a.endswith('/all')},primitives=z['primitives'])
  write(D/(stage.upper()+'_COMPACT_TABLES.json'),compact);write(D/(stage.upper()+'_PAIRED.json'),z['comparisons'])
 return z
def finishpilot():
 checkpoint('pilot_reduce_before');rr=readrows('pilot');z=build('pilot');inst={}
 for name,a,b,e in [('K0_RUN5','K0_W1','R63_W2','RUN5'),('R63_bin1','R63_W2','K0_W1','bin1')]:
  r=rr if e!='bin1'else[dict(r,bin1=r['gates']['bin1'])for r in rr];inst[name]=paired(r,a,b,e)
 inst['passed']=all(inst[k]['p']<.01 for k in ['K0_RUN5','R63_bin1']);write(D/'INSTRUMENT.json',inst)
 s=state();s.update(instrument=inst['passed'],cohort_started=True);seal(s)
 tim=[read(D/f'PILOT_COUNTS_PART{i}.json')for i in [0,1]];speed=len(rr)/max(x['seconds']for x in tim);remaining=12900-elapsed();n=4096;nn=1024;rn=4096;reportn=1024;shrinks=[]
 def blocks():return 6*n+rn+3*nn+reportn
 # Preserve at least twenty minutes for independent validation in addition to
 # the delivery reserve already subtracted from remaining.
 if blocks()/speed>remaining-1200:reportn=0;shrinks.append('Q4_D0 NOT_RUN')
 if blocks()/speed>remaining-1200:rn=2048;shrinks.append('R63_SB3L 2048')
 if blocks()/speed>remaining-1200:n=3072;nn=768;rn=min(rn,n);shrinks.append('all primaries3072, nulls proportional')
 write(D/'MAIN_ALLOCATION.json',dict(n=n,nulln=nn,r63n=rn,reportn=reportn,shrinks=shrinks,blocks=blocks(),pilot_blocks=len(rr),two_worker_blocks_per_s=speed,forecast_seconds=blocks()/speed,remaining_before_delivery=remaining,unspent_stage_minutes_transferred=True))
 # The unified summary/export adapter was completed after pilot start. Prove
 # its exact verdict inputs are identical on every already-drawn row.
 assert z['primitives']==primitive(rr);before=decisions(primitive(rr),s);render=renderer(z['primitives'],before);assert json.loads(render)['labels']==finalizer(rr,expected('pilot'),'pilot',read(D/'PLAN_EXPECTATIONS.json'))
 write(D/'TABLE_ADAPTER_BOOKKEEPING.json',dict(event='BOOKKEEPING_SLIP',late_control='unified full descriptive table/export adapter',measurements_changed=0,proof_rows=len(rr),primitive_hash=digest(primitive(rr)),labels_identical=True,qualification='Late table adapter control; source/key/encoder/detector/reducer/row/finalizer/renderer/validation adapter were rehearsed before pilot. No failed value or changed decision.'))
 checkpoint('stage3_complete',instrument=inst['passed'],speed=speed,allocation=read(D/'MAIN_ALLOCATION.json'))
def finishmain():
 checkpoint('main_reduce_before');z=build('main');rr=readrows('main');tim=[read(D/f'MAIN_COUNTS_PART{i}.json')for i in [0,1]];drops=sum(len(t['drops'])for t in tim);attempted=sum(t['attempted']for t in tim)
 s=state();s.update(complete=all(z['input_counts'].get(a,0)>=3072 for a in PRIMARY if a!='R63_SB3L')and z['input_counts'].get('R63_SB3L',0)>=2048,source_failure_fraction=drops/attempted,no_value_fraction=0);seal(s)
 labels=finalizer(rr,expected('main'),'main',read(D/'PLAN_EXPECTATIONS.json'),balanced=expected('main')['R63_SB3L']==expected('main')['Q4'])
 langs={lang:decisions(primitive([r for r in rr if r['language']==lang]),s)for lang in ['en','fi']}
 write(D/'FINAL_LABEL.json',dict(pooled=labels,language=langs,primitives=z['primitives'],Q4_WIDE_LATE5_vs_Q4=z['comparisons']['Q4_WIDE:Q4/all']['LATE5'],score_changes='lead review only; none applied'))
 proj=read(D/'PROJECTIONS_FROZEN.json')['predictions'];out={}
 for a,p in proj.items():
  g=z['groups'][a+'/all'];means=g['GAPCHI']['mean_gap_counts'];actual=dict(gap_means=means,Omega=g['scalar']['Omega']['mean'],bins=[s['median']for s in g['raw_bins']],LATE5=g['events']['LATE5']['rate'],CMm5=g['events']['CMm5']['rate'])
  out[a]=dict(predicted=p,observed=actual,gap_RMSE=float(np.sqrt(np.mean((np.asarray(means)-np.asarray(p['gap_means']))**2))))
 write(D/'PROJECTION_SCORE.json',out);checkpoint('stage4_main_complete',labels=labels,dropped_trials=drops)
if __name__=='__main__':
 if sys.argv[1]=='pilot':finishpilot()
 elif sys.argv[1]=='main':finishmain()
 else:build(sys.argv[1])

print('788_TABLES_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter788 import *
from decision788 import *
from functools import lru_cache
import decimal
PAIRS=[('I_ARC',b)for b in ['I_ARC_RB','I_SCAT','I_SB3L','K0_F1L','K0_FSL','K0A_F1L','K0A_FSL']]+[('I_ARC_RB',b)for b in ['I_SB3L','K0_F1L','K0_FSL','I_ARC_RB_NULL']]+[('I_SCAT',b)for b in ['I_SB3L','I_SCAT_NULL']]+[(a,b)for a in ['K0A_F1L','K0A_FSL']for b in [a.replace('K0A','K0'),a+'_NULL']]+[('I_ARC_LF','I_LF'),('I_ARC_LP','I_LP')]
def readrows(stage):return[json.loads(l)for slot in [0,1]for l in(G/stage/f'part{slot}'/'rows.jsonl').open()]
def expected(stage):
 built=read(D/'BUILD_STATUS.json')['built']
 if stage=='rehearsal':n=8;nn=8
 elif stage=='pilot':n=256;nn=64
 elif stage=='report':return {a:read(D/'MAIN_ALLOCATION.json')['report_counts'][a]for a in REPORT if read(D/'MAIN_ALLOCATION.json')['report_counts'].get(a,0)>0 and built[a]}
 else:z=read(D/'MAIN_ALLOCATION.json');n=z['n'];nn=z['nulln']
 out={a:n for a in PRIMARY if built[a]};out.update({a+'_NULL':nn for a in NULL_PARENTS if built[a]})
 if stage=='pilot':out.update(K0_W1=n,R63_W2=n)
 if stage=='rehearsal':out.update({a:n for a in REPORT if built[a]})
 return out
@lru_cache(None)
def exact_tail(w,l):
 d=w+l
 if not d:return '1'
 term=math.comb(d,w);num=term
 for k in range(w,d):term=term*(d-k)//(k+1);num+=term
 with decimal.localcontext()as c:c.prec=40;return str(decimal.Decimal(num)/(decimal.Decimal(2)**d))
def build(stage,writeout=True):
 rs=readrows(stage);ex=expected(stage);validate(rs,ex,stage,read(D/'PLAN_EXPECTATIONS.json'));z=dict(stage=stage,input_counts=ex,groups={},comparisons={},common_block_band={},primitives=primitive(rs),cell_status={a:'BUILT'if read(D/'BUILD_STATUS.json')['built'].get(a,True)else'NOT_BUILT'for a in PRIMARY+REPORT})
 for a in ex:
  for lang in ['all','en','fi']:
   rr=[r for r in rs if r['id']==a and(lang=='all'or r['language']==lang)]
   if not rr:continue
   g=RED.summary(rr);mat=np.asarray([r['gap_counts']for r in rr]);mean=mat.mean(axis=0);chi=((mat-mean)**2/np.maximum(mean,.5)).sum(axis=1);eye=np.asarray([5,9,26,11,12,12,11,18,11,10,7]);ec=float(((eye-mean)**2/np.maximum(mean,.5)).sum())
   g['b_Eye_two_sided']=place([r['b']for r in rr],110.904);g['b_scope']='Owner explicitly authorizes published110.904 as the Eye scalar; no raw Eye read.'
   g['GAPCHI']=dict(Eye_value=ec,one_sided_upper=float(np.mean(chi>=ec)),midrank=mid(list(chi),ec),mean_gap_counts=mean.tolist(),distribution=T.desc(list(map(float,chi))),weight=0)
   g['gap_eye_midrank']=[mid(list(mat[:,j]),int(eye[j]))for j in range(11)]
   cc=[r for r in rr if r['CMm5']];g['CMm5_corner_full']=[{k:r[k]for k in ['trial','language','bins','event_bins','rank_bins','S2','E8','J','M','R','largest','n5','gap_counts','Omega','b','class_histogram','LATE4','LATE5','passages','closures','closures_m']}for r in cc]
   floor_targets=dict(passages=18,extras=13,closures=69,closures_m=7,noncommuting=119,triangle_agreements=25,triangle_failures=0)
   g['floor_Eye_midrank']={k:mid([r[k]for r in rr],v)for k,v in floor_targets.items()};g['corner_floor_Eye_midrank']={k:mid([r[k]for r in cc],v)for k,v in floor_targets.items()}
   g['corner_gap_eye_midrank']=[mid([r['gap_counts'][j]for r in cc],int(eye[j]))for j in range(11)];g['corner_Omega_two_sided']=place([r['Omega']for r in cc],60/132)if cc else None;g['corner_b_two_sided']=place([r['b']for r in cc],110.904)if cc else None
   rem=rr;chain={}
   for k,fn in [('largest<=5_and_MF',lambda r:r['largest']<=5 and r['MF']),('S2',lambda r:r['gates']['S2_band']),('bin1',lambda r:r['gates']['bin1']),('bin2',lambda r:r['gates']['bin2']),('R',lambda r:r['gates']['R_band']),('J',lambda r:r['gates']['J_band'])]:
    n=len(rem);rem=[r for r in rem if fn(r)];chain[k]=dict(before=n,after=len(rem),exact95=interval(len(rem),n))
   g['chain_largest_MF']=chain;rem=cc;ladder={}
   for name,fn in [('LATE5',lambda r:r['LATE5']),('Omega_within_.12',lambda r:abs(r['Omega']-60/132)<=.12),('passages>=18',lambda r:r['passages']>=18),('closures>=69',lambda r:r['closures']>=69),('gap2<=9',lambda r:r['gap_counts'][0]<=9)]:
    n=len(rem);rem=[r for r in rem if fn(r)];ladder[name]=dict(before=n,after=len(rem),exact95=interval(len(rem),n),weight=0)
   g['ladder']=ladder;z['groups'][a+'/'+lang]=g
 for a,b in PAIRS:
  if a not in ex or b not in ex:z['comparisons'][a+':'+b]=dict(status='NOT_BUILT'if not read(D/'BUILD_STATUS.json')['built'].get(a.removesuffix('_NULL'),True)or not read(D/'BUILD_STATUS.json')['built'].get(b.removesuffix('_NULL'),True)else'NOT_RUN');continue
  for lang in ['all','en','fi']:
   zz={}
   for ep in EPS:
    p=paired(rs,a,b,ep,lang);p['p_exact_decimal']=exact_tail(p['wins'],p['losses']);p['p_reverse_exact_decimal']=exact_tail(p['losses'],p['wins']);p['floating_underflow']=p['p']==0 and p['p_exact_decimal']!='0';zz[ep]=p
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
  compact=dict(input_counts=ex,status=z['cell_status'],groups={a:dict(n=g['n'],medians={f:g['scalar'][f]['median']for f in ['S2','E8','Omega','R','J','M','largest','b']},raw_bins=[s['median']for s in g['raw_bins']],events={f:g['events'][f]for f in ['CMm','CMm5','CM5F','LATE4','LATE5']},Omega_place=g['Omega_two_sided_placement'],b_place=g['b_Eye_two_sided'],corner_Omega_place=g['corner_Omega_two_sided'],GAPCHI_upper=g['GAPCHI']['one_sided_upper'])for a,g in z['groups'].items()if a.endswith('/all')})
  write(D/(stage.upper()+'_COMPACT_TABLES.json'),compact);write(D/(stage.upper()+'_PAIRED.json'),z['comparisons'])
 return z
if __name__=='__main__':build(sys.argv[1])

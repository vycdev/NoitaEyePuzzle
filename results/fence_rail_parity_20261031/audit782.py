print('782_AUDIT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base782 import *
import reduce782 as V,cohort782 as H
import pre779 as P

def bucket(d):return str(d)if d<=8 else'9-12'if d<=12 else'13-16'if d<=16 else'17-24'if d<=24 else'25+'
def prediction(pt,rates):
 bins=[0.]*5;ties=[0]*5
 for i,j,f in S.TREE:
  d=0
  for t in range(f,min(L[i],L[j])):
   lag=t-f
   if 1<=lag<=64:
    b=0 if lag<=4 else 1 if lag<=8 else 2 if lag<=16 else 3 if lag<=32 else 4;e=pt[i][t]==pt[j][t];v=rates['tied'if e else'unequal'].get(bucket(d));p=v['rate']if v and v['rate']is not None else 1/83;bins[b]+=p;ties[b]+=e
   d+=pt[i][t]!=pt[j][t]
 return dict(bins=bins,S2=sum(bins[:4]),ties=ties)

def run():
 clock('stage2_before');native();arith={};built={};sourceaudit={};projections={};kernel=read(ROOT/'results/tie_kernel_source_20261031/KERNEL_TABLES.json')['groups']['763/K0/ALL']['pooled']
 for a in PRIMARY+REPORT:
  p=plan782(a);ids,groups=OLD779.separate_ids(a);assert len(groups)==len(p['groups'])and all(len({p['ids'][x]for x in g})==1 for g in groups)
  arith[a]={}
  for settle in [0,3]:
   wins=P.forced_windows(p['ids'],settle);arith[a][str(settle)]=dict(**P.graph_windows(wins),forced_windows=wins,largest_source_class=max(map(len,p['groups'])),source_histogram=p['class_histogram'],tie_bins=F.bins_from_ids(p['ids']),within_body_equalities=P.within(p['ids']),same_letter_runs=P.runs(p['ids']),edges_removed=p['loss'],fenced=p.get('fenced',[]),wanted=p['wanted'],realized=p['realized'])
  settle=3 if a in PRIMARY[:2]else 0;built[a]='NOT_BUILT'if arith[a][str(settle)]['largest']>7 else'BUILT'
 save('TEXT_AUDIT.json',dict(before_first_new_cipher=True,cells=arith,built=built));s=state();s['built']=built;s['removed_edges']={a:len(plan782(a)['loss'])for a in SPECS};seal(s)
 from projection782 import freeze;projections=freeze(arith)
 cache={};pred=[]
 with(G/'source_audit.jsonl').open('w')as out:
  for a in PRIMARY+REPORT:
   tag=text_tag(a)
   if tag in cache:continue
   vv=[]
   for i in range(64):
    q=source782(782020000+i,i,a);check_source(q,a,global_check=False);bad=global24_separate(q['pt']);assert bool(bad)==bool(global_no24(q['pt']));flat=sum(q['pt'],[]);hist=dict(collections.Counter(len(g)for g in plan782(a)['groups']));vv.append(dict(index=i,language=q['language'],source_hash=q['source_hash'],no24=bad,source_histogram=hist));out.write(canon(dict(arm=a,source=q))+'\n')
    if a.startswith('K0'):
     pr=prediction(q['pt'],kernel);pred.append(dict(arm=a,index=i,**pr))
   cache[tag]=vv;sourceaudit[tag]=dict(arm=a,n=64,no24_failures=sum(bool(r['no24'])for r in vv),details=vv,histogram=plan782(a)['class_histogram'],target={'2':41,'3':17,'4':35,'5':18})
   clock('stage2_source_recipe',arm=a,no24=sourceaudit[tag]['no24_failures'])
 save('SOURCE_AUDIT.json',dict(passed=True,recipes=sourceaudit,independent_literal_checker=True));save('SOURCE_KERNEL_COMPANION.json',dict(report_only=True,rows=pred))
 #128 full-size IRREG keys, literal no-double proof plus separate decode and settle3 supplied-state check.
 kk=H.keys([dict(trial=782030000+i,index=i,A=len(S.book_for(i)['alphabet']),language=S.book_for(i)['language'])for i in range(128)],G/'irreg_legality/keys');checks=[]
 import validation782 as Q
 for i,(t,krow)in enumerate(kk.items()):
  k=krow['keys']['IRREG_R6_3'];V.legal_key(k,'IRREG_R6_3');src=source782(t,i,'IRREG_SB3L');q=packet782(src,k,'IRREG_SB3L','legality');Q.physical(q);assert all(x!=y for b in q['S']for x,y in zip(b,b[1:]));settled=P.forced_windows(plan782('IRREG_SB3L')['ids'],3)
  for bi,bj,delta,lo,hi in settled:
   pairs=list(zip(q['S'][bi][lo:hi],q['S'][bj][lo+delta:hi+delta]));forward={};backward={}
   for x,y in pairs:assert forward.setdefault(x,y)==y and backward.setdefault(y,x)==x
  checks.append(dict(trial=t,key_hash=digest(k),packet_hash=q['packet_hash']))
 save('IRREG_LEGALITY.json',dict(passed=True,keys=128,characters=128*1027,zero_doubles=True,proof='R independent on C83; each swap preserves bank and complement, S advances one, so emitted old-bank label lies outside next read bank irrespective of delayed action and rotated reader. Last3 plaintext symbols determine queue; common suffix settles after3.',physical_inverse=True,checks=checks))
 save('SCIENCE_FREEZE.json',dict(utc=clock('science_freeze')['utc'],code={p.name:sha(p)for p in D.iterdir()if p.suffix in ['.py','.cpp','.cjs']},checklist=sha(D/'CONTROL_CHECKLIST.json'),projections=sha(D/'PROJECTIONS_PRE_DRAW.json')));checkpoint('stage2',built=built)

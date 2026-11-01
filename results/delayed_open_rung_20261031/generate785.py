print('785_GENERATE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from laws785 import *
model=load('sourceplant785',OLD/'generated/code/model518.py')
def plant(p,tag):
 r=random.Random(int.from_bytes(hashlib.sha256(f'785:{tag}'.encode()).digest()[:16],'little'));key=draw(p,r,True);failed=0
 while True:
  src=model.source(p,r)
  if src is not None:break
  failed+=1
  if failed>100000:raise RuntimeError('source cap')
 pt=src['pt'];ct=encode(key,pt)
 assert tree(pt)==p['prefix']==tree(ct) and positions(key,ct,True)==pt and positions(key,pt)==ct
 return dict(tag=tag,params=p,ciphertext=ct),dict(key=key,plaintext=pt,source=src,source_failures=failed)
def gaprule(pk,ans):
 n=pk['params']['n'];counts=[[0,0] for _ in range(n)];gaps=[0,0];short=[0,0]
 for row in pk['ciphertext']:
  seen={}
  for t,c in enumerate(row):
   counts[c][t%2]+=1
   for prev in seen.get(c,[]):
    g=t-prev;gaps[g%2]+=1
    if g<=12:short[g%2]+=1
   seen.setdefault(c,[]).append(t)
 actual=set(ans['key']['deck'][x] for x in ans['key']['B']);obs=[x for x in range(n) if sum(counts[x])];pred={x:counts[x][0]>=counts[x][1] for x in obs};ok=sum(pred[x]==(x in actual) for x in obs)
 tp=sum(pred[x] for x in obs if x in actual);tn=sum(not pred[x] for x in obs if x not in actual);pos=sum(x in actual for x in obs);neg=len(obs)-pos
 return dict(tag=pk['tag'],observed=len(obs),correct=ok,accuracy=ok/len(obs),balanced_accuracy=(tp/pos+tn/neg)/2 if pos and neg else None,even_gap_share=gaps[0]/sum(gaps) if sum(gaps) else None,odd_gap_share=gaps[1]/sum(gaps) if sum(gaps) else None,short_even_share=short[0]/sum(short) if sum(short) else None,predictions=[dict(label=x,even=counts[x][0],odd=counts[x][1],predict_bank=pred[x],actual_bank=x in actual) for x in obs])
if __name__=='__main__':
 clock('stage2_before')
 proofs=[];orbits=[];tests=0
 for law in ['R','I']:
  for a,d,k in itertools.product([3,4],[0,3],[1,2]):
   p=dict(n=11,a=a,d=d,k=k,law=law)
   if law=='I' and k==1:
    proofs.append(dict(**p,status='NOT_DEFINED_REPORT_ONLY',reason='unchanged balanced IRREG requires integral k/2; no rounded new law substituted'));continue
   for seed in range(16):
    key=draw(p,random.Random(785010000+seed));assert legal(key,p)
    for w in itertools.product(range(a),repeat=5):
     ct=encode(key,[w]);assert ct==positions(key,[w]) and positions(key,ct,True)==[list(w)] and all(x!=y for row in ct for x,y in zip(row,row[1:]));tests+=1
   proofs.append(dict(**p,status='PASS',zero_doubles='universal bank-separation proof; exhaustive length5 at16 keys; no rejected keys',roundtrip=True))
 for law in ['R','I']:
  for a in [27,30]:
   for z in range(128):
    p=dict(n=83,a=a,d=3,k=6,law=law);key=draw(p,random.Random(785020000+z));assert legal(key,p);w=[random.Random(785030000+z*1000+i).randrange(a) for i in range(256)];ct=encode(key,[w]);assert positions(key,ct,True)==[w] and positions(key,[w])==ct and not any(x==y for x,y in zip(ct[0],ct[0][1:]));seen={0};todo=[0]
    while todo:
     x=todo.pop()
     for U in [key['S']]+key['actions']:
      if U[x] not in seen:seen.add(U[x]);todo.append(U[x])
    orbits.append(dict(law=law,a=a,seed=z,orbit=len(seen),rejected=0))
 # Covariance witness: distinct first letters, d identical successors, then fixed face relabelling.
 cov=[]
 for law in ['R','I']:
  for d in [0,3]:
   p=dict(n=11,a=4,d=d,k=2,law=law);key=draw(p,random.Random(785040000+d));_,ss=encode(key,[[0]+[2]*d,[1]+[2]*d],True);s,t=ss;assert s['q']==t['q'];sigma={x:y for x,y in zip(s['deck'],t['deck'])};suffix=[0,3,1,2,0,1,1,3]*4;left=encode({**key,'deck':s['deck']},[s['q']+suffix]) if False else None
   D1=s['deck'];D2=t['deck'];q=s['q'];checks=0
   for a in suffix:
    shift=sum(x+1 for x in q if x>=0);bank=key['B'] if law=='R' else key['read'];site=bank[(a+shift)%len(bank)];assert sigma[D1[site]]==D2[site];old=q[0] if q else a;U=key['S'] if old<0 else key['actions'][old];D1=[D1[x] for x in U];D2=[D2[x] for x in U];q=q[1:]+[a] if q else [];checks+=1
   cov.append(dict(law=law,d=d,checks=checks,settled_after=d,pass_=True))
 save('LEGALITY.json',dict(toy_rows=proofs,exhaustive_words=tests,fullsize_keys=len(orbits),fullsize_orbits=orbits,covariance=cov,no_keys_rejected=True,zero_double_proof='B independent in C_N; S(B) disjoint B; every T preserves B and complement, hence U(B)=S(B); card just emitted moves outside B; next read remains in B. Includes blank commits.'))
 clock('stage2_legality_checkpoint')
 # Descriptive source-positive and shape census, independent of fresh study draws.
 from collections import Counter
 import statistics
 rows=[];shortcuts=[];flat={}
 for ci,cell in enumerate(CELLS):
  p=pcell(cell);crows=[]
  for z in range(512 if cell in ['R3','R4','I4'] else 64):
   pk,ans=plant(p,785600000+ci*10000+z);sh=shape(pk);row=dict(cell=cell,tag=pk['tag'],source_failures=ans['source_failures'],**sh);rows.append(row);crows.append(row)
   if z<64:shortcuts.append(dict(cell=cell,**gaprule(pk,ans)))
  flat[cell]=dict(draws=len(crows),open=sum(r['shape']=='OPEN' for r in crows)/len(crows),closed=sum(r['shape']=='CLOSED' for r in crows)/len(crows),labels_min=min(r['labels'] for r in crows),labels_max=max(r['labels'] for r in crows),labels_median=statistics.median(r['labels'] for r in crows),largest_share_median=statistics.median(r['largest_share'] for r in crows),smallest_share_median=statistics.median(r['smallest_all_share'] for r in crows),smallest_observed_share_median=statistics.median(r['smallest_observed_share'] for r in crows),uniform=1/11,source_failures=sum(r['source_failures'] for r in crows))
  save('SOURCE_CENSUS_ROWS.json',rows);save('FLATNESS.json',flat);save('SHORTCUT_ROWS.json',shortcuts)
 save('SHORTCUT.json',{cell:{k:statistics.mean(r[k] for r in shortcuts if r['cell']==cell and r[k] is not None) for k in ['accuracy','balanced_accuracy','even_gap_share','odd_gap_share','short_even_share']} for cell in CELLS})
 clock('stage1_shortcut_and_stage2_census_checkpoint')
 # First-come OPEN packets. Removed pilots use A4; there is no planted-key selection.
 cohort=[];ledger=[]
 for ci,cell in enumerate(CELLS):
  p=pcell(cell);family=p['law'];need=CELLS[cell][3];pilotneed=2 if cell in ['R4','I4'] else 0
  if cell in ['R4','I4'] and flat[cell]['open']<.02:continue
  idx=0
  while need or pilotneed:
   tag=785100000+ci*100000+idx;idx+=1;pk,ans=plant(p,tag);sh=shape(pk);role='discard' if sh['shape']!='OPEN' else 'pilot' if pilotneed else 'fresh'
   ledger.append(dict(tag=tag,cell=cell,source_failures=ans['source_failures'],shape=sh['shape'],labels=sh['labels'],role=role,object_sha=objsha(pk)))
   if role=='discard':continue
   if role=='pilot':pilotneed-=1
   else:need-=1
   save(f'generated/solver/packet{tag}.input.json',pk);save(f'generated/evaluator/{tag}.json',ans);cohort.append(dict(tag=tag,cell=cell,fresh=role=='fresh',role=role,input_sha=objsha(pk),**sh))
   if role=='pilot':save(f'generated/oracle/{tag}.json',dict(key=ans['key'],supplied_actions=[0,1],oracle_only=True))
  save('COHORT.json',cohort);save('DRAW_LEDGER.json',ledger)
 clock('stage2_checkpoint')
